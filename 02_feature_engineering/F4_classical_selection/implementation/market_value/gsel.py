# -*- coding: utf-8 -*-
"""
gsel -- the adopted statistical feature-selection procedure, as a reusable implementation.

THE ADOPTED METHODOLOGY (approved 2026-12-23)

    relevance   a variable is RELEVANT if   |Spearman rho| >= 0.050   OR   eta >= 0.050
                at ANY of the prediction horizons, where `eta` is the bias-corrected
                correlation ratio on the correlation scale, sqrt(max(epsilon_squared, 0)),
                computed over quantile groups of the FEATURE (deciles) or, for an unordered
                categorical, over its own levels.  The TARGET is never discretized.

    redundancy  among relevant variables, any pair with |Pearson r| >= 0.90 is resolved
                iteratively in descending |r|, on the pair's COMMON ROWS, by
                    1  number of relevance criteria passed
                    2  correlation ratio, material margin (eta-squared difference >= 0.005)
                    3  coverage
                    4  correlation ratio, immaterial margin
                    5  lexicographic
                Unordered categoricals are screened as ONE VARIABLE EACH and are not placed in
                the numeric redundancy graph; indicator-level redundancy belongs to encoding.

    categorical levels with fewer than 10 DISTINCT PLAYERS of support are pooled before the
                correlation ratio is computed, and a surviving categorical is one-hot encoded
                only after the variable itself has survived.

This module is written to be applied to other candidate pools -- the MALMAS and hybrid pools --
without modification.  It takes a measurements frame, a development panel and a candidate list;
it knows nothing about market value specifically.

    from gsel import select, THRESHOLD
    result = select(panel_dev, candidates, measures, horizons=[1, 2, 3])

Nothing here fits a model, touches a test split, or reads a target beyond the columns named.
"""
import itertools

import numpy as np
import pandas as pd

from g00_stats import eta_corrected, feature_groups, BINS

THRESHOLD = 0.050
REDUNDANCY = 0.90
MATERIAL = 0.005
MIN_PLAYERS = 10
MIN_N = 200


#  ---------------------------------------------------------------------------------------------
#  categorical support
#  ---------------------------------------------------------------------------------------------
def pooling_plan(frame, cat_cols, id_col, min_players=MIN_PLAYERS):
    """Which levels of each categorical have fewer than `min_players` DISTINCT PLAYERS.

    Row count is not the right support measure for a panel: one player contributing forty rows
    is one observation of that level, not forty.  Returns {col: {'pooled': [...], 'kept': [...],
    'support': {level: n_players}}}.
    """
    plan = {}
    for c in cat_cols:
        if c not in frame.columns:
            continue
        g = frame.groupby(c, observed=True)[id_col].nunique()
        pooled = sorted(str(k) for k, v in g.items() if v < min_players)
        plan[c] = dict(pooled=pooled,
                       kept=sorted(str(k) for k, v in g.items() if v >= min_players),
                       support={str(k): int(v) for k, v in g.items()})
    return plan


def apply_pooling(values, plan_for_col, label='__pooled__'):
    s = pd.Series(values).astype('object')
    if not plan_for_col or not plan_for_col['pooled']:
        return s.to_numpy()
    return s.where(~s.astype(str).isin(set(plan_for_col['pooled'])), other=label).to_numpy()


#  ---------------------------------------------------------------------------------------------
#  relevance
#  ---------------------------------------------------------------------------------------------
def relevance(measures, threshold=THRESHOLD, measure_cols=('abs_rho', 'eta')):
    """Apply the relevance rule to a measurements frame for ONE dataset.

    `measures` has one row per (variable, horizon) with the measure columns.  Returns a frame
    indexed by variable with the best value of each measure, which measures passed, and the
    number of criteria passed (needed by redundancy step 1).
    """
    rows = []
    for v, g in measures.groupby('variable'):
        best = {m: (float(np.nanmax(g[m].to_numpy(float)))
                    if np.isfinite(g[m].to_numpy(float)).any() else np.nan)
                for m in measure_cols}
        passed = [m for m in measure_cols
                  if np.isfinite(best[m]) and best[m] >= threshold]
        rows.append(dict(variable=v, n_criteria=len(passed),
                         passed_on=','.join(passed) if passed else '',
                         is_relevant=bool(passed),
                         **{'best_' + m: best[m] for m in measure_cols}))
    return pd.DataFrame(rows).set_index('variable')


#  ---------------------------------------------------------------------------------------------
#  redundancy
#  ---------------------------------------------------------------------------------------------
def redundancy(frame, variables, n_criteria, target_cols, threshold=REDUNDANCY,
               material=MATERIAL, min_n=MIN_N):
    """Iterative correlation-based pruning with the five-step retention rule.

    `variables` must be numeric columns of `frame`.  `target_cols` are the target columns the
    correlation ratio is computed against on common rows.  Returns (survivors, decisions).
    """
    nums = [c for c in variables if c in frame.columns]
    if len(nums) < 2:
        return set(nums), []
    X = frame[nums].apply(pd.to_numeric, errors='coerce')
    P = X.corr(method='pearson').abs()
    notna = {c: X[c].notna().to_numpy() for c in nums}
    cover = {c: float(X[c].notna().mean()) for c in nums}
    cache = {}

    def eta_common(c, rows, rk):
        key = (c, rk)
        if key in cache:
            return cache[key]
        v = X[c].to_numpy(float)
        vals = []
        for tc in target_cols:
            y = frame[tc].to_numpy(float)
            ok = rows & np.isfinite(v) & np.isfinite(y)
            if ok.sum() < min_n:
                continue
            g = feature_groups(v[ok], False)
            if g is None:
                continue
            _, e2, _, _ = eta_corrected(g, y[ok])
            if np.isfinite(e2):
                vals.append(e2)
        cache[key] = float(np.mean(vals)) if vals else np.nan
        return cache[key]

    pairs = []
    for a, b in itertools.combinations(nums, 2):
        r = P.loc[a, b]
        if np.isfinite(r) and r >= threshold:
            pairs.append((a, b, float(r)))
    pairs.sort(key=lambda p: -p[2])

    alive, decisions = set(nums), []
    for a, b, r in pairs:
        if a not in alive or b not in alive:
            continue
        rows = notna[a] & notna[b]
        rk = '%s|%s' % (a, b)
        ca, cb = int(n_criteria.get(a, 0)), int(n_criteria.get(b, 0))
        if ca != cb:
            step, drop = 1, (b if ca > cb else a)
            detail = 'criteria passed %d vs %d' % (ca, cb)
        else:
            ea, eb = eta_common(a, rows, rk), eta_common(b, rows, rk)
            diff = (ea - eb) if np.isfinite(ea) and np.isfinite(eb) else 0.0
            if abs(diff) >= material:
                step, drop = 2, (b if diff > 0 else a)
                detail = 'eta2 on common rows %.5f vs %.5f (material)' % (ea, eb)
            elif abs(cover[a] - cover[b]) > 1e-9:
                step, drop = 3, (b if cover[a] > cover[b] else a)
                detail = 'coverage %.4f vs %.4f' % (cover[a], cover[b])
            elif abs(diff) > 1e-12:
                step, drop = 4, (b if diff > 0 else a)
                detail = 'eta2 on common rows %.5f vs %.5f (immaterial)' % (ea, eb)
            else:
                step, drop = 5, max(a, b)
                detail = 'exact tie, lexicographic'
        alive.discard(drop)
        decisions.append(dict(a=a, b=b, pearson_r=r, resolved_by=step, dropped=drop,
                              retained=(b if drop == a else a), detail=detail))
    return alive, decisions


#  ---------------------------------------------------------------------------------------------
#  the whole procedure
#  ---------------------------------------------------------------------------------------------
def select(panel_dev, candidates, measures, target_cols, categorical=(), id_col='pid',
           threshold=THRESHOLD, measure_cols=('abs_rho', 'eta')):
    """Apply relevance then redundancy to one dataset.  Development rows only.

    Returns a dict with the relevance frame, the survivors, the redundancy decisions, the
    categorical pooling plan, and a per-candidate decision record.
    """
    rel = relevance(measures, threshold=threshold, measure_cols=measure_cols)
    relevant_vars = [v for v in candidates if v in rel.index and rel.loc[v, 'is_relevant']]
    cats = [c for c in relevant_vars if c in categorical]
    nums = [c for c in relevant_vars if c not in categorical]
    ncrit = {v: rel.loc[v, 'n_criteria'] for v in relevant_vars}

    survivors, decisions = redundancy(panel_dev, nums, ncrit, target_cols, threshold=REDUNDANCY)
    selected = set(survivors) | set(cats)

    plan = pooling_plan(panel_dev, [c for c in categorical if c in candidates], id_col)

    dropped_by = {d['dropped']: d for d in decisions}
    records = []
    for v in candidates:
        r = rel.loc[v] if v in rel.index else None
        if r is None or not r.is_relevant:
            outcome, why = 'removed: not relevant', (
                'best |rho| %s, best eta %s, both below %.3f'
                % ('%.4f' % r.best_abs_rho if r is not None and np.isfinite(r.best_abs_rho)
                   else 'undefined',
                   '%.4f' % r.best_eta if r is not None and np.isfinite(r.best_eta) else 'n/a',
                   threshold) if r is not None else 'not measured (insufficient rows)')
        elif v in selected:
            outcome, why = 'SELECTED', 'passed on %s' % r.passed_on
        else:
            d = dropped_by.get(v, {})
            outcome = 'removed: redundant'
            why = ('|Pearson r| = %.4f with %s; resolved at step %d (%s)'
                   % (d.get('pearson_r', float('nan')), d.get('retained', '?'),
                      d.get('resolved_by', -1), d.get('detail', '')))
        records.append(dict(
            variable=v, outcome=outcome, reason=why,
            is_categorical=v in categorical,
            best_abs_rho=(r.best_abs_rho if r is not None else np.nan),
            best_eta=(r.best_eta if r is not None else np.nan),
            n_criteria=(int(r.n_criteria) if r is not None else 0),
            passed_on=(r.passed_on if r is not None else '')))

    return dict(relevance=rel, relevant=relevant_vars, selected=sorted(selected),
                decisions=decisions, pooling=plan, records=pd.DataFrame(records))


def encoded_columns(selected, pooling, categorical=(), drop_first=True):
    """How many model-ready columns `selected` becomes after one-hot encoding.

    Reported separately from the SELECTED VARIABLE count: a categorical is one variable however
    many indicators it becomes.  `drop_first` omits one level as the reference category, which is
    what an intercept model requires and what keeps the indicators from being exactly collinear --
    the same condition the redundancy step was applied to enforce.
    """
    n, detail = 0, []
    for v in selected:
        if v in categorical and v in pooling:
            k = len(pooling[v]['kept']) + (1 if pooling[v]['pooled'] else 0)
            add = max(k - 1, 1) if drop_first else k
            detail.append(dict(variable=v, levels=k, columns=add))
            n += add
        else:
            n += 1
    return n, pd.DataFrame(detail)
