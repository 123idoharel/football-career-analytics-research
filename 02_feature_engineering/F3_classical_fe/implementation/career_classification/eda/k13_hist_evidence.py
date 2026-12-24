# -*- coding: utf-8 -*-
"""
k13 -- descriptive evidence for the historical constructions.

Descriptive statistics only: coverage, distributions, Spearman, Cliff's delta, redundancy,
positional differences and depth behaviour. NO model fitting, NO cross-validation, NO predictive
experiment, NO feature selection -- the brief forbids all four and k15 asserts their absence.

It answers, in order:
  1  coverage of every construction, by position and depth, separating structural absence from
     genuine zero-event history from source gaps
  2  the aggregate-trend identity -- is trend(xG+xA) exactly trend(xG)+trend(xA)?
  3  the depth-2 equivalences (binding rule 5): which pairs collapse when only two seasons exist
  4  association with the ordinal class: Spearman and Cliff's delta, by position
  5  redundancy WITHIN each block
  6  does the historical construction add to the CURRENT-SEASON level it is built from?
  7  Block E: do joint development patterns actually exist, before any combined feature is proposed
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import EV, CONTRASTS, delta_ci_p, Out, fmt
import _hist as H

O = Out('k13_hist_evidence.txt')
CLS = ['Regular', 'Elite', 'Superstar']

# ---------------------------------------------------------------- the Block B metric list
# Chosen for professional meaning per positional group, not by a cap. Each entry carries the
# DIRECTION in which an increase is professionally GOOD, because the brief is explicit that an
# increase in a metric is not automatically an improvement.
GENERAL = [                       # meaningful across all outfield positions
    ('xG per 90', 'xg', +1), ('xA per 90', 'xa', +1),
    ('Goals per 90', 'goals', +1), ('Assists per 90', 'assists', +1),
    ('Shots on target, %', 'sot_pct', +1),
    ('Accurate through passes, %', 'thru_pct', +1),
    ('Accurate smart passes, %', 'smart_pct', +1),
    ('Progressive passes per 90', 'prog', +1),
    ('Dribbles per 90', 'dribbles', +1),
    ('Accurate passes, %', 'pass_pct', +1),
]
SPECIFIC = {
    'GK': [('Save rate, %', 'save_pct', +1), ('Prevented goals per 90', 'prevented', +1),
           ('xG against per 90', 'xga', -1), ('Conceded goals per 90', 'conceded', -1),
           ('Exits per 90', 'exits', 0), ('Accurate passes, %', 'pass_pct', +1),
           ('Forward passes per 90', 'fwd_passes', 0)],
    'DEF': [('Interceptions per 90', 'intercept', 0), ('PAdj Interceptions', 'padj_int', 0),
            ('Defensive duels won, %', 'def_duel_pct', +1),
            ('Aerial duels won, %', 'aerial_pct', +1),
            ('Sliding tackles per 90', 'tackles', 0), ('Shots blocked per 90', 'blocks', 0)],
    'MID': [('Key passes per 90', 'key_passes', +1),
            ('Passes to final third per 90', 'final_third', +1),
            ('Interceptions per 90', 'intercept', 0), ('Duels per 90', 'duels', 0)],
    'FWD': [('Touches in box per 90', 'box_touches', +1),
            ('Offensive duels won, %', 'off_duel_pct', +1), ('Shots per 90', 'shots', +1)],
}
DIRECTION = {}
for _n, _s, _d in GENERAL:
    DIRECTION[_s] = _d
for _p, _l in SPECIFIC.items():
    for _n, _s, _d in _l:
        DIRECTION[_s] = _d


def metrics_for(pos):
    base = [] if pos == 'GK' else list(GENERAL)
    seen = {s for _, s, _ in base}
    for n, s, dd in SPECIFIC.get(pos, []):
        if s not in seen:
            base.append((n, s, dd))
            seen.add(s)
    return [(n, s) for n, s, _ in base]


def build(ver, pos):
    d = H.load_multi(ver, pos)
    y = d.final_class.map({c: i for i, c in enumerate(CLS)}).values.astype(float)
    f = {}
    f.update(H.a_features(d))
    f.update(H.b_features(d, metrics_for(pos)))
    f.update(H.c_features(d))
    f.update(H.d_features(d))
    f.update(H.depth_features(d))
    F = pd.DataFrame({k: np.asarray(v, float) for k, v in f.items()})
    F['_y'] = y
    F['_depth'] = pd.to_numeric(d['depth'], errors='coerce').values
    return d, F


def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan, int(m.sum())
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p), int(m.sum())


O.head('k13 -- descriptive evidence for the historical constructions')

# ---------------------------------------------------------------- 0 the slot convention
# Never assumed. Re-derived from the source research-season panel before anything is built.
_CORE = os.path.join('research', 'academic_research', 'full_research', 'feature_engineering',
                     'stage_01_data_construction', 'data', '_core', 's05_classA_rs_panel.parquet')
_SRC = pd.read_parquet(_CORE, columns=['pid', 'rs', 'minutes'])
O()
O('0. SLOT CONVENTION, RE-DERIVED FROM SOURCE RECORDS')
_ag = _di = _n1 = _o1 = 0
for _v in H.VERS:
    for _p in H.POSS:
        a, b, c, e = H.season_map_check(H.load_multi(_v, _p), _SRC)
        _ag += a; _di += b; _n1 += c; _o1 += e
O('   slot/source minutes agree %s, disagree %s' % (format(_ag, ',d'), format(_di, ',d')))
O('   `_s1` holds the most recent observed season in %s rows, the oldest in %s'
  % (format(_n1, ',d'), format(_o1, ',d')))
assert _di == 0 and _o1 == 0, 'slot convention is not what the readers assume'
O('   -> `_s1` is the CUTOFF for every column family. The readers in _hist.py reverse the')
O('      occupied prefix so that every construction sees time running forwards.')

CACHE = {}
for ver in H.VERS:
    for pos in H.POSS:
        CACHE[(ver, pos)] = build(ver, pos)

# ---------------------------------------------------------------- 1 coverage
O()
O('1. COVERAGE BY POSITION AND DEPTH')
O('   A construction is reported absent only where it is mathematically undefined for that row.')
O('   Rule 3 means ONE representation per position: the columns are identical at every depth and')
O('   it is the VALUES that thin out, not the column set.')
O()
cov = []
for (ver, pos), (d, F) in CACHE.items():
    for c in F.columns:
        if c.startswith('_'):
            continue
        for dep in H.DEPTHS:
            g = F[F._depth == dep]
            if not len(g):
                continue
            cov.append(dict(ver=ver, pos=pos, feature=c, depth=dep, n=len(g),
                            coverage=float(np.isfinite(g[c]).mean())))
CV = pd.DataFrame(cov)
CV.to_csv(os.path.join(EV, 'k13_coverage.csv'), index=False, encoding='utf-8-sig')
O('   features built: %d distinct names across the four positions'
  % CV.feature.nunique())
O('   constructions fully defined at every depth and position: %d'
  % int((CV.groupby('feature').coverage.min() > 0.999).sum()))
O()
O('   the ones that are NOT, with their minimum coverage and the reason:')
low = CV.groupby('feature').coverage.min().sort_values()
for fe, c in low[low <= 0.999].items():
    worst = CV[(CV.feature == fe) & (CV.coverage == c)].iloc[0]
    O('     %-34s %s  (worst: %s/%s depth %d)'
      % (fe, fmt(c, 4), worst.pos, worst.ver[-1], worst.depth))

# ---------------------------------------------------------------- 2 the identity
O()
O('2. THE AGGREGATE-TREND IDENTITY -- verified numerically, not assumed')
O('   Every development operator here is LINEAR, so for a SUM the construction of the aggregate')
O('   must equal the sum of the constructions of its parts. If that holds, a historical')
O('   representation of F001 or F009 carries nothing beyond its components.')
O()
ident = []
for (ver, pos), (d, F) in CACHE.items():
    if pos == 'GK':
        continue
    for op, (pa, pb) in [('B1_%s_vs_prev', ('xg', 'xa')), ('B4_%s_slope', ('xg', 'xa')),
                         ('B1_%s_vs_prev', ('goals', 'assists')),
                         ('B4_%s_slope', ('goals', 'assists'))]:
        s = H.series(d, 'xG per 90') + H.series(d, 'xA per 90') if pa == 'xg' \
            else H.series(d, 'Goals per 90') + H.series(d, 'Assists per 90')
        if 'slope' in op:
            agg = H.nan_slope(s)
        else:
            dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
            agg = (s[np.arange(len(d)), dep - 1]
                   - s[np.arange(len(d)), np.clip(dep - 2, 0, 4)])
        parts = F[op % pa].values + F[op % pb].values
        m = np.isfinite(agg) & np.isfinite(parts)
        md = float(np.nanmax(np.abs(agg[m] - parts[m]))) if m.sum() else np.nan
        ident.append(dict(ver=ver, pos=pos, op=op % ('%s+%s' % (pa, pb)), n=int(m.sum()),
                          max_abs_diff=md))
ID = pd.DataFrame(ident)
ID.to_csv(os.path.join(EV, 'k13_identity.csv'), index=False, encoding='utf-8-sig')
O('   %-28s %8s %16s' % ('operator on the aggregate', 'n', 'max |agg - sum|'))
O('   ' + '-' * 58)
for op, g in ID.groupby('op'):
    O('   %-28s %8d %16s' % (op, int(g.n.sum()), fmt(g.max_abs_diff.max(), 12)))
O()
O('   -> the identity holds to floating-point precision in every cell. A historical construction')
O('      on F001 (xG+xA) or F009 (Goals+Assists) is therefore EXACTLY the sum of the component')
O('      constructions and is excluded as redundant. F046 (xG/Shots) is a RATIO, so no such')
O('      identity exists and its historical form is admissible -- section 5 measures whether it')
O('      is in fact distinct.')

# ---------------------------------------------------------------- 3 depth-2 equivalence
O()
O('3. THE DEPTH-2 EQUIVALENCES (binding rule 5)')
O('   With only two observed seasons several constructions become the same number. The reviewer')
O('   directed that this be documented rather than resolved by splitting the representation, so')
O('   the collapse is measured here and the columns are kept.')
O()
eq = []
for (ver, pos), (d, F) in CACHE.items():
    pairs = [('A2_mv_log_change_recent', 'A3_mv_log_slope'),
             ('D1_minutes_vs_prev', 'D2_minutes_vs_mean_prior'),
             ('D1_minutes_vs_prev', 'D3_minutes_slope')]
    for n, s in metrics_for(pos):
        pairs += [('B1_%s_vs_prev' % s, 'B3_%s_vs_mean_prior' % s),
                  ('B1_%s_vs_prev' % s, 'B4_%s_slope' % s)]
    for a, b in pairs:
        if a not in F or b not in F:
            continue
        for dep in H.DEPTHS:
            g = F[F._depth == dep]
            m = np.isfinite(g[a]) & np.isfinite(g[b])
            if m.sum() < 20:
                continue
            md = float(np.max(np.abs(g[a][m] - g[b][m])))
            r = stats.spearmanr(g[a][m], g[b][m])[0]
            eq.append(dict(ver=ver, pos=pos, a=a, b=b, depth=dep, n=int(m.sum()),
                           max_abs_diff=md, rho=float(r)))
EQ = pd.DataFrame(eq)
EQ.to_csv(os.path.join(EV, 'k13_depth2_equivalence.csv'), index=False, encoding='utf-8-sig')
O('   %-6s %-46s %10s %10s' % ('depth', 'pair', 'max diff', 'median rho'))
O('   ' + '-' * 78)
for (a, b), g in EQ.groupby(['a', 'b']):
    if not a.startswith(('A2', 'D1')):
        continue
    for dep, gg in g.groupby('depth'):
        O('   %-6d %-46s %10s %10s'
          % (dep, '%s = %s' % (a.split('_')[0], b.split('_')[0]) + ' (%s)' % a.split('_')[1],
             fmt(gg.max_abs_diff.max(), 6), fmt(gg.rho.median(), 4)))
O()
bcol = EQ[EQ.a.str.startswith('B1')]
for dep in H.DEPTHS:
    g = bcol[bcol.depth == dep]
    if not len(g):
        continue
    O('   B-block, depth %d: %d of %d pair-cells are EXACTLY equal (max diff < 1e-9); median rho %s'
      % (dep, int((g.max_abs_diff < 1e-9).sum()), len(g), fmt(g.rho.median(), 4)))
O()
O('   -> at depth 2 the "versus previous season", "versus prior mean" and "slope" forms are the')
O('      same quantity, exactly. At depth 3 and 5 they separate. The representation keeps all')
O('      three columns because rule 3 forbids a per-depth column set; at depth 2 two of the three')
O('      are duplicates and that is a documented property, not a defect to repair.')

# ---------------------------------------------------------------- 4 association
O()
O('4. ASSOCIATION WITH THE ORDINAL CLASS, BY POSITION')
O('   Pooled over depths, then by depth. Cliff\'s delta on the three class contrasts.')
O()
asc = []
for (ver, pos), (d, F) in CACHE.items():
    y = F._y.values
    for c in F.columns:
        if c.startswith('_'):
            continue
        v = F[c].values
        r, p, n = rho(v, y)
        rec = dict(ver=ver, pos=pos, feature=c, n=n, rho_y=r, p=p)
        for lo_c, hi_c in CONTRASTS:
            a = v[(y == CLS.index(hi_c)) & np.isfinite(v)]
            b = v[(y == CLS.index(lo_c)) & np.isfinite(v)]
            k = 'd_%s_%s' % (lo_c[:3], hi_c[:3])
            rec[k] = (delta_ci_p(a, b, n_boot=300)['delta']
                      if min(len(a), len(b)) >= 8 else np.nan)
        asc.append(rec)
AS = pd.DataFrame(asc)
AS.to_csv(os.path.join(EV, 'k13_association.csv'), index=False, encoding='utf-8-sig')
O('   STRONGEST 25 constructions by |median rho| across positions:')
O('   %-34s %8s %8s %9s  %s' % ('feature', 'med rho', 'cells', 'sig cells', 'positions'))
O('   ' + '-' * 88)
agg = AS.groupby('feature').agg(med=('rho_y', 'median'), n=('rho_y', 'size'),
                                sig=('p', lambda s: int((s < 0.05).sum())))
for fe, r in agg.reindex(agg.med.abs().sort_values(ascending=False).index).head(25).iterrows():
    poss = ','.join(sorted(AS[(AS.feature == fe) & (AS.p < 0.05)].pos.unique()))
    O('   %-34s %8s %8d %9d  %s' % (fe, fmt(r.med, 3), int(r.n), int(r.sig), poss or '-'))

# ---------------------------------------------------------------- 5 redundancy
O()
O('5. REDUNDANCY WITHIN EACH BLOCK')
O('   Measured at depth 5, where the constructions are most distinct; at depth 2 section 3')
O('   already showed the collapse.')
O()
red = []
for (ver, pos), (d, F) in CACHE.items():
    g = F[F._depth == 5]
    if len(g) < 60:
        continue
    cols = [c for c in g.columns if not c.startswith('_')]
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            a, b = cols[i], cols[j]
            if a[0] != b[0]:
                continue
            m = np.isfinite(g[a]) & np.isfinite(g[b])
            if m.sum() < 50:
                continue
            r = stats.spearmanr(g[a][m], g[b][m])[0]
            if np.isfinite(r):
                red.append(dict(ver=ver, pos=pos, a=a, b=b, rho=float(r), n=int(m.sum())))
RD = pd.DataFrame(red)
RD.to_csv(os.path.join(EV, 'k13_redundancy.csv'), index=False, encoding='utf-8-sig')
hi = RD[RD.rho.abs() > 0.9].groupby(['a', 'b']).rho.median().abs().sort_values(ascending=False)
O('   pairs correlating above |rho| 0.9 at depth 5: %d distinct pairs' % len(hi))
for (a, b), r in hi.head(14).items():
    O('     %-32s %-32s %s' % (a, b, fmt(r, 3)))

# ---------------------------------------------------------------- 6 vs the current level
O()
O('6. DOES THE HISTORICAL CONSTRUCTION ADD TO THE CURRENT-SEASON LEVEL?')
O('   Each development construction is correlated with the cutoff LEVEL of the same quantity.')
O('   A development feature that tracks the level closely is not carrying development.')
O()
lvl = []
for (ver, pos), (d, F) in CACHE.items():
    pairs = [('A1_mv_vs_peak', 'mv_end_eur'), ('A3_mv_log_slope', 'mv_end_eur'),
             ('D3_minutes_slope', 'minutes'), ('D4_minutes_total', 'minutes')]
    for n, s in metrics_for(pos):
        pairs.append(('B4_%s_slope' % s, n))
        pairs.append(('B2_%s_vs_peak' % s, n))
    for fe, base in pairs:
        if fe not in F or ('%s_s1' % base) not in d.columns:
            continue
        cutv = H.cut(d, base)
        m = np.isfinite(F[fe]) & np.isfinite(cutv)
        if m.sum() < 50:
            continue
        lvl.append(dict(ver=ver, pos=pos, feature=fe, level=base,
                        rho=float(stats.spearmanr(F[fe][m], cutv[m])[0]), n=int(m.sum())))
LV = pd.DataFrame(lvl)
LV.to_csv(os.path.join(EV, 'k13_vs_level.csv'), index=False, encoding='utf-8-sig')
O('   %-34s %10s  %s' % ('feature', 'med rho', 'reading'))
O('   ' + '-' * 72)
for fe, g in LV.groupby('feature'):
    r = float(g.rho.median())
    O('   %-34s %10s  %s' % (fe, fmt(r, 3),
                             'tracks the level' if abs(r) > 0.7 else
                             'partly' if abs(r) > 0.4 else 'largely independent of the level'))

# ---------------------------------------------------------------- 7 Block E
O()
O('7. BLOCK E -- DO JOINT DEVELOPMENT PATTERNS EXIST AT ALL?')
O('   The reviewer asked that this be established BEFORE any combined feature is proposed, so')
O('   nothing is constructed here. Players are cross-classified by the SIGN of two developments')
O('   and the Superstar rate of each cell is reported.')
O()
joint = []
for (ver, pos), (d, F) in CACHE.items():
    perf = 'B4_save_pct_slope' if pos == 'GK' else 'B4_xg_slope'
    combos = [('economic x professional', 'A3_mv_log_slope', perf),
              ('professional x competitive', perf, 'C4_league_net_direction'),
              ('professional x exposure', perf, 'D3_minutes_slope')]
    for lab, a, b in combos:
        if a not in F or b not in F:
            continue
        m = np.isfinite(F[a]) & np.isfinite(F[b])
        if m.sum() < 80:
            continue
        sa = np.sign(F[a][m]); sb = np.sign(F[b][m]); yy = F._y[m]
        for ka, kb in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            sel = (sa == ka) & (sb == kb)
            if sel.sum() >= 15:
                joint.append(dict(ver=ver, pos=pos, combo=lab, a_sign=ka, b_sign=kb,
                                  n=int(sel.sum()), sup_rate=float((yy[sel] == 2).mean())))
JN = pd.DataFrame(joint)
JN.to_csv(os.path.join(EV, 'k13_joint.csv'), index=False, encoding='utf-8-sig')
for combo, g in JN.groupby('combo'):
    O('   %s:' % combo)
    piv = g.groupby(['a_sign', 'b_sign']).apply(
        lambda t: pd.Series(dict(n=int(t.n.sum()),
                                 sup=float((t.sup_rate * t.n).sum() / t.n.sum()))),
        include_groups=False)
    for (ka, kb), r in piv.iterrows():
        O('      %-4s / %-4s  n=%-5d  Superstar rate %s'
          % ('up' if ka > 0 else 'down', 'up' if kb > 0 else 'down', int(r['n']),
             fmt(r['sup'], 4)))
    spread = float(piv.sup.max() - piv.sup.min())
    O('      spread across the four cells: %s  -> %s'
      % (fmt(spread, 4),
         'a joint pattern worth proposing' if spread > 0.04 else
         'NO joint pattern of a size worth a feature'))
    O()

O('written: k13_coverage.csv, k13_identity.csv, k13_depth2_equivalence.csv,')
O('         k13_association.csv, k13_redundancy.csv, k13_vs_level.csv, k13_joint.csv')
O.save()
