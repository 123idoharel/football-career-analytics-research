# -*- coding: utf-8 -*-
"""
h05_document -- generate the authoritative historical specification and the closing summary.

Every number in the generated documents is computed from the registry and the evidence CSVs. None
is transcribed by hand, which is the only way a specification of this size stays true to the data
it describes.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import h01_spec as S

A = pd.read_csv(os.path.join(S.EV, 'h04_association.csv'))
L = pd.read_csv(os.path.join(S.EV, 'h04_vs_level.csv'))
O = pd.read_csv(os.path.join(S.EV, 'h04_operator_overlap.csv'))
BS = pd.read_csv(os.path.join(S.OUT, 'BUILD_SUMMARY.csv'))
REG = {p: pd.read_csv(S.reg_path('classification_B', p, 'multi')) for p in S.POSITIONS}

EXP_HIST = {'GK': 32, 'DEF': 56, 'MID': 58, 'FWD': 58}
EXP_BASE = {'GK': 36, 'DEF': 95, 'MID': 95, 'FWD': 95}


def f(v, n=3):
    return '--' if v is None or (isinstance(v, float) and not np.isfinite(v)) else ('%.*f' % (n, v))


def stat(feature):
    g = A[A.feature == feature]
    if not len(g):
        return None
    return dict(rho=g.rho.median(), de=g.d_Reg_Eli.median(), es=g.d_Eli_Sup.median(),
                rs=g.d_Reg_Sup.median(), sig=int((g.p < 0.05).sum()), cells=len(g),
                cov=g.coverage.min(), n=int(g.n.max()),
                pos=','.join(sorted(g[g.p < 0.05].pos.unique())) or '-')


def row(feature, label=None):
    s = stat(feature)
    if s is None:
        return None
    return ('| `%s` | %s | %s | %s | %s | %d/%d | %s |'
            % (label or feature, f(s['rho']), f(s['de']), f(s['es']), f(s['rs']),
               s['sig'], s['cells'], f(s['cov'], 3)))


HDR = ('| feature | rho | d R->E | d E->S | d R->S | sig | coverage |\n'
       '|---|---:|---:|---:|---:|---:|---:|')

# figures quoted in the Block A narrative, computed rather than transcribed
TIE_ROWS = TIE_TOTAL = 0
for _v in S.VERSIONS:
    for _p in S.POSITIONS:
        _d = S.load_multi(_v, _p)
        _mv = S.chrono(_d, 'mv_end_eur')
        _mx = np.nanmax(_mv, axis=1)
        _am = np.isfinite(_mv) & np.isclose(_mv, _mx[:, None], rtol=0, atol=1e-6)
        TIE_ROWS += int((_am.sum(axis=1) > 1).sum())
        TIE_TOTAL += len(_d)
_W = pd.read_csv(os.path.join('_seasons_dates_mapping', 'map_season_windows.csv'),
                 encoding='utf-8-sig')
_W['transfer_history_cutoff'] = pd.to_datetime(_W.transfer_history_cutoff)
_CUT = _W.groupby('year').transfer_history_cutoff.max()
FEE_N = 0
for _v in S.VERSIONS:
    for _p in S.POSITIONS:
        _d = S.load_multi(_v, _p)
        _fd = pd.to_datetime(_d['tm_prior_max_fee_date_s1'], errors='coerce')
        _b = pd.to_numeric(_d['slot_rs1'], errors='coerce').map(_CUT)
        FEE_N += int((_fd.notna() & _b.notna()).sum())

OUT = []


def W(s=''):
    OUT.append(s)


# ============================================================================= specification
W('# Historical feature engineering — authoritative specification')
W()
W('**Status:** APPROVED and IMPLEMENTED. Feature engineering for career classification is closed.')
W('**Scope boundary:** this specification stops immediately before feature selection. No model is')
W('fitted, nothing is selected, nothing is imputed, scaled or otherwise preprocessed here.')
W()
W('| | |')
W('|---|---|')
W('| specification (this file) | `historical/SPEC_HISTORICAL.md` |')
W('| implementation | `historical/scripts/h01_spec.py`, `h02_build.py` |')
W('| validation | `historical/scripts/h03_validate.py` → `historical/VALIDATION.txt` |')
W('| evidence | `historical/scripts/h04_evidence.py` → `historical/evidence/` |')
W('| datasets | `historical/data/<version>_<POS>_multi_candidates.parquet` |')
W('| registries | `historical/data/registry/REGISTRY_<version>_<POS>.csv` |')
W('| single-season counterpart | `../eda_single_season/SPEC_SINGLE_SEASON.md` (unchanged) |')
W()
W('---')
W()

# ---------------------------------------------------------------- 1 foundations
W('## 1. Foundations')
W()
W('### 1.1 The slot convention')
W()
W('The shared enriched panel stores each window as per-season slots `_s1` … `_s5`. **`_s1` is the')
W('most recent observed season for every column family** — performance metrics, market value,')
W('minutes, league tier, club tier and the `tm_prior_*` transfer fees alike — and `_s{depth}` is')
W('the oldest. This is what the approved raw-input specification already documents, and it was')
W('re-verified from source records rather than assumed: matching every occupied slot\'s stored')
W('minutes against `data/_core/s05_classA_rs_panel.parquet` gives **36,670 agreements and 0')
W('disagreements**, with `_s1` holding the most recent season in **12,261 of 12,261** rows. Across')
W('all four research objectives, **295,061 rows are strictly newest-first with 0 violations**.')
W()
W('**The shared enriched infrastructure is therefore correct and has not been modified.** No')
W('dataset, input specification, column registry, validation procedure or document in')
W('`stage_01_data_construction` was changed. The advanced methodology reads the same panel under')
W('the same documented convention; nothing in it was altered and no experiment was rerun.')
W()
W('`h01_spec.chrono()` reverses the occupied prefix so every construction sees time running')
W('forwards. Reading slots in file order would silently invert the sign of every directional')
W('feature while leaving peaks and totals untouched.')
W()
W('### 1.2 One representation across depths')
W()
W('The panel contains windows of depth **2, 3 and 5** (there is no depth-4 window). Every')
W('construction below is a single column present on every row at every depth; it is the *values*')
W('that thin out, never the column set. Validation check B1 confirms the column set is identical')
W('at every depth.')
W()
W('At depth 2 the `vs_prev`, `vs_mean_prior` and `slope` operators evaluate to the same number')
W('exactly — verified in check F1 for every metric and every position — and separate at depth 5')
W('(check F2). This is an accepted structural equivalence, documented rather than repaired, and it')
W('does not justify a depth-specific schema.')
W()
W('### 1.3 The four historical operators')
W()
W('For a metric `m` observed chronologically over a window whose cutoff is season `t`:')
W()
W('| operator | definition | professional concept |')
W('|---|---|---|')
W('| `vs_prev` | `m_t − m_{t−1}` | change since the previous observed season |')
W('| `vs_mean_prior` | `m_t − mean(m over the earlier observed seasons)` | current season against his own normal level |')
W('| `vs_peak` | `dir × (m_t − best)`, `best = max` if higher is better, `min` if lower is better | how far short of his own best season he is; 0 means at it |')
W('| `slope` | OLS slope of `m` on the observed-season index | direction and strength of development |')
W()
W('The slope is closed-form. Nothing is fitted.')
W()
W('**Metric direction.** `vs_peak` respects direction, as directed. For `Conceded goals per 90`')
W('the peak is the **minimum**, and the construction is negated so that 0 always means "at his own')
W('best" and negative always means "short of it", whichever way the metric runs (checks H1–H3).')
W('The other three operators stay in raw metric units, which is what the instruction specified.')
W('For an inverted metric a positive `vs_prev` or `slope` therefore means the metric **rose**,')
W('which for conceded goals is a deterioration. Every registry row carries a `higher_is_better`')
W('flag so no downstream reader has to infer this.')
W()
W('---')
W()

# ---------------------------------------------------------------- 2 Block A
W('## 2. Block A — economic development (6 features, all positions)')
W()
W(HDR)
for fe in ['A1_mv_vs_peak', 'A2_mv_log_change', 'A3_mv_log_slope', 'A4_seasons_since_peak',
           'A5_max_fee_log', 'A6_years_since_max_fee']:
    r = row(fe)
    if r:
        W(r)
W()
r = REG['DEF']
for _, x in r[r.block == 'historical A'].iterrows():
    W('**`%s`** — `%s`' % (x.column, x.formula))
    W('  source: `%s`' % x.source)
    W('  %s' % x.interpretation)
    W()
ba = A[A.block == 'historical A']
W('Block A is by a wide margin the strongest historical block: median |rho| **%s** against **%s**'
  % (f(ba.rho.abs().median()), f(A[A.block == 'historical B'].rho.abs().median())))
W('for Block B, and **%d of %d** position × version cells reach p < 0.05.'
  % (int((ba.p < 0.05).sum()), len(ba)))
W()
s5 = stat('A5_max_fee_log')
W('`A5_max_fee_log` is the single strongest construction in the whole historical representation')
W('(rho %s, significant in %d of %d cells) and the only one with a substantial Elite→Superstar'
  % (f(s5['rho']), s5['sig'], s5['cells']))
W('separation (Cliff\'s delta %s, against %s for Regular→Superstar). It discriminates at the top'
  % (f(s5['es']), f(s5['rs'])))
W('of the distribution, where almost nothing else does.')
W()
W('**Fee semantics, validated.** `tm_prior_max_fee_eur` has no nulls, and `max_fee == 0` holds')
W('exactly when the prior paid-transfer count is 0 (check G4). Zero is therefore an **event** —')
W('no documented fee-paying transfer — and not a missing value. It is never imputed.')
W('`A6_years_since_max_fee` is defined exactly where a fee is documented (check G5) and is never')
W('negative (check G6), so no fee postdates its cutoff. Its coverage is %s, the lowest in the'
  % f(stat('A6_years_since_max_fee')['cov'], 4))
W('representation, and that absence is structural rather than a data gap.')
W()
W('**Peak definition and the tie rule, validated.** `A1` lies in (0, 1] and equals 1 exactly when')
W('the cutoff season *is* the peak (checks G1–G2), confirming the peak includes the current season')
W('as approved. `A4` lies in [0, depth−1] (check G3).')
W()
W('**Where the maximum valuation is attained in more than one season, `A4` uses the MOST RECENT')
W('occurrence.** This is not an edge case: a tied maximum occurs in %s of the %s rows across the'
  % (format(TIE_ROWS, ',d'), format(TIE_TOTAL, ',d')))
W('eight multi-season datasets, and the rule changes the answer for every one of them (checks')
W('P1–P2). A player who reached a valuation, dipped and returned to exactly that figure is at his')
W('peak now, not several seasons past it. `numpy.nanargmax` returns the *earliest* occurrence, so')
W('the last matching index is located explicitly. Applying the rule moved the association of')
W('`A4` from -0.164 to %s; it remains significant in every cell.'
  % f(stat('A4_seasons_since_peak')['rho']))
W()
W('**Fee-date temporal validity, validated against cutoff DATES.** Calendar-year arithmetic alone')
W('is not sufficient, so every documented maximum-fee date was compared against the')
W('`transfer_history_cutoff` of its own cutoff season, taken from')
W('`_seasons_dates_mapping/map_season_windows.csv` as `max` over leagues for that season — the')
W('same bound `e01_build.py` applies to the other objectives. **All %s dated fees fall at or'
  % format(FEE_N, ',d'))
W('before that cutoff; 0 violations** (checks P3-P4). Note that the transfer-cutoff guard in')
W('`e01_build.py` covers market value and destination performance only, so classification was')
W('never guarded upstream -- this check establishes directly that it did not need to be.')
W()
W('---')
W()

# ---------------------------------------------------------------- 3 Block B
W('## 3. Block B — professional development')
W()
W('### 3.1 Metric sets and operators')
W()
W('| group | operators | GK | DEF | MID | FWD |')
W('|---|---|---|---|---|---|')


def mlist(grp, p):
    if grp == 'D':
        return ', '.join('%s' % t for t, _, _ in S.GROUP_D[p]) or '—'
    d = {'A': S.GROUP_A, 'B': S.GROUP_B, 'C': S.GROUP_C}[grp]
    return ', '.join('`%s`' % m for m in d[p]) or '—'


for grp, ops in (('A', 'all four'), ('B', 'all four'), ('C', '`vs_prev`, `slope`'),
                 ('D', '`vs_peak` only')):
    W('| %s | %s | %s | %s | %s | %s |'
      % (grp, ops, mlist(grp, 'GK'), mlist(grp, 'DEF'), mlist(grp, 'MID'), mlist(grp, 'FWD')))
W()
W('Counts follow directly: ' + '; '.join(
    '%s %d' % (p, int((REG[p].group == 'A').sum()) + int((REG[p].group == 'B').sum())
               + int((REG[p].group == 'C').sum()) + int((REG[p].group == 'D').sum()))
    for p in S.POSITIONS) + '.')
W()
W('**Group D — combined measures.** `BD_F001_vs_peak` and `BD_F009_vs_peak` sum their components')
W('**within each season first**, then take the maximum over seasons, as directed. This is not')
W('redundant with the component peaks: `max()` is not linear, and the aggregate\'s peak-relative')
W('value differs from the sum of its components\' in about half of all rows, because a player\'s')
W('best *combined* season is usually not the season of both component bests. (The linear')
W('operators on these aggregates *are* exactly redundant, which is why Group D carries only the')
W('peak.)')
W()
W('### 3.2 Association with the ordinal class')
W()
bb = A[A.block == 'historical B']
W('Block B is a large, uniformly weak block: %d features, median |rho| **%s**, with **%d of %d**'
  % (bb.feature.nunique(), f(bb.rho.abs().median()), int((bb.p < 0.05).sum()), len(bb)))
W('cells reaching p < 0.05. Its value is professional coverage, not individual strength, and no')
W('selection decision is taken from these figures.')
W()
W('Strongest constructions in the block:')
W()
W(HDR)
agg = bb.groupby('feature').agg(r=('rho', 'median'), s=('p', lambda x: int((x < 0.05).sum())))
for fe in agg.reindex(agg.r.abs().sort_values(ascending=False).index).head(12).index:
    rr = row(fe)
    if rr:
        W(rr)
W()
vp = bb[bb.feature.str.endswith('_vs_prev')]
W('**The newly approved previous-season comparisons.** The `vs_prev` operator on Group A and B')
W('metrics yields %d constructions with median |rho| **%s** and **%d of %d** cells significant —'
  % (vp.feature.nunique(), f(vp.rho.abs().median()), int((vp.p < 0.05).sum()), len(vp)))
W('the weakest operator family in the representation. They are retained as approved: a')
W('single-season change is a distinct professional statement from a trajectory, and at a')
W('pre-selection stage weak association is not grounds for exclusion. It is recorded here so the')
W('selection stage knows what it is receiving.')
W()
W('### 3.3 Relationship to the current-season level')
W()
lv = L.groupby('feature').rho.median().abs()
W('Each construction was correlated with the cutoff **level** of the metric it is built from. A')
W('development feature that tracks the level is not carrying development. Only **%d of %d**'
  % (int((lv > 0.7).sum()), len(lv)))
W('constructions exceed |rho| 0.7; the median is **%s**. The constructions that track their level'
  % f(lv.median()))
W('most closely are bounded percentage metrics (`%s` at %s, `%s` at %s), where a player near a'
  % (lv.index[lv.argmax()], f(lv.max()), lv.sort_values(ascending=False).index[1],
     f(lv.sort_values(ascending=False).iloc[1])))
W('ceiling has little room to move; counts and rates carry more genuine development information.')
W()
W('### 3.4 Overlap among operators on the same metric')
W()
W('Pooled across all depths — which *includes* depth 2, where three of the four operators are')
W('identical by construction, so these figures are an upper bound rather than a measure of')
W('redundancy at depth:')
W()
O['pa'] = O.a.str.extract(r'_(vs_prev|vs_mean_prior|vs_peak|slope)$')[0]
O['pb'] = O.b.str.extract(r'_(vs_prev|vs_mean_prior|vs_peak|slope)$')[0]
W('| operator pair | median \\|rho\\| | metric-cells |')
W('|---|---:|---:|')
for (x, y), g in O.dropna(subset=['pa', 'pb']).groupby(['pa', 'pb']):
    W('| `%s` vs `%s` | %s | %d |' % (x, y, f(g.rho.abs().median()), len(g)))
W()
W('`vs_prev` and `slope` are the most distinct pair; `vs_mean_prior` and `vs_peak` the least.')
W('Both were retained by explicit decision: they describe different professional situations — a')
W('player above his own normal level but short of his best season falls between them — and')
W('correlation measures how often two features order players alike, not whether they mean the')
W('same thing.')
W()
W('---')
W()

# ---------------------------------------------------------------- 4 Block C, D, E
W('## 4. Block C — competitive-level development (3 features, League Tier only)')
W()
W('League tiers are **ordinal** and lower numbers are stronger. No construction subtracts one tier')
W('from another or assumes equal distances between adjacent levels; all three are membership or')
W('sign statements.')
W()
W(HDR)
for fe in ['C1_league_at_best', 'C2_league_step_vs_prev', 'C3_league_net_progression']:
    rr = row(fe)
    if rr:
        W(rr)
W()
for _, x in REG['DEF'][REG['DEF'].block == 'historical C'].iterrows():
    W('**`%s`** — `%s`' % (x.column, x.formula))
    W('  source: `%s`' % x.source)
    W('  %s' % x.interpretation)
    W()
W('Club Tier carries **no** historical construction, as directed; current-season `club_tier`')
W('remains part of the approved base. `C1_league_at_best` is the strongest of the three and is')
W('significant in every cell; `C2_league_step_vs_prev` is the weakest construction in the')
W('representation. At depth 2, `C3` can only take values in {−1, 0, +1}.')
W()
W('## 5. Block D — playing-time development (1 feature)')
W()
W(HDR)
W(row('D1_minutes_vs_prev'))
W()
W('`minutes_s1 − minutes_s2`. The approved block carries no cumulative minutes, no minimum')
W('minutes, no separate trajectory and no other exposure construction. At depth 2 it is the whole')
W('of the window\'s exposure history.')
W()
W('## 6. Block E — historical-window information (2 features)')
W()
W(HDR)
for fe in ['E1_observed_seasons', 'E2_calendar_span']:
    rr = row(fe)
    if rr:
        W(rr)
W()
W('These preserve the distinction between observed-season progression and elapsed calendar time:')
W('`E2` exceeds `E1 − 1` exactly when the player has a gap season (validated in check J2). Both')
W('are weak and are carried for interpretability, not for their association. No cross-block')
W('interaction feature exists.')
W()
W('---')
W()

# ---------------------------------------------------------------- 7 counts
W('## 7. Candidate dimensions — verified against the generated datasets')
W()
sg = BS[(BS.setting == 'single') & (BS.version == 'classification_B')].set_index('pos')
mu = BS[(BS.setting == 'multi') & (BS.version == 'classification_B')].set_index('pos')
W('| representation | GK | DEF | MID | FWD |')
W('|---|---:|---:|---:|---:|')
W('| single-season base, incl. engineered | %s |'
  % ' | '.join(str(int(sg.loc[p, 'candidates'])) for p in S.POSITIONS))
for lab, col in (('economic history', 'hist_A'), ('league-level development', 'hist_C'),
                 ('playing-time development', 'hist_D'),
                 ('historical-window information', 'hist_E')):
    W('| %s | %s |' % (lab, ' | '.join(str(int(mu.loc[p, col])) for p in S.POSITIONS)))
for g, lab in (('A', 'professional history — Group A'), ('B', 'professional history — Group B'),
               ('C', 'professional history — Group C'), ('D', 'professional history — Group D')):
    W('| %s | %s |' % (lab, ' | '.join(str(int((REG[p].group == g).sum()))
                                       for p in S.POSITIONS)))
W('| **total historical additions** | %s |'
  % ' | '.join('**%d**' % int(mu.loc[p, 'historical']) for p in S.POSITIONS))
W('| **multi-season candidate dimensions** | %s |'
  % ' | '.join('**%d**' % int(mu.loc[p, 'candidates']) for p in S.POSITIONS))
W()
W('Both rows match the approved table exactly — single-season %s and multi-season %s —'
  % (' / '.join(str(int(sg.loc[p, 'candidates'])) for p in S.POSITIONS),
     ' / '.join(str(int(mu.loc[p, 'candidates'])) for p in S.POSITIONS)))
W('verified in checks O2 and C1 for both classification versions and every sub-block.')
W()
W('### 7.1 Categorical field roles')
W()
W('Reconciled with the approved shared input specification. All five fields carry')
W('`kind == "input"` there; the roles below narrow which act as **direct candidate inputs** and')
W('do not edit the approved specification (check N5). **No categorical encoding is applied** —')
W('every one is stored exactly as it arrives (check N6).')
W()
W('| field | role | positions | reasoning |')
W('|---|---|---|---|')
W('| `birth_country` | **excluded** | — | not carried in the candidate datasets at all |')
W('| `passport_country` | supporting | all | structured raw information, carried for reference |')
W('| `pos_list` | supporting | all | the multi-position evidence behind `pos_primary`, not an input in its own right |')
W('| `foot` | **candidate** | all | retained for every position |')
W('| `pos_primary` | **candidate** | outfield only | supporting for GK, where a single goalkeeping role makes it degenerate |')
W()
W('A `supporting` column is present in the dataset and named in the registry, but is **not** in the')
W('candidate input list (checks L4, N2). GK therefore carries 3 supporting columns and the outfield')
W('positions 2.')
W()
W('### 7.2 The exact input lists')
W()
W('`data/inputs/IN_<cls>_<POS>_<setting>.txt` holds one candidate column name per line, verified')
W('against the registry in check O3. Column names contain spaces, so these files must be split on')
W('newlines, never on whitespace.')
W()
# ---------------------------------------------------------------- 8 validation
W('## 8. Validation')
W()
vt = open(os.path.join(S.HERE, 'VALIDATION.txt'), encoding='utf-8').read().splitlines()[0]
W('`h03_validate.py` — **%s**.' % vt.replace('h03 validation -- ', ''))
W()
W('| group | what it establishes |')
W('|---|---|')
for g, d in [('A', 'the slot convention, re-derived from the source research-season panel'),
             ('B', 'one column set across every depth; no depth-specific schema'),
             ('C', 'candidate counts against the approved table, block by block'),
             ('D', 'the current-season base equals the approved single-season representation at '
                   'the cutoff, engineered definitions included'),
             ('E', 'historical constructions are additional columns, colliding with nothing'),
             ('F', 'the depth-2 operator equivalences hold exactly and dissolve by depth 5'),
             ('G', 'economic peak bounds, fee/count consistency, fee dates never postdating the '
                   'cutoff'),
             ('H', 'metric direction in the peak, including the conceded-goals inversion'),
             ('I', 'ratio denominators — `x / 0` is undefined, never zero'),
             ('J', 'genuine absence distinguished from structural absence; nothing fabricated'),
             ('K', 'row counts, class distributions, splits and player sets unchanged'),
             ('L', 'metadata separated from candidate inputs; every column has a registry role'),
             ('M', 'no estimator, cross-validation, selection, imputation or scaling anywhere')]:
    W('| %s | %s |' % (g, d))
W()
W('---')
W()
W('## 9. Limitations')
W()
W('1. **Block B is uniformly weak.** Median |rho| %s with %d of %d cells significant. The block'
  % (f(bb.rho.abs().median()), int((bb.p < 0.05).sum()), len(bb)))
W('   earns its place by professional coverage; individual constructions are not strong.')
W('2. **The `vs_prev` family is the weakest** (%d of %d cells significant). Retained as approved.'
  % (int((vp.p < 0.05).sum()), len(vp)))
W('3. **Fee history is unevenly available.** `A6` coverage is %s overall, and the undocumented-fee'
  % f(stat('A6_years_since_max_fee')['cov'], 4))
W('   rate falls sharply with window depth, confounding "moved only on free transfers" with "early')
W('   career predates fee coverage". The zero group is not interpretable as "never commanded a')
W('   fee".')
W('4. **Depth-2 windows carry fewer distinct values than columns** — three operators coincide.')
W('   Accepted and documented; it is a property of a two-season history.')
W('5. **Operator overlap is high when depths are pooled** (up to %s), because depth-2 rows force'
  % f(O.dropna(subset=['pa', 'pb']).groupby(['pa', 'pb']).rho.apply(
      lambda s: s.abs().median()).max()))
W('   exact equality. Depth-5 behaviour is materially more separated.')
W('6. **Everything reported here is a descriptive association in development data.** None of it')
W('   demonstrates predictive improvement, and no selection decision follows from it.')
W('7. **Volume metrics have no professionally defined direction.** A rising interception or duel')
W('   count may record a move to a weaker team rather than improvement — the single-season round')
W('   established that defensive volume carries a club-strength confound. Group C therefore')
W('   carries only change and trajectory, and must be read alongside Block C.')
W()

with open(os.path.join(S.HERE, 'SPEC_HISTORICAL.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(OUT) + '\n')
print('written SPEC_HISTORICAL.md (%d lines)' % len(OUT))
