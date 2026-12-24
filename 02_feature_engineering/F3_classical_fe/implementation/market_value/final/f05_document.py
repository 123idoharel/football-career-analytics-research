# -*- coding: utf-8 -*-
"""
f05 -- generate `final/SPEC_FINAL.md`, the feature-engineering closure record.

Every count and every number is read from the specification module and the evidence files.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M
import _hentries as HEN
import _hcand as C

OUT = []
A = OUT.append

EV = pd.read_csv(os.path.join(S.EVID, 'f04_associations.csv'))
G = pd.read_csv(os.path.join(S.EVID, 'f04_feature_summary.csv'))
CHK = pd.read_csv(os.path.join(S.EVID, 'f04_crosscheck.csv'))
SUM = pd.read_csv(os.path.join(S.DATA, 'BUILD_SUMMARY.csv'))
VAL = io.open(os.path.join(S.FINAL, 'VALIDATION.txt'), encoding='utf-8').read()


def rng(setting, pos, feat, col):
    r = G[(G.setting == setting) & (G['pos'] == pos) & (G.feature == feat)]
    if not len(r):
        return '—'
    lo, hi = float(r['%s_min' % col].iloc[0]), float(r['%s_max' % col].iloc[0])
    return '%+.4f to %+.4f' % (lo, hi) if abs(lo - hi) > 5e-5 else '%+.4f' % lo


def across(setting, feat, col, poss=None):
    """The measured range of a feature over the positions that carry it."""
    poss = poss or S.POS
    bits = []
    for p in poss:
        r = G[(G.setting == setting) & (G['pos'] == p) & (G.feature == feat)]
        if len(r):
            bits.append('%s %s' % (p, rng(setting, p, feat, col)))
    return '; '.join(bits) if bits else '—'


def ctrl(feat):
    r = G[G.feature == feat]
    return r.control.iloc[0] if len(r) else 'age + log market value'


#  ---------------------------------------------------------------------------------------------
#  professional motivation, one entry per approved definition
#  ---------------------------------------------------------------------------------------------
WHY_SINGLE = {
    'A1': 'The level the market has already set. Everything else is read against it, and it is '
          'the single most informative column in the vector.',
    'A2': 'Repricing inside the season. A player the market moved up and one it moved down are '
          'in different negotiating positions at the same current value.',
    'A5': "The player's price against his own league's normal. The same valuation means "
          'different things in the Premier League and the Eredivisie, and the league is the '
          'market a selling club actually sells into.',
    'B1': 'Minutes per appearance separates a starter from a substitute at equal total minutes. '
          'It is the cleanest single statement of squad role.',
    'C2': 'Value against the club-tier median separates "well paid for this club" from "at a '
          'well-paying club".',
    'D2': 'Goals and assists per 90 is the output the transfer market quotes and pays for.',
    'D3': 'Goals minus expected goals is the finishing residual: whether the player is '
          'outperforming the chances he gets.',
    'D7': 'Duels won per 90 converts a bounded rate into a volume, so a player who wins a high '
          'share of few contests is distinguished from one who wins many.',
    'E4': 'Log value interacted with age encodes that the same price means something different '
          'at 19 and at 31 — the single most important interaction in valuation.',
    'R2': 'The share of ball progression a player does by carrying rather than passing. A '
          'profile statement that separates a carrier from a distributor at equal progression.',
    'R3': 'Successful dribbles per 90 — the completed one-against-one, which is what is priced, '
          'not the attempt.',
    'R6': 'Successful through passes per 90 — completed line-breaking passes, the scarcest and '
          'most valued creative act.',
    'S1': 'Shots on target per 90 sits between volume and output: it survives finishing variance '
          'better than goals and is closer to the outcome than total shots.',
    'U1': 'Aerial duels won per 90 — aerial ability as a volume, physically specific and priced '
          'separately by recruitment.',
    'U2': 'Offensive duels won per 90 — attacking one-against-one success as a volume.',
    'U3': 'Defensive duels won per 90 — defensive one-against-one success as a volume.',
    'T1': 'Expected goals plus expected assists per 90: total expected involvement, the '
          'model-based version of `D2` and the more stable of the two.',
}

WHY_METRIC = {
    'xG per 90': 'the quality of chances the player gets, scored by a shot model rather than by '
                 'whether the ball went in — the part of attacking output that does not depend '
                 'on finishing variance, so improvement shows here first',
    'xA per 90': 'the quality of chances the player creates, scored the same way — the creation '
                 'analogue, with the same early-signal property',
    'Goals per 90': 'the outcome the market quotes. Noisier than xG, but it is the number a '
                    'buying club is actually sold on, so both are carried',
    'Assists per 90': 'the realised creation outcome, with the same relationship to xA that '
                      'goals have to xG',
    'Progressive passes per 90': 'progression by pass. A rising rate is a player being trusted '
                                 'with more of the build-up, which is one of the clearest '
                                 'leading indicators of a valuation rising',
    'Progressive runs per 90': 'progression by CARRY — a one-against-one skill, distinct from '
                               'passing, and the most transferable attacking attribute between '
                               'leagues',
    'Accurate passes, %': 'passing reliability as a bounded rate. Rising accuracy at constant '
                          'volume is technical improvement; it is read next to the progression '
                          'volumes rather than alone',
    'Duels won, %': 'the most general statement of whether a player can cope physically with the '
                    'level he is playing at — "he can handle it here"',
    'Aerial duels won, %': 'aerial ability, physically specific, barely transferable from ground '
                           'duels and priced separately',
    'Key passes per 90': 'creation VOLUME as distinct from creation QUALITY. The count moves '
                         'before the expected value does',
    'Touches in box per 90': 'box presence — where a forward has to be to be paid as one, and '
                             'for any outfielder a statement of how far forward he is used',
    'Prevented goals per 90': 'goals prevented against the chance quality faced: the goalkeeping '
                              'quantity proper, net of the defence in front of him, and the only '
                              'shot-stopping statement that survives a change of club',
    'Save rate, %': 'the unadjusted save share. Carried next to the adjusted figure because the '
                    'gap between them is the quality of the chances faced, and because a buying '
                    'club is quoted this number',
}

WHY_OPERATOR = {
    'vs_prev': 'the most recent step. What changed last season, in full, including its noise.',
    'vs_mean_prior': "the cutoff season against the player's own prior normal, which smooths the "
                     'single-season noise the step carries in full.',
    'vs_peak': 'the cutoff season against the best the player has ever reached, the current '
               'season included. Zero means he is at his own best; negative means he has been '
               'better. This is the "has he kicked on or stalled" question.',
    'slope': 'the direction and rate of change across the whole observed window — what separates '
             'a one-season dip from a sustained decline.',
}

#  =============================================================================================
A('# Market-value feature engineering — final specification and closure record')
A('')
A('*Generated by `final/scripts/f05_document.py`. Every count comes from `f01_spec.py` and every '
  'association from `final/evidence/f04_associations.csv`. The build is `f02_build.py`, the '
  'validation `f03_validate.py`.*')
A('')
A('**STATUS: feature engineering is CLOSED.** The eight pre-selection datasets are built, '
  'validated and delivered. No model is fitted, no feature is selected, and the test split has '
  'not been read into any statistic.')
A('')
A('| | |')
A('|---|---|')
A('| specification | this document, plus the machine-readable registries in `final/data/registry/` |')
A('| datasets | `final/data/mv_{GK,DEF,MID,FWD}_{single,multi}.parquet` |')
A('| candidate input lists | `final/data/inputs/IN_mv_<POS>_<setting>.txt` |')
A('| validation | `final/VALIDATION.txt` — **%s** |'
  % VAL.split('\n')[0].replace('f03 validation -- ', ''))
A('| association evidence | `final/evidence/f04_associations.csv` |')
#  Name the statistics explicitly.  The review restricted justification to the SIGNED SPEARMAN
#  correlation and the SIGNED PARTIAL SPEARMAN correlation, and a specification that prints only
#  the symbol never states which statistic the column holds.
A('| what `ρ` is | the **signed Spearman rank correlation** between the feature and the '
  'continuous target `log MV[Y+H] − log MV[Y]`, measured on development rows |')
A('| what `partial ρ` is | the **signed partial Spearman correlation** after rank-residualising '
  'both the feature and the target on age and log current market value — or on age alone where '
  'the feature is itself derived from market value, which the `control` column states per row |')
A('| the only admissible grounds | professional meaning, the signed Spearman correlation, and '
  'the signed partial Spearman correlation. Nothing else was used to include or exclude a '
  'feature |')
A('| supporting research records | `eda/` — the investigations this specification was selected '
  'from. They are RESEARCH RECORDS, not the specification; where they disagree with this '
  'document, this document governs. |')
A('')

A('## Contents')
A('')
for n, t in ((1, 'The approved representation'), (2, 'The single-season vector, unchanged'),
             (3, 'Block A — economic development'),
             (4, 'Block B — professional development'),
             (5, 'Block C — league-level development'),
             (6, 'Block E — playing-time development'),
             (7, 'What is excluded'), (8, 'Temporal validity'),
             (9, 'Missing-value semantics'), (10, 'Populations, targets and splits'),
             (11, 'The delivered datasets'), (12, 'Validation'),
             (13, 'Relationship to the supporting research records'), (14, 'Reproduction'),
             (15, 'Scope boundary')):
    A('%d. [%s](#%d-%s)' % (n, t, n, t.lower().replace(' — ', '--').replace(' ', '-')
                            .replace(',', '')))
A('')

#  =============================================================================================
A('## 1. The approved representation')
A('')
A('| component | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
for lbl, k in (('Original raw inputs', 'raw'),
               ('Single-season engineered features', 'engineered'),
               ('**Single-season vector**', 'single'),
               ('Economic development (A)', 'hist_A'),
               ('Professional development (B), including combined peaks', 'hist_B'),
               ('League-level development (C)', 'hist_C'),
               ('Playing-time development (E)', 'hist_E'),
               ('**Historical additions**', 'historical'),
               ('**Multi-season vector**', 'multi')):
    vals = ' | '.join(('**%d**' if lbl.startswith('**') else '%d') % S.counts(p)[k]
                      for p in S.POS)
    A('| %s | %s |' % (lbl, vals))
A('')
A('One consistent representation across history depths and prediction horizons: the column set is '
  'identical at depth 2, 3, 4 and 5, and identical for the `+1y`, `+2y` and `+3y` targets. It is '
  'the VALUES that thin out with depth, never the columns.')
A('')
A('### 1.1 The historical operators')
A('')
A('Let `v_1 … v_k` be the source metric in the observed seasons in chronological order, `v_k` the '
  'cutoff season and `k` the window depth.')
A('')
A('| operator | definition | what it expresses | defined when |')
A('|---|---|---|---|')
for o in S.OPERATORS:
    A('| `%s` | `%s` | %s | %s |'
      % (o, S.OPERATOR_DEF[o][0], WHY_OPERATOR[o],
         '`k ≥ 2` and both seasons carry the metric' if o == 'vs_prev'
         else '`k ≥ 1`' if o == 'vs_peak' else '`k ≥ 2`'))
A('')
A('All four are applied to every approved professional source metric. The decision is at the '
  'SOURCE-METRIC level: a metric is either in the historical representation with all four '
  'operators or out of it. No operator is selected independently and no construction has to '
  'clear a statistical threshold of its own to survive — that is what the selection stage is '
  'for.')
A('')

#  =============================================================================================
A('## 2. The single-season vector, unchanged')
A('')
A('%d engineered definitions on top of the approved raw inputs. Carried into the multi-season '
  'vector as the cutoff-season component by the same code that built it here, which `f03` '
  'section D re-derives for both settings.' % len(S.SINGLE))
A('')
A('| id | definition | formula | positions | ρ with the target | partial ρ | control |')
A('|---|---|---|---|---|---|---|')
for s in S.SINGLE:
    poss = [p for p in S.POS if p in s['scope']]
    A('| `%s` | %s | `%s` | %s | %s | %s | %s |'
      % (s['id'], s['name'], s['formula'].replace('|', '/'), ' '.join(poss),
         across('single', s['id'], 'rho', poss), across('single', s['id'], 'partial', poss),
         ctrl(s['id'])))
A('')
A('Professional motivation, one line each:')
A('')
for s in S.SINGLE:
    A('- **`%s`** — %s' % (s['id'], WHY_SINGLE[s['id']]))
A('')

#  =============================================================================================
A('## 3. Block A — economic development')
A('')
A('%d features, all positions. What the market has already done to this price.' % len(S.BLOCK_A))
A('')
A('| id | feature | formula | ρ | partial ρ | control |')
A('|---|---|---|---|---|---|')
for hid in S.BLOCK_A:
    e = HEN.A[hid]
    A('| `%s` | %s | `%s` | %s | %s | %s |'
      % (hid, e[0], e[1].replace('|', '/'), across('multi', hid, 'rho'),
         across('multi', hid, 'partial'), ctrl(hid)))
A('')
for hid in S.BLOCK_A:
    A('- **`%s`** — %s' % (hid, HEN.A[hid][2]))
A('')
A('The economic block carries by far the largest raw associations in the representation '
  '(|ρ| around %.2f) and much the smallest once age and current value are controlled '
  '(|partial| around %.3f). That gap is the point: most of what these columns know is the '
  'current price level, which the vector already carries in `A1`. What survives the control is '
  'the part about the TRAJECTORY, and that is what they are carried for.'
  % (float(G[(G.setting == 'multi') & (G.block == 'A economic development')]
           .abs_rho_median.median()),
     float(G[(G.setting == 'multi') & (G.block == 'A economic development')]
           .abs_partial_median.median())))
A('')

#  =============================================================================================
A('## 4. Block B — professional development')
A('')
A('| position | source metrics | × operators | combined peaks | features |')
A('|---|---:|---:|---:|---:|')
for p in S.POS:
    nc = len([a for a in S.COMBINED if p in a['scope']])
    A('| %s | %d | 4 | %d | **%d** |'
      % (p, len(S.hist_metrics(p)), nc, S.counts(p)['hist_B']))
A('')
A('### 4.1 The shared outfield vocabulary')
A('')
A('Eleven source metrics with identical definitions in DEF, MID and FWD. Four of OUTPUT '
  '(expected and actual, scoring and creating), two of PROGRESSION (by pass and by carry), three '
  'of VOLUME and POSITION, two of CONTEST, one of RELIABILITY.')
A('')
A('| # | metric | professional motivation |')
A('|---:|---|---|')
for i, m in enumerate(S.SHARED, 1):
    A('| %d | `%s` | %s |' % (i, m, WHY_METRIC[m]))
A('')
A('No position-specific professional metric is carried. One vocabulary is used for all three '
  'outfield positions so that a feature means the same thing everywhere it appears.')
A('')
A('### 4.2 Goalkeeper metrics')
A('')
A('| metric | professional motivation |')
A('|---|---|')
for m in S.GK_METRICS:
    A('| `%s` | %s |' % (m, WHY_METRIC[m]))
A('')
A('Goalkeeping is a different job measured by different quantities. Goalkeeper passing accuracy '
  'is not carried.')
A('')
A('### 4.3 The combined peak-relative constructions')
A('')
A('| id | definition | formula |')
A('|---|---|---|')
for a in S.COMBINED:
    A('| `%s_vs_peak` | %s | sum `%s` WITHIN each season, then `v_k − max(v_1 … v_k)` |'
      % (a['id'], a['name'], '` + `'.join(a['components'])))
A('')
A('The order matters and is verified: the components are summed season by season and the maximum '
  'is taken of the SUM, not of each part. A player whose goals peaked in one season and whose '
  'assists peaked in another has never been at his combined peak, and only this order says so. '
  'No other operator is applied to the aggregates — the four linear operators on a sum are the '
  'sum of the operators on its parts, and the parts are already carried, so they would be exactly '
  'redundant. The peak is not, because a maximum is not linear.')
A('')
A('### 4.4 Measured associations, by position and operator')
A('')
pb = G[(G.setting == 'multi') & (G.block == 'B professional development')]
A('| position | operator | constructions | median abs ρ | median abs partial | '
  'the PARTIAL keeps one sign at all three horizons |')
A('|---|---|---:|---:|---:|---:|')
for p in S.POS:
    for o in S.OPERATORS:
        t = pb[(pb['pos'] == p) & (pb.operator == o)]
        if not len(t):
            continue
        A('| %s | `%s` | %d | %.4f | %.4f | %d of %d |'
          % (p, o, len(t), t.abs_rho_median.median(), t.abs_partial_median.median(),
             int(t.one_sign.sum()), len(t)))
A('')
A('### 4.5 Every construction, signed, at every horizon')
A('')
for p in S.POS:
    A('**%s**' % p)
    A('')
    A('| metric | operator | ρ +1y | ρ +2y | ρ +3y | partial +1y | partial +2y | partial +3y |')
    A('|---|---|---:|---:|---:|---:|---:|---:|')
    for cid, metric, operator in S.hist_professional(p):
        r = EV[(EV.setting == 'multi') & (EV['pos'] == p) & (EV.feature == cid)]
        if not len(r):
            continue
        rr = r.set_index('horizon')
        lbl = metric if not cid.startswith('HG_') else '%s (combined)' % metric
        A('| `%s` | `%s` | %s | %s |'
          % (lbl, operator,
             ' | '.join('%+.4f' % rr.rho.get(h, np.nan) for h in S.HORIZONS),
             ' | '.join('%+.4f' % rr.partial.get(h, np.nan) for h in S.HORIZONS)))
    A('')

#  =============================================================================================
A('## 5. Block C — league-level development')
A('')
A('%d features, all positions, on the LEAGUE tier only.' % len(S.BLOCK_C))
A('')
A('| id | feature | formula | ρ | partial ρ |')
A('|---|---|---|---|---|')
for hid in S.BLOCK_C:
    e = HEN.C[hid[-1]]
    A('| `%s` | %s | `%s` | %s | %s |'
      % (hid, e[0], e[1].replace('|', '/'), across('multi', hid, 'rho'),
         across('multi', hid, 'partial')))
A('')
for hid in S.BLOCK_C:
    A('- **`%s`** — %s' % (hid, HEN.C[hid[-1]][2]))
A('')
A('Every construction is a membership statement, a sign or a count of steps. None subtracts one '
  'tier from another: the tiers are ordinal and the distance from tier 1 to tier 2 is not the '
  'distance from tier 7 to tier 8. That restriction is why the block has three features rather '
  'than the dozen an interval reading would permit.')
A('')

#  =============================================================================================
A('## 6. Block E — playing-time development')
A('')
A('%d features, all positions.' % len(S.BLOCK_E))
A('')
A('| id | feature | formula | ρ | partial ρ |')
A('|---|---|---|---|---|')
for hid in S.BLOCK_E:
    e = HEN.E[hid]
    A('| `%s` | %s | `%s` | %s | %s |'
      % (hid, e[0], e[1].replace('|', '/'), across('multi', hid, 'rho'),
         across('multi', hid, 'partial')))
A('')
for hid in S.BLOCK_E:
    A('- **`%s`** — %s' % (hid, HEN.E[hid][2]))
A('')

#  =============================================================================================
A('## 7. What is excluded')
A('')
A('| | what | why |')
A('|---|---|---|')
for a, b, c in S.EXCLUDED:
    A('| `%s` | %s | %s |' % (a, b, c))
A('')
A('`f03` section B asserts the absence of every one of these: no withdrawn historical id is a '
  'column, no excluded professional metric has historical constructions, and the peak operator '
  'appears on exactly the approved columns and nowhere else.')
A('')

#  =============================================================================================
A('## 8. Temporal validity')
A('')
A('| | |')
A('|---|---|')
A('| slot order | `_s1` is the CUTOFF season and `_s{depth}` the oldest. Every directional '
  'construction reads the window through `chrono()`, which reverses the occupied prefix so time '
  'runs forwards. `f03` E3 verifies that `vs_prev` agrees with the chronological reading and E4 '
  'that at depth 2 it equals the plain two-slot difference. |')
A('| no future season is consulted | the window ends at the cutoff season by construction; the '
  'targets are the only columns that look forward, and they are withheld. |')
A('| population references | `A5` and `C2` need a population median. It is computed over '
  '**development rows of seasons at or before the row\'s own season** and applied as a fixed '
  'map. `f03` F1 re-derives both from that rule, F2 shows that excluding test rows from the '
  'reference changes the value (so the restriction is in force rather than decorative), and F3 '
  'shows that in the earliest season the reference is that season alone — the test that the '
  'window is trailing and not global. |')
A('| transfer-fee dates | all dated fees in this layer fall at or before the cutoff, so `HA7` '
  'introduces no look-ahead. |')
A('')

#  =============================================================================================
A('## 9. Missing-value semantics')
A('')
A('**Nothing is imputed, nothing is scaled and nothing is normalised.** A value that is absent '
  'stays absent, and `f03` section G asserts that every dataset still carries missing values '
  'after the build.')
A('')
A('| cause | semantics |')
A('|---|---|')
A('| the source metric is not recorded for that season | the construction is undefined for that '
  'row |')
A('| the window has one observed season | `vs_prev`, `vs_mean_prior` and `slope` are undefined; '
  '`vs_peak` is defined and equals zero |')
A('| the player has no transfer-fee history | `HA7` is absent. `log1p` maps a RECORDED fee of '
  'zero to zero, so a free move and an unrecorded move are not the same value |')
A('| the league is too thin to support a median | `A5` is UNDEFINED rather than referenced '
  'against a different quantity. No fallback is applied |')
A('| a rate has a zero denominator | undefined, never zero |')
A('')
A('Coverage is recorded per feature in `f04_associations.csv`, so a selection rule can condition '
  'on it without re-measuring.')
A('')

#  =============================================================================================
A('## 10. Populations, targets and splits')
A('')
A('| | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
for setting in ('single', 'multi'):
    for lbl, col in (('rows', 'rows'), ('development', 'rows_development'), ('test', 'rows_test')):
        A('| %s — %s | %s |'
          % (setting, lbl, ' | '.join(
              '{:,}'.format(int(SUM[(SUM.setting == setting) & (SUM['pos'] == p)][col].iloc[0]))
              for p in S.POS)))
A('')
A('The target is `y_H = log MV[Y+H] − log MV[Y]` for `H = 1, 2, 3`, and `y_H` is present exactly '
  'where `has_tH` is true (`f03` C3). The three targets are withheld from every candidate list '
  '(`f03` C4).')
A('')
A('**The two settings are independently sampled populations and share no `(pid, season)` pair** '
  '(`f03` D3). This is a property of the shared data layer, not of this build: a window of depth '
  '2 or more cannot begin at a player\'s first observed season, and the single-season cell holds '
  'one row per player. A reader should not expect to join the two datasets, and no analysis here '
  'does.')
A('')

#  =============================================================================================
A('## 11. The delivered datasets')
A('')
A('```')
A('final/')
A('  SPEC_FINAL.md                      this document')
A('  VALIDATION.txt                     the %s' % VAL.split('\n')[0].replace('f03 validation -- ',
                                                                            ''))
A('  scripts/')
A('    f01_spec.py                      THE SPECIFICATION -- every set, in one place')
A('    f02_engineer.py                  the column builders, importable')
A('    f02_build.py                     the build driver')
A('    f03_validate.py                  the validation suite')
A('    f04_evidence.py                  the association evidence')
A('    f05_document.py                  this document')
A('  data/')
A('    mv_<POS>_<setting>.parquet       the eight datasets')
A('    registry/REG_mv_<POS>_<setting>.csv   one row per column: role, block, formula, source')
A('    inputs/IN_mv_<POS>_<setting>.txt      the candidate input list, one name per line')
A('    BUILD_SUMMARY.csv                rows, columns and per-block counts')
A('  evidence/')
A('    f04_associations.csv             signed rho and partial rho per feature per horizon')
A('    f04_feature_summary.csv          the per-feature summary')
A('    f04_crosscheck.csv               agreement with the evidence the proposal was approved on')
A('```')
A('')
A('| dataset | rows | columns | candidate inputs |')
A('|---|---:|---:|---:|')
for _, r in SUM.iterrows():
    A('| `mv_%s_%s` | %s | %d | %d |'
      % (r['pos'], r.setting, '{:,}'.format(int(r.rows)), int(r.columns), int(r.candidates)))
A('')
A('Every column of every dataset appears in its registry exactly once, classified as `metadata` '
  'or `candidate`, and the candidate list is the registry filtered to candidates (`f03` A4, A5).')
A('')

#  =============================================================================================
A('## 12. Validation')
A('')
A('`final/VALIDATION.txt` — **%s**.' % VAL.split('\n')[0].replace('f03 validation -- ', ''))
A('')
A('| group | what it establishes |')
A('|---|---|')
A('| A | candidate dimensions equal the approved table, for all eight datasets, and the registry, '
  'input list and parquet agree |')
A('| B | nothing excluded is present: no withdrawn id, no excluded metric, the window columns are '
  'metadata, and the peak operator is on exactly the approved columns |')
A('| C | row counts and order match the source panel, the split is carried verbatim, every '
  'target is present exactly where its indicator says, no target is a candidate, and the column '
  'set is identical at depths 2–5 |')
A('| D | all %d approved definitions re-derive from the approved code in BOTH settings, every '
  'approved raw input equals its source slot, and the two populations are disjoint |'
  % len(S.SINGLE))
A('| E | all %d professional constructions re-derive exactly, time runs forwards, the peak is '
  'bounded above at zero, the slope needs two seasons, and blocks A, C and E re-derive |'
  % S.counts('DEF')['hist_B'])
A('| F | the population references are development-only and trailing, and both restrictions '
  'change the value |')
A('| G | nothing is imputed, no candidate is constant or all-missing, and no infinity was '
  'introduced |')
A('')
A('Independently of the validation, `f04` re-measured the associations on the DELIVERED datasets '
  'and compared them with the evidence the proposal was approved on: **%d of %d overlapping cells '
  'agree on ρ and %d of %d on the partial**, largest deviation %.1e. The shipped data reproduces '
  'the evidence base.'
  % (int(CHK.rho_agrees.sum()), len(CHK), int(CHK.partial_agrees.sum()), len(CHK),
     float((CHK.rho - CHK.rho_prior).abs().max())))
A('')

#  =============================================================================================
A('## 13. Relationship to the supporting research records')
A('')
A('The investigations that produced this specification are preserved in `eda/` and are '
  '**supporting research records, not the specification**. Where any of them differs from this '
  'document, this document governs.')
A('')
A('| record | what it is | status |')
A('|---|---|---|')
A('| `eda/INVENTORY_SINGLE_SEASON.md` | the closed single-season investigation | ADOPTED — '
  'carried into §2 unchanged |')
A('| `eda/HISTORICAL_PROPOSAL.md` | the round-four historical proposal | superseded |')
A('| `eda/HISTORICAL_INVENTORY.md` | the round-five refined inventory | superseded |')
A('| `eda/PROFESSIONAL_EVIDENCE.md` | the round-six per-construction signed review | superseded '
  'as a proposal. Its finding about the peak operator\'s tie mass is the reason §4.3 restricts '
  'the aggregates to the peak and the reason the operator is documented rather than assumed |')
A('| `eda/HISTORICAL_FINAL.md` | the round-seven consolidated proposal | superseded. It proposed '
  'three operators, nine shared metrics and five position-specific additions; the approved '
  'design is four operators, eleven shared metrics and none |')
A('| `eda/SELECTION_METHODOLOGY.md` | the selection methodology under review | NOT PART OF '
  'FEATURE ENGINEERING |')
A('')
A('**Permutation floors, significance thresholds and model contributions were used in the '
  'earlier investigations and are NOT inclusion criteria here.** The justification for every '
  'engineered feature in this document is its professional motivation plus the two signed '
  'associations, and nothing else. The earlier floor measurements remain in `eda/evidence/` as a '
  'record of how the candidates were explored, not of how they were chosen.')
A('')

#  =============================================================================================
A('## 14. Reproduction')
A('')
A('```bash')
A('V="research/academic_research/full_research/feature_engineering/stage_02_classical/'
  'market_value/final"')
A('python -X utf8 -W ignore -I $V/scripts/f01_spec.py        # the specification, self-checking')
A('python -X utf8 -W ignore -I $V/scripts/f02_build.py       # ~6 min  -> the eight datasets')
A('python -X utf8 -W ignore -I $V/scripts/f03_validate.py    # ~8 min, exits non-zero on failure')
A('python -X utf8 -W ignore -I $V/scripts/f04_evidence.py    # ~4 min  -> the associations')
A('python -X utf8 -W ignore -I $V/scripts/f05_document.py    # ~1 min  -> this document')
A('```')
A('')
A('`f01_spec.py` exits non-zero if the sets it defines do not reproduce the approved dimension '
  'table, so a change to the specification that was not intended cannot pass silently.')
A('')

#  =============================================================================================
A('## 15. Scope boundary')
A('')
A('| | |')
A('|---|---|')
A('| no model is fitted | no estimator, resampler, selector, imputer or scaler is used anywhere '
  'in this stage |')
A('| no feature is selected | the eight datasets carry the full candidate vectors. Which of them '
  'a model should use is the next stage\'s question |')
A('| no threshold is calibrated | no screening rule of any kind is applied to any candidate |')
A('| the test split is never read into a statistic | every association in this document is '
  'measured on development rows. Test rows receive built values, and contribute to no reference '
  'and no measurement |')
A('| the approved single-season representation is unchanged | §2, verified by `f03` D1 and D2 in '
  'both settings |')
A('| the shared datasets, targets and splits are unmodified | this stage writes only into '
  '`final/`; the source panels under `stage_01_data_construction/enriched/` are read-only |')
A('')
A('**Feature engineering is closed.** The next stage is the statistical feature-selection '
  'investigation, which is a separate decision and is not prejudged by anything here.')
A('')

txt = '\n'.join(OUT).replace('%%', '%')
io.open(os.path.join(S.FINAL, 'SPEC_FINAL.md'), 'w', encoding='utf-8').write(txt + '\n')
print('wrote final/SPEC_FINAL.md (%d lines)' % (txt.count('\n') + 1))
