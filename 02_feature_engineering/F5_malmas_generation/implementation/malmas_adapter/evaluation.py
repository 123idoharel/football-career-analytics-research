# -*- coding: utf-8 -*-
"""Internal candidate evaluation -- the substituted gain evaluators.

Preserved from upstream, unchanged:
  * one candidate at a time, baseline versus baseline + candidate
  * cross-validation on development data only
  * acceptance is is_effective = gain > 0
  * the classification gain is the UNWEIGHTED SUM of an AUC difference and an
    accuracy difference, with macro one-vs-rest AUC (main_func.py:442-493)
  * the internal model is upstream's own get_model()

Adapted, each for a stated reason:
  M1  missing values are PRESERVED as NaN and routed by XGBoost, never filled
      with 0 as upstream's preprocess_X does -- 0 is a meaningful value for a
      per-90 metric, and structural season absence is itself informative
  M2  player-grouped folds, fixed once per cell
  M3  independent per-target evaluation, aggregated by an equal-weight mean
  M4  for regression, the POOLED RELATIVE RMSE IMPROVEMENT, because upstream's
      nrmse = RMSE / mean(y) is undefined in practice on a log-ratio target
      whose mean is near zero and changes sign between settings
  M10 the evaluation baseline is Configuration B, a restriction applied here
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence

from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, roc_auc_score

#: plan section 8.3 -- eps = EPS_SCALE * sd(y_t) on rows_t
EPS_SCALE = 1e-9


# ---------------------------------------------------------------------------
# Encoding. Deterministic, fitted on the complete development population once
# per cell and applied unchanged. NaN stays NaN -- this is not imputation.
# ---------------------------------------------------------------------------
class OrdinalEncoding:
    def __init__(self) -> None:
        self.maps: Dict[str, Dict[object, int]] = {}

    def fit(self, df: pd.DataFrame) -> 'OrdinalEncoding':
        for col in df.columns:
            s = df[col]
            if s.dtype == object or str(s.dtype) in ('category', 'string'):
                cats = pd.Index(s.dropna().astype(str).unique()).sort_values()
                self.maps[col] = {c: i for i, c in enumerate(cats)}
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = {}
        for col in df.columns:
            s = df[col]
            if col in self.maps:
                out[col] = s.astype(object).where(s.notna()).map(
                    lambda v: self.maps[col].get(str(v), np.nan)
                    if v is not None and v == v else np.nan).astype('float64')
            elif s.dtype == object or str(s.dtype) in ('category', 'string'):
                # a candidate-produced categorical never seen at fit time
                cats = pd.Index(s.dropna().astype(str).unique()).sort_values()
                m = {c: i for i, c in enumerate(cats)}
                out[col] = s.astype(object).where(s.notna()).map(
                    lambda v: m.get(str(v), np.nan)
                    if v is not None and v == v else np.nan).astype('float64')
            elif str(s.dtype) == 'bool':
                out[col] = s.astype('float64')
            elif str(s.dtype).startswith(('Int', 'UInt', 'Float', 'boolean')):
                out[col] = s.astype('Float64').astype('float64')
            else:
                out[col] = pd.to_numeric(s, errors='coerce').astype('float64')
        return pd.DataFrame(out, index=df.index)


def validity_verdict(frame: pd.DataFrame) -> Dict[str, str]:
    """Plan section 12.3: reject infinities and all-null; keep NaN; keep constants."""
    verdicts = {}
    for col in frame.columns:
        s = frame[col]
        if s.isna().all():
            verdicts[col] = 'reject_all_null'
            continue
        if pd.api.types.is_numeric_dtype(s) and np.isinf(
                pd.to_numeric(s, errors='coerce').to_numpy(dtype='float64',
                                                           na_value=np.nan)).any():
            verdicts[col] = 'reject_infinite'
            continue
        verdicts[col] = 'accept'
    return verdicts


# ---------------------------------------------------------------------------
@dataclass
class EvaluationContext:
    """Everything the substituted evaluators need, keyed by the run.

    Upstream carries one target_column string; the adapter passes one designated
    name to satisfy its drop, and the evaluator reads the real target list here.
    """
    cell_key: str
    task: str                       # 'classification' | 'regression'
    targets: List[str]
    y: pd.DataFrame                 # development targets, aligned to baseline
    folds: np.ndarray               # fixed fold id per development row
    eval_mask: np.ndarray           # rows the internal model is scored on
    baseline_columns: List[str]     # Configuration B baseline, grows on persist
    encoding: OrdinalEncoding = field(default_factory=OrdinalEncoding)
    model_factory: Optional[object] = None
    n_folds: int = 5
    eps_scale: float = EPS_SCALE
    #: baseline scores keyed by the baseline column tuple. Upstream calls the
    #: evaluator once per agent-round, so without this the baseline is refit on
    #: every call -- 5 of every 15 model fits. The cache changes no result: the
    #: key is the exact baseline, which only changes when persist_top appends a
    #: feature, and that invalidates it automatically.
    _baseline_cache: Dict[tuple, dict] = field(default_factory=dict,
                                               repr=False)
    baseline_fits_saved: int = 0

    #: Parallel fitting, approved 2026-12-20. `fit_workers` is how many folds
    #: fit at once; `fit_n_jobs` is the cores each one asks for. 1/None keeps
    #: the original sequential behaviour exactly. Measured per candidate with
    #: the baseline cached: 1.81x / 1.50x / 2.58x on the 553-, 19,997- and
    #: 21,763-row cells, BIT-IDENTICAL every time (t14). Bounded deliberately:
    #: each worker holds its own design matrix, and peak process RSS was
    #: 994 MB at 5 workers.
    fit_workers: int = 1
    fit_n_jobs: Optional[int] = None
    #: plan 10.4 -- statistic recomputations, NOT model fits
    population_refits: int = 0

    def rows_for_target(self, t: str) -> np.ndarray:
        """rows_t -- development rows where t is non-null, intersected with the
        evaluation sample. Never intersected ACROSS targets."""
        return (self.y[t].notna().to_numpy()) & self.eval_mask


# ---------------------------------------------------------------------------
def _one_fold(ctx, f, folds, Xr, Xr_fold, yr, classification, classes):
    """Fit ONE fold and return its slice. Pure with respect to the context.

    Everything this touches is already materialised: the frames, the fold
    vector and the target. In particular it never executes candidate code,
    so `population`'s thread-local recorder is NEVER set inside a worker --
    which is the property that makes parallel fitting safe (see
    `_fit_predict`).
    """
    tr = folds != f
    va = ~tr
    if not va.any() or not tr.any():
        return f, None, None
    model = ctx.model_factory()
    if ctx.fit_n_jobs:
        # Each worker gets a share of the cores. Without this every worker
        # asks for all of them and they thrash; measured 2.5x slower.
        try:
            model.set_params(n_jobs=ctx.fit_n_jobs)
        except Exception:                                      # noqa: BLE001
            pass
    ytr = yr.iloc[tr]
    Xf = Xr if Xr_fold is None else Xr_fold[f]
    if classification:
        codes = {c: i for i, c in enumerate(classes)}
        model.fit(Xf.iloc[tr], ytr.map(codes).to_numpy())
        p = model.predict_proba(Xf.iloc[va])
        present = sorted({codes[c] for c in np.unique(ytr.to_numpy())})
        full = np.zeros((p.shape[0], len(classes)), dtype='float64')
        for j, cls in enumerate(present):
            full[:, cls] = p[:, j]
        return f, np.array(present)[p.argmax(axis=1)], full
    model.fit(Xf.iloc[tr], ytr.to_numpy())
    return f, model.predict(Xf.iloc[va]), None


def _fit_predict(ctx: EvaluationContext, X: pd.DataFrame, y: pd.Series,
                 rows: np.ndarray, classification: bool,
                 per_fold_X: Optional[List[pd.DataFrame]] = None):
    """Out-of-fold predictions on rows, using the FIXED fold assignment.

    `per_fold_X` is plan 10.4. For a population-dependent candidate the
    feature is not one column but five -- one per fold, each fitted on that
    fold's TRAINING rows only -- so the rows a fold scores never contributed
    to the statistic used to score them. The model fits are unchanged in
    number; only which column they see changes.

    **Parallel fitting (approved 2026-12-20).** The folds are independent:
    different training rows, the same model specification, and -- under plan
    10.4 -- their OWN already-materialised frame. Running them concurrently
    changes only WHEN each fit happens, never what it computes, and the
    out-of-fold slices are reassembled by fold index so the result does not
    depend on completion order.

    The leakage safeguard is structural, not incidental. Every `per_fold_X[f]`
    is built BEFORE this function is called, on the calling thread, inside
    `population_scope`. No worker executes candidate code, so no worker ever
    has a thread-local population recorder -- a fold physically cannot reach
    another fold's reference population from here. `t14` asserts this with a
    tripwire rather than trusting the argument.
    """
    idx = np.flatnonzero(rows)
    folds = ctx.folds[idx]
    Xr = X.iloc[idx]
    Xr_fold = ([f.iloc[idx] for f in per_fold_X]
               if per_fold_X is not None else None)
    yr = y.iloc[idx]
    pred = np.full(len(idx), np.nan, dtype='float64')
    proba = None
    classes = np.unique(yr.to_numpy()) if classification else None
    if classification:
        proba = np.full((len(idx), len(classes)), np.nan, dtype='float64')

    args = (folds, Xr, Xr_fold, yr, classification, classes)
    if ctx.fit_workers and ctx.fit_workers > 1:
        with ThreadPoolExecutor(max_workers=ctx.fit_workers) as ex:
            done = list(ex.map(lambda f: _one_fold(ctx, f, *args),
                               range(ctx.n_folds)))
    else:
        done = [_one_fold(ctx, f, *args) for f in range(ctx.n_folds)]

    for f, p, full in done:
        if p is None:
            continue
        va = folds == f
        pred[va] = p
        if full is not None:
            proba[va] = full
    return idx, pred, proba, classes


def _record_fold_dispersion(rec: dict, target: str, fold_gains, fold_scores):
    """Write the dispersion evidence for one target. Adds keys only.

    `gain_se::t` is the standard error of the aggregate gain for this target.
    With it and `n::t`, the smallest evaluation sample that still separates a
    gain of a given size from noise follows directly, because the error grows
    as sqrt(n_full / n).
    """
    vals = [g for g in fold_gains if g == g]
    rec[f'gain_folds::{target}'] = ';'.join(f'{g:.6g}' for g in fold_gains)
    rec[f'fold_n::{target}'] = ';'.join(str(f.get('n', 0)) for f in fold_scores)
    if len(vals) >= 2:
        sd = float(np.std(vals, ddof=1))
        rec[f'gain_sd_folds::{target}'] = sd
        rec[f'gain_se::{target}'] = sd / float(np.sqrt(len(vals)))
    else:
        rec[f'gain_sd_folds::{target}'] = float('nan')
        rec[f'gain_se::{target}'] = float('nan')


def _fold_component_scores(ctx, idx, y, pred, proba, classes, folds_of_idx):
    """Per-fold scores from the SAME out-of-fold predictions. No extra fits.

    EVIDENCE ONLY (approved 2026-12-20). The aggregate gain and the acceptance
    rule are untouched; this adds the dispersion of the gain across folds, from
    which the sampling error of the aggregate can be estimated:

        SE(gain) ~= sd(per-fold gain) / sqrt(n_folds)

    and, because a fold holds about n/n_folds rows, the error at a SMALLER
    evaluation sample follows SE(n) ~= SE(n_full) * sqrt(n_full / n). That is
    what makes it possible to ask whether 5,000-10,000 rows would still
    separate a real gain from noise, WITHOUT running the pilot twice.
    """
    out = []
    yr = y.iloc[idx].to_numpy()
    for f in range(ctx.n_folds):
        m = folds_of_idx == f
        n_f = int(m.sum())
        if n_f < 2:
            out.append({'n': n_f, 'auc': float('nan'), 'acc': float('nan'),
                        'rmse': float('nan')})
            continue
        if ctx.task == 'classification':
            try:
                auc, acc = _classification_scores(yr[m], pred[m],
                                                  proba[m] if proba is not None
                                                  else None, classes)
            except Exception:                                  # noqa: BLE001
                auc, acc = float('nan'), float('nan')
            out.append({'n': n_f, 'auc': auc, 'acc': acc})
        else:
            sse = float(np.nansum((yr[m] - pred[m]) ** 2))
            out.append({'n': n_f, 'rmse': float(np.sqrt(sse / max(1, n_f)))})
    return out


def _classification_scores(yr: np.ndarray, pred: np.ndarray,
                           proba: np.ndarray, classes: np.ndarray):
    codes = {c: i for i, c in enumerate(classes)}
    y_int = np.array([codes[v] for v in yr])
    acc = accuracy_score(y_int, pred)
    if len(classes) == 2:
        auc = roc_auc_score(y_int, proba[:, 1])
    else:
        auc = roc_auc_score(y_int, proba, multi_class='ovr', average='macro')
    return float(auc), float(acc)


def evaluate_candidates(ctx: EvaluationContext,
                        base: pd.DataFrame,
                        candidates: pd.DataFrame,
                        refit: Optional[Dict[str, Callable]] = None
                        ) -> pd.DataFrame:
    """Score every candidate column against the current baseline.

    Returns one row per candidate with the aggregate gain G, the per-target
    vector, every N_t, and the diagnostics the plan requires.
    """
    verdicts = validity_verdict(candidates)
    base_enc = ctx.encoding.transform(base[ctx.baseline_columns])

    # --- baseline scores, once per target, cached across evaluator calls ---
    cache_key = tuple(ctx.baseline_columns)
    cached = ctx._baseline_cache.get(cache_key)
    if cached is not None:
        ctx.baseline_fits_saved += ctx.n_folds * len(ctx.targets)
        base_scores = cached
        targets_to_score = []
    else:
        base_scores = {}
        targets_to_score = list(ctx.targets)
    for t in targets_to_score:
        rows = ctx.rows_for_target(t)
        n_t = int(rows.sum())
        if n_t < ctx.n_folds:
            base_scores[t] = {'n': n_t, 'skip': 'too_few_rows'}
            continue
        y = ctx.y[t]
        if ctx.task == 'classification':
            idx, pred, proba, classes = _fit_predict(ctx, base_enc, y, rows, True)
            auc, acc = _classification_scores(y.iloc[idx].to_numpy(), pred,
                                              proba, classes)
            base_scores[t] = {'n': n_t, 'auc': auc, 'acc': acc,
                              'classes': classes,
                              'folds': _fold_component_scores(
                                  ctx, idx, y, pred, proba, classes,
                                  ctx.folds[idx])}
        else:
            idx, pred, _, _ = _fit_predict(ctx, base_enc, y, rows, False)
            sse = float(np.nansum((y.iloc[idx].to_numpy() - pred) ** 2))
            rmse = float(np.sqrt(sse / n_t))
            sd = float(np.nanstd(y.iloc[idx].to_numpy()))
            base_scores[t] = {'n': n_t, 'rmse': rmse, 'sd': sd,
                              'eps': ctx.eps_scale * sd,
                              'folds': _fold_component_scores(
                                  ctx, idx, y, pred, None, None,
                                  ctx.folds[idx])}
    if cached is None:
        ctx._baseline_cache[cache_key] = base_scores

    # --- candidates --------------------------------------------------------
    results = []
    for col in candidates.columns:
        rec = {'feature': col, 'validity': verdicts[col]}
        if verdicts[col] != 'accept':
            rec.update({'gain': float('nan'), 'rejected': True})
            results.append(rec)
            continue
        cand_enc = ctx.encoding.transform(candidates[[col]])
        combined = pd.concat([base_enc, cand_enc], axis=1)

        # --- plan 10.4: refit a population-dependent feature per fold ------
        per_fold_X = None
        fn = (refit or {}).get(col)
        if fn is not None:
            per_fold_X = []
            for f in range(ctx.n_folds):
                refitted = fn(ctx.folds != f)
                enc = ctx.encoding.transform(
                    pd.DataFrame({col: refitted}, index=candidates.index))
                per_fold_X.append(pd.concat([base_enc, enc], axis=1))
            ctx.population_refits += ctx.n_folds
            rec['population_dependent'] = True
            rec['fitted_per_fold'] = True
        else:
            rec['population_dependent'] = False
            rec['fitted_per_fold'] = False

        per_target, degenerate = {}, []
        for t in ctx.targets:
            bs = base_scores[t]
            if 'skip' in bs:
                per_target[t] = float('nan')
                continue
            rows = ctx.rows_for_target(t)
            y = ctx.y[t]
            if ctx.task == 'classification':
                idx, pred, proba, classes = _fit_predict(
                    ctx, combined, y, rows, True, per_fold_X)
                auc, acc = _classification_scores(y.iloc[idx].to_numpy(), pred,
                                                  proba, classes)
                per_target[t] = (auc - bs['auc']) + (acc - bs['acc'])
                rec[f'auc_gain::{t}'] = auc - bs['auc']
                rec[f'acc_gain::{t}'] = acc - bs['acc']
                _cf = _fold_component_scores(ctx, idx, y, pred, proba,
                                             classes, ctx.folds[idx])
                _g = [((c.get('auc', float('nan')) - b.get('auc', float('nan')))
                       + (c.get('acc', float('nan')) - b.get('acc', float('nan'))))
                      for c, b in zip(_cf, bs.get('folds') or [])]
                _record_fold_dispersion(rec, t, _g, _cf)
            else:
                idx, pred, _, _ = _fit_predict(ctx, combined, y, rows,
                                               False, per_fold_X)
                sse = float(np.nansum((y.iloc[idx].to_numpy() - pred) ** 2))
                rmse = float(np.sqrt(sse / bs['n']))
                # The epsilon guard. eps = eps_scale * sd(y_t), so on a
                # DEGENERATE target sd is 0, eps is 0, and a strict `<` can
                # never fire -- the next line would then divide by a zero
                # baseline RMSE. The guard must therefore test sd as well and
                # compare with `<=`. Found by offline test 4.
                if bs['sd'] <= 0.0 or bs['rmse'] <= bs['eps']:
                    per_target[t] = 0.0
                    degenerate.append(t)
                else:
                    per_target[t] = (bs['rmse'] - rmse) / bs['rmse']
                rec[f'rmse::{t}'] = rmse
                # reported contrast only; cannot change the approved rule
                rec[f'sd_normalised::{t}'] = ((bs['rmse'] - rmse) / bs['sd']
                                              if bs['sd'] > 0 else float('nan'))
                rec[f'base_rmse::{t}'] = bs['rmse']
                _cf = _fold_component_scores(ctx, idx, y, pred, None, None,
                                             ctx.folds[idx])
                _g = [((b.get('rmse', float('nan')) - c.get('rmse', float('nan')))
                       / b['rmse']) if b.get('rmse') else float('nan')
                      for c, b in zip(_cf, bs.get('folds') or [])]
                _record_fold_dispersion(rec, t, _g, _cf)
            rec[f'gain::{t}'] = per_target[t]
            rec[f'n::{t}'] = bs['n']
        vals = [v for v in per_target.values() if v == v]
        rec['gain'] = float(np.mean(vals)) if vals else float('nan')
        rec['n_targets_scored'] = len(vals)
        rec['degenerate_baseline'] = ','.join(degenerate)
        rec['candidate_null_share'] = float(candidates[col].isna().mean())
        rec['rejected'] = False
        results.append(rec)

    out = pd.DataFrame(results)
    if 'gain' in out.columns:
        out = out.sort_values('gain', ascending=False,
                              na_position='last').reset_index(drop=True)
    return out
