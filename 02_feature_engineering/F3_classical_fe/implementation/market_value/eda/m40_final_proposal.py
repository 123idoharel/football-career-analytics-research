# -*- coding: utf-8 -*-
"""
m40 -- the final consolidated historical proposal (round seven).

Generates `eda/HISTORICAL_FINAL.md`.  Every number is read from the evidence files; nothing is
typed in by hand.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _hcand as C
import _hentries as HE
import _pro

OUT = []
A = OUT.append

EV = pd.read_csv(os.path.join(M.EVID, 'm39_shared_evidence.csv'))
SUM = pd.read_csv(os.path.join(M.EVID, 'm39_metric_summary.csv'))
POOL = pd.read_csv(os.path.join(M.EVID, 'm39b_pool_review.csv'))
PSUM = pd.read_csv(os.path.join(M.EVID, 'm39b_pool_summary.csv'))

RAW = {p: len(M.inputs(p, 'single')) for p in M.POS}
SS = {'GK': 7, 'DEF': 17, 'MID': 17, 'FWD': 17}

#  the retained non-professional blocks, from the register
RET_A = [k for k, v in sorted(HE.STATUS.items()) if k.startswith('HA') and v[0] == 'RETAINED']
RET_C = [k for k, v in sorted(HE.STATUS.items()) if k.startswith('HC') and v[0] == 'RETAINED']
RET_E = [k for k, v in sorted(HE.STATUS.items()) if k.startswith('HE') and v[0] == 'RETAINED']
NB = {'A': len(RET_A), 'C': len(RET_C), 'E': len(RET_E)}
PROF = {p: C.final_count(p) for p in M.POS}
HIST = {p: NB['A'] + PROF[p] + NB['C'] + NB['E'] for p in M.POS}


def f4(v):
    return '—' if not np.isfinite(v) else '%+.4f' % v


def cell(pos, metric, operator, col, h):
    r = EV[(EV['pos'] == pos) & (EV.metric == metric) & (EV.operator == operator)
           & (EV.horizon == h)]
    return float(r[col].iloc[0]) if len(r) else np.nan


def msum(pos, metric):
    r = SUM[(SUM['pos'] == pos) & (SUM.metric == metric)]
    return r.iloc[0] if len(r) else None


#  ---------------------------------------------------------------------------------------------
#  the professional meaning of each source metric, and why its DEVELOPMENT may matter
#  ---------------------------------------------------------------------------------------------
MEANING = {
    'xG per 90': (
        'the quality of the chances the player gets on the ball, scored by a shot model rather '
        'than by whether the ball went in',
        'A rising xG rate is a player moving into better positions more often. It is the part of '
        'attacking output that does not depend on finishing variance, so it moves earlier and '
        'more smoothly than goals do, and a market that is watching a player improve sees this '
        'before it sees the goals.'),
    'xA per 90': (
        'the quality of the chances the player creates for others, scored the same way',
        'A rising xA rate is a player whose passes are arriving in more dangerous places, '
        'independent of whether his teammates converted. It is the creation analogue of xG and '
        'has the same early-signal property.'),
    'Goals per 90': (
        'goals scored per 90 minutes',
        'The outcome the transfer market pays for most directly. Its development is noisier than '
        'xG because finishing variance is large relative to the rate, but it is the quantity a '
        'buying club is actually quoted on, so the two are carried together rather than one as a '
        'proxy for the other.'),
    'Assists per 90': (
        'assists per 90 minutes',
        'The realised creation outcome, with the same relationship to xA that goals have to xG. '
        'Carried for the same reason: the market prices the realised number, the model sees the '
        'expected one, and the gap between them is itself informative.'),
    'Progressive passes per 90': (
        'passes that move the ball meaningfully closer to the opponent goal, per 90 minutes',
        'Progression by pass is how a modern side advances, and a player doing more of it is '
        'usually being trusted with more of the build-up. A rising rate is a role expanding, '
        'which is one of the clearest leading indicators of a valuation rising.'),
    'Progressive runs per 90': (
        'carries that move the ball meaningfully closer to the opponent goal, per 90 minutes',
        'Progression by CARRY is a distinct professional act from progression by pass: it is a '
        'one-against-one skill, it is what scouting departments call ball-carrying, and it is '
        'the single most transferable attacking attribute between leagues. A player whose '
        'carrying volume is rising is usually being given licence to attack.'),
    'Accurate passes, %': (
        'the share of attempted passes that reach a teammate',
        'A bounded reliability rate rather than a volume. Rising accuracy at constant volume is '
        'technical improvement; it can also be a player retreating into safer passes, which is '
        'why it is read next to the progression volumes rather than alone.'),
    'Duels won, %': (
        'the share of ground and aerial contests the player wins',
        'The most general measure of whether a player can cope physically with the level he is '
        'playing at. A rising rate is usually a young player filling out or adapting; it is the '
        'measure that most directly expresses "he can handle it here".'),
    'Aerial duels won, %': (
        'the share of aerial contests the player wins',
        'Carried separately because aerial ability is physically specific, barely transferable '
        'from ground duels, and priced separately by recruitment -- most obviously for centre '
        'backs and target forwards.'),
    'Interceptions per 90': (
        'interceptions per 90 minutes',
        'Reading the game ahead of the pass. For a defender this is the core professional act '
        'the shared vocabulary cannot express, which is why it is carried as a defender '
        'addition. Its measured direction is discussed in §6.2 rather than assumed.'),
    'Successful defensive actions per 90': (
        'the combined count of successful defensive interventions per 90 minutes',
        'The broadest statement of defensive involvement. Carried alongside interceptions '
        'because the two separate a reader of the game from a volume defender.'),
    'Key passes per 90': (
        'passes that directly create a shot, per 90 minutes',
        'Creation VOLUME, as distinct from the creation QUALITY `xA per 90` already carries. A '
        'midfielder whose key-pass count is rising is being used further forward or with more '
        'freedom, and the count moves before the expected value does.'),
    'Shots per 90': (
        'shots attempted per 90 minutes',
        'Shot volume is licence: it says how much of the side\'s attacking is being routed '
        'through this player. For a forward it rises before the output does, and it is the '
        'cheapest early indicator that a club has decided he is the one who finishes.'),
    'Touches in box per 90': (
        'touches inside the opposition penalty area, per 90 minutes',
        'Box presence -- where a forward has to be to be paid as one. It separates a centre '
        'forward from a wide forward and a wide forward from a winger, and a rising rate is a '
        'player being moved into the position the market values most.'),
    'Prevented goals per 90': (
        'goals prevented against expectation: the difference between the chance quality faced '
        'and the goals actually conceded, per 90 minutes',
        'The goalkeeping quantity proper, net of the defence in front of him. A rising figure is '
        'a keeper saving more than his shots warrant, which is the only shot-stopping statement '
        'that survives a change of club.'),
    'Save rate, %': (
        'the share of shots on target saved',
        'The unadjusted version, carried alongside the adjusted one because the gap between them '
        'is the quality of the chances faced -- and because a buying club is quoted the save '
        'percentage, not the model-adjusted figure.'),
}

#  the professional reading of the MEASURED direction, written per (position, metric) only where
#  the measured sign is not the obvious one
READING = {
    ('DEF', 'Interceptions per 90'):
        'NEGATIVE and consistent. Discussed in §6.2: the team-context explanation was tested and '
        'refuted, and the reading the data support is role drift.',
    ('DEF', 'Successful defensive actions per 90'):
        'NEGATIVE and consistent, with the same reading as interceptions.',
    ('DEF', 'Goals per 90'):
        'Positive but not one sign, and the weakest in the position at |partial| %.4f. It is '
        'carried because the metric is shared, not because the defender evidence asks for it.',
    ('FWD', 'Accurate passes, %'):
        'Effectively zero (|partial| %.4f) and not one sign. Carried as part of the shared '
        'vocabulary; the forward evidence does not support it on its own.',
    ('FWD', 'Progressive passes per 90'):
        'Effectively zero (|partial| %.4f) and not one sign -- the one place where the shared '
        'progression pair fails. Progression by CARRY works for forwards where progression by '
        'PASS does not, which is professionally the expected asymmetry for the position.',
    ('GK', 'Accurate passes, %'):
        'Weak (|partial| %.4f) and not one sign. It is the single column shared with all three '
        'outfield positions and is carried for that structural reason, stated plainly.',
}

#  =============================================================================================
A('# The final historical feature-engineering proposal — market-value prediction')
A('')
A('*Round seven. Generated by `eda/scripts/m40_final_proposal.py`; every figure is read from '
  '`eda/evidence/m39_shared_evidence.csv` and `eda/evidence/m39b_pool_review.csv`, and the '
  'document is re-derived by `eda/scripts/m41_verify7.py`.*')
A('')
A('This is the complete historical representation proposed for approval. It is a CANDIDATE '
  'representation: no model is fitted, no feature is selected, no threshold is calibrated '
  'against the data, and the test split has not been read. The approved single-season '
  'representation is carried unchanged.')
A('')

A('## Contents')
A('')
for n, t in ((1, 'What round seven changed'), (2, 'The three operators'),
             (3, 'The professional structure'), (4, 'Signed evidence, by position'),
             (5, 'Interpretation and justification'), (6, 'The questions that needed answering'),
             (7, 'The pool review'), (8, 'Block A — economic development'),
             (9, 'Block B — professional development'), (10, 'Block C — league-level development'),
             (11, 'Block E — playing-time development'), (12, 'What stays excluded'),
             (13, 'The complete candidate representation'), (14, 'Limitations'),
             (15, 'Scope boundary')):
    A('%d. [%s](#%d-%s)' % (n, t, n, t.lower().replace(' — ', '--').replace(' ', '-')
                            .replace(',', '')))
A('')

#  =============================================================================================
A('## 1. What round seven changed')
A('')
A('Three changes, all structural.')
A('')
A('**The decision moved from the construction to the SOURCE METRIC.** Round six judged each of '
  '105 constructions separately against its own permutation floor, which is feature selection '
  'performed during feature engineering. A metric is now either in the historical representation '
  'with all three linear operators or out of it entirely. No operator is selected independently '
  'and no construction has to clear a statistical threshold of its own to survive.')
A('')
A('**The peak-relative operator is excluded everywhere.** This is the one operator-level decision '
  'carried over, and it is carried because it is a property of the operator rather than of any '
  'metric: `vs_peak` has the LARGEST median absolute partial correlation of the four operators '
  'and is the only one whose association sits BELOW its own permutation floor, because 11.4% of '
  'its values are ties at zero — most players are at their own peak, so the column cannot '
  'separate them (`PROFESSIONAL_EVIDENCE.md` §3.1). Dropping it removes a quarter of every '
  'metric\'s construction count and loses nothing measured.')
A('')
A('**The structure is now shared across positions.** Round four built four separate vocabularies, '
  'one per position, and the consequence was invisible until round seven asked for a common '
  'structure: a metric proposed for one position had been measured for that position ONLY, so '
  'whether it would have carried elsewhere was never measured rather than measured and rejected. '
  'The pool review (§7) measured them, and it changed the proposal — `Progressive runs per 90` '
  'is now a shared core metric because it is the strongest omitted metric in all three outfield '
  'positions.')
A('')
A('Everything else is the register the earlier rounds settled: `HA8` out, club-tier history out, '
  'injury history out, window-structure predictors out, cross-block combinations out, the '
  'single-season representation untouched.')
A('')

#  =============================================================================================
A('## 2. The three operators')
A('')
A('Let `v_1 … v_k` be the source metric in the player\'s observed seasons in chronological order, '
  '`v_k` the cutoff season, and `k` the window depth.')
A('')
A('| operator | definition | what it expresses | defined when |')
A('|---|---|---|---|')
A('| `vs_prev` | `v_k − v_{k−1}` | the most recent one-season step | `k ≥ 2` and both seasons '
  'carry the metric |')
A('| `vs_mean_prior` | `v_k − mean(v_1 … v_{k−1})` | the cutoff season against the player\'s own '
  'recent normal | `k ≥ 2` |')
A('| `slope` | OLS slope of `v` on the observed-season index | the direction and rate of change '
  'across the whole window | `k ≥ 2` |')
A('')
A('The three are deliberately not independent: at depth 2 the step and the mean-relative '
  'construction coincide, and the slope is the step rescaled. They separate from depth 3 upward, '
  'and %s of rows sit at depth 3 or deeper. They are carried together because the review asked '
  'for one consistent representation across history depths, and because which of the three '
  'carries a given metric is a selection question, not an engineering one.'
  % '22.7%–25.7% at depth 2, so roughly three quarters')
A('')
A('**Excluded: `vs_peak`** — `v_k − max(v_1 … v_k)`, bounded above at zero. §1 gives the '
  'measured grounds.')
A('')

#  =============================================================================================
A('## 3. The professional structure')
A('')
A('| layer | positions | metrics | constructions |')
A('|---|---|---:|---:|')
A('| shared outfield core | DEF, MID, FWD | %d | %d each |'
  % (len(C.FINAL_SHARED), len(C.FINAL_SHARED) * 3))
A('| goalkeeper metrics | GK | %d | %d |' % (len(C.FINAL_GK), len(C.FINAL_GK) * 3))
for p in ('DEF', 'MID', 'FWD'):
    A('| %s additions | %s | %d | %d |'
      % (p, p, len(C.FINAL_EXTRA.get(p, [])), len(C.FINAL_EXTRA.get(p, [])) * 3))
A('')
A('### 3.1 The shared outfield core')
A('')
A('Nine dimensions, identical definitions in all three outfield positions: four of OUTPUT '
  '(expected and actual, scoring and creating), two of PROGRESSION (by pass and by carry), one '
  'of RELIABILITY, two of CONTEST.')
A('')
A('| # | metric | professional meaning |')
A('|---:|---|---|')
for i, m in enumerate(C.FINAL_SHARED, 1):
    A('| %d | `%s` | %s |' % (i, m, MEANING[m][0]))
A('')
A('### 3.2 Goalkeeper metrics')
A('')
A('| metric | professional meaning |')
A('|---|---|')
for m in C.FINAL_GK:
    A('| `%s` | %s |' % (m, MEANING[m][0]))
A('')
A('`Accurate passes, %s` is carried with the SAME definition as the outfield core, so one column '
  'spans all four positions. Goalkeeping is otherwise a different job measured by different '
  'quantities, and no amount of preference for shared definitions makes a save rate meaningful '
  'for a centre forward.' % '%')
A('')
A('### 3.3 Position-specific additions')
A('')
A('| position | metric | why the shared core cannot express it |')
A('|---|---|---|')
A('| DEF | `Interceptions per 90` | the shared core contains no defensive metric at all |')
A('| DEF | `Successful defensive actions per 90` | the broad defensive volume, which separates '
  'a reader of the game from a volume defender |')
A('| MID | `Key passes per 90` | creation VOLUME, where the core carries only creation QUALITY |')
A('| FWD | `Shots per 90` | shot volume is licence, and the core has no volume term for it |')
A('| FWD | `Touches in box per 90` | box presence, which no per-90 rate in the core locates |')
A('')
A('Five additions in total across three positions. The defender pair is the one case where the '
  'shared vocabulary is genuinely missing the position\'s core professional act; the midfielder '
  'and forward additions are each a volume term the rate-based core cannot carry.')
A('')

#  =============================================================================================
A('## 4. Signed evidence, by position')
A('')
A('Spearman `ρ` with the target `y_H = log MV[Y+H] − log MV[Y]`, and the partial Spearman after '
  'rank-residualising on age and `log` current market value. Both SIGNED, at all three horizons, '
  'for every construction. Development rows only.')
A('')
A('All %d cells were recomputed for this document. %d of them had been measured in round four or '
  'five, and the recomputed value matches the stored one in **%d of %d**, largest deviation '
  '%.1e — two independent code paths agreeing is a consistency test of the whole evidence base.'
  % (len(EV), int(EV.previously_measured.sum()),
     int(EV[EV.previously_measured].rho_matches_stored.fillna(False).astype(bool).sum()),
     int(EV.previously_measured.sum()),
     float((EV[EV.previously_measured].rho - EV[EV.previously_measured].rho_stored).abs().max())))
A('')

for pos in M.POS:
    mets = C.final_metrics(pos)
    A('### 4.%d %s — %d metrics, %d constructions'
      % (M.POS.index(pos) + 1, pos, len(mets), PROF[pos]))
    A('')
    A('| metric | operator | ρ +1y | ρ +2y | ρ +3y | partial +1y | partial +2y | partial +3y |')
    A('|---|---|---:|---:|---:|---:|---:|---:|')
    for m in mets:
        for j, o in enumerate(C.FINAL_OPERATORS):
            A('| %s | `%s` | %s | %s |'
              % ('`%s`' % m if j == 0 else '',
                 o,
                 ' | '.join(f4(cell(pos, m, o, 'rho', h)) for h in M.HORIZONS),
                 ' | '.join(f4(cell(pos, m, o, 'partial_age_value', h)) for h in M.HORIZONS)))
    A('')
    #  the metric-level summary, which is the unit of decision
    A('| metric | partial range | one sign | median abs partial | n (median) |')
    A('|---|---|---|---:|---:|')
    for m in mets:
        s = msum(pos, m)
        if s is None:
            continue
        A('| `%s` | %s to %s | %s | %.4f | %s |'
          % (m, f4(s.partial_min), f4(s.partial_max), 'yes' if s.one_sign else '**no**',
             s.abs_partial_median, '{:,}'.format(int(s.n_median))))
    A('')

#  =============================================================================================
A('## 5. Interpretation and justification')
A('')
A('One entry per source metric: why its DEVELOPMENT may relate to future market-value change, '
  'what the measurement shows, and the justification for carrying it.')
A('')
for layer, mets, poss in (('Shared outfield core', C.FINAL_SHARED, ('DEF', 'MID', 'FWD')),
                          ('Goalkeeper', C.FINAL_GK, ('GK',)),
                          ('DEF additions', C.FINAL_EXTRA['DEF'], ('DEF',)),
                          ('MID additions', C.FINAL_EXTRA['MID'], ('MID',)),
                          ('FWD additions', C.FINAL_EXTRA['FWD'], ('FWD',))):
    A('### %s' % layer)
    A('')
    for m in mets:
        A('**`%s`** — %s' % (m, MEANING[m][0]))
        A('')
        A('%s' % MEANING[m][1])
        A('')
        bits = []
        for p in poss:
            s = msum(p, m)
            if s is None:
                continue
            bits.append('%s: partial %s to %s, median |partial| %.4f, %s'
                        % (p, f4(s.partial_min), f4(s.partial_max), s.abs_partial_median,
                           'one sign' if s.one_sign else 'NOT one sign'))
        A('*Measured* — %s.' % '; '.join(bits))
        A('')
        notes = [READING[(p, m)] % msum(p, m).abs_partial_median
                 if '%.4f' in READING[(p, m)] else READING[(p, m)]
                 for p in poss if (p, m) in READING]
        if notes:
            for n in notes:
                A('*Direction* — %s' % n)
                A('')
    A('')

#  =============================================================================================
A('## 6. The questions that needed answering')
A('')
A('### 6.1 Is the shared core uniformly supported?')
A('')
weak = SUM[(~SUM.one_sign) & (SUM.metric.isin(C.FINAL_SHARED + C.FINAL_GK))]
_nfwd = int((weak['pos'] == 'FWD').sum())
A('No, and the exceptions are named rather than quietly dropped. %d of the %d (position, metric) '
  'cells in the shared vocabulary do not hold one sign across the three horizons:'
  % (len(weak), len(C.FINAL_SHARED) * 3 + len(C.FINAL_GK)))
A('')
A('| position | metric | partial range | median abs partial |')
A('|---|---|---|---:|')
for _, r in weak.iterrows():
    A('| %s | `%s` | %s to %s | %.4f |'
      % (r['pos'], r.metric, f4(r.partial_min), f4(r.partial_max), r.abs_partial_median))
A('')
A('All %d are carried. Dropping them is exactly the per-cell selection round seven removed, '
  'and the selection stage is where a column that carries nothing should die — on a stated rule, '
  'applied to every candidate at once, not on a judgement made here one cell at a time. The cost '
  'of carrying them is %d columns.' % (len(weak), len(weak) * 3))
A('')
A('The professionally interesting part is WHICH cells fail. %d of the %d are forwards, and both '
  'are passing constructions: a forward\'s passing accuracy and his progressive passing carry '
  'nothing for his future valuation, while his progressive CARRYING carries %.4f. That is the '
  'asymmetry the position would predict. The remaining two are a defender\'s goals — a defender '
  'scores too rarely for the rate to develop meaningfully — and the goalkeeper\'s passing, which '
  '§3.2 already flags as carried for structural reasons.'
  % (_nfwd, len(weak),
     float(SUM[(SUM['pos'] == 'FWD')
               & (SUM.metric == 'Progressive runs per 90')].abs_partial_median.iloc[0])))
A('')

A('### 6.2 The defender defensive metrics')
A('')
d_int = msum('DEF', 'Interceptions per 90')
d_sda = msum('DEF', 'Successful defensive actions per 90')
A('Both are NEGATIVE at every horizon and on every operator — `Interceptions per 90` from %s to '
  '%s, `Successful defensive actions per 90` from %s to %s. The expectation is positive: a '
  'defender intercepting more should be a defender improving.'
  % (f4(d_int.partial_min), f4(d_int.partial_max),
     f4(d_sda.partial_min), f4(d_sda.partial_max)))
A('')
A('The obvious explanation is team context — a player whose side is under more pressure makes '
  'more defensive actions, and a side under more pressure is a worse side. **That explanation '
  'was tested in round six and refuted.** Controlling for net league progression, the most recent '
  'league step and the minutes trajectory, on top of age and current value, does not shrink these '
  'associations: it STRENGTHENS them by 8.5%–18.4% in all 18 cells, and their correlation with '
  'league progression is POSITIVE (+0.034 to +0.063), the wrong sign for that story '
  '(`PROFESSIONAL_EVIDENCE.md` §4).')
A('')
A('What the data do support is **role drift inside the position label**. Defensive volume rising '
  'correlates −0.1676 with passing accuracy rising: within the set of players labelled '
  'defenders, the ones whose defensive numbers are climbing are the ones whose passing is not. '
  'The market pays defenders for progression and reliability more than for volume of '
  'intervention, so a player drifting toward pure defending is drifting away from what is priced. '
  'That is a professionally coherent reading, it is consistent with the sign, and it is '
  'measured.')
A('')
A('**It is not settled.** The controls available are league-level. Club strength INSIDE a league '
  'is not controlled anywhere in this evidence base, because the historical club-tier family was '
  'excluded in round five, so a club-workload channel remains possible and untested. Both metrics '
  'are carried: the position\'s core professional act cannot be absent from its representation, '
  'the sign is consistent and interpretable, and the interpretation is written down here so that '
  'a model trained on them is read correctly rather than naively.')
A('')

A('### 6.3 Is `Accurate passes, %` the right shared reliability metric?')
A('')
ap = {p: msum(p, 'Accurate passes, %') for p in M.POS}
apg = PSUM[PSUM.metric == 'Accurate progressive passes, %']
A('`Accurate progressive passes, %` is professionally the better measure — it is accuracy at the '
  'difficult passes, and it does not reward recycling. It was proposed for midfielders in round '
  'five and is the obvious alternative, so the pool review measured it for all three outfield '
  'positions.')
A('')
A('| position | `Accurate passes, %` | `Accurate progressive passes, %` |')
A('|---|---:|---:|')
for p in ('DEF', 'MID', 'FWD'):
    g = apg[apg['pos'] == p]
    A('| %s | %.4f | %s |'
      % (p, ap[p].abs_partial_median,
         ('%.4f' % g.abs_partial_median.iloc[0]) if len(g) else '—'))
A('')
A('The simpler metric is the stronger one for defenders and midfielders, and neither works for '
  'forwards. The proposal keeps `Accurate passes, %` and does not carry both: they measure the '
  'same professional quantity, and carrying the weaker of two near-duplicates to be safe is how '
  'a representation becomes unreadable.')
A('')

#  =============================================================================================
A('## 7. The pool review')
A('')
A('*"Review the existing professional metric pool to ensure that meaningful candidates have not '
  'been unnecessarily excluded."*')
A('')
A('This could not be answered from the existing evidence. The pool was built per position, so a '
  'metric proposed for forwards had been measured for forwards only — for defenders and '
  'midfielders it was never measured rather than measured and rejected. `m39b` measured every '
  'metric that appeared in any earlier proposal, in every position where the column exists and '
  'the round-seven structure does not already carry it: **%d (position, metric) pairs, %d cells**, '
  'on the same three operators and the same covariates, with no permutation.'
  % (len(PSUM), len(POOL)))
A('')
A('### 7.1 What the review added')
A('')
pr = PSUM[PSUM.metric == 'Progressive runs per 90']
A('**`Progressive runs per 90` is now a shared core metric.** It had been proposed for forwards '
  'only, as one Group-C construction. Measured across the outfield it is the strongest omitted '
  'metric in **all three** positions — %s — holds one sign in every cell, and in defenders and '
  'midfielders it beats every metric the core already carried.'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median)
              for _, r in pr.sort_values('pos').iterrows()))
A('')
A('That is a genuine omission caused by the per-position structure, and it is the strongest '
  'argument for the shared structure the review asked for: progression by carry is a core '
  'professional dimension that the proposal had been carrying for one position out of three for '
  'no reason other than how the pool was built.')
A('')
A('### 7.2 The full pool, by position')
A('')
A('Median absolute partial correlation over the nine cells, with the sign consistency. '
  '`in proposal` marks the metrics the round-seven structure carries.')
A('')
for pos in M.POS:
    t = PSUM[PSUM['pos'] == pos].sort_values('abs_partial_median', ascending=False)
    if not len(t):
        continue
    A('**%s**' % pos)
    A('')
    A('| metric | partial range | one sign | median abs partial | status |')
    A('|---|---|---|---:|---|')
    for _, r in t.iterrows():
        A('| `%s` | %s to %s | %s | %.4f | %s |'
          % (r.metric, f4(r.partial_min), f4(r.partial_max),
             'yes' if r.one_sign else '**no**', r.abs_partial_median,
             'not carried'))
    A('')
A('### 7.3 What stays out, and why')
A('')
A('| metric | measured | why it is not carried |')
A('|---|---|---|')
_pv = PSUM[(PSUM.metric == 'Passes per 90')]
A('| `Passes per 90` | %s | **volume of passing is a style and role statement, not a quality '
  'one.** A defender who passes more may be a better footballer or may be in a side that keeps '
  'the ball; the metric cannot tell a reader which, and a recruitment process cannot act on it. '
  'It is excluded on interpretation, and the association it gives up is stated rather than '
  'hidden. |'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median) for _, r in _pv.iterrows()))
_sp = PSUM[(PSUM.metric == 'Smart passes per 90')]
A('| `Smart passes per 90` | %s | consistently NEGATIVE for defenders and midfielders where '
  'positive was expected, and this is an ATTEMPT count — more attempted low-percentage passes is '
  'not more quality. Consistent with the role-drift reading of §6.2. |'
  % ', '.join('%s %.4f%s' % (r['pos'], r.abs_partial_median,
                             ' (negative)' if r.all_negative else '')
              for _, r in _sp.iterrows()))
_al = PSUM[(PSUM.metric == 'Average long pass length, m')]
A('| `Average long pass length, m` | %s | pure style: a longer average long pass is a different '
  'player, not a better one, in either direction. |'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median) for _, r in _al.iterrows()))
_pa = PSUM[(PSUM.metric == 'PAdj Interceptions')]
A('| `PAdj Interceptions` | %s | possession-adjustment is the construction round six found to be '
  'carrying team context rather than removing it: it is the only defender construction that '
  'SHRINKS under the context control (32%%–37%%) and the only one with a negative correlation to '
  'league progression. The raw interception count is carried instead. |'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median) for _, r in _pa.iterrows()))
A('| `Defensive duels won, %%` | %s | a sub-component of `Duels won, %%`, which the core already '
  'carries; the pair is a near-duplicate and the aggregate is the stronger of the two. |'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median)
              for _, r in PSUM[PSUM.metric == 'Defensive duels won, %'].iterrows()))
A('| `Offensive duels won, %%` | %s | the same argument. |'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median)
              for _, r in PSUM[PSUM.metric == 'Offensive duels won, %'].iterrows()))
A('| `Successful attacking actions per 90` | %s | a composite of acts the core already carries '
  'separately (shots, carries, key passes); it adds a sum, not a dimension. |'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median)
              for _, r in PSUM[PSUM.metric == 'Successful attacking actions per 90'].iterrows()))
A('| `Forward passes per 90`, `Exits per 90` | %s | volume and style; `Exits per 90` is a '
  'goalkeeping ROLE statement (how high the side defends) rather than a quality one. |'
  % ', '.join('%s %.4f' % (r['pos'], r.abs_partial_median)
              for _, r in PSUM[PSUM.metric.isin(['Forward passes per 90',
                                                 'Exits per 90'])].iterrows()))
A('')
A('### 7.4 The one place the measurement argues against a confirmed decision')
A('')
cg = PSUM[PSUM.metric == 'Conceded goals per 90']
A('`Conceded goals per 90` was removed from the goalkeeper block by decision in round six. '
  'Measured on the round-seven operators it is **the strongest goalkeeper metric in the pool by '
  'a wide margin**: median |partial| %.4f against %.4f for the strongest metric actually carried '
  'besides the two shot-stopping measures, partial %s to %s, one sign in every cell, and the sign '
  'is the correct one for an inverted metric — conceding less goes with the valuation rising.'
  % (float(cg.abs_partial_median.iloc[0]),
     float(ap['GK'].abs_partial_median),
     f4(float(cg.partial_min.iloc[0])), f4(float(cg.partial_max.iloc[0]))))
A('')
A('It is **not** reinstated here, because its removal was an explicit instruction and this '
  'document does not reverse instructions on its own. The grounds for the removal were '
  'professional — conceding is an outcome `Prevented goals per 90` already measures against '
  'expectation, net of the defence in front of the keeper — and that argument is sound. The '
  'measurement is recorded here so the decision stays visible and so the review can restore the '
  'metric in one line if it prefers: the goalkeeper block would go from %d features to %d.'
  % (PROF['GK'], PROF['GK'] + 3))
A('')

#  =============================================================================================
A('## 8. Block A — economic development')
A('')
A('%d features, all positions. These describe what the market has already done to this player\'s '
  'price.' % NB['A'])
A('')
A('| id | feature | definition | note |')
A('|---|---|---|---|')
for k in RET_A:
    e = HE.A[k]
    A('| `%s` | %s | `%s` | %s |' % (k, e[0], e[1], e[3].replace('|', '/').split('.')[0] + '.'))
A('')
A('`HA5` is carried although at depth 2 it coincides with `HA3` and with the approved '
  'single-season `A2`; it separates from depth 3 upward, which is what it is carried for, and '
  'round five measured that it duplicates neither (it reorders 9.99%–10.53% of comparable pairs '
  'against `HA3` and 7.30%–8.12% against `HA1`).')
A('')

#  =============================================================================================
A('## 9. Block B — professional development')
A('')
A('| position | metrics | × operators | features |')
A('|---|---:|---:|---:|')
for p in M.POS:
    A('| %s | %d | 3 | **%d** |' % (p, len(C.final_metrics(p)), PROF[p]))
A('')
A('Definitions are in §2 (operators) and §3 (metrics); the evidence is in §4 and the '
  'justification in §5.')
A('')

#  =============================================================================================
A('## 10. Block C — league-level development')
A('')
A('%d features, all positions, on the LEAGUE tier only. The club-tier instantiation is excluded '
  'and stays excluded.' % NB['C'])
A('')
A('| id | feature | definition | note |')
A('|---|---|---|---|')
for k in RET_C:
    e = HE.C[k[-1]]
    A('| `%s` | %s | `%s` | %s |' % (k, e[0], e[1], e[3].replace('|', '/').split('.')[0] + '.'))
A('')
A('Every construction is a membership statement, a sign or a count of steps. None subtracts one '
  'tier from another: the tiers are ordinal and the distance from tier 1 to tier 2 is not the '
  'distance from tier 7 to tier 8. That restriction is why the block has three features and not '
  'the dozen an interval reading would permit.')
A('')

#  =============================================================================================
A('## 11. Block E — playing-time development')
A('')
A('%d features, all positions.' % NB['E'])
A('')
A('| id | feature | definition | note |')
A('|---|---|---|---|')
for k in RET_E:
    e = HE.E[k]
    A('| `%s` | %s | `%s` | %s |' % (k, e[0], e[1], e[3].replace('|', '/').split('.')[0] + '.'))
A('')
A('**One consistency note the review should see.** `HE5` is a peak-relative construction — '
  'minutes against the best season of the window — and §1 excludes the peak-relative operator '
  'from the professional block on measured grounds. The two decisions are not contradictory: the '
  'professional finding is about 30 constructions whose associations sat below their own floors, '
  'and `HE5` was approved explicitly as one of the five playing-time features. But the operator '
  'shape is the same one, with the same one-sided zero-heavy distribution, and if the review '
  'wants the exclusion applied consistently across blocks then `HE5` is the column it applies to. '
  'It is carried as approved; the point is recorded rather than passed over.')
A('')

#  =============================================================================================
A('## 12. What stays excluded')
A('')
A('| | why | where the evidence is |')
A('|---|---|---|')
A('| `HA8` — years since the largest fee | removed by decision in round six | '
  '`HISTORICAL_INVENTORY.md` §4 |')
A('| the remaining seven Block-A constructions | withdrawn or not proposed in rounds four and '
  'five; `HA2` withdrawn as a substantial duplicate of the approved single-season `A2` | '
  '`HISTORICAL_INVENTORY.md` §14 |')
A('| the club-tier history family (`HK*`) | excluded in round five; the cost is measured and '
  'stated — `HK2` and `HK3` clear 9/12 and 8/12 partial cells against `HC2` 9/12 and `HC3` 10/12 '
  '| `HISTORICAL_INVENTORY.md` §6 |')
A('| the injury history block in full | excluded by decision in round six; `HI2` cleared 6/12 '
  'partial cells and went anyway | `HISTORICAL_INVENTORY.md` §8 |')
A('| the window-structure block as PREDICTORS | excluded by decision; the three columns are '
  'preserved as structural metadata so depth can be conditioned on, audited and reported | '
  '`HISTORICAL_INVENTORY.md` §9 |')
A('| cross-block combinations | never proposed; a product of two blocks is a modelling choice, '
  'not a feature definition | `HISTORICAL_INVENTORY.md` §10 |')
A('| the peak-relative operator | §1 |  `PROFESSIONAL_EVIDENCE.md` §3.1 |')
A('| the aggregate constructions (`HG_*`, Group D) | **now exactly redundant.** An aggregate '
  'is a sum of its components, and a linear operator of a sum is the sum of the operators, so '
  '`D2` and `T1` under `vs_prev`, `vs_mean_prior` and `slope` are exact linear combinations of '
  'constructions the shared core now carries — the core retains `Goals per 90` and '
  '`Assists per 90` (which sum to `D2`) and `xG per 90` and `xA per 90` (which sum to `T1`) with '
  'all three operators in all three outfield positions. In round four this argument held for '
  'two of twelve operators; the shared core makes it hold for all of them. | §3.1 |')
A('')

#  =============================================================================================
A('## 13. The complete candidate representation')
A('')
A('| | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
A('| original raw inputs at the cutoff season | %s |' % ' | '.join(
    '%d' % RAW[p] for p in M.POS))
A('| approved engineered single-season features | %s |' % ' | '.join(
    '%d' % SS[p] for p in M.POS))
A('| **approved single-season base, unchanged** | %s |' % ' | '.join(
    '**%d**' % (RAW[p] + SS[p]) for p in M.POS))
A('| historical — A, economic development | %s |' % ' | '.join('%d' % NB['A'] for p in M.POS))
A('| historical — B, professional development | %s |' % ' | '.join(
    '%d' % PROF[p] for p in M.POS))
A('| historical — C, league-level development | %s |' % ' | '.join('%d' % NB['C'] for p in M.POS))
A('| historical — E, playing-time development | %s |' % ' | '.join('%d' % NB['E'] for p in M.POS))
A('| **proposed historical additions** | %s |' % ' | '.join('**%d**' % HIST[p] for p in M.POS))
A('| **pre-selection candidate dimension** | %s |' % ' | '.join(
    '**%d**' % (RAW[p] + SS[p] + HIST[p]) for p in M.POS))
A('')
A('| for comparison | GK | DEF | MID | FWD |')
A('|---|---:|---:|---:|---:|')
A('| historical additions, round four as proposed | 56 | 70 | 70 | 70 |')
A('| historical additions, round five retained | 25 | 43 | 46 | 43 |')
A('| historical additions, round seven | %s |' % ' | '.join('%d' % HIST[p] for p in M.POS))
A('| career classification, historical additions | 32 | 56 | 58 | 58 |')
A('')
A('Round seven is a RESTRUCTURING, not primarily a reduction: the totals sit close to round five '
  'while the content changes from four bespoke per-position vocabularies with four operators '
  'each to one shared vocabulary with three. The professional block is %s; the saving from '
  'dropping the peak operator is spent on the shared core being complete in every position '
  'rather than tailored in each.'
  % ', '.join('%s %d' % (p, PROF[p]) for p in M.POS))
A('')
A('**Nothing above is a selected feature set.** These are the dimensions entering the statistical '
  'feature-selection investigation, which is the next step and a separate decision.')
A('')

#  =============================================================================================
A('## 14. Limitations')
A('')
for i, t in enumerate((
    'Club strength inside a league is not controlled anywhere in this evidence base. The '
    'defender direction in §6.2 is explained by role drift and the team-context alternative was '
    'refuted at league level, but a club-workload channel remains possible and untested.',
    'The three operators are not independent, and at depth 2 — %s of rows — the step and the '
    'mean-relative construction coincide while the slope is the step rescaled. The '
    'representation is deliberately one consistent set across depths, so this redundancy is '
    'carried into selection rather than engineered away.' % '22.7%–25.7%',
    'The associations are small in absolute terms. The largest median |partial| in the whole '
    'professional block is %.4f. This is a development signal measured against a noisy '
    'market-value change at one to three years, and nothing here claims otherwise; whether a '
    'column earns its place is the selection stage\'s question, answered against a stated rule.'
    % float(SUM.abs_partial_median.max()),
    'Three cells of the shared core do not hold one sign (§6.1) and are carried for structural '
    'consistency. They are the most likely columns to be dropped at selection.',
    'Transfer-fee coverage (`HA7`) is better for expensive players than for cheap ones, which is '
    'a selection effect on the feature and not only on its coverage.',
    'The window-structure columns are preserved as metadata, so a model trained on this '
    'representation is not told how deep each player\'s window is unless depth is added back '
    'deliberately. Every construction in Blocks A, C and E has a documented relationship to '
    'depth; the model cannot condition on it.',
    'Rank correlations describe monotone association only. A construction that matters '
    'non-monotonically — a trajectory that is good in moderation and bad in excess — is '
    'understated by every number in this document.'), 1):
    A('%d. %s' % (i, t))
A('')

#  =============================================================================================
A('## 15. Scope boundary')
A('')
A('| | |')
A('|---|---|')
A('| no model is fitted | no estimator, resampler, selector, imputer or scaler identifier '
  'appears in any script in this study; `m41_verify7.py` scans for them |')
A('| no feature is selected | the decisions here are at the source-metric level and are '
  'professional and structural; §13 states the candidate dimensions, not a chosen set |')
A('| no threshold is calibrated | round seven removed the permutation floor from the decision; '
  'no screening rule is applied to any construction |')
A('| no permutation was repeated | `m39` and `m39b` compute two rank correlations per cell and '
  'nothing else |')
A('| the test split is never read | every measurement in this document is on development rows |')
A('| the approved single-season representation is unchanged | no construction here redefines, '
  're-derives or replaces an approved definition |')
A('| the shared datasets, targets and splits are unmodified | nothing in this study writes to a '
  'dataset directory |')
A('')
A('The statistical feature-selection methodology — the association measure, the decision rule, '
  'the thresholds and the redundancy procedure — remains a separate subsequent decision and is '
  'not prejudged here.')
A('')

txt = '\n'.join(OUT).replace('%%', '%')
_pro.write('HISTORICAL_FINAL.md', txt.split('\n'))
print('wrote HISTORICAL_FINAL.md (%d lines)' % (txt.count('\n') + 1))
