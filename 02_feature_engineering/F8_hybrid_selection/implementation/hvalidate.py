# -*- coding: utf-8 -*-
"""Hybrid arm validation: exactly the analyses the classical arms performed.

classification -> the restricted player-block permutation null, 50 permutations per
                  dataset, evaluated at the same four relaxation rungs (METHODOLOGY 2.3).
market value   -> the threshold sensitivity ladder (THRESHOLD_SENSITIVITY). No
                  permutation: the market-value arm performed none.
Both           -> materialisation verification, category retention, origin contribution.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
import hrun
import clsfs
import gsel
from gtax import pro_category

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
NPERM = 50
SEED = 20261224
#: literature benchmarks x (1 - relaxation); 15% is the ADOPTED configuration
RUNGS = {'0%': (0.010, 0.100, 0.147), '15%': (0.0085, 0.085, 0.12495),
         '30%': (0.007, 0.070, 0.1029), '50%': (0.005, 0.050, 0.0735)}
MV_LADDER = [0.050, 0.070, 0.100]


def _screen(frame, numeric, cfg):
    """Coverage gate exactly as fit() applies it: below min_coverage is PARKED, not screened."""
    X = {c: pd.to_numeric(frame[c], errors='coerce').astype(float).values for c in numeric}
    cov = {c: float(np.isfinite(X[c]).mean()) for c in numeric}
    screened = [c for c in numeric if cov[c] >= cfg.min_coverage]
    return X, cov, screened


def _stats(X, screened, y, contrast_ok, cfg):
    """[eta2, rho, d_RE, d_ES, d_RS] per screened feature, as feature_stats returns it."""
    return {c: clsfs.feature_stats(X[c], y, contrast_ok, cfg) for c in screened}


def _rate(st, rung_cfg):
    """Share of screened features passing the k-of-3 rule, via the FROZEN passes()."""
    if not st:
        return np.nan
    n = sum(1 for v in st.values() if v is not None and clsfs.passes(v, rung_cfg)[0])
    return n / len(st)


def cls_null():
    rng = np.random.default_rng(SEED)
    out, det = [], []
    cfgs = {k: clsfs.Config(eta2=e, rho=r, delta=d) for k, (e, r, d) in RUNGS.items()}
    for key in hprep.units('classification'):
        frame, cands, unordered, tgts, _ = hprep.load_unit(key)
        numeric = [c for c in cands if c not in unordered]
        y = frame['final_class'].map(clsfs.CLASS_ORDER).values.astype(float)
        pid = frame['pid'].to_numpy()
        npl = {c: frame.loc[frame['final_class'] == c, 'pid'].nunique()
               for c in clsfs.CLASS_ORDER}
        contrast_ok = [min(npl[lo], npl[hi]) >= clsfs.APPROVED.min_class_players
                       for lo, hi in clsfs.CONTRASTS]
        X, cov, screened = _screen(frame, numeric, clsfs.APPROVED)
        obs = _stats(X, screened, y, contrast_ok, clsfs.APPROVED)
        nullp = {k: [] for k in RUNGS}
        for _ in range(NPERM):
            yp = clsfs.restricted_permutation(y, pid, rng)
            stp = _stats(X, screened, yp, contrast_ok, clsfs.APPROVED)
            for k in RUNGS:
                nullp[k].append(_rate(stp, cfgs[k]))
        for k in RUNGS:
            o = _rate(obs, cfgs[k])
            n = float(np.nanmean(nullp[k]))
            out.append(dict(unit=key, rung=k, n_numeric=len(numeric),
                            n_screened=len(screened), n_parked=len(numeric) - len(screened),
                            observed_relevance=round(o, 4), null_relevance=round(n, 4),
                            pass_rate_gap=round(o - n, 4),
                            ratio_obs_over_null=round(o / n, 3) if n > 0 else np.nan,
                            fdp_estimate=round(n / o, 4) if o > 0 else np.nan))
        det += [dict(unit=key, feature=c, eta2=v[0], rho=v[1],
                     max_abs_delta=max([abs(z) for z in v[2:] if np.isfinite(z)] or [np.nan]))
                for c, v in obs.items() if v is not None]
        a = [r for r in out if r['unit'] == key and r['rung'] == '15%'][0]
        print('    %-30s screened %3d  observed %.3f  null %.3f  ratio %s'
              % (key, a['n_screened'], a['observed_relevance'], a['null_relevance'],
                 a['ratio_obs_over_null']))
    N = pd.DataFrame(out)
    N.to_csv(os.path.join(OUT, 'VALIDATION_cls_permutation_null.csv'), index=False,
             encoding='utf-8-sig')
    pd.DataFrame(det).to_csv(os.path.join(OUT, 'VALIDATION_cls_observed_statistics.csv'),
                             index=False, encoding='utf-8-sig')
    return N


def mv_sensitivity():
    rows = []
    for key in hprep.units('market_value'):
        sub = hprep.SCOPE.sub(key)
        meas = pd.read_csv(os.path.join(OUT, sub, 'measures.csv'))
        frame, cands, unordered, tgts, _ = hprep.load_unit(key)
        kept = {}
        for th in MV_LADDER:
            rel = gsel.relevance(meas, threshold=th)
            relevant = [v for v in cands if v in rel.index and rel.loc[v, 'is_relevant']]
            nums = [v for v in relevant if v not in unordered]
            ncrit = {v: rel.loc[v, 'n_criteria'] for v in relevant}
            surv, dec = gsel.redundancy(frame, nums, ncrit,
                                        ['y_%d' % h for h in (1, 2, 3)],
                                        threshold=gsel.REDUNDANCY)
            sel = set(surv) | {v for v in relevant if v in unordered}
            kept[th] = sel
            rows.append(dict(unit=key, threshold=th, candidates=len(cands),
                             relevant=len(relevant), removed=len(dec), selected=len(sel)))
        rows[-1]['note'] = ('kept at 0.050 but not at 0.070: %d'
                            % len(kept[0.050] - kept[0.070]))
        print('    %-26s %s' % (key, ' | '.join('%.3f->%d' % (t, len(kept[t]))
                                                for t in MV_LADDER)))
    S = pd.DataFrame(rows)
    S.to_csv(os.path.join(OUT, 'VALIDATION_mv_threshold_sensitivity.csv'), index=False,
             encoding='utf-8-sig')
    return S


def verify_outputs():
    """Every materialised unit: shape, alignment, no all-NaN, no constant."""
    rows = []
    for key in hprep.units():
        sub = hprep.SCOPE.sub(key)
        d = os.path.join(OUT, sub)
        X = pd.read_parquet(os.path.join(d, 'selected.parquet'))
        y = pd.read_parquet(os.path.join(d, 'targets.parquet'))
        sf = pd.read_csv(os.path.join(d, 'selected_features.csv'))
        idc = [c for c in X.columns if c in ('obs_id', 'pid', 'depth')]
        feats = [c for c in X.columns if c not in idc]
        src = pd.read_parquet(os.path.join(hprep.POOLS, sub, 'targets.parquet'))
        tg = [c for c in y.columns if c not in idc]
        rows.append(dict(
            unit=key, rows=len(X), columns=len(feats), variables=len(sf),
            rows_match=len(X) == len(y),
            keys_aligned=bool((X[idc].values == y[idc].values).all()),
            keys_unique=not X[idc].duplicated().any(),
            no_all_nan=not any(X[c].isna().all() for c in feats),
            no_constant=not any(X[c].nunique(dropna=True) <= 1 for c in feats),
            targets_identical=bool(y[tg].equals(src[tg])),
            dev_rows_only=len(X) == len(pd.read_parquet(
                os.path.join(hprep.POOLS, sub, 'candidates.parquet')))))
    V = pd.DataFrame(rows)
    V['ok'] = V[[c for c in V.columns if c.startswith(('rows_match', 'keys_', 'no_',
                                                       'targets_', 'dev_'))]].all(axis=1)
    V.to_csv(os.path.join(OUT, 'VALIDATION_outputs.csv'), index=False, encoding='utf-8-sig')
    return V


def category_retention():
    sel = pd.read_csv(os.path.join(OUT, 'HYBRID_SELECTED_FEATURES.csv'))
    rows = []
    for key in hprep.units():
        sub = hprep.SCOPE.sub(key)
        cl = pd.read_csv(os.path.join(hprep.POOLS, sub, 'candidates.csv'))
        chosen = set(sel[sel['unit'] == key]['feature'])
        for _, c in cl.iterrows():
            rows.append(dict(unit=key, objective=key.split('/')[0], feature=c['feature'],
                             origin=c['group'],
                             category=pro_category(c['feature']) or 'unmatched',
                             selected=c['feature'] in chosen))
    C = pd.DataFrame(rows)
    C.to_csv(os.path.join(OUT, 'CATEGORY_DETAIL.csv'), index=False, encoding='utf-8-sig')
    piv = C.groupby(['category', 'origin']).agg(
        candidates=('selected', 'size'), selected=('selected', 'sum')).reset_index()
    piv['retention'] = (piv['selected'] / piv['candidates']).round(4)
    piv.to_csv(os.path.join(OUT, 'CATEGORY_RETENTION.csv'), index=False, encoding='utf-8-sig')
    return C, piv


if __name__ == '__main__':
    print('verifying materialised outputs')
    V = verify_outputs()
    print('  all 24 units pass:', bool(V['ok'].all()))
    print()
    print('category retention')
    C, piv = category_retention()
    print(piv.to_string(index=False))
    print()
    print('market value: threshold sensitivity ladder')
    mv_sensitivity()
    print()
    print('classification: %d restricted player-block permutations per dataset' % NPERM)
    N = cls_null()
    print()
    a = N[N['rung'] == '15%']
    print('  ADOPTED rung, pooled over 16 datasets: observed %.3f  null %.3f  ratio %.2f'
          % (a['observed_relevance'].mean(), a['null_relevance'].mean(),
             a['observed_relevance'].mean() / a['null_relevance'].mean()))
