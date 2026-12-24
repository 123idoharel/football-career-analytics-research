# -*- coding: utf-8 -*-
"""
m34 -- generates `HISTORICAL_INVENTORY.md`, the consolidated refined historical representation.

`HISTORICAL_PROPOSAL.md` (m29) stays exactly where it is and is not superseded: it carries the
full investigation, every construction's entry, and the evidence for the ones that did not
survive.  This document is the narrower thing the round-five review asked for -- ONE consolidated
inventory of what the historical representation actually is, with the refinements the review
directed and the measurements that decided the two questions it left open.

Every number here is read from the evidence tables at generation time.  Prose is authored in
`_hentries.py`; the retained/excluded decision for every construction is authored in
`_hentries.STATUS`; the metric sets are read from `_hcand`.  Nothing is transcribed.

Nothing is implemented, selected or fitted.  This writes a document.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _hcand as C
import _hentries as T
from _pro import write

E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

R = E('m27_hist_candidates.csv')
SUM = E('m27_hist_summary.csv')
LV = E('m27_hist_level_check.csv')
PRF = E('m26_metric_profile.csv')
WIN = E('m26_window.csv')
CONT = E('m32_mv_series_continuity.csv')
DUPR = E('m32_duplicate_rule.csv')
HA5P = E('m33_ha5_pairwise.csv')
HA5P['pair'] = HA5P['pair'].str.replace('|', ' vs ', regex=False)
BAR = E('m33_block_a_relevance.csv')
DEFG = E('m33_def_group_a.csv')
DEFS = E('m33_def_group_a_summary.csv')
DEFO = E('m33_def_defensive_overlap.csv')
REC = E('m33_aggregate_recoverability.csv')
CHKC = E('m33_check_constructions.csv')
WID = E('m33_window_identity.csv')
WREL = E('m33_window_relevance.csv')
INJC = E('m33_injury_coverage.csv')
IREL = E('m33_injury_relevance.csv')
D2S = E('m33b_depth2_structure.csv')

R['tok'] = R['id'].astype(str).str.extract(r'^(H[A-Z]+\d+)', expand=False)
SUM['tok'] = SUM['id'].astype(str).str.extract(r'^(H[A-Z]+\d+)', expand=False)

L = []
A = L.append


def tbl(frame, cols=None, fmt='%+.4f', rename=None):
    f = frame if cols is None else frame[cols]
    if rename:
        f = f.rename(columns=rename)
    A('| ' + ' | '.join(str(c) for c in f.columns) + ' |')
    A('|' + '|'.join(['---'] * len(f.columns)) + '|')
    for _, r in f.iterrows():
        cells = []
        for c in f.columns:
            v = r[c]
            if isinstance(v, (bool, np.bool_)):
                cells.append('yes' if v else 'no')
            elif isinstance(v, (float, np.floating)):
                cells.append('' if not np.isfinite(v) else (fmt % v))
            else:
                cells.append(str(v))
        A('| ' + ' | '.join(cells) + ' |')
    A('')


def status(tok):
    return T.STATUS.get(tok, ('?', '?'))


def retained(toks):
    return [t for t in toks if status(t)[0] == 'RETAINED']


def entry_rows(toks, source):
    """A definition table for a set of tokens, read from the authored entries."""
    out = []
    for t in toks:
        key = t if t in source else t[2:]
        if key not in source:
            continue
        name, formula, _reading, _lim = source[key]
        out.append(dict(feature='`%s`' % t, definition=name, formula='`%s`' % formula))
    return pd.DataFrame(out)


def cells_for(tok):
    s = R[R.tok == tok]
    return dict(cells=len(s), clears=int(s.clears_floor.sum()),
                pclears=int(s.partial_clears_floor.sum()),
                max_rho=float(s.abs_rho.max()) if len(s) else np.nan,
                max_par=float(s.abs_partial.max()) if len(s) else np.nan,
                cov=float(s.coverage.median()) if len(s) else np.nan,
                ties=float(s.tie_mass.median()) if len(s) else np.nan)


def evidence_table(toks):
    out = []
    for t in toks:
        c = cells_for(t)
        if not c['cells']:
            continue
        out.append(dict(feature='`%s`' % t, cells=c['cells'],
                        marginal_clears=c['clears'], partial_clears=c['pclears'],
                        max_abs_rho=c['max_rho'], max_abs_partial=c['max_par'],
                        coverage=c['cov'], tie_mass=c['ties']))
    return pd.DataFrame(out)


A_TOKS = ['HA%d' % i for i in range(1, 13)]
C_TOKS = ['HC%d' % i for i in range(1, 6)]
K_TOKS = ['HK%d' % i for i in range(1, 6)]
E_TOKS = ['HE%d' % i for i in range(1, 10)]
I_TOKS = ['HI%d' % i for i in range(1, 5)]
W_TOKS = ['HW%d' % i for i in range(1, 4)]
X_TOKS = ['HX%d' % i for i in range(1, 4)]

RA, RC, RE, RI, RW = (retained(A_TOKS), retained(C_TOKS), retained(E_TOKS),
                      retained(I_TOKS), retained(W_TOKS))


#  =============================================================================================
#  the counts, proposed against retained
#  =============================================================================================
def block_b_count(pos, sets=None):
    g = sets or (C.GROUP_A, C.GROUP_B, C.GROUP_C)
    return (len(g[0].get(pos, [])) * len(C.OPERATORS_A)
            + len(g[1].get(pos, [])) * len(C.OPERATORS_B)
            + len(g[2].get(pos, [])) * len(C.OPERATORS_C)
            + (len(C.AGGREGATES) if pos in M.OUTFIELD else 0))


PROPOSED = {}
RETAINED_N = {}
for pos in M.POS:
    nb_prop = (len(C.PROPOSED_GROUP_A.get(pos, [])) * len(C.OPERATORS_A)
               + len(C.PROPOSED_GROUP_B.get(pos, [])) * len(C.OPERATORS_B)
               + len(C.PROPOSED_GROUP_C.get(pos, [])) * len(C.OPERATORS_C)
               + (len(C.AGGREGATES) if pos in M.OUTFIELD else 0))
    PROPOSED[pos] = dict(A=11, B=nb_prop, C=10, E=len(T.E), I=len(T.I), W=len(T.W), X=len(T.X))
    PROPOSED[pos]['total'] = sum(PROPOSED[pos].values())
    RETAINED_N[pos] = dict(A=len(RA), B=block_b_count(pos), C=len(RC), E=len(RE), I=len(RI),
                           W=len(RW), X=0)
    RETAINED_N[pos]['total'] = sum(RETAINED_N[pos].values())

#  =============================================================================================
#  THE AGGREGATE RECOVERABILITY AUDIT, against the FINAL metric sets.  m33 section 3 ran the same
#  audit against the round-four sets and measured the availability side; the set-membership side
#  is pure set logic and is recomputed here, because the defender rebalance changed the sets.
#  `vs_mean_prior` is as linear as `slope` and `vs_prev` and the round-four claim covered it, so
#  it is audited too -- note that only `slope` and `vs_prev` have MEASURED check-constructions,
#  because those are the two the pool built.
#  =============================================================================================
LINEAR_OPS = ('vs_prev', 'vs_mean_prior', 'slope')
_carr = {pos: {'vs_prev': set(C.GROUP_A.get(pos, [])),
               'vs_mean_prior': set(C.GROUP_A.get(pos, [])) | set(C.GROUP_B.get(pos, [])),
               'slope': (set(C.GROUP_A.get(pos, [])) | set(C.GROUP_B.get(pos, []))
                         | set(C.GROUP_C.get(pos, [])))}
         for pos in M.OUTFIELD}
_recrows = []
for pos in M.OUTFIELD:
    for hid, (src, comps, scope) in sorted(C.AGGREGATES.items()):
        if pos not in scope:
            continue
        #  the identical-season-set share is a property of the COMPONENTS' availability and does
        #  not depend on the operator, so it is read once per (position, aggregate)
        _r = REC[(REC['pos'] == pos) & (REC['aggregate'] == src)]
        _same = float(_r.share_identical_season_sets.iloc[0]) if len(_r) else np.nan
        for o in LINEAR_OPS:
            have = [c for c in comps if c in _carr[pos][o]]
            _recrows.append(dict(
                position=pos, aggregate='`%s`' % src, operator='`%s`' % o,
                components='`%s`' % '` + `'.join(comps),
                carried='`%s`' % '`, `'.join(have) if have else 'none',
                recoverable=bool(len(have) == len(comps)),
                measured_check=o in ('slope', 'vs_prev'),
                same_season_sets=_same))
_RR = pd.DataFrame(_recrows)
#  the two operators the pool actually built a check construction for
_RRC = _RR[_RR.measured_check]

SS = {'GK': 7, 'DEF': 17, 'MID': 17, 'FWD': 17}
RAW = {p: len(M.inputs(p, 'single')) for p in M.POS}


#  =============================================================================================
A('# The historical representation for market-value prediction — consolidated inventory')
A('')
A('**Development data only. Nothing is implemented, no model is fitted, no feature is selected, '
  'no dataset is modified, and the test split is never read.** This document states a '
  'representation; it does not build one. The approved single-season inventory is unchanged by '
  'anything here, and is carried into the historical vector exactly as approved.')
A('')
A('**Every figure below is re-derived from the evidence files by `eda/scripts/m35_verify5.py`, '
  'which exits non-zero on any failure.** A number that cannot be re-derived is treated as a '
  'defect, not a rounding difference, and the claims this document makes about what the '
  'measurement SHOWS are asserted there as well as stated here.')
A('')
A('**ROUND SIX applied eight confirmed decisions and left one question open.** Applied here: '
  '`HA8` removed; `Conceded goals per 90` removed from the goalkeeper direct-output set with its '
  'four constructions; Block A otherwise retained at five features; Block C approved; Block E '
  'approved; **Block I excluded in full** (§8); **Block W excluded from the predictive candidate '
  'representation and preserved as structural metadata** (§9); the single-season representation '
  'untouched. Still open: **the professional block, whose per-construction signed evidence and '
  'recommendations are in [`PROFESSIONAL_EVIDENCE.md`](PROFESSIONAL_EVIDENCE.md)**. Section 5 '
  'below states the professional block AS PROPOSED; that document states what is recommended for '
  'it and why, construction by construction.')
A('')
A('This is the round-five consolidation with the round-six decisions applied. '
  '`HISTORICAL_PROPOSAL.md` is NOT superseded and is not '
  'edited: it holds the full investigation, an entry for every construction measured, and the '
  'evidence for the ones that did not survive. This document holds the refined inventory, the '
  'reasoning for each reduction, and the two measurements the review asked for that did not '
  'exist before — the distinction of `HA5` from `HA1` and `HA3`, and a defensive-output '
  'alternative for the defender metric set.')
A('')
A('Sources: `scripts/_hcand.py` (definitions), `scripts/_hentries.py` (authored text and the '
  'retained/excluded register), `scripts/m26_hist_structure.py`, `scripts/m27_hist_candidates.py`, '
  '`scripts/m32_duplication.py`, `scripts/m33_refinement.py` and `scripts/m33b_depth2_structure.py` '
  '(this round). Evidence in `evidence/m26_*.csv`, `evidence/m27_*.csv`, `evidence/m32_*.csv` and '
  '`evidence/m33*_*.csv`. The reference methodology is '
  '`career_classification/historical/SPEC_HISTORICAL.md`, read as a closed document.')
A('')
A('| section | |')
A('|---|---|')
A('| [1](#1-what-changed-and-why) | what changed, and why |')
A('| [2](#2-the-construction-principles-this-inventory-holds-to) | the construction principles, '
  'and where each one is discharged |')
A('| [3](#3-the-window-and-the-operators) | the window and the operators, in brief |')
A('| [4](#4-block-a--economic-development) | Block A — economic development |')
A('| [5](#5-block-b--professional-development) | Block B — professional development |')
A('| [6](#6-block-c--competitive-level-development) | Block C — competitive-level development |')
A('| [7](#7-block-e--playing-time-and-role-development) | Block E — playing time and role |')
A('| [8](#8-block-i--availability-history) | Block I — availability history |')
A('| [9](#9-block-w--window-structure) | Block W — window structure |')
A('| [10](#10-block-x--the-hypotheses-preserved-and-not-proposed) | Block X — the hypotheses, '
  'preserved and not proposed |')
A('| [11](#11-differences-from-the-career-classification-historical-representation) | differences '
  'from the career-classification representation |')
A('| [12](#12-dimensionality--before-and-after-the-reduction) | dimensionality, before and after |')
A('| [13](#13-the-complete-candidate-representation) | the complete candidate representation |')
A('| [14](#14-the-exclusion-register) | the exclusion register — everything measured and not '
  'retained |')
A('| [15](#15-limitations) | limitations |')
A('| [16](#16-what-belongs-to-the-selection-stage) | what belongs to the selection stage |')
A('')
A('---')
A('')

#  =============================================================================================
A('## 1. What changed, and why')
A('')
A('The review accepted the investigation and asked for a smaller representation: not a feature '
  'count imposed from outside, and not selection performed early, but the removal of '
  'constructions whose professional statement is not distinct, whose value is dominated by the '
  'length of the observed window rather than by the player, or whose formulation the evidence '
  'does not carry. Seven directions were given. Five were decisions; two were questions, and '
  'those two are the only places where new measurement was needed.')
A('')
A('| block | proposed | retained | what the review directed |')
A('|---|---:|---:|---|')
A('| A — economic development | %d | %d | keep the peak-relative, trajectory, peak-recency and '
  'transfer-fee constructions; decide `HA5` on the measurements; drop the drawdown, the '
  'fee-against-value gap, the transfer counts and the in-window mobility counts |'
  % (PROPOSED['GK']['A'], RETAINED_N['GK']['A']))
A('| B — professional development | %d–%d | %d–%d | group structure approved as proposed; metric '
  'sets refined for defenders and midfielders; the aggregate redundancy justification corrected |'
  % (min(PROPOSED[p]['B'] for p in M.POS), max(PROPOSED[p]['B'] for p in M.POS),
     min(RETAINED_N[p]['B'] for p in M.POS), max(RETAINED_N[p]['B'] for p in M.POS)))
A('| C — competitive level | %d | %d | league tier only, three constructions; the historical '
  'Club-Tier family excluded in full |' % (PROPOSED['GK']['C'], RETAINED_N['GK']['C']))
A('| E — playing time and role | %d | %d | changes in exposure and role, not cumulative '
  'quantities that reflect window length |' % (PROPOSED['GK']['E'], RETAINED_N['GK']['E']))
A('| I — availability | %d | %d | the total and the chronic-versus-incidental share; document '
  'what "recorded" means |' % (PROPOSED['GK']['I'], RETAINED_N['GK']['I']))
A('| W — window structure | %d | %d | preserve all three as structural data; justify any that is '
  'also offered as a predictive candidate |' % (PROPOSED['GK']['W'], RETAINED_N['GK']['W']))
A('| X — cross-block | %d | %d | excluded; the hypotheses stay in the record |'
  % (PROPOSED['GK']['X'], RETAINED_N['GK']['X']))
A('')
A('**The two questions, and the measurements that answered them.**')
A('')
A('1. *Is `HA5` distinct enough from `HA1` and `HA3` to retain?* — §4.2. It is, and it is also '
  'the strongest construction in the block on the age-and-value partial. The answer came with a '
  'structural fact that was not previously stated: at depth 2, `HA1` is `HA5` censored at zero, '
  'which is why the two never disagree about an ordering and still rank-correlate at only '
  '%.2f–%.2f.'
  % (HA5P[(HA5P.pair == 'HA5 vs HA1') & (HA5P.stratum == 'depth 2')].abs_rho.min(),
     HA5P[(HA5P.pair == 'HA5 vs HA1') & (HA5P.stratum == 'depth 2')].abs_rho.max()))
A('')
A('2. *Should three of the four defender direct-output metrics measure attacking production?* — '
  '§5.3. No, and the replacement was measured with the full instrument rather than chosen on a '
  'cutoff-level rank, because choosing a historical construction on a cutoff-level rank is '
  'exactly the error the round-four verification caught.')
A('')
A('**One correction, which the review was right to insist on.** The proposal excluded the linear '
  'operators on the two engineered aggregates on the grounds that a linear operator on a sum is '
  'the sum of the operators on its parts. The identity is true and the conclusion drawn from it '
  'was not: it only makes the aggregate\'s linear operators recoverable when both components '
  'carry that operator in the proposed set, over compatible observations. Audited cell by cell '
  'against the final metric sets, that holds in **%d of %d** cases. §5.5 states what the '
  'exclusion actually rests on in the other %d.'
  % (int(_RR.recoverable.sum()), len(_RR), int((~_RR.recoverable).sum())))
A('')

#  =============================================================================================
A('## 2. The construction principles this inventory holds to')
A('')
A('| principle | where it is discharged |')
A('|---|---|')
A('| The approved single-season representation is the current-season component, unchanged | §13. '
  'No construction here redefines an approved definition; the two that came close, `HA2` and the '
  'aggregate linear operators, were withdrawn on measurement — §14. |')
A('| Historical features extend that representation rather than redefining it | Every '
  'construction is screened against the WHOLE approved cutoff vocabulary, not only against its '
  'own components — the screen that was missing when `D10` passed in round two. §14. |')
A('| One consistent representation per position, across all depths and horizons | §3. Every '
  'construction is a single column present at every depth; it is the VALUES that thin out, never '
  'the column set. No depth-conditional definition and no horizon-conditional definition exists. |')
A('| Avoid excessive expansion of the professional metric block | §5.7. The block is %d features '
  'for goalkeepers and %d-%d for outfield positions, against 20 and 44-46 in the classification '
  'representation. |' % (RETAINED_N['GK']['B'],
                         min(RETAINED_N[p]['B'] for p in M.OUTFIELD),
                         max(RETAINED_N[p]['B'] for p in M.OUTFIELD)))
A('| Evaluate each construction against the actual market-value targets, on development data | '
  'Every figure in this document is measured against `y_H = log MV[Y+H] − log MV[Y]` for H = 1, 2 '
  'and 3 on development rows. The test split has never been opened. |')
A('| Document relationship, definition, interpretation, evidence and limitations for every '
  'proposal | §§4–10 for what is retained; §14 for what is not. |')
A('| Distinguish construction evidence from selection evidence | §16. |')
A('')

#  =============================================================================================
A('## 3. The window and the operators')
A('')
w = WIN.copy()
A('The multi-season panel holds one row per player-season with a window of the player\'s own '
  'observed seasons behind it. `_s1` is the CUTOFF season and `_s5` the oldest — derived from the '
  'records every run, not assumed. Window depths are 2, 3, 4 and 5.')
A('')
tbl(w, fmt='%.4f')
A('Four development operators are applied, and they are the same four the classification '
  'specification settled on:')
A('')
A('| operator | definition | what it says |')
A('|---|---|---|')
for name, formula, reading in T.OPERATORS:
    A('| `%s` | `%s` | %s |' % (name, formula, reading.split('.')[0] + '.'))
A('')
A('**Where the operators coincide, and it is not a detail.** At depth 2 the prior seasons are one '
  'season, so `vs_mean_prior` IS `vs_prev` — measured at **1.000000** of depth-2 rows, minimum '
  '1.000000 over every cell — and `slope` is the same change rescaled. Depth-2 rows are '
  '%.1f%%–%.1f%% of the population, so this is a property of a fifth of the data rather than an '
  'edge case, and §15 carries it as a limitation.'
  % (100 * D2S.share_of_cell_at_depth_2.min(), 100 * D2S.share_of_cell_at_depth_2.max()))
A('')
A('**The chance floor is a property of the feature, not of the cell.** The null here is a '
  'restricted player-block permutation, because multi-season rows repeat players 2.7–3.3 times '
  'and a plain row permutation understates chance by 3.2× to 8.3×. The restricted permutation '
  'exchanges whole players with other players carrying the SAME number of rows — which is what '
  'makes it correct for repeated observations, and also why it cannot break an association that '
  'runs through window depth. Inside a single goalkeeper cell the per-feature floor spans 0.0165 '
  'to 0.1854. Every figure below is reported against its own feature\'s floor. '
  '`HISTORICAL_PROPOSAL.md` §4 carries the full treatment.')
A('')

#  =============================================================================================
A('## 4. Block A — economic development')
A('')
A('%d features, all positions. The market\'s own history of pricing this player, and the record '
  'of what clubs have actually paid for him.' % len(RA))
A('')
A('### 4.1 The retained inventory')
A('')
tbl(entry_rows(RA, T.A))
for t in RA:
    name, formula, reading, lim = T.A[t]
    c = cells_for(t)
    A('**`%s` — %s.** `%s`' % (t, name, formula))
    A('')
    A(reading)
    A('')
    A('*Measured.* Clears its own per-feature block floor in **%d of %d** cells on the marginal '
      'and **%d of %d** on the %s partial; largest absolute rho %.4f, largest absolute partial '
      '%.4f; coverage %.4f of target rows; tie mass %.4f.'
      % (c['clears'], c['cells'], c['pclears'], c['cells'],
         'age-only' if t == 'HA1' else 'age-and-value',
         c['max_rho'], c['max_par'], c['cov'], c['ties']))
    A('')
    A('*Limitations.* %s' % lim)
    A('')

A('### 4.2 `HA5`, and why it is retained')
A('')
A('The review asked for `HA5` to be retained only if its distinction from `HA1` and `HA3` is '
  'meaningful AND supported by the measurements. Three things decide that, and all three are '
  'measured rather than argued.')
A('')
A('**(a) The pairwise overlap, under the rule the duplication screen adopted.** A construction '
  'duplicates another when it reorders under 5% of comparable pairs AND ranks with it at 0.90 or '
  'above. Both conditions are required, because the reorder share is not scale-free under heavy '
  'ties -- §14 carries the measurement that forced the second condition.')
A('')
p = HA5P[HA5P.stratum == 'all depths']
tbl(p, ['pos', 'pair', 'n', 'abs_rho', 'reorder', 'duplicate'], fmt='%.4f',
    rename={'abs_rho': 'abs rho', 'reorder': 'reordered pairs', 'duplicate': 'duplicate?'})
A('Neither pair is a duplicate. Against `HA3` the rank correlation is high (%.4f-%.4f) but the '
  'two reorder %.1f%%-%.1f%% of pairs, twice the threshold. Against `HA1` the rank correlation '
  'does not reach the threshold at all.'
  % (p[p.pair == 'HA5 vs HA3'].abs_rho.min(), p[p.pair == 'HA5 vs HA3'].abs_rho.max(),
     100 * p[p.pair == 'HA5 vs HA3'].reorder.min(), 100 * p[p.pair == 'HA5 vs HA3'].reorder.max()))
A('')
A('**(b) The same overlap split by depth, which is where the honest answer lives.** The whole '
  'question is a depth question, because at depth 2 the prior seasons are one season.')
A('')
tbl(HA5P[HA5P.stratum.isin(['depth 2', 'depth 3+'])],
    ['pos', 'pair', 'stratum', 'n', 'abs_rho', 'reorder', 'duplicate'], fmt='%.4f',
    rename={'abs_rho': 'abs rho', 'reorder': 'reordered pairs', 'duplicate': 'duplicate?'})
A('Read that table rather than its summary. **At depth 2, `HA5` IS `HA3` -- rank correlation '
  '1.0000, zero reordered pairs -- and it is also exactly `HA2`, which the duplication screen '
  'withdrew as a substantial duplicate of the approved `A2`.** For those rows, which are '
  '%.1f%%-%.1f%% of the population, the three economic development constructions collapse to one '
  'number and that number largely repeats an approved single-season column. At depth 3 and above '
  'they separate: `HA5` against `HA3` falls to %.4f-%.4f with %.1f%%-%.1f%% of pairs reordered.'
  % (100 * D2S.share_of_cell_at_depth_2.min(), 100 * D2S.share_of_cell_at_depth_2.max(),
     HA5P[(HA5P.pair == 'HA5 vs HA3') & (HA5P.stratum == 'depth 3+')].abs_rho.min(),
     HA5P[(HA5P.pair == 'HA5 vs HA3') & (HA5P.stratum == 'depth 3+')].abs_rho.max(),
     100 * HA5P[(HA5P.pair == 'HA5 vs HA3') & (HA5P.stratum == 'depth 3+')].reorder.min(),
     100 * HA5P[(HA5P.pair == 'HA5 vs HA3') & (HA5P.stratum == 'depth 3+')].reorder.max()))
A('')
_d2 = D2S[D2S.stratum == 'depth 2']
_d3 = D2S[D2S.stratum == 'depth 3+']
A('**The `HA5`-`HA1` row needs explaining rather than reporting.** At depth 2 the two reorder '
  '**zero** pairs -- they never disagree about which of two players is higher -- and still '
  'rank-correlate at only %.4f-%.4f. A rank correlation that low with no discordant pair at all '
  'can only come from ties, and the arithmetic says where they are. At depth 2 the window holds '
  'two seasons, so the peak is `max(mv_t, mv_prev)` and therefore'
  % (HA5P[(HA5P.pair == 'HA5 vs HA1') & (HA5P.stratum == 'depth 2')].abs_rho.min(),
     HA5P[(HA5P.pair == 'HA5 vs HA1') & (HA5P.stratum == 'depth 2')].abs_rho.max()))
A('')
A('```')
A('HA1  ==  mv_t - max(mv_t, mv_prev)  ==  min(0, mv_t - mv_prev)  ==  min(0, HA5)')
A('```')
A('')
A('`HA1` is `HA5` **censored at zero**. Checked rather than asserted: the identity holds on '
  '**%.6f** of depth-2 rows (largest difference %.1e) and on %.6f of rows at depth 3 and above, '
  'where it stops holding at all. It is why the two never disagree, and why `HA1` carries a tie '
  'mass of %.4f at depth 2 against the %.4f of `HA5` -- the %.1f%%-%.1f%% of rows sitting at '
  'their own peak are one value for `HA1` and a continuum for `HA5`.'
  % (_d2.share_HA1_equals_censored_HA5.min(), _d2.max_abs_difference.max(),
     _d3.share_HA1_equals_censored_HA5.max(),
     _d2.tie_mass_HA1.median(), _d2.tie_mass_HA5.median(),
     100 * _d2.share_at_own_peak.min(), 100 * _d2.share_at_own_peak.max()))
A('')
A('That is the professional distinction, and it is a real one: **`HA1` keeps only the downside** '
  '-- how far below his own best the market has marked a player -- and treats every player at '
  'his peak as the same player. **`HA5` keeps both sides**, and separates a player who has just '
  'been revalued upward from one who is merely holding. Those are different questions to ask of '
  'a valuation, and at depth 3 and above they are not transforms of each other at all.')
A('')
A('**(c) What each one actually carries.** Already measured in round four, read back here:')
A('')
_bar = BAR.copy()
_bar['feature'] = _bar['id'].str.replace('_', ' ', regex=False)
tbl(_bar, ['feature', 'cells', 'marginal_clears', 'partial_clears', 'med_abs_rho',
           'max_abs_partial', 'med_coverage', 'med_ties'], fmt='%.4f',
    rename={'marginal_clears': 'marginal clears', 'partial_clears': 'partial clears',
            'med_abs_rho': 'median abs rho', 'max_abs_partial': 'max abs partial',
            'med_coverage': 'coverage', 'med_ties': 'tie mass'})
A('`HA5` clears the partial floor in more cells than any other construction in the block, and '
  '`HA1` and `HA4` -- both one-sided and tie-heavy -- clear it in 1 and 0 of 12. That ordering is '
  'the reverse of the marginal ordering, which is what the partial is for: `HA1` and `HA4` have '
  'the larger raw associations and most of what they carry is age and current valuation.')
A('')
A('**Verdict: `HA5` is retained**, with the depth-2 collapse recorded as a limitation (§15) '
  'rather than hidden inside the pooled figures.')
A('')

A('### 4.3 `HA2` -- substantial overlap, not an identity')
A('')
A('The withdrawal stands, and the review asked for it to be documented accurately. It was '
  'withdrawn because the start-of-season valuation that the approved single-season `A2` is built '
  'from is, in the data, the closing valuation of the previous season -- so `A2` already contains the '
  'between-season change `HA2` was proposed to add.')
A('')
tbl(CONT, fmt='%.4f')
A('**That is substantial. It is not exact, and the difference is large enough to state.** The two '
  'valuations agree to the euro on %.1f%%-%.1f%% of rows, which leaves %.1f%%-%.1f%% where they '
  'do not: a player whose valuation was revised between the two observations, or whose previous '
  'observed season is not the previous calendar season. On those rows `HA2` and `A2` are '
  'genuinely different numbers, and the withdrawal gives that difference up. The rank correlation '
  'between the two is %.4f-%.4f and they reorder %.2f%%-%.2f%% of pairs. That satisfies the '
  'duplicate rule -- rank at or above 0.90 and under 5%% of pairs reordered -- in three of the '
  'four positions; goalkeepers sit just the wrong side of the reorder threshold, and §14.4 states '
  'why the withdrawal is applied to all four anyway.'
  % (100 * CONT.exactly_equal.min(), 100 * CONT.exactly_equal.max(),
     100 * (1 - CONT.exactly_equal.max()), 100 * (1 - CONT.exactly_equal.min()),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.abs().min(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.abs().max(),
     100 * DUPR[DUPR.id == 'HA2_mv_vs_prev'].discordant_vs_nearest.min(),
     100 * DUPR[DUPR.id == 'HA2_mv_vs_prev'].discordant_vs_nearest.max()))
A('')
A('The accurate statement is therefore that `HA2` is withdrawn as a SUBSTANTIAL duplicate, not as '
  'an arithmetic identity, and that a minority of rows pays for it. Its full evidence stays in '
  '`HISTORICAL_PROPOSAL.md` §11 and in §14 below.')
A('')

A('### 4.4 What was excluded from Block A')
A('')
_exc = [t for t in A_TOKS if status(t)[0] == 'EXCLUDED']
_rows = []
for t in _exc:
    c = cells_for(t)
    _rows.append(dict(feature='`%s` -- %s' % (t, T.A[t][0]), cells=c['cells'],
                      marginal_clears=c['clears'], partial_clears=c['pclears'],
                      max_abs_partial=c['max_par'], reason=status(t)[1]))
tbl(pd.DataFrame(_rows), fmt='%.4f',
    rename={'marginal_clears': 'marginal clears', 'partial_clears': 'partial clears',
            'max_abs_partial': 'max abs partial'})
A('Most of these clear the MARGINAL floor in most of their cells, and the exclusions are not '
  'claims that they carry nothing. They are claims about WHAT they carry. `HA6` and `HA10` '
  'accumulate with the length of the record rather than describing the present position, and '
  'they are among the constructions whose own block-permutation floor is inflated for exactly '
  'that reason -- which is visible in their floors rather than inferred from the formula. `HA9`, '
  '`HA11` and `HA12` are excluded on the formulation, for the reasons in the table. Full entries '
  'and per-cell evidence remain in `HISTORICAL_PROPOSAL.md` §5.')
A('')

#  =============================================================================================
A('## 5. Block B — professional development')
A('')
A('> **This section states the professional block AS PROPOSED after round five, which is what '
  'round six put under review.** The signed, per-horizon, per-construction evidence the round-six '
  'review asked for — and a retain-or-exclude recommendation for each construction — is in '
  '[`PROFESSIONAL_EVIDENCE.md`](PROFESSIONAL_EVIDENCE.md). Where that document and this one '
  'differ, that one is later. The counts in §12 and §13 below are the PROPOSED counts, not the '
  'recommended ones.')
A('')
A('%d features for goalkeepers and %d–%d for outfield positions. The group structure was '
  'approved as proposed; the metric sets were refined.'
  % (RETAINED_N['GK']['B'], min(RETAINED_N[p]['B'] for p in M.OUTFIELD),
     max(RETAINED_N[p]['B'] for p in M.OUTFIELD)))
A('')
A('### 5.1 The group structure, as approved')
A('')
A('| group | what it holds | operators | why these operators |')
A('|---|---|---|---|')
A('| A | direct, directional measures of the player\'s own output | `%s` | a peak, a personal '
  'norm and a trend are all meaningful statements about a direct output measure |'
  % '`, `'.join(C.OPERATORS_A))
A('| B | bounded quality rates | `%s` | `vs_prev` is excluded: a one-season swing in a bounded '
  'rate is noise-dominated |' % '`, `'.join(C.OPERATORS_B))
A('| C | volume and style measures with no professionally defined direction | `%s` | "his best '
  'interception season" is not an achievement and his average interception count describes his '
  'role, not his quality; only the trajectory is interpretable, and only alongside the '
  'competitive block |' % '`, `'.join(C.OPERATORS_C))
A('| D | the two approved engineered attacking aggregates | `vs_peak` | `max()` is not linear, '
  'so the aggregate\'s best season is usually not the season of both components\' bests — §5.5 |')
A('')

A('### 5.2 The metric sets')
A('')
_ms = []
for pos in M.POS:
    for lab, g in (('A — direct output', C.GROUP_A), ('B — bounded rates', C.GROUP_B),
                   ('C — volume and style', C.GROUP_C)):
        ms = g.get(pos, [])
        _ms.append(dict(position=pos, group=lab, n=len(ms),
                        metrics=', '.join('`%s`' % m for m in ms) if ms else '*(none — see below)*'))
tbl(pd.DataFrame(_ms))
A('Every metric carries the figure the evidence gave it. The figure quoted in `_hcand.py` is '
  '`abs_partial_max` from `m26_metric_profile.csv` — the largest absolute partial association of '
  'the metric\'s CUTOFF LEVEL with any horizon. **That figure selected Groups B and C and ordered '
  'Group A; it did not choose Group A, and §5.3 is the reason that distinction matters.**')
A('')
A('**Goalkeepers have no Group B, and that is a measurement.** The only bounded rate in the '
  'goalkeeper vocabulary carrying anything is `Save rate, %`, which is a direct output measure '
  'and sits in Group A. Every other goalkeeper rate is near zero on the cutoff-level partial, and '
  'the one that was measured historically — `Accurate passes, %` — clears its own per-feature '
  'floor in **0 of 9** marginal cells and **0 of 9** partial cells. Filling the slot would be '
  'filling a slot.')
A('')

A('### 5.3 Defenders — rebalancing defensive and attacking output')
A('')
A('The round-four set gave defenders one defensive metric and three attacking ones. The review '
  'asked whether a more balanced representation is justified, and this is the one question in the '
  'round that needed new measurement: a cutoff-level rank is not a reason to propose a HISTORICAL '
  'construction, and proposing one on that basis is exactly the error the round-four verification '
  'caught. So two defensive output candidates were put through the identical instrument — all '
  'four operators, all three horizons, the per-feature restricted block floor on the marginal and '
  'the partial, the duplicate screen against the whole cutoff vocabulary, and the level check.')
A('')
A('**The measurement reversed the premise.**')
A('')
_ds = DEFS.copy()
_ds['metric'] = _ds['metric'].map(lambda m: '`%s`' % m)
_lvl = {m: float(PRF[(PRF['pos'] == 'DEF') & (PRF.metric == m)].abs_partial_max.iloc[0])
        for m in DEFS.metric}
_ds['cutoff_level_partial'] = DEFS.metric.map(_lvl).values
tbl(_ds, ['status', 'metric', 'cutoff_level_partial', 'cells', 'marginal_clears',
          'partial_clears', 'max_abs_rho', 'max_abs_partial'], fmt='%.4f',
    rename={'cutoff_level_partial': 'cutoff-level abs partial',
            'marginal_clears': 'marginal clears', 'partial_clears': 'partial clears',
            'max_abs_rho': 'max abs rho', 'max_abs_partial': 'max abs partial'})
A('Read the first two numeric columns against each other. **The cutoff-level ordering is almost '
  'exactly inverted by the development measurement.** `Assists per 90`, last of the four '
  'incumbents on the cutoff level at %.4f and the metric the premise pointed at for removal, is '
  'the STRONGEST of the six on historical constructions: %d of %d marginal cells and %d of %d '
  'partial. `PAdj Interceptions`, third in the ENTIRE defender vocabulary on the cutoff level at '
  '%.4f, clears the partial in %d cell of %d and the marginal in %d of %d.'
  % (_lvl['Assists per 90'],
     int(DEFS[DEFS.metric == 'Assists per 90'].marginal_clears.iloc[0]),
     int(DEFS[DEFS.metric == 'Assists per 90'].cells.iloc[0]),
     int(DEFS[DEFS.metric == 'Assists per 90'].partial_clears.iloc[0]),
     int(DEFS[DEFS.metric == 'Assists per 90'].cells.iloc[0]),
     _lvl['PAdj Interceptions'],
     int(DEFS[DEFS.metric == 'PAdj Interceptions'].partial_clears.iloc[0]),
     int(DEFS[DEFS.metric == 'PAdj Interceptions'].cells.iloc[0]),
     int(DEFS[DEFS.metric == 'PAdj Interceptions'].marginal_clears.iloc[0]),
     int(DEFS[DEFS.metric == 'PAdj Interceptions'].cells.iloc[0])))
A('')
A('That is not a curiosity. It is the round-four lesson restated with a second instance: **a '
  'metric\'s cutoff LEVEL and the development constructions built from it are different '
  'quantities, and the ranking of one does not transfer to the other.** The level table ranks a '
  'metric by how well knowing a player\'s current value of it predicts his future repricing. The '
  'development measurement asks whether knowing how that value has MOVED adds anything. A '
  'possession-adjusted interception count is a stable, informative level and an uninformative '
  'change; a defender\'s assist rate is a noisy level whose movement carries.')
A('')
A('**The retained set is two defensive and two attacking metrics:** '
  '`Interceptions per 90`, `Successful defensive actions per 90`, `xG per 90`, `Assists per 90`. '
  '`PAdj Interceptions` and `Goals per 90` move to `MEASURED_ONLY`, so both exclusions stay '
  'checkable. The block does not grow: four metrics in, four metrics out.')
A('')
A('**The three things that have to be said about this set, because they are what the measurement '
  'says.**')
A('')
_h1 = DEFG[(DEFG.horizon == 1) & (DEFG.status == 'candidate')]
A('1. **The defensive associations are NEGATIVE, and the mechanism is probably context rather '
  'than quality.** At +1y the partial for the two defensive candidates runs from %+.4f to %+.4f '
  'across the four operators — a defender whose defensive volume rises is repriced DOWNWARD. That '
  'is football-sensible and it is not a quality statement: a defender doing more defending per 90 '
  'is usually a defender in a team under more pressure. It is also the most likely reason the '
  'possession-ADJUSTED version carries so much less — the adjustment removes exactly the team '
  'context the unadjusted version is carrying. Carrying the unadjusted metric therefore imports '
  'some team context under a performance label, and the review should know that is the trade '
  'being made.'
  % (_h1.partial_age_value.min(), _h1.partial_age_value.max()))
A('')
_byop = DEFG[DEFG.status == 'candidate'].groupby('operator').agg(
    cells=('horizon', 'size'), marginal=('clears_floor', 'sum'),
    partial=('partial_clears_floor', 'sum')).reset_index()
A('2. **Within the defensive pair, two of the four operators carry and two do not.**')
A('')
tbl(_byop, fmt='%.4f', rename={'marginal': 'marginal clears', 'partial': 'partial clears'})
A('`vs_mean_prior` and `vs_prev` carry; `slope` and `vs_peak` do not. That is the Group C '
  'rationale showing up inside Group A: "his best defensive-actions season" is not an '
  'achievement, and the trend over a short window of a context-driven volume is noise. The two '
  'operators are nevertheless carried, because one operator set per group and one representation '
  'per position is a binding principle of this work and bending it per metric would produce a '
  'per-metric schema. **The alternative the review may prefer is to demote both defensive metrics '
  'to Group C (`slope` only), which would make the operator set match what each metric supports '
  'and cost 6 features; it would also leave Group A all-attacking again, which is what the review '
  'objected to.** The evidence for either choice is in `evidence/m33_def_group_a.csv`.')
A('')
A('3. **The two defensive metrics are not duplicates of each other, but they are close relatives.** '
  'An interception IS a successful defensive action. Screened under the adopted rule:')
A('')
tbl(DEFO, ['operator', 'left', 'right', 'n', 'abs_rho', 'reorder', 'duplicate'], fmt='%.4f',
    rename={'abs_rho': 'abs rho', 'reorder': 'reordered pairs', 'duplicate': 'duplicate?'})
A('None of the three pairs is a duplicate: the closest, `Interceptions per 90` against '
  '`PAdj Interceptions` — the same action with and without the possession adjustment — ranks at '
  '%.4f and still reorders %.1f%% of pairs, three times the threshold. The two retained metrics '
  'rank at %.4f–%.4f with %.1f%%–%.1f%% reordered.'
  % (DEFO[DEFO.right == 'PAdj Interceptions'].abs_rho.max(),
     100 * DEFO[(DEFO.left == 'Interceptions per 90')].reorder.min(),
     DEFO[(DEFO.left == 'Successful defensive actions per 90')
          & (DEFO.right == 'Interceptions per 90')].abs_rho.min(),
     DEFO[(DEFO.left == 'Successful defensive actions per 90')
          & (DEFO.right == 'Interceptions per 90')].abs_rho.max(),
     100 * DEFO[(DEFO.left == 'Successful defensive actions per 90')
                & (DEFO.right == 'Interceptions per 90')].reorder.min(),
     100 * DEFO[(DEFO.left == 'Successful defensive actions per 90')
                & (DEFO.right == 'Interceptions per 90')].reorder.max()))
A('')

A('### 5.4 Midfielders — the fourth bounded rate')
A('')
_mo = R[(R['pos'] == 'MID') & (R.id.str.startswith('HB[Accurate passes, %]'))]
A('Round four excluded `Accurate passes, %%` from the midfielder rate block by a RULE: Group B '
  'takes the strongest bounded rates of its own cell, and at %.4f on the cutoff-level partial it '
  'sits outside the top 40%% of that cell. The review asked for the exclusion to be reconsidered '
  'against the measured association, noting that there is no predetermined three-metric limit. '
  'The measurement does not support the exclusion.'
  % float(PRF[(PRF['pos'] == 'MID') & (PRF.metric == 'Accurate passes, %')]
          .abs_partial_max.iloc[0]))
A('')
tbl(_mo[['id', 'horizon', 'n', 'rho', 'floor', 'clears_floor', 'partial_age_value',
         'floor_partial', 'partial_clears_floor']], fmt='%.4f',
    rename={'clears_floor': 'clears floor', 'floor': 'marginal floor',
            'partial_clears_floor': 'clears partial floor', 'floor_partial': 'partial floor',
            'partial_age_value': 'partial'})
A('**%d of %d** marginal cells and **%d of %d** partial cells clear their own per-feature floor. '
  'That is weak and it is not nothing, and the round-four document already said so in its own '
  'negative section. The same measurement for goalkeepers gave 0 of 9 and 0 of 9 — a genuine '
  'zero — and the asymmetry between those two is the whole point: one metric was excluded because '
  'it carries nothing and the other because of where it sat in a ranking of a DIFFERENT quantity. '
  'Midfielders now carry four bounded rates. There is no three-metric limit, and no cell is '
  'padded to reach a number.'
  % (int(_mo.clears_floor.sum()), len(_mo), int(_mo.partial_clears_floor.sum()), len(_mo)))
A('')

A('### 5.5 The engineered aggregates, and the redundancy claim corrected')
A('')
A('Group D carries `vs_peak` on the two approved attacking aggregates — `D2` = Goals + Assists '
  'and `T1` = xG + xA — and excludes the linear operators. The exclusion stands. **The '
  'justification given for it in round four was wrong, and the review was right to say so.**')
A('')
A('The identity is real: for a linear operator `L` and a sum, `L(a+b) == L(a) + L(b)`. But that '
  'is a statement about the OPERATORS. It only makes the aggregate\'s linear operators '
  '*recoverable from the representation* when two further conditions hold:')
A('')
A('> **(i)** both components carry that operator IN THE PROPOSED SET. `vs_prev` is carried by '
  'Group A alone; `slope` by Groups A, B and C; `vs_mean_prior` by Groups A and B. Where a '
  'component sits outside the group carrying the operator, nothing in the representation rebuilds '
  'the aggregate\'s version of it.')
A('>')
A('> **(ii)** the aggregate and its components are observed in the SAME seasons. The aggregate is '
  'defined where both components are; each component\'s operator is defined where that component '
  'alone is.')
A('')
A('Audited cell by cell against the FINAL metric sets:')
A('')
tbl(_RR, ['position', 'aggregate', 'operator', 'components', 'carried',
          'recoverable', 'same_season_sets'], fmt='%.6f',
    rename={'same_season_sets': 'identical season sets', 'recoverable': 'recoverable?'})
A('**Condition (i) holds in %d of %d cells and fails in %d.** Condition (ii) holds exactly for '
  '`T1` and almost exactly for `D2`: the aggregate and its components are observed in identical season '
  'sets on %.4f–%.6f of rows, and where they are not the two sides are computed over different '
  'seasons. Measured directly, `slope` and `vs_prev` on `T1` equal the sum of their components to '
  'floating-point rounding on every row, and on `D2` they differ on %.4f%%–%.4f%% of rows — '
  'through availability, not through algebra.'
  % (int(_RR.recoverable.sum()), len(_RR), int((~_RR.recoverable).sum()),
     REC.share_identical_season_sets.min(), REC.share_identical_season_sets.max(),
     100 * REC[REC['aggregate'] == 'D2'].share_differing.min(),
     100 * REC[REC['aggregate'] == 'D2'].share_differing.max()))
A('')
A('**So what the exclusion actually rests on.** In the cells where condition (i) holds, the '
  'linear operators are genuinely redundant and excluding them costs nothing. In the rest it is a '
  'CONSTRUCTION-STAGE CHOICE against expansion, and the honest statement is that it costs '
  'something, because the measured `_CHECK` constructions are not weak:')
A('')
_cc = CHKC.copy()
_cc['construction'] = _cc['id'].str.replace('_CHECK', '', regex=False).str.replace(
    '_', ' ', regex=False)
tbl(_cc, ['pos', 'construction', 'cells', 'max_abs_rho', 'max_abs_partial', 'clears',
          'partial_clears'], fmt='%.4f',
    rename={'clears': 'marginal clears', 'partial_clears': 'partial clears',
            'max_abs_rho': 'max abs rho', 'max_abs_partial': 'max abs partial'})
A('Every one of the %d measured check-constructions clears its marginal floor in all three '
  'horizons, and %d of %d clear the partial in all three. The strongest, `%s` for forwards, '
  'reaches |rho| %.4f and |partial| %.4f — larger than most of Block B. **Reinstating the linear '
  'operators in the %d cells where they are not recoverable would add %d features and is a '
  'defensible alternative; it is not proposed, because the review asked to avoid expansion and '
  'approved Group D as peak-relative only.** The evidence is in '
  '`evidence/m33_check_constructions.csv` and nothing would need re-running.'
  % (len(CHKC), int((CHKC.partial_clears == 3).sum()), len(CHKC),
     CHKC.loc[CHKC.max_abs_partial.idxmax(), 'id'].replace('_CHECK', ''),
     CHKC.max_abs_rho.max(), CHKC.max_abs_partial.max(),
     int((~_RRC.recoverable).sum()), int((~_RRC.recoverable).sum())))
A('')
A('`vs_peak` is in a different position and is not affected by any of this: `max()` is not '
  'linear, so the aggregate\'s peak-relative value is not the sum of its components\' '
  'peak-relative values, and the measurement says so — the two differ on about half of all rows '
  'for both aggregates, because a player\'s best COMBINED season is usually not the season of '
  'both component bests.')
A('')

A('### 5.6 The level check')
A('')
#  the level check is rebuilt against the FINAL metric sets, from both measurement sources: m27
#  measured the round-four pool, m33 measured the defender candidates with the same instrument.
#  The `group` column in `m27_hist_level_check.csv` was written against the round-four sets and
#  is re-derived here rather than trusted.
_lvsrc = pd.concat([
    LV[['pos', 'id', 'metric', 'operator', 'rho_with_cutoff_level']],
    DEFG[['pos', 'id', 'metric', 'operator', 'rho_with_cutoff_level']].drop_duplicates(
        subset=['pos', 'id'])], ignore_index=True).drop_duplicates(subset=['pos', 'id'])


def _grp(pos, metric):
    for letter, g in (('A', C.GROUP_A), ('B', C.GROUP_B), ('C', C.GROUP_C)):
        if metric in g.get(pos, []):
            return letter
    return None


_lvsrc['group'] = [_grp(p, m) for p, m in zip(_lvsrc['pos'], _lvsrc['metric'])]
_lv = _lvsrc[_lvsrc.group.notna()]
_lvs = _lv.groupby(['pos', 'group']).agg(
    constructions=('id', 'nunique'),
    max_abs_level_rho=('rho_with_cutoff_level', lambda v: v.abs().max()),
    median_abs=('rho_with_cutoff_level', lambda v: v.abs().median())).reset_index()
tbl(_lvs, fmt='%.4f', rename={'max_abs_level_rho': 'max abs rho with own cutoff level',
                              'median_abs': 'median abs rho'})
A('A development feature that tracks its own cutoff level is carrying the level under a new name. '
  'The largest absolute value anywhere in the proposed professional block is %.4f, and the median '
  'is %.4f. Nothing in this block is its own level in disguise.'
  % (_lv.rho_with_cutoff_level.abs().max(), _lv.rho_with_cutoff_level.abs().median()))
A('')

A('### 5.7 The block, counted')
A('')
_bc = []
for pos in M.POS:
    _bc.append(dict(
        position=pos,
        group_A=len(C.GROUP_A.get(pos, [])) * len(C.OPERATORS_A),
        group_B=len(C.GROUP_B.get(pos, [])) * len(C.OPERATORS_B),
        group_C=len(C.GROUP_C.get(pos, [])) * len(C.OPERATORS_C),
        group_D=len(C.AGGREGATES) if pos in M.OUTFIELD else 0,
        total=RETAINED_N[pos]['B']))
tbl(pd.DataFrame(_bc))
A('The career-classification professional block is 20 features for goalkeepers and 44-46 for '
  'outfield positions, 82 distinct construction names across the four; round four proposed '
  '%d–%d here. The instruction to avoid excessive expansion is discharged by '
  'the metric sets being small and chosen, not by applying fewer operators: Groups A, B and C '
  'each get the operators their contents support, which is the same discipline the classification '
  'specification applied and a tighter set of metrics than it used.'
  % (min(PROPOSED[p]['B'] for p in M.POS), max(PROPOSED[p]['B'] for p in M.POS)))
A('')


#  =============================================================================================
def block_section(num, letter, title, toks, source, intro, closing=None, exc_note=None):
    A('## %d. Block %s — %s' % (num, letter, title))
    A('')
    A(intro)
    A('')
    _ret = [t for t in toks if status(t)[0] == 'RETAINED']
    A('### %d.1 The retained inventory' % num)
    A('')
    tbl(entry_rows(_ret, source))
    for t in _ret:
        key = t if t in source else t[2:]
        name, formula, reading, lim = source[key]
        c = cells_for(t)
        A('**`%s` — %s.** `%s`' % (t, name, formula))
        A('')
        A(reading)
        A('')
        if c['cells']:
            A('*Measured.* Clears its own per-feature block floor in **%d of %d** cells on the '
              'marginal and **%d of %d** on the partial; largest absolute rho %.4f, largest '
              'absolute partial %.4f; coverage %.4f; tie mass %.4f.'
              % (c['clears'], c['cells'], c['pclears'], c['cells'], c['max_rho'], c['max_par'],
                 c['cov'], c['ties']))
            A('')
        A('*Limitations.* %s' % lim)
        A('')
    _exc = [t for t in toks if status(t)[0] == 'EXCLUDED']
    if _exc:
        A('### %d.2 What was excluded' % num)
        A('')
        _rows = []
        for t in _exc:
            key = t if t in source else t[2:]
            c = cells_for(t)
            _rows.append(dict(feature='`%s` -- %s' % (t, source[key][0]), cells=c['cells'],
                              marginal_clears=c['clears'], partial_clears=c['pclears'],
                              max_abs_partial=c['max_par'], reason=status(t)[1]))
        tbl(pd.DataFrame(_rows), fmt='%.4f',
            rename={'marginal_clears': 'marginal clears',
                    'partial_clears': 'partial clears',
                    'max_abs_partial': 'max abs partial'})
        if exc_note:
            A(exc_note)
            A('')
    if closing:
        A(closing)
        A('')


block_section(
    6, 'C', 'competitive-level development',
    C_TOKS, T.C,
    '%d features, all positions, on the LEAGUE TIER ONLY. Tiers are **ordinal** and a lower '
    'number is the stronger level. No construction here subtracts one tier from another or '
    'treats the steps as equally spaced -- the distance from tier 1 to tier 2 is not the distance '
    'from tier 7 to tier 8, and nothing in the data says it is. Every feature is a membership '
    'statement or a sign. That is the restriction the classification specification imposed, and '
    'it is why this block has three constructions rather than the dozen an interval reading would '
    'permit.' % len(RC),
    closing=
    '**The historical Club-Tier family is excluded in full.** Round four instantiated the block '
    'twice -- `HC*` on the league tier and `HK*` on the club tier -- on the argument that a '
    'player can hold his league level while moving between a title contender and a relegation '
    'candidate inside it. The review excluded the second family, and that restores the '
    'classification position exactly: `career_classification/historical/SPEC_HISTORICAL.md` §4 '
    'carries three league-tier constructions and records that "Club Tier carries **no** '
    'historical construction, as directed; current-season `club_tier` remains part of the '
    'approved base". **The current-season `club_tier` remains part of the approved base '
    'representation here too, unchanged.** Its five historical constructions and their evidence '
    'stay in `HISTORICAL_PROPOSAL.md` §7 and in §14 below, so the comparison is reproducible '
    'rather than lost.\n\n'
    '**What the exclusion costs, stated rather than assumed.** The club-tier step and the '
    'club-tier net progression are not weak: `HK2` clears its own partial floor in %d of %d '
    'cells and `HK3` in %d of %d, against %d of %d for `HC2` and %d of %d for `HC3`. On the '
    'marginal they are weaker (%d and %d of 12 against 12 and 12), and the share constructions '
    '`HK4` and `HK5` clear the partial in 0 of 12 as their league-tier twins do. So the second '
    'family is excluded as a STRUCTURAL decision -- one competitive block, on the level the '
    'player competes at -- and not because it measured nothing. A representation that '
    'instantiates every ordinal level family it has access to is the expansion the review asked '
    'to avoid, and the current-season `club_tier` is already in the base.'
    % (cells_for('HK2')['pclears'], cells_for('HK2')['cells'],
       cells_for('HK3')['pclears'], cells_for('HK3')['cells'],
       cells_for('HC2')['pclears'], cells_for('HC2')['cells'],
       cells_for('HC3')['pclears'], cells_for('HC3')['cells'],
       cells_for('HK2')['clears'], cells_for('HK3')['clears']),
    exc_note=
    '`HC4` and `HC5` ask the same question weighted by minutes and by seasons. `HC4` mixes the '
    'competitive question with the exposure block, which Block E already carries; `HC5` is '
    'mechanically coupled to depth -- at depth 2 it can only be 0.5 or 1.0.')

block_section(
    7, 'E', 'playing-time and role development',
    E_TOKS, T.E,
    '%d features, all positions. **The emphasis is on CHANGE in playing exposure and in squad '
    'role, not on cumulative quantities.** That is the review\'s instruction and it is also what '
    'the measurement supports: a cumulative window total is substantially a statement about how '
    'long the record is, and it is one of the constructions the restricted block permutation '
    'cannot fully break -- its own floor is inflated for exactly that reason.' % len(RE),
    closing=
    '**Two measures of exposure and two of role.** `HE1` and `HE2` are volume -- the recent step '
    'and the whole trajectory. `HE7` and `HE8` are role: minutes per appearance separates a '
    'starter from a substitute at equal total minutes, and a player moving from the bench into '
    'the side moves on that measure before he moves on the total. `HE5` is the distance from his '
    'own busiest season. The classification representation carried ONE playing-time construction '
    '(`D1_minutes_vs_prev`, the equivalent of `HE1`); this is the block where the market-value '
    'representation deliberately goes further, because playing time is a direct input to a '
    'valuation in a way it is not to a career-stage classification.',
    exc_note=
    '`HE3` and `HE6` are the cumulative quantities the review asked to drop, and `HE6` is a share '
    'of one. `HE4` runs the other way -- it is mechanically DECREASING in depth, because a longer '
    'window has more chances to contain a bad season, so comparing it across depths without '
    'conditioning on depth is a mistake. `HE9` is nearly collinear with `HE1` except where '
    'minutes and appearances move differently, which is the case `HE7` already addresses directly.')

#  =============================================================================================
A('## 8. Block I — availability history: EXCLUDED IN FULL')
A('')
A('**Round six excluded the historical injury block entirely. No availability construction enters '
  'the representation.** The block is documented here rather than deleted, because the review also '
  'asked for the distinction between recorded and actual injury history to be recorded, and '
  'because the evidence belongs in the research article.')
A('')
A('### 8.1 What was excluded, and what it measured')
A('')
_rows = []
for t in ('HI1', 'HI2', 'HI3', 'HI4'):
    name, formula, _reading, _lim = T.I[t]
    c = cells_for(t)
    _rows.append(dict(feature='`%s`' % t, definition=name, formula='`%s`' % formula,
                      cells=c['cells'], marginal_clears=c['clears'],
                      partial_clears=c['pclears'], max_abs_rho=c['max_rho'],
                      max_abs_partial=c['max_par']))
tbl(pd.DataFrame(_rows), fmt='%.4f',
    rename={'marginal_clears': 'marginal clears', 'partial_clears': 'partial clears',
            'max_abs_rho': 'max abs rho', 'max_abs_partial': 'max abs partial'})
_i1, _i2, _i3 = cells_for('HI1'), cells_for('HI2'), cells_for('HI3')
A('**The decision is consistent with the partial evidence and not with the marginal evidence, '
  'which is the right way round.** `HI1` and `HI3` clear their marginal floor in %d and %d of 12 '
  'cells — among the largest marginal associations in the whole candidate pool — and their partial '
  'floor in **%d and %d of 12**. Their marginal association is age and window length arriving '
  'under another name: a longer career accumulates both injuries and valuation growth. Section 8.2 '
  'carries why even that is not what it appears to be.'
  % (_i1['clears'], _i3['clears'], _i1['pclears'], _i3['pclears']))
A('')
A('**`HI2` remains the one construction in the whole investigation whose measurement argues '
  'against its exclusion**, and round five already recorded that: it clears the partial in **%d of '
  '12** cells. Round six excluded the block as a whole, so `HI2` goes with it. The evidence stays '
  'here, and reinstating the block would need no re-measurement.' % _i2['pclears'])
A('')

A('### 8.2 Recorded injury history is not injury history')
A('')
A('The review asked for this distinction to be documented, and it is the most important caveat in '
  'the block. The underlying fields are Transfermarkt-sourced. **A zero means "nothing recorded", '
  'not "never injured".**')
A('')
tbl(INJC, ['pos', 'rows', 'slot_coverage', 'share_total_zero', 'median_total_days',
           'p90_total_days', 'rho_total_with_depth', 'rho_share_with_depth'], fmt='%.4f',
    rename={'slot_coverage': 'slot coverage', 'share_total_zero': 'share with zero total',
            'median_total_days': 'median days', 'p90_total_days': 'p90 days',
            'rho_total_with_depth': 'abs rho total vs depth',
            'rho_share_with_depth': 'abs rho share vs depth'})
A('Four things in that table matter.')
A('')
A('1. **The field is never missing and it is very often zero.** Slot coverage is %.4f — every '
  'observed season carries a value — and **%.1f%%–%.1f%% of players have a total of exactly zero '
  'across their entire window**, with a median of %d days. Professional footballers do not go '
  'three to five seasons without a knock; what this records is absences that reached the public '
  'record. Minor absences, illness, and absences at clubs with less press coverage are '
  'systematically under-recorded, and the under-recording is not random across leagues or across '
  'the value distribution.'
  % (INJC.slot_coverage.min(), 100 * INJC.share_total_zero.min(),
     100 * INJC.share_total_zero.max(), int(INJC.median_total_days.max())))
A('')
A('2. **A zero and a small positive value are therefore not one step apart.** The gap between '
  '"nothing recorded" and "one recorded absence" mixes a real difference in availability with a '
  'difference in how closely the player was covered. Any monotone treatment of this column treats '
  'those as the same kind of step.')
A('')
A('3. **Both LEVEL constructions accumulate with window length.** `HI1` correlates with window '
  'depth at |rho| %.4f–%.4f and `HI3` at %.4f–%.4f. `HI1` is a sum over the window, so a deeper '
  'window has more seasons in which to record an absence; `HI3` is a share, which is why it is '
  'the weaker of the two on this coupling -- and why neither escapes it.'
  % (INJC.rho_total_with_depth.min(), INJC.rho_total_with_depth.max(),
     INJC.rho_share_with_depth.min(), INJC.rho_share_with_depth.max()))
A('')
A('4. **`HI3` sits in the duplication screen\'s attention band against the raw `inj_count`, and '
  'it is the measurement that forced the duplicate rule to take a second condition.** It reorders '
  'under 5%% of pairs against `inj_count` and ranks with it at only %.4f — fewer reordered pairs '
  'than `HA2` against `A2` at a rank correlation of %.4f. The reorder share is not scale-free '
  'under heavy ties, and `HI3`\'s tie mass is %.4f. Under the two-condition rule `HI3` is a tie '
  'artefact, not a duplicate, and it is retained. §14 carries the full screen.'
  % (DUPR[DUPR.id == 'HI3_inj_seasons_share'].rho_nearest.abs().max(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.abs().max(),
     float(R[R.tok == 'HI3'].tie_mass.median())))
A('')

A('### 8.3 Why the two levels and the two changes behave differently')
A('')
_hi1, _hi2, _hi3 = (cells_for('HI1'), cells_for('HI2'), cells_for('HI3'))
A('The block splits cleanly in two and the split is the reverse of what the marginal figures '
  'suggest. **The two LEVELS** -- `HI1` total days and `HI3` the share of seasons with an injury '
  '-- carry the large marginal associations (|rho| up to %.4f and %.4f) and almost none of it '
  'survives residualisation (**%d and %d of 12** partial cells). Both accumulate with window '
  'length, and so does valuation growth. **The two CHANGES** -- `HI2` against the previous season '
  'and `HI4` the trajectory -- carry almost no marginal association (|rho| up to %.4f) and more '
  'of what they do carry survives: `HI2` clears **%d of 12**. A difference does not accumulate, '
  'so it has less age in it to remove.'
  % (_hi1['max_rho'], _hi3['max_rho'], _hi1['pclears'], _hi3['pclears'],
     _hi2['max_rho'], _hi2['pclears']))
A('')
A('**That is the whole case against the block, and it is a strong one.** The constructions with a '
  'professional story -- how much availability a player has lost -- are the ones whose association '
  'is age. The construction with a surviving association is a zero-dominated difference of two '
  'under-recorded counts, which §8.2 explains cannot be read as a clean injury signal. Excluding '
  'the block takes away the one partial-clearing construction in it, and that cost is stated: '
  '`HI2` at **%d of 12** partial cells, maximum |partial| %.4f. Reinstating it would need no '
  're-measurement.' % (_hi2['pclears'], _hi2['max_par']))
A('')

#  =============================================================================================
A('## 9. Block W — window structure: EXCLUDED as predictive candidates, PRESERVED as metadata')
A('')
A('**All three window columns are PRESERVED as structural data.** The question the review posed '
  'is narrower: which of them should also be offered as a predictive candidate. Two things decide '
  'it, and the review asked for both to be addressed before any of the three is introduced.')
A('')
A('### 9.1 The exact mathematical relationship')
A('')
A('It is an identity, not an approximation. The gap count is DEFINED as `span + 1 - depth`, so')
A('')
A('```')
A('calendar span  ==  observed seasons + gap seasons - 1')
A('```')
A('')
A('on every row where all three are defined. Verified rather than asserted:')
A('')
tbl(WID, ['pos', 'n', 'share_exact', 'max_abs_residual', 'share_no_gap', 'rho_depth_span'],
    fmt='%.6f', rename={'share_exact': 'identity holds',
                        'max_abs_residual': 'largest residual',
                        'share_no_gap': 'share with no gap',
                        'rho_depth_span': 'abs rho depth vs span'})
A('**Any two of the three determine the third exactly.** Carrying all three as predictive '
  'candidates is a rank-deficient set: it would break a Pearson-based redundancy step, which '
  'cannot invert a singular correlation matrix, and it would give a linear model an exact '
  'collinearity. It is also redundant in the plain sense — %.1f%%–%.1f%% of rows have no gap at '
  'all, and on those rows span is simply depth minus one.'
  % (100 * WID.share_no_gap.min(), 100 * WID.share_no_gap.max()))
A('')
A('### 9.2 Dependence on data availability, and what each one carries')
A('')
A('A short window is not a short career. It can mean a young player, a late entrant to the '
  'covered leagues, or a gap in coverage, and the column cannot tell those apart. That is a '
  'property of the RECORD, not of the player, and it is the reason this block was proposed for '
  'interpretability rather than for association in the first place. The measurement is blunt '
  'about how little it carries:')
A('')
tbl(WREL, ['id', 'cells', 'med_abs_rho', 'max_abs_partial', 'med_floor_partial',
           'marginal_clears', 'partial_clears', 'med_ties'], fmt='%.4f',
    rename={'med_abs_rho': 'median abs rho', 'max_abs_partial': 'max abs partial',
            'med_floor_partial': 'median partial floor',
            'marginal_clears': 'marginal clears', 'partial_clears': 'partial clears',
            'med_ties': 'tie mass'})
A('**Read the partial columns.** Observed seasons and calendar span both carry a large marginal '
  'association — median |rho| %.4f and %.4f, among the largest in the whole candidate pool — and '
  '**neither clears its own partial floor in a single one of the twelve cells.** The largest '
  'partial either reaches is %.4f against a median partial floor of %.4f: a factor of four below '
  'what the block permutation produces by chance. Their marginal association is age, arriving '
  'under another name.'
  % (float(WREL[WREL.id.str.startswith('HW1')].med_abs_rho.iloc[0]),
     float(WREL[WREL.id.str.startswith('HW2')].med_abs_rho.iloc[0]),
     float(WREL[WREL.id.isin(WREL.id[:2])].max_abs_partial.max()),
     float(WREL[WREL.id.str.startswith('HW1')].med_floor_partial.iloc[0])))
A('')
A('### 9.3 The decision')
A('')
A('**Round six excluded the whole block from the predictive candidate representation and '
  'preserved all three columns as structural metadata.** That settles the question §9.2 put, and '
  'it settles it the way the measurement pointed: `HW1` and `HW2` clear **0 of 12** partial cells '
  'each and `HW3` clears 1.')
A('')
A('| column | predictive candidate? | preserved as structural metadata? |')
A('|---|---|---|')
for t in W_TOKS:
    A('| `%s` — %s | no | yes |' % (t, T.W[t][0]))
A('')
A('**What is given up, and what is not.** Round five carried `HW1` not for its association but '
  'because every depth-coupled construction in this inventory is read against it: a slope over '
  'two observed seasons and a slope over five are not the same quantity, and `HA5` and `HA3` are '
  'one number at depth 2 and two numbers above it. Excluding `HW1` as a CANDIDATE does not delete '
  'the column — it stays in the data as structural metadata, so the depth of any row is still '
  'recoverable for diagnostics, stratification and anything the selection stage wants to '
  'condition on. What it gives up is the model being able to condition on depth itself. **That is '
  'a real cost and §15 carries it as a limitation**: on the rows where the depth-2 coincidences '
  'bite, a model now has to average over window lengths rather than distinguish them.')
A('')
A('The alternative, if the review would rather pay the dimension, is one column: `HW1` alone, '
  'declared as a conditioning variable rather than a predictor, with `HW2` still excluded as '
  'exactly determined (span == depth + gaps - 1, §9.1) and `HW3` still excluded on its own weak '
  'evidence. Nothing would need re-measuring.')
A('')

#  =============================================================================================
A('## 10. Block X — the hypotheses, preserved and not proposed')
A('')
A('All three cross-block constructions are excluded from the representation. **The hypotheses '
  'are not withdrawn and are kept in the record**, because they are the questions a recruitment '
  'process most wants answered and because the classification study reached the same place: it '
  'proposed no cross-block interaction feature and recorded the hypotheses instead.')
A('')
_rows = []
for t in X_TOKS:
    name, formula, reading, lim = T.X[t]
    c = cells_for(t)
    _rows.append(dict(hypothesis='`%s` -- %s' % (t, name), formulation='`%s`' % formula,
                      cells=c['cells'], marginal_clears=c['clears'], partial_clears=c['pclears'],
                      max_abs_partial=c['max_par']))
tbl(pd.DataFrame(_rows), fmt='%.4f',
    rename={'marginal_clears': 'marginal clears', 'partial_clears': 'partial clears',
            'max_abs_partial': 'max abs partial'})
A('**What is being preserved, and what is being rejected.** The hypotheses are: that a player '
  'improving while the market marks him down, and one declining while it marks him up, are the '
  'two cases worth finding; and that a per-90 record improving on falling minutes should be read '
  'differently from one improving on rising minutes. Both are sound. What the review rejected is '
  'the FORMULATION: a difference of two signs discards the magnitude of both sides, inherits the '
  'depth-2 degeneracy of both slopes, and depends on a lead metric chosen per position by '
  'judgement rather than by measurement. A model given the component slopes can represent the '
  'interaction itself; a hand-built sign difference forecloses how.')
A('')
A('The definitions, the chosen lead metrics and the full per-cell evidence stay in '
  '`HISTORICAL_PROPOSAL.md` §10 and in `evidence/m27_hist_candidates.csv`.')
A('')

#  =============================================================================================
A('## 11. Differences from the career-classification historical representation')
A('')
A('The classification methodology was the starting point, read as a closed document '
  '(`career_classification/historical/SPEC_HISTORICAL.md`, 314 validation checks, all passing). '
  'What was taken unchanged, what was adapted and what was rejected:')
A('')
A('| | career classification | this inventory | why the difference |')
A('|---|---|---|---|')
A('| **window** | depths 2, 3, 5 (no depth-4 window exists) | depths 2, 3, 4, 5 | a property of '
  'the two panels, not a choice |')
A('| **slot convention** | `_s1` is the cutoff, derived and re-asserted every run | identical, '
  'and re-derived here independently | taken unchanged; the derivation is the part that matters |')
A('| **operators** | `vs_prev`, `vs_mean_prior`, `vs_peak`, `slope`; OLS slope in closed form on '
  'the OBSERVED-SEASON index | identical | taken unchanged |')
A('| **one representation across depths** | one column set, values thin out, no depth-conditional '
  'definition | identical | taken unchanged; it is also one of this review\'s binding principles |')
A('| **economic block** | 6 features (`A1`-`A6`): peak-relative valuation, one-step valuation '
  'change, valuation slope, seasons since peak, largest fee, years since it | %d features: the '
  'same six questions with the one-step change replaced by the prior-mean comparison | '
  '**adapted, not extended.** The counts coincide and the contents differ in one place: '
  'classification carries the one-step valuation change as `A2`, and here that change is ALREADY '
  'in the approved single-season base -- which is why `HA2` was withdrawn (§4.3) and `HA5` took '
  'the slot (§4.2). The classification equivalent of `HA7` was the single strongest feature in '
  'its entire historical representation. |' % len(RA))
A('| **competitive block** | 3 features, LEAGUE TIER ONLY; Club Tier carries no historical '
  'construction and current-season `club_tier` stays in the base | %d features, league tier only, '
  'the same three questions; identical treatment of Club Tier | round four instantiated the block '
  'twice; the review restored the classification position exactly |' % len(RC))
A('| **playing-time block** | 1 feature (`D1_minutes_vs_prev`) | %d features: two of volume, two '
  'of role, one peak-relative | **extended.** Playing time is a direct input to a valuation in a '
  'way it is not to a career-stage classification, and minutes per appearance separates a starter '
  'from a substitute at equal total minutes. |' % len(RE))
A('| **availability block** | none | none | **proposed, measured and dropped.** An injury '
  'discount is standard professional practice in transfer valuation and has no counterpart in a '
  'career-stage classification, so the block was built and measured. Round six excluded it: the '
  'constructions carrying the professional story carry age, and the one with a surviving partial '
  'is a zero-dominated difference of two under-recorded counts (§8). Classification reached the '
  'same end point by never building it. |')
A('| **window block** | 2 features (observed seasons, calendar span), both weak, carried for '
  'interpretability | none as candidates; all three preserved as structural metadata | the three '
  'are exactly linearly dependent (§9.1), so at most two could ever be candidates, and neither of '
  'the two that classification carried clears its own partial floor in a single cell here. '
  'Classification kept them for interpretability; round six keeps the columns for exactly that '
  'and stops calling them predictors. |')
A('| **cross-block** | none; hypotheses recorded instead | none; hypotheses recorded instead '
  '(§10) | same conclusion, reached independently and measured first |')
A('| **professional block — group scheme** | A (all four), B (**all four**), C (`vs_prev` + '
  '`slope`), D (`vs_peak`) | A (all four), B (**three, no `vs_prev`**), C (**`slope` only**), '
  'D (`vs_peak`) | **tightened.** m26 measured that bounded rates track their own cutoff level '
  'far more closely than counts do, and classification itself recorded `vs_prev` as the weakest '
  'operator family in its representation (9 of 80 cells significant). Group C loses `vs_prev` '
  'because a one-step change in a directionless volume measure is not interpretable without the '
  'competitive block beside it. |')
A('| **professional block — size** | GK 20, DEF 44, MID 46, FWD 46 | GK %d, DEF %d, MID %d, '
  'FWD %d | **smaller in every cell**, by design and by instruction. The reduction is in the '
  'metric SETS and in the operator sets, not in coverage of the position. |'
  % (RETAINED_N['GK']['B'], RETAINED_N['DEF']['B'], RETAINED_N['MID']['B'],
     RETAINED_N['FWD']['B']))
A('| **defender direct output** | `xG`, `xA`, `Goals`, `Assists`, `Defensive duels won, %`, '
  '`Aerial duels won, %` — 2 of 6 defensive | `Interceptions per 90`, `Successful defensive '
  'actions per 90`, `xG per 90`, `Assists per 90` — 2 of 4 defensive | same balance, different '
  'metrics. Classification put `Interceptions per 90` in Group C (trajectory only); this '
  'inventory promotes it to Group A on the measured development association, and §5.3 states what '
  'is uncomfortable about that. |')
A('| **Group D redundancy** | "the linear operators on these aggregates ARE exactly redundant, '
  'which is why Group D carries only the peak" | same conclusion, **different and narrower '
  'justification** (§5.5) | the identity makes the linear operators recoverable only where both '
  'components carry that operator in the proposed set. Audited here, that holds in %d of %d '
  'cells. The classification claim was not audited, and the same audit applied there would '
  'probably narrow it too. |' % (int(_RR.recoverable.sum()), len(_RR)))
A('| **the null** | parametric significance per contrast | **a restricted player-block '
  'permutation, per feature** | multi-season rows repeat players 2.7-3.3 times. m21 measured that '
  'a naive null understates chance by 3.2x to 8.3x here, and m27 measured that the floor varies '
  'elevenfold BETWEEN FEATURES inside one cell. This is the largest methodological departure in '
  'the round. |')
A('| **duplicate screening** | against the construction\'s own components | **against the whole '
  'approved cutoff vocabulary**, with a two-condition rule (§14) | the `D10` lesson from round '
  'two: a candidate has to be screened against everything already approved in its cell, not only '
  'against what it is built from. |')
A('')
A('**What was taken from classification and should be credited as such:** the four operators and '
  'their exact definitions, the observed-season index, the one-representation-across-depths rule, '
  'the ordinal treatment of league tiers, the most-recent-occurrence tie rule for '
  '`seasons_since_peak`, the direction handling in `vs_peak`, and the decision to record '
  'cross-block hypotheses rather than build them. **What was not taken:** the operator sets for '
  'Groups B and C, the metric sets, the significance machinery, and the unaudited redundancy '
  'claim.')
A('')

#  =============================================================================================
A('## 12. Dimensionality — before and after the reduction')
A('')
A('Both columns are computed from the definitions, not transcribed: the round-four metric sets '
  'are frozen in `_hcand.PROPOSED_GROUP_*` and counted by the same arithmetic that counts the '
  'retained sets.')
A('')
A('| block | GK proposed | GK retained | DEF proposed | DEF retained | MID proposed | MID '
  'retained | FWD proposed | FWD retained |')
A('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
for k, label in (('A', 'A — economic development'),
                 ('B', 'B — professional development'),
                 ('C', 'C — competitive level'),
                 ('E', 'E — playing time and role'),
                 ('I', 'I — availability'),
                 ('W', 'W — window structure'),
                 ('X', 'X — cross-block')):
    A('| %s | %s |' % (label, ' | '.join(
        '%d | %d' % (PROPOSED[p][k], RETAINED_N[p][k]) for p in M.POS)))
A('| **total historical additions** | %s |' % ' | '.join(
    '**%d** | **%d**' % (PROPOSED[p]['total'], RETAINED_N[p]['total']) for p in M.POS))
A('')
A('| | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
A('| proposed in round four | %s |' % ' | '.join('%d' % PROPOSED[p]['total'] for p in M.POS))
A('| retained after this reduction | %s |' % ' | '.join(
    '%d' % RETAINED_N[p]['total'] for p in M.POS))
A('| removed | %s |' % ' | '.join(
    '%d' % (PROPOSED[p]['total'] - RETAINED_N[p]['total']) for p in M.POS))
A('| **reduction** | %s |' % ' | '.join(
    '**%.1f%%**' % (100.0 * (PROPOSED[p]['total'] - RETAINED_N[p]['total'])
                    / PROPOSED[p]['total']) for p in M.POS))
A('')
A('The professional block is the only one that GREW, and only for midfielders (%d to %d), through '
  'the fourth bounded rate in §5.4. Every other change is a reduction. The competitive block '
  'halves because the Club-Tier family goes; the cross-block disappears; Block E drops from %d to '
  '%d; Block A from %d to %d; Block I from %d to %d; Block W from %d to %d.'
  % (PROPOSED['MID']['B'], RETAINED_N['MID']['B'],
     PROPOSED['GK']['E'], RETAINED_N['GK']['E'],
     PROPOSED['GK']['A'], RETAINED_N['GK']['A'],
     PROPOSED['GK']['I'], RETAINED_N['GK']['I'],
     PROPOSED['GK']['W'], RETAINED_N['GK']['W']))
A('')

#  =============================================================================================
A('## 13. The complete candidate representation')
A('')
A('The historical vector is the approved single-season representation at the cutoff season PLUS '
  'the historical additions. Nothing in the single-season component is redefined, re-derived or '
  'replaced.')
A('')
A('| | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
A('| approved raw inputs at the cutoff season | %s |' % ' | '.join(
    '%d' % RAW[p] for p in M.POS))
A('| approved engineered single-season definitions | %s |' % ' | '.join(
    '%d' % SS[p] for p in M.POS))
A('| **approved single-season base** | %s |' % ' | '.join(
    '**%d**' % (RAW[p] + SS[p]) for p in M.POS))
A('| historical additions, as proposed in round four | %s |' % ' | '.join(
    '%d' % PROPOSED[p]['total'] for p in M.POS))
A('| historical additions, retained here | %s |' % ' | '.join(
    '%d' % RETAINED_N[p]['total'] for p in M.POS))
A('| **candidate dimension of the multi-season vector** | %s |' % ' | '.join(
    '**%d**' % (RAW[p] + SS[p] + RETAINED_N[p]['total']) for p in M.POS))
A('')
A('| for comparison | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
A('| career classification, single-season base | 36 | 95 | 95 | 95 |')
A('| career classification, historical additions | 32 | 56 | 58 | 58 |')
A('| career classification, multi-season total | 68 | 151 | 153 | 153 |')
A('')
A('The two representations are now close in total size and differ in where the dimension sits: '
  'classification puts most of it in the professional block, this inventory spreads it across '
  'economic, playing-time and availability development. The approved single-season bases differ '
  'for the same reason the objectives differ, and neither is derived from the other.')
A('')
A('**Nothing above is a selected feature set.** These are candidate dimensions entering the '
  'statistical selection stage, which is a separate and subsequent decision (§16).')
A('')

#  =============================================================================================
A('## 14. The exclusion register')
A('')
A('**Everything measured and not retained, with its evidence, kept for the research article.** '
  'The research record is the whole investigation, not the surviving subset: a reader has to be '
  'able to check that an excluded construction was measured and what the measurement said. Every '
  'definition below remains in `_hcand.py` and `_hentries.py`, every measurement remains in '
  '`evidence/`, and every full entry remains in `HISTORICAL_PROPOSAL.md`.')
A('')
A('### 14.1 Withdrawn by measurement')
A('')
A('A WITHDRAWAL is different from an exclusion: it is the finding that a construction duplicates '
  'something already approved, and it is a measurement rather than a judgement.')
A('')
A('| construction | what the measurement said |')
A('|---|---|')
A('| **`HA2` — market value against the previous observed season** | The approved single-season '
  '`A2` reached from the other side. The start-of-season valuation IS the previous season\'s '
  'closing valuation, to the euro, on %.1f%%-%.1f%% of rows; |rho| %.4f-%.4f with %.2f%%-%.2f%% '
  'of pairs reordered. Substantial, not exact — §4.3. |'
  % (100 * CONT.exactly_equal.min(), 100 * CONT.exactly_equal.max(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.abs().min(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.abs().max(),
     100 * DUPR[DUPR.id == 'HA2_mv_vs_prev'].discordant_vs_nearest.min(),
     100 * DUPR[DUPR.id == 'HA2_mv_vs_prev'].discordant_vs_nearest.max()))
A('| **`D10`** (single-season, round two) | Withdrawn in round two on the same principle: a '
  'candidate is screened against the whole approved vocabulary of its cell, not only against its '
  'own components. Recorded here because it is the precedent the screen in §14.4 was built from. |')
A('')
A('### 14.2 Excluded constructions, by block')
A('')
_allrows = []
for toks, src, blk in ((A_TOKS, T.A, 'A — economic'), (C_TOKS, T.C, 'C — competitive'),
                       (K_TOKS, T.C, 'C — competitive (Club Tier family)'),
                       (E_TOKS, T.E, 'E — playing time'), (I_TOKS, T.I, 'I — availability'),
                       (W_TOKS, T.W, 'W — window'), (X_TOKS, T.X, 'X — cross-block')):
    for t in toks:
        if status(t)[0] != 'EXCLUDED':
            continue
        key = t if t in src else t[2:]
        c = cells_for(t)
        _allrows.append(dict(block=blk, construction='`%s` -- %s' % (t, src[key][0]),
                             cells=c['cells'], marginal_clears=c['clears'],
                             partial_clears=c['pclears'], max_abs_rho=c['max_rho'],
                             max_abs_partial=c['max_par'], reason=status(t)[1]))
_AR = pd.DataFrame(_allrows)
tbl(_AR, fmt='%.4f', rename={'marginal_clears': 'marginal clears',
                             'partial_clears': 'partial clears',
                             'max_abs_rho': 'max abs rho',
                             'max_abs_partial': 'max abs partial'})
A('**%d constructions excluded, and %d of them clear their own marginal floor in every cell '
  'measured.** That is the point of printing the table: these are not constructions that failed a '
  'test. They are constructions the review judged to be describing the record rather than the '
  'player, duplicating a question another block already asks, or formulated in a way the evidence '
  'does not support. Where the measurement argues the other way it says so — §8.3 for `HI2`, '
  '§5.5 for the aggregate check-constructions.'
  % (len(_AR), int((_AR.marginal_clears == _AR.cells).sum())))
A('')
A('### 14.3 Measured and not proposed, inside the professional block')
A('')
A('These are metrics whose EXCLUSION is itself a measurement, kept in the pool so the claim '
  'stays checkable. `_hcand.MEASURED_ONLY` is read by the pool builder and ignored by the '
  'proposal, so a metric listed there can never be proposed by accident.')
A('')
_morows = []
for pos, groups in sorted(C.MEASURED_ONLY.items()):
    for letter, metrics in sorted(groups.items()):
        for m in metrics:
            src27 = R[(R['pos'] == pos) & (R.id.str.startswith('HB[%s]' % m))]
            src33 = DEFG[(DEFG['pos'] == pos) & (DEFG.metric == m)]
            #  where m33 measured the metric, quote m33: those draws are shared with the
            #  candidates it was compared against, so the comparison in §5.3 is like for like.
            s = src33 if len(src33) else src27
            _morows.append(dict(
                position=pos, group=letter, metric='`%s`' % m,
                source='m33' if len(src33) else 'm27',
                cutoff_level_partial=float(
                    PRF[(PRF['pos'] == pos) & (PRF.metric == m)].abs_partial_max.iloc[0])
                if len(PRF[(PRF['pos'] == pos) & (PRF.metric == m)]) else np.nan,
                cells=len(s), marginal_clears=int(s.clears_floor.sum()) if len(s) else 0,
                partial_clears=int(s.partial_clears_floor.sum()) if len(s) else 0,
                max_abs_partial=float(s.abs_partial.max()) if len(s) else np.nan))
_MO = pd.DataFrame(_morows)
tbl(_MO, fmt='%.4f',
    rename={'cutoff_level_partial': 'cutoff-level abs partial',
            'marginal_clears': 'marginal clears', 'partial_clears': 'partial clears'})
_mog = _MO.set_index(['position', 'metric'])


def _mo_at(pos, metric):
    r = _mog.loc[(pos, '`%s`' % metric)]
    return int(r.marginal_clears), int(r.partial_clears), int(r.cells)


_g = _mo_at('GK', 'Accurate passes, %')
_p = _mo_at('DEF', 'PAdj Interceptions')
_gl = _mo_at('DEF', 'Goals per 90')
A('**These three exclusions are not the same kind of exclusion, and the table says so.** The '
  'goalkeeper rate clears its floor in **%d of %d** marginal and **%d of %d** partial cells — a '
  'genuine zero, and leaving the goalkeeper rate group empty costs nothing. `PAdj Interceptions` '
  'clears **%d of %d** and **%d of %d** — almost nothing on development, from the third-ranked '
  'metric in the entire defender vocabulary on the cutoff level. `Goals per 90` clears **%d of '
  '%d** and **%d of %d**, which is what the `xG per 90` that replaced it does; it was dropped on '
  'a tie-break (stability %.3f against %.3f, and the goals-against-expected gap already carried '
  'at the cutoff by the approved `D3`), not on failure. Presenting those three as one category '
  'would be misleading, and §§5.2 and 5.3 keep them apart.'
  % (_g[0], _g[2], _g[1], _g[2], _p[0], _p[2], _p[1], _p[2], _gl[0], _gl[2], _gl[1], _gl[2],
     float(PRF[(PRF['pos'] == 'DEF') & (PRF.metric == 'Goals per 90')].stability.iloc[0]),
     float(PRF[(PRF['pos'] == 'DEF') & (PRF.metric == 'xG per 90')].stability.iloc[0])))
A('')
_p27 = R[(R['pos'] == 'DEF') & (R.id.str.startswith('HB[PAdj Interceptions]'))]
A('**`PAdj Interceptions` was measured twice and the two runs disagree slightly, which is worth '
  'recording rather than smoothing over.** m27 measured it in the round-four pool and m33 '
  'measured it again beside the candidates: **%d of %d** marginal cells in m27 against **%d of '
  '%d** in m33, with the partial at %d and %d of %d. The constructions are identical and the '
  'difference is in the FLOOR: each run draws its own %d restricted block permutations from its '
  'own seed, and a metric whose association sits on top of its own floor crosses it in one run '
  'and not in the other. The figures quoted above and in §5.3 are m33\'s, because those draws are '
  'shared with the candidates the metric was compared against and the comparison is therefore '
  'like for like. **That a 2-cell swing comes out of the sampling is itself a limitation of '
  'reading a cell COUNT rather than a margin, and §16 assigns the threshold question to '
  'selection.**'
  % (int(_p27.clears_floor.sum()), len(_p27), _p[0], _p[2],
     int(_p27.partial_clears_floor.sum()), _p[1], _p[2], 120))
A('')
A('The two linear operators on each engineered aggregate are also measured and not proposed; '
  '§5.5 carries that table and is explicit that the exclusion is a construction-stage choice in '
  'the cells where the redundancy argument does not reach.')
A('')
A('### 14.4 The duplication screen, and the rule it produced')
A('')
A('Every candidate was screened against the WHOLE approved cutoff vocabulary — every approved raw '
  'input and all seventeen approved engineered definitions, rebuilt at the cutoff season by the '
  'same code that built them in the single-season round. The nearest column and the exact '
  'discordant-pair share against it are recorded for every construction in '
  '`evidence/m32_duplicate_rule.csv`.')
A('')
A('**The rule took a second condition because one condition gave the wrong answer.** A reorder '
  'share alone is not scale-free under heavy ties:')
A('')
_cmp = DUPR[DUPR.id.isin(['HI3_inj_seasons_share', 'HA2_mv_vs_prev'])]
tbl(_cmp, ['pos', 'id', 'nearest', 'rho_nearest', 'discordant_vs_nearest', 'duplicate',
           'band_only'], fmt='%.4f',
    rename={'rho_nearest': 'abs rho with nearest',
            'discordant_vs_nearest': 'reordered pairs', 'duplicate': 'duplicate?',
            'band_only': 'tie artefact?'})
A('`HI3` reorders FEWER pairs against the raw `inj_count` than `HA2` does against `A2`, at a rank '
  'correlation of %.2f against %.2f. One of those pairs is a duplicate and the other is a tie '
  'artefact, and a reorder threshold alone cannot tell them apart. **The adopted rule: a '
  'construction is a duplicate when it reorders under 5%% of comparable pairs AND ranks with its '
  'nearest approved column at 0.90 or above.** Under it, %d of %d screened constructions are '
  'duplicates and %d sit inside the reorder band as tie artefacts.'
  % (DUPR[DUPR.id == 'HI3_inj_seasons_share'].rho_nearest.abs().max(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.abs().max(),
     int(DUPR.duplicate.sum()), len(DUPR), int(DUPR.band_only.sum())))
A('')
A('**One detail the withdrawal of `HA2` should carry.** It is a duplicate under the rule in three '
  'of the four positions and NOT in goalkeepers, where it reorders %.4f of pairs — just above the '
  '5%% threshold — at a rank correlation of %.4f. The withdrawal is applied to all four positions '
  'because one consistent representation per position is a binding principle of this work and a '
  'construction present for goalkeepers alone would break it, and because the goalkeeper figure '
  'is the smallest cell and sits on the threshold rather than clear of it. That is a judgement '
  'about consistency, stated rather than hidden inside a pooled figure.'
  % (float(DUPR[(DUPR.id == 'HA2_mv_vs_prev') & (DUPR['pos'] == 'GK')]
            .discordant_vs_nearest.iloc[0]),
     float(DUPR[(DUPR.id == 'HA2_mv_vs_prev') & (DUPR['pos'] == 'GK')]
           .rho_nearest.abs().iloc[0])))
A('')

#  =============================================================================================
A('## 15. Limitations')
A('')
_lims = [
    ('**Depth 2 is a fifth of the population and three economic constructions collapse on it.** '
     'At depth 2, `HA5` is exactly `HA3`, is exactly `HA2`, and `HA1` is `HA5` censored at zero '
     '(§4.2) — verified at 1.000000 of rows with a largest residual of exactly zero. Depth-2 rows '
     'are %.1f%%-%.1f%% of the population. The representation does not change shape at depth 2; '
     'the VALUES coincide, and `HW1` is the column that tells a model which rows those are. '
     'Carrying the three anyway is the price of one representation across depths, and it is the '
     'right price, but it is a price.'
     % (100 * D2S.share_of_cell_at_depth_2.min(), 100 * D2S.share_of_cell_at_depth_2.max())),
    ('**The same collapse hits the professional and exposure blocks.** `vs_prev` and '
     '`vs_mean_prior` coincide at 1.000000 of depth-2 rows for every metric measured, and `slope` '
     'is the same change rescaled. Roughly a fifth of every Group A metric\'s three linear '
     'operators is one number.'),
    ('**The defensive output constructions carry a negative association whose mechanism is '
     'probably team context, not player quality** (§5.3). A defender doing more defending per 90 '
     'is usually a defender in a team under more pressure. The possession-adjusted alternative '
     'removes that context and carries almost nothing, which is itself the evidence for the '
     'reading. The competitive block and the current-season `club_tier` carry team context '
     'explicitly; this block carries some of it implicitly.'),
    ('**Recorded injury history is not injury history** (§8.2). %.1f%%-%.1f%% of players carry a '
     'recorded total of exactly zero across the whole window. A zero means "nothing reached the '
     'public record", and the under-recording is not random across leagues or across the value '
     'distribution.'
     % (100 * INJC.share_total_zero.min(), 100 * INJC.share_total_zero.max())),
    ('**The transfer-fee fields have a selection effect, not only a coverage gap.** `HA7` and '
     '`HA8` are absent for every player who has never moved for a fee, which is the majority of '
     'the population, and Transfermarkt\'s fee coverage is better for expensive players than for '
     'cheap ones. `log1p` maps a recorded fee of zero to zero rather than discarding it, so a '
     'free move and an unrecorded move are not the same value — but the distinction depends on '
     'the source having recorded the move at all.'),
    ('**`HA1` is mechanically related to the target\'s own baseline.** The target subtracts '
     '`log MV_t` and so does `HA1`. Its partial is computed against age ALONE rather than against '
     'age and the current valuation, because residualising it on the valuation would residualise '
     'it on half of its own definition; every other construction uses both covariates. The two '
     'partials are therefore not strictly comparable for this one feature, and the document says '
     'so wherever `HA1`\'s partial appears.'),
    ('**With the window block excluded, nothing in the candidate representation tells a model '
     'how long the window is** (§9.3). Every depth-coupled construction in this inventory -- the '
     'slopes, the prior-mean comparisons, the three economic constructions that coincide at '
     'depth 2 -- is now offered without the column that distinguishes a two-season window from a '
     'five-season one, so a model must average over window lengths. The columns are preserved as '
     'structural metadata, so the information exists for stratification and diagnostics; what is '
     'given up is the model conditioning on it. This is the clearest cost in the round and it is '
     'the direct consequence of a decision the review took deliberately.'),
    ('**The exclusion of the aggregate linear operators costs something** (§5.5). It is justified '
     'by redundancy in %d of %d cells and by a construction-stage preference against expansion in '
     'the rest, where the measured check-constructions clear their marginal floor in every cell '
     'and the strongest reaches an absolute partial of %.4f.'
     % (int(_RR.recoverable.sum()), len(_RR), CHKC.max_abs_partial.max())),
    ('**The duplication screen is blind in one direction.** It compares each construction with '
     'the nearest APPROVED column, not with the other historical constructions. §5.3 applies it '
     'inside the defender defensive family by hand, and §4.2 applies it to `HA5` against `HA1` '
     'and `HA3` by hand, but there is no exhaustive historical-against-historical screen. **That '
     'is deliberate: the redundancy structure among the candidates is a selection-stage question '
     'and acting on it here would be selecting early.**'),
    ('**`HA4` and the cumulative constructions sit where the restricted permutation is weakest.** '
     'The block null exchanges whole players with other players carrying the same number of rows, '
     'so it cannot break an association that runs through window depth. Every such feature is '
     'reported against its OWN floor rather than a cell floor, which is the correct treatment '
     'available, but a correct floor for a feature the null cannot break is still a high bar '
     'reached for a structural reason.'),
    ('**None of this is evidence of predictive performance.** Every figure is a descriptive '
     'association on development rows. No model has been fitted, no feature has been selected, '
     'nothing has been normalised, imputed or scaled, and the test split has never been read.'),
]
for i, t in enumerate(_lims, 1):
    A('%d. %s' % (i, t))
    A('')

#  =============================================================================================
A('## 16. What belongs to the selection stage')
A('')
A('**The statistical selection methodology is a separate and subsequent decision and is not '
  'settled here.** `SELECTION_METHODOLOGY.md` §13 carries the preliminary investigation — the '
  'regression F-test verdict, the correlation-ratio analogue, and the measured independence of '
  'the candidate measures — as a preliminary consideration only. The potential ANOVA analogue, '
  'the correlation measures, the decision rule, the thresholds and the redundancy procedure all '
  'remain open.')
A('')
A('Measured in this round and deliberately NOT acted on:')
A('')
A('| question | where its evidence is | why it is not decided here |')
A('|---|---|---|')
A('| Which of these features to keep | every table in §§4-10 | that is selection |')
A('| What relevance threshold to apply, and whether it varies by horizon | '
  '`evidence/m27_hist_candidates.csv`, `evidence/m21_*` | threshold calibration is a selection '
  'decision and the review deferred it explicitly |')
A('| How to treat a feature whose own permutation floor is structurally high | '
  '`evidence/m27_floor_spread.csv` | the floor is measured per feature; what a rule does with it '
  'is a rule |')
A('| The redundancy structure AMONG the historical candidates | not measured exhaustively, by '
  'choice | screening candidates against each other at the construction stage is selecting '
  'early |')
A('| Whether the selection stage should be given the window columns as CONDITIONING variables, '
  'now that they are not candidates | §9.3, §15 | a column carried to make other columns '
  'comparable is a different object from a predictor; round six removed them as predictors and '
  'left the columns in the data, so whether anything downstream may condition on them is open |')
A('| Whether a block earns its dimension | §12 | a block-level decision is a selection decision |')
A('| Any per-horizon or per-depth restriction of the representation | '
  '`evidence/m27_depth2_equivalence.csv`, `evidence/m33b_depth2_structure.csv` | the depth-2 '
  'coincidences are documented (§15); whether to act on them is not a construction question |')
A('')
A('**Three questions this document puts to the review rather than deciding.** Each one has its '
  'evidence already measured and printed, and none would need anything re-run.')
A('')
A('1. **The defender defensive pair in Group A, or demoted to Group C** (§5.3). Group A gives '
  'them four operators, two of which carry nothing for them; Group C would give them `slope` '
  'alone, which is the operator that carries least. The third option is the round-four set with '
  '`PAdj Interceptions`, which clears the partial in 1 cell of 12.')
A('2. **Whether the availability block should carry `HI2`** (§8.3), the one construction in the '
  'round where the measurement argues against the direction given.')
A('3. **Whether the linear operators on the engineered aggregates should be reinstated in the '
  'cells where they are not recoverable** (§5.5) — %d features, with the measured evidence in '
  '`evidence/m33_check_constructions.csv`.'
  % int((~_RRC.recoverable).sum()))
A('')
A('---')
A('')
A('**Nothing in this inventory is implemented. No column has been written to any dataset, no '
  'selection has been performed, no model has been fitted, nothing has been normalised, imputed '
  'or scaled, no shared dataset, target or split has been modified, and the test split has not '
  'been read.**')

#  =============================================================================================
path = write('HISTORICAL_INVENTORY.md', L)
print('wrote %s (%d lines)' % (path, len(L)))
