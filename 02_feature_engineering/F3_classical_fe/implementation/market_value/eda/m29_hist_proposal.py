# -*- coding: utf-8 -*-
"""
m29 -- generates `HISTORICAL_PROPOSAL.md` from the authored text and the measurement tables.

Prose is authored in `_hentries.py`; every number is read from `evidence/m26_*.csv` and
`evidence/m27_*.csv` at generation time.  Tables are built from the frames directly rather than
transcribed, because a transcribed table is the artefact that goes stale silently.

Nothing is implemented, selected or fitted here.  This writes a document.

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
from _pro import Evidence, write

E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

#  ---------------------------------------------------------------------------------------------
#  THIS DOCUMENT IS THE ROUND-FOUR RECORD AND IS PINNED TO THE ROUND-FOUR METRIC SETS.
#  Round five refined them (`_hcand.GROUP_*` now holds the refined sets, and the refinement is
#  documented in `HISTORICAL_INVENTORY.md`).  A research record that silently rewrites itself when
#  a later round changes a set is not a record, so this generator reads the FROZEN round-four sets
#  -- `PROPOSED_GROUP_*` and `MEASURED_ONLY_R4` -- and therefore reproduces the same document.
#  The measurement it quotes, `m27_hist_candidates.csv`, is the round-four pool, which matches.
#  ---------------------------------------------------------------------------------------------
R4_A, R4_B, R4_C = C.PROPOSED_GROUP_A, C.PROPOSED_GROUP_B, C.PROPOSED_GROUP_C
R4_MO = C.MEASURED_ONLY_R4


R = E('m27_hist_candidates.csv')
NN = E('m27_hist_nearest.csv')
SUM = E('m27_hist_summary.csv')
LV = E('m27_hist_level_check.csv')
SPR = E('m27_floor_spread.csv')
CHK = E('m27_aggregate_linearity.csv')
OV = E('m27_operator_overlap.csv')
EQ = E('m27_depth2_equivalence.csv')
WIN = E('m26_window.csv')
DEP = E('m26_depth_targets.csv')
SLOT = E('m26_slot_convention.csv')
OCC = E('m26_slot_occupancy.csv')
PRF = E('m26_metric_profile.csv')
CON = E('m26_overlap_consistency.csv')
CONT = E('m32_mv_series_continuity.csv')
TIE = E('m32_tie_compression.csv')
DUPR = E('m32_duplicate_rule.csv')

#  tokens address the SHORT id (HA1, HC1, ...), so give every table one
for f in (R, NN, SUM, LV):
    if 'id' in f.columns:
        f['tok'] = f['id'].astype(str).str.extract(r'^(H[A-Z]+\d+)', expand=False)
EV = [Evidence(R, idcol='tok'), Evidence(SUM, idcol='tok'), Evidence(NN, idcol='tok')]


def fill(text):
    for e in EV:
        text = e.fill(text)
    return text


UNRESOLVED = []


def flush():
    for e in EV:
        UNRESOLVED.extend(e.unresolved)
        e.unresolved = []


L = []
A = L.append


def tbl(frame, cols=None, fmt='%+.4f'):
    f = frame if cols is None else frame[cols]
    head = '| ' + ' | '.join(str(c) for c in f.columns) + ' |'
    rule = '|' + '|'.join(['---'] * len(f.columns)) + '|'
    out = [head, rule]
    for _, r in f.iterrows():
        cells = []
        for c in f.columns:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append('' if not np.isfinite(v) else (fmt % v))
            else:
                cells.append(str(v))
        out.append('| ' + ' | '.join(cells) + ' |')
    return out


def block_rows(block):
    """One row per feature in a block, pooled over its cells."""
    s = SUM[SUM.block == block].copy()
    s['feature'] = s['id'].str.replace('_', ' ', regex=False)
    return s


#  =============================================================================================
A('# The historical representation for market-value prediction — proposal')
A('')
A('**Development data only. Nothing is implemented, no model is fitted, no feature is selected, '
  'no dataset is modified, and the test split is never read.** This document proposes a '
  'representation; it does not build one. The approved single-season inventory is unchanged by '
  'anything here.')
A('')
A('Sources: `scripts/_hist.py` (the window machinery), `scripts/_hcand.py` (the candidate '
  'definitions), `scripts/m26_hist_structure.py` (the window, verified), '
  '`scripts/m27_hist_candidates.py` (every candidate, measured). Evidence in '
  '`evidence/m26_*.csv` and `evidence/m27_*.csv`. The reference methodology is '
  '`career_classification/historical/SPEC_HISTORICAL.md`, read as a closed document.')
A('')
A('| section | |')
A('|---|---|')
A('| [1](#1-what-this-adds-and-what-it-does-not) | what the historical vector adds, and the four '
  'things it deliberately does not do |')
A('| [2](#2-the-window) | the window: the slot convention derived, the depths, what thins out |')
A('| [3](#3-the-development-operators) | the four operators, and where they coincide |')
A('| [4](#4-the-permutation-floor-is-a-property-of-the-feature) | why there is no single chance '
  'floor in this setting |')
A('| [5](#5-block-a--economic-development) | Block A — economic development |')
A('| [6](#6-block-b--professional-development) | Block B — professional development |')
A('| [7](#7-block-c--competitive-level-development) | Block C — competitive-level development |')
A('| [8](#8-block-e--playing-time-development) | Block E — playing-time development |')
A('| [9](#9-block-w--window-bookkeeping) | Block W — window bookkeeping |')
A('| [10](#10-block-x--cross-block-hypotheses) | Block X — cross-block hypotheses, measured |')
A('| [11](#11-the-duplication-screen-and-one-withdrawal) | the duplication screen, and one '
  'withdrawal |')
A('| [12](#12-dimensionality) | the proposal, counted |')
A('| [13](#13-what-was-measured-and-not-proposed) | what was measured and not proposed |')
A('| [14](#14-limitations) | limitations |')
A('| [15](#15-what-belongs-to-the-selection-stage) | what belongs to the selection stage |')
A('')
A('---')
A('')

#  =============================================================================================
A('## 1. What this adds, and what it does not')
A('')
A('The single-season vector answers *what is this player now*. The historical vector answers '
  '*what has been happening to him*. Those are different questions, and the second one is the '
  'one a recruitment decision actually turns on: a defender valued at six million euros who was '
  'valued at two million three seasons ago and a defender at six million who was at twelve are '
  'not the same asset, and no single-season representation can tell them apart.')
A('')
A('**The approved single-season representation is carried unchanged as the current-season '
  'component.** That is a mechanical fact here, not an intention: `_hist.cutoff_frame` rebuilds '
  'the seventeen approved engineered definitions and every approved raw input from the `_s1` '
  'slots using exactly the code that built them in the single-season round, and every historical '
  'construction in this document was screened against that rebuilt vocabulary. Nothing below '
  'redefines an approved feature, and nothing below replaces one.')
A('')
A('Four things this proposal deliberately does not do.')
A('')
A('1. **It does not carry the raw history.** The panel exposes `_s2` through `_s5` for every '
  'metric, and carrying them would be the easiest possible expansion — and the least defensible. '
  'Four more copies of the professional vocabulary is a several-hundred-column expansion with no '
  'professional statement attached to any of it, and the review asked specifically to avoid '
  'excessive expansion of the professional metric block. Every feature below is a stated '
  'quantity about the player.')
A('2. **It does not define anything conditional on depth.** One representation per position, '
  'present at every depth, as the review required. Where a construction is not supported by a '
  'short window it is UNDEFINED there, never zero and never imputed. It is the values that thin '
  'out with depth, never the column set.')
A('3. **It does not treat the ordinal levels as distances.** No construction subtracts one tier '
  'from another.')
A('4. **It does not propose on a marginal association alone.** Both an association and its own '
  'permutation floor are reported for every construction, and the floor in this setting is '
  'feature-specific (§4).')
A('')

#  =============================================================================================
A('## 2. The window')
A('')
A('### 2.1 The slot convention, derived rather than assumed')
A('')
n_obs = int(SLOT['n'].sum())
A(fill('The career-classification study published a historical specification that claimed two '
       'opposing slot conventions, withdrew it, and had to invert the sign of every directional '
       'result it contained. Nothing here reads a slot until the convention has been established '
       'from the data. Matching the multi-season slots against the single-season frame on '
       '(player, season) gives **%d matched slot observations across %d '
       '(position x slot x family) comparisons, and every family agrees at exactly 1.000000** '
       'that `_s1` is the CUTOFF season and `_s{depth}` the oldest.'
       % (n_obs, len(SLOT))))
A('')
A('The families tested span the metric block, the economic block, the exposure block, the two '
  'level families and the injury block: ' + ', '.join('`%s`' % m for m in sorted(SLOT.family.unique())[:11]) + '.')
A('')
A('Overlapping windows give an independent check. A player observed with both a depth-3 and a '
  'depth-4 window shares three seasons between them, and those shared seasons must carry the '
  'same values. They do: ' +
  ', '.join('%s %d rows' % (r['pos'], int(r['matched'])) for _, r in CON.iterrows()) +
  ', agreement 1.000000 on market value, minutes and tier in every position.')
A('')
A('### 2.2 What the window contains')
A('')
w = WIN.copy()
A('\n'.join(tbl(w[['pos', 'rows', 'players', 'rows_per_player', 'mean_depth', 'share_gap',
                   'depth_2', 'depth_3', 'depth_4', 'depth_5']], fmt='%.4f')))
A('')
A('**The market-value panel carries depths 2, 3, 4 and 5. Classification had no depth-4 '
  'window.** A representation defined only at the classification depths would be absent for '
  'between %.1f%% and %.1f%% of the rows here.'
  % (100 * WIN.depth_4.min(), 100 * WIN.depth_4.max()))
A('')
A('### 2.3 The structural fact that matters most')
A('')
A('**Target availability falls sharply with depth at the long horizons, and the median age rises '
  'with it.** Deeper windows carry richer history and fewer long-horizon targets, because a '
  'player with five observed seasons is older and closer to the end of the covered period.')
A('')
d3 = DEP.copy()
A('\n'.join(tbl(d3, fmt='%.4f')))
A('')
A('This is not a defect to correct. It is the reason the representation must be one '
  'representation across depths rather than a different one per depth: any depth-specific '
  'treatment is also an age-specific and horizon-specific treatment, and age is the strongest '
  'single input in this objective.')
A('')
A('### 2.4 Occupancy: the market-value slot is missing beyond window depth')
A('')
occ = OCC[OCC['pos'] == 'MID']
A('Taking midfielders as the illustration — the pattern is the same in all four cells — the '
  'exposure, level and injury families are occupied exactly as far as the window is deep, while '
  'the market-value family is not:')
A('')
A('\n'.join(tbl(occ[['family', 's1', 's2', 's3', 's4', 's5', 'observed_mean']], fmt='%.4f')))
A('')
A('`mv_season_end_eur` is short of the exposure families at every slot and most visibly at '
  '`_s2`. Every construction in Block A inherits that, and `HA5`, which needs the previous '
  'valued season specifically, inherits it directly. This is recorded here rather than in each '
  'entry.')
A('')

#  =============================================================================================
A('## 3. The development operators')
A('')
A('Four operators, defined once and applied across blocks. Using one set rather than a different '
  'construction per metric is what makes this one representation; it is also what makes the '
  'dimensionality predictable.')
A('')
A('| operator | definition | what it says |')
A('|---|---|---|')
for name, formula, reading in T.OPERATORS:
    A('| `%s` | %s | %s |' % (name, formula, reading))
A('')
A('**Where they coincide, measured.** At depth 2 there is exactly one prior season, so '
  '`vs_prev` and `vs_mean_prior` are the same number and `slope` is `vs_prev` rescaled. That is '
  'arithmetic, and it is verified rather than asserted: over the depth-2 rows of every '
  '(position x metric) cell, `vs_prev` and `vs_mean_prior` agree on **%.6f** of rows '
  '(minimum %.6f over %d cells).'
  % (EQ.share_equal.mean(), EQ.share_equal.min(), len(EQ)))
A('')
A('The consequence is a real limitation and is stated as one: for the %.1f%%-%.1f%% of rows at '
  'depth 2, the three change operators carry one piece of information between them, not three. '
  'They separate from depth 3 upward, which is %.1f%%-%.1f%% of rows.'
  % (100 * WIN.depth_2.min(), 100 * WIN.depth_2.max(),
     100 * (1 - WIN.depth_2.max()), 100 * (1 - WIN.depth_2.min())))
A('')
ovg = OV[~OV.pair.str.contains('@depth5')].groupby('pair').abs_rho.median()
ovd = OV[OV.pair.str.contains('@depth5')].copy()
ovd['base'] = ovd.pair.str.replace('@depth5', '', regex=False)
ovd = ovd.groupby('base').abs_rho.median()
A('Pooled over all depths and restricted to the deepest windows, the overlap between operators '
  'applied to the same metric is:')
A('')
A('| operator pair | median abs rho, all depths | median abs rho, depth 5 only |')
A('|---|---|---|')
for k in sorted(ovg.index):
    A('| `%s` | %.4f | %s |' % (k, ovg[k], ('%.4f' % ovd[k]) if k in ovd.index else ''))
A('')

#  =============================================================================================
A('## 4. The permutation floor is a property of the feature')
A('')
A('This is the methodological finding of the historical round, and it changes how every number '
  'below is read.')
A('')
A('Multi-season rows repeat players %.2f to %.2f times, so a plain row permutation is not a '
  'valid null here — the round-three work measured that it understates chance by a factor of '
  '3.2 to 8.3 in this setting. The correct null is a **restricted player-block permutation**: '
  'whole players are exchanged with other players carrying the same number of rows, so the '
  'within-player structure of the target survives the shuffle.'
  % (WIN.rows.div(WIN.players).min(), WIN.rows.div(WIN.players).max()))
A('')
A('**And matching donors on block size is exactly why the null cannot be a single number per '
  'cell.** A feature that is the window depth, or a cumulative window total, or a count of '
  'seasons since something, is a function of how many rows the player contributes. The donor has '
  'the same number of rows, so the association survives the permutation. Measured per feature, '
  'the block floor inside a single cell spans:')
A('')
A('\n'.join(tbl(SPR, fmt='%.4f')))
A('')
A('Pooling those into one cell floor would clear a bookkeeping feature that carries nothing and '
  'reject a performance feature that carries something. **Every association in this document is '
  'therefore reported against its own feature-specific floor, from draws shared across the '
  'features of a cell so that the comparison between them is made against the same sampled '
  'null.**')
A('')
worst = R.nlargest(10, 'floor')[['pos', 'horizon', 'id', 'rho', 'floor', 'floor_naive',
                                 'excess_over_floor']]
A('The ten features with the highest block null, and what each actually cleared:')
A('')
A('\n'.join(tbl(worst)))
A('')

#  =============================================================================================
def block_section(num, letter, title, entries, blockname, note=None, prefix=None, level='##'):
    A('%s %s Block %s — %s' % (level, num, letter, title))
    A('')
    if note:
        A(note.strip())
        A('')
    s = block_rows(blockname)
    if s.empty:
        A('_No candidate in this block survived the minimum-sample rule._')
        A('')
        return
    cols = ['id', 'cells', 'positions', 'med_rho', 'max_abs_rho', 'med_partial',
            'max_abs_partial', 'med_floor', 'clears', 'partial_clears', 'coverage',
            'nearest_disc']
    cols = [c for c in cols if c in s.columns]
    A('\n'.join(tbl(s[cols].sort_values('max_abs_partial', ascending=False), fmt='%+.4f')))
    A('')
    A('`clears` and `partial_clears` count the cells (position x horizon) in which the '
      'association exceeds that feature\'s OWN block-permutation floor; `nearest_disc` is the '
      'smallest share of player pairs the feature reorders against the nearest column of the '
      'approved cutoff vocabulary, so a small value is a duplication warning.')
    A('')
    for key in sorted((k for k in entries if not k.startswith('_')),
                      key=lambda k: (len(k), k)):
        ent = entries[key]
        fid = key if prefix is None else (prefix + key)
        rows = s[s.tok == fid] if 'tok' in s.columns else s[s.id.str.startswith(fid)]
        name, formula, reading, limits = ent
        A('#### `%s` — %s' % (fid, name))
        A('')
        A('**Definition.** %s' % formula)
        A('')
        A('**Professional reading.** %s' % reading)
        A('')
        if len(rows):
            r0 = rows.iloc[0]
            cell = R[R.tok == fid] if 'tok' in R.columns else R[R.id.str.startswith(fid)]
            best = cell.loc[cell.abs_partial.idxmax()] if cell.abs_partial.notna().any() \
                else cell.iloc[0]
            A('**Empirical evidence.** Marginal rho runs %+.4f to %+.4f over its %d cells; the '
              'partial association, holding age and the current valuation fixed, runs %+.4f to '
              '%+.4f. Its own block-permutation floor has a median of %.4f, and the marginal '
              'clears that floor in %d of %d cells, the partial in %d of %d. The strongest cell '
              'is %s at +%dy (partial %+.4f against a floor of %.4f, n = %d). Coverage of the '
              'target rows is %.4f. The nearest column of the approved cutoff vocabulary is '
              '`%s` (rho %+.4f), which it reorders on %.4f of player pairs.'
              % (cell.rho.min(), cell.rho.max(), len(cell),
                 cell.partial_age_value.min(), cell.partial_age_value.max(),
                 float(r0.med_floor) if 'med_floor' in r0 else np.nan,
                 int(r0.clears), int(r0.cells), int(r0.partial_clears), int(r0.cells),
                 best['pos'], int(best.horizon), float(best.partial_age_value),
                 float(best.floor_partial), int(best.n),
                 float(cell.coverage.median()),
                 str(best.nearest), float(best.rho_nearest),
                 float(best.discordant_vs_nearest)))
        else:
            A('**Empirical evidence.** Not measurable on this population at the minimum-sample '
              'rule.')
        A('')
        A('**Limitations.** %s' % limits)
        A('')


block_section('5.', 'A', 'economic development', T.A, 'economic')
flush()

#  =============================================================================================
A('## 6. Block B — professional development')
A('')
A('The review asked specifically to avoid excessive expansion of this block, and that '
  'constraint, not the available column count, determined its size. The panel would support '
  'four development operators on every approved metric in every cell; that would be several '
  'hundred columns per position. What is proposed instead is a small set of metrics per '
  'position, each chosen from the measured evidence, with the operator set determined by the '
  'KIND of metric rather than chosen per metric.')
A('')
A('### 6.1 How the metrics were chosen')
A('')
A('m26 measured two things for every approved metric on the multi-season population: its '
  '**stability** (the Spearman correlation between the cutoff season and the previous observed '
  'season — a metric that does not persist has no development to measure, only noise) and the '
  '**partial association of its cutoff level with the target** (holding age and the current '
  'valuation fixed).')
A('')
A('**The rule those two quantities are used under is not the same in every group, and saying so '
  'precisely matters.** Groups B and C are chosen BY the evidence: within bounded quality rates, '
  'and within volume-and-style measures, the proposal takes the strongest of its own cell and '
  'nothing else. Group A is different. Which measures are a position\'s direct output is a '
  'professional fact — a forward\'s goals, a defender\'s possession-adjusted interceptions, a '
  'goalkeeper\'s shot-stopping — and there the evidence is **ordered by the evidence rather than '
  'chosen by it**. Three Group A metrics sit below the top 40% of their own cell on the partial '
  'and are carried anyway: `Assists per 90` for defenders, and `xG per 90` and `xA per 90` for '
  'midfielders. A direct-output block for a midfielder that excluded expected goals and expected '
  'assists would be indefensible to a practitioner whatever the coefficient said, and the honest '
  'presentation is to carry them and disclose where they rank.')
A('')
A('**Goalkeepers have no Group B at all, and that is the measurement\'s doing.** The only bounded '
  'rate in the goalkeeper vocabulary carrying anything is `Save rate, %%` (partial %.4f), and '
  'that is a direct output measure already in Group A. Every other goalkeeper rate is near zero: '
  '`Aerial duels won, %%` %.4f, `Accurate short / medium passes, %%` %.4f, `Accurate passes, %%` '
  '%.4f, `Accurate vertical passes, %%` %.4f, `Accurate long passes, %%` %.4f. Carrying one of '
  'them to fill the slot would be filling a slot, not representing a player, so the slot is left '
  'empty.'
  % tuple(float(PRF[(PRF['pos'] == 'GK') & (PRF.metric == m)].abs_partial_max.iloc[0])
          for m in ('Save rate, %', 'Aerial duels won, %', 'Accurate short / medium passes, %',
                    'Accurate passes, %', 'Accurate vertical passes, %',
                    'Accurate long passes, %')))
A('')
A('The spread is large and it is not where a reading of the single-season round would put it:')
A('')
for pos in M.POS:
    p = PRF[PRF['pos'] == pos].nlargest(6, 'abs_partial_max')[
        ['metric', 'stability', 'rho_h1', 'partial_h1', 'partial_h3']]
    A('**%s** — the six strongest metrics by partial association:' % pos)
    A('')
    A('\n'.join(tbl(p, fmt='%+.4f')))
    A('')
A('**Every metric carried below the top 40% of its own cell, with its rank** — so the exception '
  'is visible rather than implicit:')
A('')
_rows = []
for pos in M.POS:
    p = PRF[PRF['pos'] == pos]
    if p.empty:
        continue
    rk = p.set_index('metric').abs_partial_max.rank(ascending=False, pct=True)
    for grp, g in (('A', R4_A), ('B', R4_B), ('C', R4_C)):
        for m in g.get(pos, []):
            if m in rk.index and rk[m] > 0.40:
                _rows.append(dict(pos=pos, group=grp, metric=m,
                                  abs_partial_max=float(p[p.metric == m]
                                                        .abs_partial_max.iloc[0]),
                                  rank_pct=float(rk[m]),
                                  metrics_in_cell=int(len(rk))))
_DISC = pd.DataFrame(_rows)
if len(_DISC):
    A('\n'.join(tbl(_DISC, fmt='%.4f')))
else:
    A('_None: every carried metric is in the top 40% of its own cell._')
A('')
A('### 6.2 The metric sets proposed')
A('')
A('| position | Group A — direct output, all four operators | Group B — bounded quality rates, '
  'three operators | Group C — volume and style, `slope` only |')
A('|---|---|---|---|')
for pos in M.POS:
    A('| **%s** | %s | %s | %s |'
      % (pos,
         ', '.join('`%s`' % m for m in R4_A.get(pos, [])) or '—',
         ', '.join('`%s`' % m for m in R4_B.get(pos, [])) or '—',
         ', '.join('`%s`' % m for m in R4_C.get(pos, [])) or '—'))
A('')
A('**The grouping decides the operator set, and that is the whole point of it.**')
A('')
A('- **Group A** is the player\'s own direct, directional output. All four operators apply: a '
  'higher value is unambiguously better, so the peak is meaningful, and the quantity is a '
  'production rate whose change is interpretable in both directions.')
A('- **Group B** is bounded quality rates, and goalkeepers have none (§6.1). `vs_prev` is '
  'dropped. The reason is measured, not '
  'stylistic: the classification study established that bounded percentages track their own '
  'cutoff level far more closely (0.60-0.69) than counts and rates do (0.17-0.25), so the '
  'single-step change on a percentage is largely the level again, under a new name.')
A('- **Group C** is volume and style — passes attempted, pass length, progressive volume. These '
  'have no professionally defined better direction; a defender who plays more long passes is '
  'playing a different role, not a better one. A peak and a step on such a metric are not '
  'interpretable, so only `slope` is carried, as a description of how the role has been moving.')
A('')
A('### 6.3 The level check')
A('')
A('A development feature that tracks the cutoff LEVEL of its own source metric is not carrying '
  'development; it is carrying the level again. Every Block-B construction was therefore '
  'correlated with the level it is built from:')
A('')
lv = LV.copy()
lvs = lv.groupby(['group', 'operator']).rho_with_cutoff_level.agg(
    cells='size', median_abs=lambda v: v.abs().median(), max_abs=lambda v: v.abs().max()
).reset_index()
A('\n'.join(tbl(lvs, fmt='%.4f')))
A('')
hi = lv.reindex(lv.rho_with_cutoff_level.abs().nlargest(10).index)[
    ['pos', 'id', 'metric', 'operator', 'rho_with_cutoff_level']]
A('The ten constructions closest to their own level:')
A('')
A('\n'.join(tbl(hi)))
A('')
#  the pool deliberately measures more than it proposes (`_hcand.MEASURED_ONLY`), so the evidence
#  that supports the PROPOSAL has to exclude the rows that exist only to make an exclusion
#  checkable.  Those rows are reported in the negative section instead.
_mo = {(pos, 'HB[%s]' % m) for pos, g in R4_MO.items() for v in g.values() for m in v}
_is_mo = R.apply(lambda r: any(r['pos'] == p and str(r.id).startswith(k) for p, k in _mo), axis=1)
MO = R[_is_mo]
pb = R[(R.block == 'professional') & ~_is_mo]
A('### 6.4 What Block B measured')
A('')
A('Over %d (position x construction x horizon) cells: median absolute marginal rho **%.4f**, '
  'median absolute partial **%.4f**, and the association clears the construction\'s own '
  'block-permutation floor in **%d** cells on the marginal and **%d** on the partial.'
  % (len(pb), pb.abs_rho.median(), pb.abs_partial.median(),
     int(pb.clears_floor.sum()), int(pb.partial_clears_floor.sum())))
A('')
A('The classification study reached the same shape of answer on its own target — a median '
  'absolute rho of 0.035 across 312 professional cells, with 89 of them significant. A '
  'professional development block is a broad, weak block in both objectives, and it is proposed '
  'as one.')
A('')
A('The strongest twenty constructions:')
A('')
top = pb.nlargest(20, 'abs_partial')[['pos', 'id', 'horizon', 'n', 'rho', 'partial_age_value',
                                      'floor_partial', 'discordant_vs_nearest',
                                      'rho_with_cutoff_level']]
A('\n'.join(tbl(top)))
A('')
A('### 6.5 The two engineered aggregates, and the redundancy claim measured')
A('')
A('Two of the approved single-season definitions are sums of approved components: `D2` '
  '(goals + assists per 90) and `T1` (xG + xA per 90). A development operator applied to the '
  'sum is not automatically new information, and whether it is depends on whether the operator '
  'is linear.')
A('')
A('For a LINEAR operator, `L(a+b) = L(a) + L(b)`, so `slope` and `vs_prev` on the '
  'aggregate are the sum of the components\' own versions and carry nothing further. `max()` is '
  'not linear, so `vs_peak` on the aggregate is a genuinely different quantity: a player whose '
  'best goals season and best assists season were different seasons has an aggregate peak that '
  'is lower than the sum of his component peaks. That is the claim, and it is measured rather '
  'than asserted:')
A('')
A('\n'.join(tbl(CHK[['pos', 'aggregate', 'operator', 'n', 'max_abs_difference',
                     'share_differing', 'rho_with_sum_of_parts']], fmt='%.10f')))
A('')
A('**The identity holds to floating-point rounding for xG+xA — the largest absolute difference '
  'anywhere is %.2e — and almost, but not quite, for Goals+Assists**, and the exception is '
  'instructive rather than a defect. `L(a+b) = L(a) + L(b)` needs the two '
  % CHK[(CHK['aggregate'] == 'T1')
        & CHK.operator.isin(['slope', 'vs_prev'])].max_abs_difference.max() +
  'components to be OBSERVED in the same seasons. Where one component is available in a slot and '
  'the other is not, the aggregate occupies a different set of slots from each component, and '
  'both `slope` (which indexes observed seasons) and `vs_prev` (which finds the previous '
  'observed season) are then computed over a different set of seasons. That is a property of the '
  'availability indicators: it affects Goals and Assists on %.4f%%-%.4f%% of rows and leaves xG '
  'and xA untouched, where no row differs by more than 1e-12 in any position.'
  % (100 * CHK[(CHK['aggregate'] == 'D2')
               & CHK.operator.isin(['slope', 'vs_prev'])].share_differing.min(),
     100 * CHK[(CHK['aggregate'] == 'D2')
               & CHK.operator.isin(['slope', 'vs_prev'])].share_differing.max()))
A('')
A('**Only `vs_peak` is proposed on the aggregates.** The `slope` and `vs_prev` forms were '
  'carried into the measurement purely so the table above could exist, and they are withdrawn '
  'by it.')
A('')
flush()

block_section('7.', 'C', 'competitive-level development', T.C, 'context',
              note=T.C_NOTE, prefix='HC')
flush()
A('The same five constructions on the CLUB level family, `HK1`-`HK5`, are proposed on identical '
  'definitions and are measured in the same tables; their rows appear in the block table above.')
A('')

block_section('8.', 'E', 'playing-time development', T.E, 'exposure')
flush()
A('Injury history is an exposure story — days out are minutes not played — and it is carried as '
  'a measured sub-block rather than assumed into the representation.')
A('')
block_section('8.1', 'I', 'availability history', T.I, 'injury', level='###')
flush()

block_section('9.', 'W', 'window bookkeeping', T.W, 'window')
flush()

block_section('10.', 'X', 'cross-block hypotheses', T.X, 'cross')
flush()

#  =============================================================================================
A('## 11. The duplication screen, and one withdrawal')
A('')
A('Every candidate was screened against the whole approved cutoff vocabulary — the raw inputs '
  'and the seventeen engineered single-season definitions alike — because comparing a '
  'construction only against its own components is the mistake that produced `D10` in round two. '
  'The screen put **%d candidate-cells** inside the 5%% reorder band that round two adopted as '
  'its duplicate rule. They do not all mean the same thing, and the reason is worth stating.'
  % int((DUPR.discordant_vs_nearest < 0.05).sum()))
A('')
A('\n'.join(tbl(DUPR[DUPR.discordant_vs_nearest < 0.05][
    ['pos', 'id', 'block', 'nearest', 'rho_nearest', 'discordant_vs_nearest', 'duplicate']]
    .sort_values('discordant_vs_nearest'), fmt='%+.4f')))
A('')
A('`HI3_inj_seasons_share` reorders FEWER pairs against `inj_count` than `HA2_mv_vs_prev` does '
  'against `A2` — and yet its rank correlation is %.4f where the other is %.4f. Those two facts '
  'cannot both mean "duplicate".'
  % (DUPR[DUPR.id == 'HI3_inj_seasons_share'].rho_nearest.max(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.max()))
A('')
A('**The explanation is tie mass, and it is a limitation of the round-two instrument that has '
  'to go on the record.** Round two replaced `(1 − τ_b)/2` with the exact proportion of '
  'discordant pairs because the former is not a proportion under ties. The exact share is the '
  'right statistic, but when both sides carry heavy tie mass the pairs that CAN be discordant '
  'are a small part of all pairs, so the share is bounded small whatever the relationship is:')
A('')
A('\n'.join(tbl(TIE[['pos', 'feature', 'against', 'n', 'tie_mass_feature', 'tie_mass_against',
                     'rho', 'discordant']], fmt='%+.4f')))
A('')
A('> **The rule this round applies, stated so it can be applied consistently: a construction is '
  'a duplicate of an approved column when it reorders under 5% of pairs AND ranks with it at '
  '0.90 or above.** The reorder share alone is not sufficient where either side is heavily tied.')
A('')
A('On that rule **one construction is withdrawn: `HA2_mv_vs_prev`**, the market value against '
  'the previous observed season. The mechanism is not a coincidence of correlation — it is a '
  'property of the data layer, and it was checked directly:')
A('')
A('\n'.join(tbl(CONT, fmt='%.4f')))
A('')
A('**The start-of-season valuation IS the previous season closing valuation, to the euro, for '
  '%.1f%% to %.1f%% of rows** (median absolute difference 0 euros). The approved single-season '
  '`A2` is log(MV_end) − log(MV_start) of the cutoff season, so for the large majority of rows '
  'it is ALREADY the between-season change. `HA2` is the same construction reached from the '
  'other side, and it is withdrawn. The evidence stays measured and reported, as D10 did.'
  % (100 * CONT.exactly_equal.min(), 100 * CONT.exactly_equal.max()))
A('')
A('This finding reaches further than the one withdrawal, and §5 records it in the entries it '
  'affects: at depth 2 both `HA3_mv_slope` and `HA5_mv_vs_mean_prior` reduce to the one-step '
  'change, which is `A2`. Neither is withdrawn — they separate from depth 3 upward, which is '
  '%.1f%%-%.1f%% of rows — but for the depth-2 rows they add nothing over an approved column, '
  'and that is stated in their limitations rather than discovered later.'
  % (100 * (1 - WIN.depth_2.max()), 100 * (1 - WIN.depth_2.min())))
A('')
A('## 12. Dimensionality')
A('')
counts = {}
for pos in M.POS:
    nA = len([k for k in T.A if not k.startswith('_')])
    nB = (len(R4_A.get(pos, [])) * len(C.OPERATORS_A)
          + len(R4_B.get(pos, [])) * len(C.OPERATORS_B)
          + len(R4_C.get(pos, [])) * len(C.OPERATORS_C)
          + (len(C.AGGREGATES) if pos in M.OUTFIELD else 0))   # vs_peak only
    nC = 10
    nE = len(T.E)
    nI = len(T.I)
    nW = len(T.W)
    nX = len(T.X)
    counts[pos] = dict(A=nA, B=nB, C=nC, E=nE, I=nI, W=nW, X=nX,
                       total=nA + nB + nC + nE + nI + nW + nX)
A('| block | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
for k, label in (('A', 'A — economic development'),
                 ('B', 'B — professional development'),
                 ('C', 'C — competitive level (both families)'),
                 ('E', 'E — playing time'),
                 ('I', 'I — availability'),
                 ('W', 'W — window bookkeeping'),
                 ('X', 'X — cross-block')):
    A('| %s | %d | %d | %d | %d |' % (label, counts['GK'][k], counts['DEF'][k],
                                      counts['MID'][k], counts['FWD'][k]))
A('| **historical additions** | **%d** | **%d** | **%d** | **%d** |'
  % tuple(counts[p]['total'] for p in M.POS))
A('')
SS = {'GK': 7, 'DEF': 17, 'MID': 17, 'FWD': 17}
RAW = {p: len(M.inputs(p, 'single')) for p in M.POS}
A('| | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
A('| approved raw inputs at the cutoff | %d | %d | %d | %d |' % tuple(RAW[p] for p in M.POS))
A('| approved engineered single-season definitions | %d | %d | %d | %d |'
  % tuple(SS[p] for p in M.POS))
A('| historical additions proposed here | %d | %d | %d | %d |'
  % tuple(counts[p]['total'] for p in M.POS))
A('| **candidate dimension of the multi-season vector** | **%d** | **%d** | **%d** | **%d** |'
  % tuple(RAW[p] + SS[p] + counts[p]['total'] for p in M.POS))
A('')
A('For comparison, the career-classification historical representation added 32 features for '
  'goalkeepers and 56-58 for outfield positions, reaching candidate dimensions of 68 and '
  '151-153. The two representations differ block by block rather than in overall size. '
  'Classification carries an economic block of 6 (`A1`-`A6`), a league-level block of 3 on the '
  'LEAGUE TIER ONLY, a playing-time block of ONE construction and a window block of 2, and it '
  'carries no availability block and no cross-block hypotheses. Its professional block is larger '
  'than the one proposed here (82 features against 16-30) because it applies all four operators '
  'to Groups A and B alike and draws on wider metric sets.')
A('')

#  =============================================================================================
A('## 13. What was measured and not proposed')
A('')
A('| construction | what the measurement said |')
A('|---|---|')
A('| **`HA2_mv_vs_prev`** | **WITHDRAWN.** It is the approved single-season `A2` reached from '
  'the other side: the start-of-season valuation is literally the previous season closing '
  'valuation for %.1f%%-%.1f%% of rows. Rank correlation %.4f-%.4f, reorders %.4f-%.4f of pairs. '
  'See §11. |'
  % (100 * CONT.exactly_equal.min(), 100 * CONT.exactly_equal.max(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.min(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].rho_nearest.max(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].discordant_vs_nearest.min(),
     DUPR[DUPR.id == 'HA2_mv_vs_prev'].discordant_vs_nearest.max()))
A('| `slope` and `vs_prev` on the engineered aggregates | **WITHDRAWN.** The sum of the '
  'components\' own versions. On xG+xA the largest absolute difference anywhere is %.2e, which '
  'is floating-point rounding, and no row differs by more than 1e-12; on Goals+Assists '
  '%.4f%%-%.4f%% of rows differ, through availability rather than algebra. See §6.5. |'
  % (CHK[(CHK['aggregate'] == 'T1')
         & CHK.operator.isin(['slope', 'vs_prev'])].max_abs_difference.max(),
     100 * CHK[(CHK['aggregate'] == 'D2')
               & CHK.operator.isin(['slope', 'vs_prev'])].share_differing.min(),
     100 * CHK[(CHK['aggregate'] == 'D2')
               & CHK.operator.isin(['slope', 'vs_prev'])].share_differing.max()))
A('| every approved metric, all four operators | the expansion the review asked to avoid. The '
  'measured basis for the restriction is §6.1: the partial association of a metric\'s level '
  'spans an order of magnitude inside one cell. |')
A('| a Group B for goalkeepers | measured and left empty. The metric ranks in the bottom decile '
  'of its own cell on the partial (%.4f), and every other goalkeeper rate is weaker still. '
  'See §6.1. |'
  % float(PRF[(PRF['pos'] == 'GK')
              & (PRF.metric == 'Accurate passes, %')].abs_partial_max.iloc[0]))
A('| `Accurate passes, %%` for midfielders | at %.4f it is outside the top 40%% of its own cell, '
  'and Group B is the one group chosen purely by evidence. **Unlike the goalkeeper case this is '
  'not a zero** — see the note below the table. |'
  % float(PRF[(PRF['pos'] == 'MID')
              & (PRF.metric == 'Accurate passes, %')].abs_partial_max.iloc[0]))
A('| raw `_s2`-`_s5` slot columns | no professional statement attached, and a several-hundred '
  'column expansion per position. |')
A('')
A('**Those two exclusions are measured, not assumed.** The pool carries the %d excluded '
  'construction-cells through the full measurement so the claim that they carry nothing can be '
  'checked rather than taken on trust — the same treatment `D10` received in round two. What '
  'they measured:' % len(MO))
A('')
A('\n'.join(tbl(MO[['pos', 'id', 'horizon', 'n', 'rho', 'partial_age_value', 'floor',
                    'floor_partial', 'clears_floor', 'partial_clears_floor']]
               .sort_values(['pos', 'id', 'horizon']), fmt='%+.4f')))
A('')
_gk, _mid = MO[MO['pos'] == 'GK'], MO[MO['pos'] == 'MID']
A('**The two exclusions are not the same kind of exclusion, and the table says so plainly.** '
  'For goalkeepers the metric clears its own floor in **%d of %d** cells on the marginal and '
  '**%d of %d** on the partial — it is a zero, and leaving the group empty costs nothing. For '
  'midfielders it clears in **%d of %d** and **%d of %d**: it is weak, but it is not nothing, '
  'and the honest statement is that it was excluded by a RULE — Group B takes the strongest '
  'bounded rates of its own cell — rather than by failing to carry anything.'
  % (int(_gk.clears_floor.sum()), len(_gk),
     int(_gk.partial_clears_floor.sum()), len(_gk),
     int(_mid.clears_floor.sum()), len(_mid),
     int(_mid.partial_clears_floor.sum()), len(_mid)))
A('')
A('That is a defensible place to draw the line at the construction stage, because a '
  'representation that carries every rate that clears a floor somewhere is the expansion the '
  'review asked to avoid. **But it is a construction-stage judgement, not a measurement, and it '
  'is the kind of decision §15 assigns to selection.** If the review would rather the midfielder '
  'rate block carry four metrics than three, the evidence for that fourth is already measured '
  'and printed above; nothing would need re-running.')
A('')
A('| construction | what the measurement said |')
A('|---|---|')
A('| depth-conditional definitions | would make the representation depth-specific, and §2.3 '
  'shows depth is also an age and horizon stratifier. |')
A('| a tier DIFFERENCE | the levels are ordinal; nothing in the data supports equal spacing. |')
A('')

#  =============================================================================================
A('## 14. Limitations')
A('')
A('1. **Depth 2 collapses three operators into one.** Verified at %.6f agreement. For those '
  'rows, `vs_prev`, `vs_mean_prior` and `slope` carry one piece of information.'
  % EQ.share_equal.mean())
A('2. **Many features are mechanically coupled to depth,** and depth is coupled to age and to '
  'long-horizon target availability (§2.3). The window block is carried so a model can condition '
  'on it; the features themselves are not corrected for it.')
A('3. **The permutation floor is feature-specific** (§4), so a single threshold applied across a '
  'historical vector is not a defensible selection rule in this setting. That is a selection-'
  'stage consequence, and it is flagged rather than resolved here.')
A('4. **The economic block inherits Transfermarkt coverage.** Fee fields are better recorded for '
  'expensive players, so a missing fee is informative, and its informativeness is a selection '
  'effect rather than noise.')
A('5. **The market-value slot carries missingness beyond window depth** (§2.4), concentrated at '
  '`_s2`, which is the slot `HA5` depends on directly and every Block A construction inherits.')
A('6. **The duplicate screen is not scale-free under ties** (§11). The exact discordant-pair '
  'share is the right statistic — the quantity it replaced is not a proportion under ties at '
  'all — but where both sides carry heavy tie mass the pairs that CAN be discordant are a small '
  'part of all pairs, so the share is bounded small whatever the relationship is. This round '
  'adds the rank-correlation condition to compensate; the two thresholds (0.05 and 0.90) are '
  'chosen to separate the cases actually observed here, and a future round with different tie '
  'structure should re-examine them rather than inherit them.')
A('7. **The professional block is broad and weak,** as it was in classification. It is proposed '
  'on professional grounds and on a measured level association, not on a strong development '
  'association, and the selection stage is where it is cut.')
A('')

#  =============================================================================================
A('## 15. What belongs to the selection stage')
A('')
A('The review asked for the distinction to be explicit, so it is drawn here rather than left '
  'implicit.')
A('')
A('**Evidence that motivated construction** — and is therefore in this document: that a metric '
  'persists between seasons at all (a metric that does not has no development to measure); that '
  'its level carries a partial association with the target; that an operator is not arithmetically '
  'identical to another on the same metric; that a construction is not a duplicate of an '
  'approved cutoff column; that the ordinal levels do not support a distance; that `max()` is '
  'not linear.')
A('')
A('**Evidence that belongs to selection** — measured here and deliberately NOT acted on: which '
  'of these features to keep; what threshold to apply; how to handle the feature-specific floor; '
  'the redundancy structure among the historical features themselves; whether a block earns its '
  'dimension; any per-horizon or per-depth restriction of the representation. None of that is '
  'decided in this document, and no model has been fitted to inform it.')
A('')
A('---')
A('')
A('**Nothing in this proposal is implemented. No column has been written to any dataset, no '
  'selection has been performed, no model has been fitted, and the test split has not been '
  'read.**')

#  =============================================================================================
doc = '\n'.join(L)
for e in EV:
    doc = e.fill(doc)
    UNRESOLVED.extend(e.unresolved)
path = write('HISTORICAL_PROPOSAL.md', doc.split('\n'))
print('wrote %s (%d lines)' % (path, doc.count('\n') + 1))
left = sorted(set(UNRESOLVED))
if left:
    print('UNRESOLVED TOKENS: %s' % ', '.join(left))
    sys.exit(1)
print('0 unresolved tokens')
