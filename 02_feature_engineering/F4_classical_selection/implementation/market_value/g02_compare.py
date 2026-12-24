# -*- coding: utf-8 -*-
"""
g02 -- the focused configuration comparison.

Applies each relevance configuration at each threshold, then the redundancy procedure, and
records what each one keeps, removes and loses.  Nothing is selected: the output is a comparison
table, and which configuration to adopt is the review's decision.

The redundancy procedure is the career-classification one, unchanged in structure:
    |Pearson r| >= 0.90, iterative over pairs in descending |r|, with the five-step retention
    rule resolved on the pair's COMMON ROWS --
        1  number of relevance criteria passed
        2  correlation ratio, material margin (eta-squared difference >= 0.005)
        3  coverage
        4  correlation ratio, immaterial margin
        5  lexicographic
A Spearman variant (|rho| >= 0.90 added as a second trigger) is run alongside so the question of
whether it earns its place is answered with a number.

Unordered categoricals are screened as ONE VARIABLE EACH and are not placed in the numeric
redundancy graph; indicator-level redundancy belongs to the encoding step, as it does in the
classification study.

The loop is organised by DATASET on the outside so each panel is read once and its two
correlation matrices are computed once; the configurations then only subset them.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import itertools
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.dirname(HERE)
FINAL = os.path.dirname(SEL)
MV = os.path.dirname(FINAL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FINAL, 'scripts'))
sys.path.insert(0, os.path.join(MV, 'eda', 'scripts'))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M
from g00_stats import eta_corrected, feature_groups

EVID = os.path.join(SEL, 'evidence')
MEAS = pd.read_csv(os.path.join(EVID, 'g01_measures.csv'))

THRESHOLDS = [0.100, 0.085, 0.070, 0.050]
RHO_REDUNDANCY = 0.90
MATERIAL = 0.005

#  The three configurations under comparison.  Each retains a variable that passes EITHER of
#  its measures at ANY of the three horizons.
CONFIGS = [
    ('rho', '|Spearman| alone', ['abs_rho'], 'any'),
    ('rho_or_eta', '|Spearman| OR correlation ratio', ['abs_rho', 'eta'], 'any'),
    ('rho_or_partial', '|Spearman| OR |partial Spearman|', ['abs_rho', 'abs_partial'], 'any'),
]
HORIZON_RULES = ['any']
HR_CONFIGS = {'rho', 'rho_or_eta', 'rho_or_partial'}


def reduce_measure(v, rule, t):
    v = np.asarray(v, float)
    if not np.isfinite(v).any():
        return False
    if rule == 'any':
        return bool(np.nanmax(v) >= t)
    if rule == 'all':
        return bool(np.isfinite(v).all() and np.nanmin(v) >= t)
    return bool(np.nanmedian(v) >= t)


def run_dataset(setting, pos):
    """Every configuration for one dataset.  Returns (result rows, retained map, decisions)."""
    d = pd.read_parquet(os.path.join(S.DATA, 'mv_%s_%s.parquet' % (pos, setting)))
    d = d[d.split == 'development'].reset_index(drop=True)
    reg = pd.read_csv(os.path.join(S.REG, 'REG_mv_%s_%s.csv' % (pos, setting))).set_index('column')
    cands = [c for c in reg.index if reg.loc[c, 'is_candidate_input']]
    nums = [c for c in cands if c not in M.CATEGORICAL and c in d.columns]

    Xm = d[nums].apply(pd.to_numeric, errors='coerce')
    PEAR = Xm.corr(method='pearson').abs()
    cover = {c: float(Xm[c].notna().mean()) for c in nums}
    notna = {c: Xm[c].notna().to_numpy() for c in nums}

    #  per-variable measure vectors, one row per horizon
    sub = MEAS[(MEAS.setting == setting) & (MEAS['pos'] == pos)]
    byvar = {v: g for v, g in sub.groupby('variable')}

    #  eta on common rows is needed only for pairs that actually conflict -- memoised
    eta_cache = {}

    def eta_common(c, rows_key, rows):
        key = (c, rows_key)
        if key in eta_cache:
            return eta_cache[key]
        v = Xm[c].to_numpy(float)
        vals = []
        for h in S.HORIZONS:
            y = d['y_%d' % h].to_numpy(float)
            ok = rows & np.isfinite(v) & np.isfinite(y)
            if ok.sum() < 200:
                continue
            g = feature_groups(v[ok], False)
            if g is None:
                continue
            _, e2, _, _ = eta_corrected(g, y[ok])
            if np.isfinite(e2):
                vals.append(e2)
        out = float(np.mean(vals)) if vals else np.nan
        eta_cache[key] = out
        return out

    pear_pairs = {}
    for a, b in itertools.combinations(nums, 2):
        r = PEAR.loc[a, b]
        if np.isfinite(r) and r >= RHO_REDUNDANCY:
            pear_pairs[(a, b)] = float(r)

    def prune(rel, npass):
        pairs = [((a, b), 'pearson', r) for (a, b), r in pear_pairs.items()]
        pairs = [p for p in pairs if p[0][0] in rel and p[0][1] in rel]
        pairs.sort(key=lambda p: -p[2])
        alive = set(rel)
        decisions = []
        for (a, b), trig, r in pairs:
            if a not in alive or b not in alive:
                continue
            rows = notna[a] & notna[b]
            rk = '%s|%s' % (a, b)
            ca, cb = npass.get(a, 0), npass.get(b, 0)
            if ca != cb:
                step, drop = 1, (b if ca > cb else a)
            else:
                ea, eb = eta_common(a, rk, rows), eta_common(b, rk, rows)
                diff = (ea - eb) if np.isfinite(ea) and np.isfinite(eb) else 0.0
                if abs(diff) >= MATERIAL:
                    step, drop = 2, (b if diff > 0 else a)
                elif abs(cover[a] - cover[b]) > 1e-9:
                    step, drop = 3, (b if cover[a] > cover[b] else a)
                elif abs(diff) > 1e-12:
                    step, drop = 4, (b if diff > 0 else a)
                else:
                    step, drop = 5, max(a, b)
            alive.discard(drop)
            decisions.append(dict(setting=setting, pos=pos, a=a, b=b, trigger=trig, r=r,
                                  resolved_by=step, dropped=drop))
        return alive, decisions

    res, retained, decs = [], {}, []
    for ckey, clabel, measures, combine in CONFIGS:
        for t in THRESHOLDS:
            for hrule in HORIZON_RULES:
                if hrule != 'any' and ckey not in HR_CONFIGS:
                    continue
                rel, npass = set(), {}
                for v, g in byvar.items():
                    flags = [reduce_measure(g[m].to_numpy(float), hrule, t) for m in measures]
                    if (any(flags) if combine == 'any' else all(flags)):
                        rel.add(v)
                        npass[v] = int(sum(flags))
                surv, dec = prune(rel, npass)
                #  categoricals are screened but never pruned numerically
                surv = set(surv) | {v for v in rel if v in M.CATEGORICAL}
                byblock = {}
                for v in surv:
                    k = reg.loc[v, 'block'].split()[0]
                    byblock['blk_' + k] = byblock.get('blk_' + k, 0) + 1
                res.append(dict(
                    config=ckey, label=clabel, threshold=t, horizon_rule=hrule,
                    redundancy='pearson', setting=setting, pos=pos,
                    candidates=len(cands), relevant=len(rel),
                    removed_redundant=len(rel) - len(surv), final=len(surv), **byblock))
                retained[(ckey, t, hrule)] = set(surv)
                if ckey == 'rho_or_eta' and t == 0.070:
                    decs += dec
    return res, retained, decs, reg


t0 = time.time()
results, allvars, all_dec = [], [], []
for setting in ('single', 'multi'):
    for pos in S.POS:
        res, retained, decs, reg = run_dataset(setting, pos)
        results += res
        all_dec += decs
        for (ckey, t, hrule), surv in retained.items():
            for v in surv:
                allvars.append(dict(config=ckey, threshold=t, horizon_rule=hrule,
                                    setting=setting, pos=pos, variable=v,
                                    block=reg.loc[v, 'block'], metric=reg.loc[v, 'metric'],
                                    operator=reg.loc[v, 'operator']))
        print('   %-6s %-4s  done  (%.1f min elapsed)' % (setting, pos, (time.time() - t0) / 60.0))

R = pd.DataFrame(results).fillna(0)
R.to_csv(os.path.join(EVID, 'g02_configurations.csv'), index=False, encoding='utf-8')
pd.DataFrame(all_dec).to_csv(os.path.join(EVID, 'g02_redundancy_decisions.csv'), index=False,
                             encoding='utf-8')
V = pd.DataFrame(allvars)
V.to_csv(os.path.join(EVID, 'g02_retained_variables.csv'), index=False, encoding='utf-8')

print('')
print('wrote g02_configurations.csv (%d rows), g02_retained_variables.csv (%d rows), '
      '%d redundancy decisions' % (len(R), len(V), len(all_dec)))
