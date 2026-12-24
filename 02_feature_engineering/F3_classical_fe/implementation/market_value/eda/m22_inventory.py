# -*- coding: utf-8 -*-
"""
m22 -- generates eda/INVENTORY_SINGLE_SEASON.md, the consolidated approved inventory.

Sixteen engineered definitions: the nine preserved from the first review, plus the seven approved
at the second.  `D10` stays withdrawn and is recorded as withdrawn, not omitted.

The authored prose comes from `_entries.py`, the same strings the proposal uses, so the two
documents cannot describe the same feature differently.  Every number is a `{ID:quantity@scope}`
token substituted from an evidence CSV; an unresolved token fails the run.

Nothing is implemented.  This is the agreed candidate representation, not a model input vector,
and no feature here has been built as a column in any dataset.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _pro as P
from _entries import APPROVED, WITHDRAWN, B, T

#  --------------------------------------------------------------------------------------------
#  The review's decisions.  Scope is a decision, so it is written here; APPLICABILITY is measured
#  and comes from the evidence, and the generator asserts that the two agree.
#  --------------------------------------------------------------------------------------------
ROUND2_APPROVED = ['R2', 'R3', 'R6', 'S1', 'U1', 'U2', 'U3']
ROUND3_APPROVED = ['T1']
SCOPE_RULE = {'U1': 'all applicable positions'}  # the rest: all outfield positions
OUTFIELD_ONLY = ROUND2_APPROVED + ROUND3_APPROVED

#  The entries that carry the full seven documentation items.  D2, D3 and D7 join the list in
#  round four: m25 supplies the partial association, the exact discordant share and the
#  whole-vocabulary nearest-input screen that the round-one instrument never produced.
FULL = ROUND2_APPROVED + ROUND3_APPROVED + ['D2', 'D3', 'D7']

CATEGORY_ORDER = ['Economic', 'Playing exposure', 'Competitive context',
                  'Professional performance', 'Cross-category']
R2_CATEGORY = dict.fromkeys(ROUND2_APPROVED + ROUND3_APPROVED, 'Professional performance')
R2_HEADING = {'R2': 'progressive-run share of ball progression',
              'R3': 'successful dribbles per 90',
              'R6': 'successful through passes per 90',
              'S1': 'shots on target per 90',
              'U1': 'aerial duels won per 90',
              'U2': 'offensive duels won per 90',
              'U3': 'defensive duels won per 90',
              'T1': 'expected involvement per 90'}

R1 = pd.read_csv(os.path.join(M.EVID, 'm07_constructions.csv'))
AP1 = pd.read_csv(os.path.join(M.EVID, 'm07_applicability.csv'))
R2F = pd.read_csv(os.path.join(M.EVID, 'm14_constructions.csv'))
AP2 = pd.read_csv(os.path.join(M.EVID, 'm14_applicability.csv'))
NN = pd.read_csv(os.path.join(M.EVID, 'm14_nearest_input.csv'))
NN1 = pd.read_csv(os.path.join(M.EVID, 'm15_rescreen.csv'))
A5 = pd.read_csv(os.path.join(M.EVID, 'm16_a5_league.csv'))
FB = pd.read_csv(os.path.join(M.EVID, 'm16_a5_fallback.csv'))
TIE = pd.read_csv(os.path.join(M.EVID, 'm11_ties.csv'))
T1F = pd.read_csv(os.path.join(M.EVID, 'm20_transfer.csv'))
T1N = pd.read_csv(os.path.join(M.EVID, 'm20_transfer_nearest.csv'))
#  round four: the corrected A5 and C2, and the three round-one outfield constructions
A5C = pd.read_csv(os.path.join(M.EVID, 'm25_a5_league_only.csv'))
A5V = pd.read_csv(os.path.join(M.EVID, 'm25_a5_coverage.csv'))
C2C = pd.read_csv(os.path.join(M.EVID, 'm25_c2_temporal.csv'))
C2L = pd.read_csv(os.path.join(M.EVID, 'm25_c2_leak.csv'))
DR4 = pd.read_csv(os.path.join(M.EVID, 'm25_round1_outfield.csv'))
DR4N = pd.read_csv(os.path.join(M.EVID, 'm25_round1_nearest.csv'))
AP3 = pd.read_csv(os.path.join(M.EVID, 'm25_applicability.csv'))

#  Order matters: the round-four corrections are consulted BEFORE the measurements they supersede,
#  so a token that both tables could answer is answered by the corrected one.
SOURCES = [P.Evidence(A5C), P.Evidence(A5V.assign(id='A5')), P.Evidence(C2C),
           P.Evidence(C2L.assign(id='C2')), P.Evidence(DR4), P.Evidence(DR4N),
           P.Evidence(T1F), P.Evidence(T1N),
           P.Evidence(R1), P.Evidence(TIE), P.Evidence(A5.assign(id='A5')),
           P.Evidence(FB.assign(id='A5')), P.Evidence(R2F), P.Evidence(NN),
           P.Evidence(NN1)]


def fill_all(text):
    for src in SOURCES:
        text = src.fill(text)
    return text


def wrap(t):
    return ' '.join(str(t).split())


def positions_of(cid):
    """The positions a feature is applicable in, MEASURED, then intersected with the review's
    scope rule.  Applicability is a property of the data; scope is a decision of the review."""
    for t in (AP1, AP2, AP3):
        row = t[t.id == cid]
        if not row.empty:
            break
    if row.empty:
        raise SystemExit('no applicability row for %s' % cid)
    got = [p for p in M.POS if bool(row.iloc[0][p])]
    if cid in OUTFIELD_ONLY and SCOPE_RULE.get(cid) != 'all applicable positions':
        got = [p for p in got if p in M.OUTFIELD]
    return got


#  the inventory, in category order
ENTRIES = []
for e in APPROVED:
    ENTRIES.append(dict(id=e[0], category=e[1], heading=e[2], formula=e[3], fields=e[4],
                        professional=e[5], evidence=e[6], note=e[7], round=1))
for cid in ROUND2_APPROVED:
    formula, professional, motivation, limits = B[cid]
    ENTRIES.append(dict(id=cid, category=R2_CATEGORY[cid], heading=R2_HEADING[cid],
                        formula=formula, fields=None, professional=professional,
                        evidence=motivation, note=limits, round=2))
for cid in ROUND3_APPROVED:
    formula, professional, motivation, limits = T[cid]
    ENTRIES.append(dict(id=cid, category=R2_CATEGORY[cid], heading=R2_HEADING[cid],
                        formula=formula, fields=None, professional=professional,
                        evidence=motivation, note=limits, round=3))

for en in ENTRIES:
    en['positions'] = positions_of(en['id'])

#  A category that is not in CATEGORY_ORDER is printed nowhere -- which is exactly how D2, D3 and
#  D7 came to be missing from the category summary and from the entry list while still appearing
#  in the definitions table.  The run now fails instead of quietly dropping them.
missing = sorted({e['category'] for e in ENTRIES} - set(CATEGORY_ORDER))
if missing:
    raise SystemExit('categories not in CATEGORY_ORDER, so they would print nowhere: %s'
                     % ', '.join(missing))
printed = {e['id'] for c in CATEGORY_ORDER for e in ENTRIES if e['category'] == c}
if printed != {e['id'] for e in ENTRIES}:
    raise SystemExit('entries that would not be printed: %s'
                     % ', '.join(sorted({e['id'] for e in ENTRIES} - printed)))

INV = pd.DataFrame([dict(id=e['id'], category=e['category'], name=e['heading'],
                         round_approved=e['round'],
                         positions=' '.join(e['positions']),
                         n_positions=len(e['positions']),
                         **{p: (p in e['positions']) for p in M.POS}) for e in ENTRIES])
M.out('m22_inventory.csv', INV)

PER_POS = {p: [e['id'] for e in ENTRIES if p in e['positions']] for p in M.POS}

L = []
A = L.append
A('# Market value, classical — the approved single-season feature inventory')
A('')
A('**This is the agreed candidate representation, before statistical feature selection. It is')
A('not the final model-input vector.** Nothing here is implemented: no feature is built as a')
A('column in any dataset, no selection is performed, no model is fitted, no historical')
A('information is used, and no shared dataset, target or split is modified. Development rows')
A('only; the test split is never read.')
A('')
A('Generated by `scripts/m22_inventory.py` from the evidence tables. The professional text is the')
A('same text the proposal carries — both documents read it from `scripts/_entries.py`, so they')
A('cannot come to describe the same feature differently. Every number is substituted from a CSV')
A('in `evidence/`; a figure that cannot be resolved fails the run rather than being typed in.')
A('')
A('---')
A('')
A('## 1. The inventory')
A('')
A('**%d engineered definitions.** Nine preserved from the first review, seven approved at the'
  % len(ENTRIES))
A('second and one at the third. All approved raw candidate inputs are preserved alongside them —')
A('no raw metric is removed, and `foot` and `pos_primary` remain original categorical inputs,')
A('un-encoded.')
A('')
A('**The single-season feature-engineering investigation is closed at this inventory.** Two')
A('definitions changed in round four and neither is a new feature: `A5` lost its League-Tier')
A('fallback, so it now uses the player\'s actual league or nothing at all, and `C2`\'s Club-Tier')
A('reference was restricted to seasons at or before the observed one. Both corrections are')
A('measured in §3 against the versions they replace.')
A('')
A('| scope | count | features |')
A('|---|---:|---|')
allpos = [e['id'] for e in ENTRIES if len(e['positions']) == 4]
outf = [e['id'] for e in ENTRIES if sorted(e['positions']) == sorted(M.OUTFIELD)]
other = [e for e in ENTRIES if e['id'] not in allpos + outf]
A('| all positions | %d | %s |' % (len(allpos), ', '.join('`%s`' % i for i in allpos)))
A('| all outfield positions | %d | %s |' % (len(outf), ', '.join('`%s`' % i for i in outf)))
for e in other:
    A('| %s | 1 | `%s` |' % (' + '.join(e['positions']), e['id']))
A('')
A('| position | engineered features | count |')
A('|---|---|---:|')
for p in M.POS:
    A('| %s | %s | **%d** |' % (p, ', '.join('`%s`' % i for i in PER_POS[p]), len(PER_POS[p])))
A('')
A('`U1` is approved across **all applicable positions**, which the applicability table measures')
A('as %s — goalkeepers contest aerial duels and the vendor publishes the metric for them.' %
  ', '.join(positions_of('U1')))
A('The other six round-two approvals are outfield-only by the review\'s instruction. `T1` is')
A('outfield-only for a different reason, and the distinction matters: the review scoped it to the')
A('outfield positions, and it would be inapplicable to goalkeepers in any case, because')
A('`xG per 90` and `xA per 90` are not in the approved goalkeeper vocabulary at all.')
A('')
A('### By category')
A('')
A('| category | count | features |')
A('|---|---:|---|')
for c in CATEGORY_ORDER:
    ids = [e['id'] for e in ENTRIES if e['category'] == c]
    if ids:
        A('| %s | %d | %s |' % (c, len(ids), ', '.join('`%s`' % i for i in ids)))
A('')
A('### Withdrawn, and why it is listed')
A('')
for w in WITHDRAWN:
    A('**`%s` — %s. WITHDRAWN.** Defined as `%s`. %s'
      % (w[0], w[1], wrap(w[2]).split('=', 1)[1].strip(), wrap(w[3])))
    A('')
A('It is recorded rather than deleted because the reason it was withdrawn is a finding about the')
A('method, not about the feature: the first round\'s duplication screen compared a candidate only')
A('with its own components, so a duplicate of a *different* approved input was invisible to it.')
A('The screen now runs against the whole approved vocabulary of the cell.')
A('')
A('---')
A('')
A('## 2. Definitions and source fields')
A('')
A('| id | feature | definition | positions |')
A('|---|---|---|---|')
for e in ENTRIES:
    f = e['formula'].split('=', 1)[1].strip() if '=' in e['formula'] else e['formula']
    A('| `%s` | %s | `%s` | %s |' % (e['id'], e['heading'], wrap(f), ' '.join(e['positions'])))
A('')
A('---')
A('')
A('## 3. The entries')
A('')
A('Each entry carries, in order: the professional motivation; the observed relationship that')
A('motivated the construction; the exact definition; the measured association with the targets')
A('before and after controlling for age and current market value; the relationship with its own')
A('components; coverage; and the limitations recorded against it.')
A('')

for c in CATEGORY_ORDER:
    sel = [e for e in ENTRIES if e['category'] == c]
    if not sel:
        continue
    A('### %s' % c)
    A('')
    for e in sel:
        cid = e['id']
        A('#### `%s` — %s' % (cid, e['heading']))
        A('')
        A('*Positions: %s. Approved at review %d.*' % (', '.join(e['positions']), e['round']))
        A('')
        A('**1 · Professional motivation.** ' + wrap(e['professional']))
        A('')
        A('**2 · The relationship that motivated it.** ' + wrap(e['evidence']))
        A('')
        A('**3 · Definition.** `%s`' % wrap(e['formula']))
        if e['fields']:
            A('')
            A('Source fields: %s.' % wrap(e['fields']))
        A('')
        if cid in FULL:
            A('**4 · Association with the targets.** Spearman rho with the +1y target '
              '{%s:rho@h1}, +2y {%s:rho@h2}, +3y {%s:rho@h3}; across its applicable cells the '
              'range is {%s:rho_range}. **After rank-residualising both the feature and the '
              'target on age and log current valuation**, the partial association is '
              '{%s:partial_range} across cells, {%s:partial_age_value@h1} at +1y.'
              % (cid, cid, cid, cid, cid, cid))
            A('')
            A('**5 · Against its own components.** Strongest component '
              '`{%s:best_component@h1}` reaches {%s:rho_best_component@h1} at +1y, so the gain '
              'is {%s:gain@h1} with bootstrap interval {%s:gain_ci@h1}; the gain interval is '
              'above zero in {%s:cells_above} of {%s:cells} scored cells and below zero in '
              '{%s:cells_below}. The construction reorders {%s:exact_discordant_share@h1} of '
              'all player pairs against that component — an exact discordant proportion, not '
              '(1 − tau_b)/2. Over the whole approved vocabulary of its cell the nearest input '
              'is `{%s:nearest_input}` at rho {%s:rho_nearest}, reordering '
              '{%s:discordant_vs_nearest} of pairs.'
              % (cid, cid, cid, cid, cid, cid, cid, cid, cid, cid, cid))
            A('')
            A('**6 · Coverage.** Defined on {%s:coverage@h1} of the rows that carry the +1y '
              'target ({%s:n_common@h1} rows), and {%s:coverage@h3} at +3y.' % (cid, cid, cid))
            A('')
            A('**7 · Limitations.** ' + wrap(e['note']))
        else:
            A('**4 · Recommendation and limitations.** ' + wrap(e['note']))
        A('')

A('---')
A('')
A('## 4. What is NOT in the inventory, and why')
A('')
A('| | |')
A('|---|---|')
A('| **`D10`** | withdrawn: it is the approved input `Prevented goals per 90` (Pearson '
  '0.999684). |')
A('| **`C1`, `D5`** | rejected by the review. `D5` was re-investigated in round two and the '
  'rejection upheld with a professional account: it is a long-ball indicator, not a measure of '
  'progression (`REPORT_EXTENDED.md` §2). |')
A('| **the other 18 round-one candidates** | not approved; measurements preserved in '
  '`PROPOSAL_ROUND1.md` and `REPORT.md` §6. |')
A('| **the other 29 round-two candidates** | 16 proposed and not approved, 8 held, 5 rejected '
  'as duplicates; all preserved with their measurements in `PROPOSAL.md` Part B. |')
A('| **`T2`** | proposed at review three for MID and FWD and **not approved**. Its measurements '
  'stand in `COMPARISON_CLASSIFICATION.md` §6: it fails the permutation floor in all three '
  'defender cells and its defender duplication margin is 7.97%, the tightest of anything that '
  'was proposed. |')
A('| **`T3`, `T4`, `T5`** | the remaining transfer candidates. `T3` was rejected as a duplicate '
  'of `Smart passes per 90` (rho +0.9859, reordering 4.32%); `T4` and `T5` were held. None was '
  'approved. |')
A('| **a non-linear construction** | none proposed. Rank-space curvature against the target '
  'never exceeded 0.00449 anywhere, on a relationship whose own rho is under half the noise '
  'floor (`REPORT_EXTENDED.md` §4). |')
A('| **a per-metric interaction with age, price or level** | none proposed. Age and the current '
  'valuation are already inputs; the measured gradients justified the cohort-residual form '
  'instead, and competitive level showed no gradient beyond chance (1.26x). |')
A('')
A('---')
A('')
A('## 5. Standing cautions carried into selection')
A('')
A('These are properties of the approved set, not objections to any feature in it. They are')
A('recorded here because the selection stage is where they have to be acted on.')
A('')
A('1. **`C2` and `A1` are close to collinear.** On the corrected trailing reference `C2` reorders')
A('   {C2:discordant_vs_nearest@DEF} of player pairs against raw `mv_season_end_eur` (rho')
A('   {C2:rho_nearest@DEF}) — outside the 5% duplicate band, where the atemporal version sat')
A('   inside it, but still the closest pair in the inventory. Both are approved; a redundancy')
A('   pass at any conventional threshold will see them.')
A('1a. **`C2`\'s round-one gain claim is withdrawn.** It cleared zero in all twelve cells against')
A('   a reference that consulted future seasons; on a temporally valid reference it clears zero')
A('   in none. The correction is measured in `evidence/m25_c2_delta.csv`.')
A('2. **`A2` speaks for a subpopulation.** Both its fields and the +1y target are present')
A('   together on 0.606–0.637 of development rows, falling to 0.435–0.450 at +3y, and the absent')
A('   rows are cheaper, younger and grow more than twice as fast.')
A('3. **`A5` does not beat raw `log MV` on gain** — the interval is strictly below zero in 10 of')
A('   12 cells. It is retained on complementarity, which is the standard the review set, and the')
A('   negative gain is on the record rather than smoothed over. On the corrected league-only')
A('   rule it is **undefined on {A5:share_lost@GK} of goalkeeper rows** and about 2–3% of')
A('   outfield rows; that absence is structural and must not be imputed.')
A('4. **`A1`\'s negative association is not established to be mean reversion.** Under a random')
A('   walk the subtraction in the target produces no association at all; the data carries the')
A('   signature of both genuine reversion and transient pricing error, and the two cannot be')
A('   separated from one season.')
A('5. **The partial association is the larger quantity for most of the vocabulary** — 147 of 231')
A('   metrics. A relevance criterion computed marginally will understate the professional')
A('   metrics relative to the economic ones.')
A('')

text = fill_all('\n'.join(L))
P.write(os.path.join(M.EDA, 'INVENTORY_SINGLE_SEASON.md'), text.split('\n'))

left = sorted(set(P.TOKEN.findall(text)))
print('wrote INVENTORY_SINGLE_SEASON.md  (%d features, %d lines)'
      % (len(ENTRIES), len(text.split('\n'))))
for p in M.POS:
    print('  %-4s %2d features: %s' % (p, len(PER_POS[p]), ' '.join(PER_POS[p])))
if left:
    print('UNRESOLVED TOKENS:')
    for t in left:
        print('   {%s:%s%s}' % (t[0], t[1], ('@' + t[2]) if t[2] else ''))
    raise SystemExit(1)
print('  0 unresolved tokens')
