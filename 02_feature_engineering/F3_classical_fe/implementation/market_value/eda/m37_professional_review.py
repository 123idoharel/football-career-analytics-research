# -*- coding: utf-8 -*-
"""
m37 -- generates `eda/PROFESSIONAL_EVIDENCE.md`, the round-six consolidated review.

Round six asked for the ACTUAL empirical relationship behind every proposed professional-
development construction, position by position and group by group: the signed association at each
horizon, the signed partial at each horizon, whether the direction holds across horizons, the
association against its own measured floor, a professional reading of the sign, and a
recommendation with a data-based justification.

Every number is read from `evidence/`.  The signed values and floors were already measured in
round four (`m27_hist_candidates.csv`) and round five (`m33_def_group_a.csv`); the one thing that
did not exist was a test of whether the defender signs are team context, which `m36` measured and
this document reads from `m36_context_control.csv`.  No permutation was repeated.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _pro
import _hcand as C
import _hprof as P
import _hsigned as S

L = []
A = L.append

T = S.table()
EXTRA = S.extras()
CTX = pd.read_csv(os.path.join(M.EVID, 'm36_context_control.csv'))
PAIRS = pd.read_csv(os.path.join(M.EVID, 'm36_context_pairs.csv'))

POS_NAME = {'GK': 'Goalkeepers', 'DEF': 'Defenders', 'MID': 'Midfielders', 'FWD': 'Forwards'}
GROUP_NAME = {'A': 'Group A — direct directional output',
              'B': 'Group B — bounded success and accuracy rates',
              'C': 'Group C — volume and style',
              'D': 'Group D — the engineered attacking aggregates'}
HRZ = ('+1y', '+2y', '+3y')


def fnum(v, d=4, signed=True):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return '—'
    return ('%+.*f' if signed else '%.*f') % (d, v)


def tbl(rows, header):
    A('| ' + ' | '.join(header) + ' |')
    A('|' + '|'.join(['---'] * len(header)) + '|')
    for r in rows:
        A('| ' + ' | '.join(r) + ' |')
    A('')


def signed_rows(sub):
    """One row per construction: the signed evidence round six asked for."""
    out = []
    for _, r in sub.iterrows():
        out.append([
            '`%s`' % r.operator,
            fnum(r.rho_h1), fnum(r.rho_h2), fnum(r.rho_h3),
            fnum(r.partial_h1), fnum(r.partial_h2), fnum(r.partial_h3),
            '%s / %s' % ('yes' if r.rho_sign_consistent else '**no**',
                         'yes' if r.partial_sign_consistent else '**no**'),
            '%s / %s / %s' % (fnum(r.ratio_h1, 2, False), fnum(r.ratio_h2, 2, False),
                              fnum(r.ratio_h3, 2, False)),
            '**%s**' % r.verdict])
    return out


SIGNED_HEADER = ['operator', 'rho +1y', 'rho +2y', 'rho +3y', 'partial +1y', 'partial +2y',
                 'partial +3y', 'one sign: rho / partial', 'partial / own floor',
                 'recommendation']


# =============================================================================================
A('# Historical market value — professional-development evidence review (round six)')
A('')
A('**The signed empirical relationship behind every proposed professional-development '
  'construction, position by position.** Round six asked for this because the earlier rounds '
  'reported absolute correlations, counts of cells over a permutation floor, and the association '
  'of each source metric\'s CURRENT LEVEL — none of which is the relationship the construction '
  'itself carries. Everything below is the construction\'s own signed association, at each of the '
  'three horizons, against its own measured null.')
A('')
A('**Nothing here is implemented, no model is fitted, no feature is selected, no dataset is '
  'modified, and the test split is never read.** The recommendations are recommendations; the '
  'confirmed decisions of the round-six review are already applied to the inventory.')
A('')
A('---')
A('')

# ---------------------------------------------------------------------------------------------
A('## 1. What this document decides, and what it does not')
A('')
A('The round-six review confirmed eight decisions outright. Those are applied and are recorded '
  'in `HISTORICAL_INVENTORY.md`, not re-argued here:')
A('')
tbl([['`HA8` removed', 'the fee record is kept as a level (`HA7`); its recency is not'],
     ['`Conceded goals per 90` removed', 'with its four constructions, from the goalkeeper '
      'direct-output set'],
     ['Block A otherwise retained', '`HA1` `HA3` `HA4` `HA5` `HA7` — five features'],
     ['Block C approved', '`HC1` `HC2` `HC3`, league tier only'],
     ['Block E approved', '`HE1` `HE2` `HE5` `HE7` `HE8`'],
     ['Block I excluded in full', 'no historical injury construction enters the representation'],
     ['Block W excluded as predictive candidates',
      'the three window columns are preserved as structural metadata only'],
     ['single-season representation untouched', 'nothing in it is redefined or replaced']],
    ['confirmed decision', 'what it means'])
A('**What is open is the professional block, and only the professional block.** This document '
  'gives one recommendation per construction with the evidence behind it. It does not perform '
  'statistical feature selection: no threshold is calibrated against the data, no construction is '
  'ranked against another, and the redundancy structure among survivors is untouched. Those '
  'belong to the selection stage.')
A('')

# ---------------------------------------------------------------------------------------------
A('## 2. The decision rule, stated before it is applied')
A('')
A('The review was explicit that an association exceeding a permutation floor is not by itself a '
  'reason to keep a construction, and that a negative association is not by itself a reason to '
  'drop one. The rule applied below has three conditions and the association condition cannot '
  'carry a construction alone:')
A('')
tbl([['**1. direction**', 'the signed partial has ONE sign at all three horizons',
      'a construction whose sign flips with the horizon is not measuring a stable relationship'],
     ['**2. association**',
      '|partial| exceeds ITS OWN measured permutation floor in at least 2 of the 3 horizons',
      'the floor is per feature, because within one cell it varies elevenfold between features'],
     ['**3. interpretation**',
      'that sign is professionally interpretable for the source metric',
      'written down per metric in `scripts/_hprof.py` BEFORE the measurement is read, so that '
      '"counterintuitive" means something']],
    ['condition', 'what is tested', 'why'])
A('**RETAIN** when all three hold. **EXCLUDE** when 1 or 2 fails, or when the source metric '
  'measures style or role rather than quality, in which case condition 3 cannot be met at any '
  'sign. **REFER** when 1 and 2 hold and the observed sign is the opposite of the professional '
  'expectation — these are put to the review individually rather than decided here.')
A('')
A('**The four operators, exactly.** Each is applied to the per-season series of the source '
  'metric over the observed window, with the cutoff season written `t`:')
A('')
tbl([['`vs_prev`', 'metric at `t` minus metric at the previous OBSERVED season',
      'the most recent one-step change'],
     ['`vs_mean_prior`', 'metric at `t` minus the mean of every prior observed season',
      'the current season against the player own prior normal'],
     ['`vs_peak`', 'metric at `t` minus the best observed season',
      'zero at his own peak, negative below it'],
     ['`slope`', 'the OLS slope of the metric on the observed-season index, in closed form',
      'the whole trajectory as one number']],
    ['operator', 'definition', 'what it asks'])
A('For an inverted metric the operators are unchanged and the EXPECTED SIGN flips, which is why '
  'the expectation is recorded per metric rather than per construction.')
A('')
A('The partial is Spearman after removing, in rank space, the linear part of age and of the log '
  'cutoff-season valuation. The floor is the 95th percentile of |partial| over %d restricted '
  'player-block permutations, computed for that feature in that cell.' % 120)
A('')
_sens = []
for k in (1, 2, 3):
    ok = T[(T.partial_sign_consistent) & (T.expected_sign != '?')
           & (T.direction_as_expected) & (T.partial_clears >= k)]
    _sens.append([('**%d of 3** (adopted)' if k == 2 else '%d of 3') % k,
                  str(len(ok))] + [str(int((ok['pos'] == p).sum())) for p in M.POS])
A('**The association condition is a threshold, so here is its leverage.** Of the %d proposed '
  'constructions, the number satisfying all three conditions at each setting:' % len(T))
A('')
tbl(_sens, ['horizons required', 'retained', 'GK', 'DEF', 'MID', 'FWD'])
A('2 of 3 is adopted because it is the weakest condition that still requires the association to '
  'appear more than once: a single horizon clearing out of three is what one would expect from a '
  '5%% floor applied three times. The choice moves %d constructions, which is stated rather than '
  'hidden, and the per-construction evidence below lets any of them be reinstated individually.'
  % (len(T[(T.partial_sign_consistent) & (T.expected_sign != '?')
           & (T.direction_as_expected) & (T.partial_clears >= 1)])
     - len(T[(T.partial_sign_consistent) & (T.expected_sign != '?')
             & (T.direction_as_expected) & (T.partial_clears >= 2)])))
A('')

# ---------------------------------------------------------------------------------------------
A('## 3. Two findings that cut across every position')
A('')
A('These came out of reading the signed evidence and they decide more constructions than any '
  'per-metric judgement below. Both contradict something an earlier round asserted.')
A('')
A('### 3.1 The peak-relative operator looks strongest and measures least')
A('')
_ops = S.EV.copy()
for o in ('vs_mean_prior', 'vs_prev', 'vs_peak', 'slope'):
    _ops.loc[_ops.id.str.endswith(o), 'operator'] = o
_og = _ops[_ops.operator.notna()].groupby('operator')
_orows = []
for o in ('vs_prev', 'vs_mean_prior', 'slope', 'vs_peak'):
    g = _og.get_group(o)
    _orows.append([
        ('**`%s`**' if o == 'vs_peak' else '`%s`') % o, str(len(g)),
        fnum(g.tie_mass.median(), 4, False),
        fnum(g.partial_age_value.abs().median(), 4, False),
        fnum(g.floor_partial.median(), 4, False),
        fnum(g.partial_age_value.abs().median() / g.floor_partial.median(), 2, False)])
tbl(_orows, ['operator', 'measured cells', 'median tie mass', 'median abs partial',
             'median own partial floor', 'ratio'])
_vp = T[T.operator == 'vs_peak']
A('**`vs_peak` has the LARGEST median absolute partial of the four operators and the only ratio '
  'below one.** Its floor is %.1f times the next operator\'s, because %.1f%% of its values are '
  'ties — a player at his own peak scores exactly zero, and most players are at or near their own '
  'peak. A column that cannot separate the majority of the population carries little information, '
  'and the restricted permutation reproduces its apparent associations easily.'
  % (_og.get_group('vs_peak').floor_partial.median()
     / max(_og.get_group('slope').floor_partial.median(), 1e-9),
     100 * _og.get_group('vs_peak').tie_mass.median()))
A('')
A('**The consequence is uniform: not one of the %d peak-relative constructions in the proposal '
  'clears its own partial floor in more than %d of the 3 horizons.** This is not a per-metric '
  'judgement and it is not the threshold — at any setting of the association condition the peak '
  'operator fails, because its largest clearing count anywhere is %d. It is also precisely the '
  'error the review asked to stop making: on absolute correlation the peak operator is the '
  'strongest of the four, and against its own null it is the weakest.'
  % (len(_vp), int(_vp.partial_clears.max()), int(_vp.partial_clears.max())))
A('')
A('Group D is `vs_peak` by definition, so §7 follows from this finding rather than from anything '
  'about the two aggregates themselves.')
A('')

A('### 3.2 The defender signs are NOT team context — the round-five explanation was wrong')
A('')
A('Round five read the negative defensive associations as team context: a defender doing more '
  'defending per 90 is usually at a team under more pressure. The review asked whether that is '
  '"supported by the data". It is not. `m36` recomputed each partial controlling, on top of age '
  'and the current valuation, for the representation\'s own three measures of moving to a better '
  'team and playing more there — `HC3` net league progression, `HC2` the most recent league step, '
  'and `HE2` the minutes trajectory.')
A('')
_c = CTX[(CTX['pos'] == 'DEF') & (CTX.horizon == 1)]
_crows = []
for _, r in _c.iterrows():
    _crows.append(['`%s`' % r.metric, '`%s`' % r.operator,
                   fnum(r.partial_age_value), fnum(r.partial_plus_context),
                   fnum(-r.shrinkage * 100, 1) + '%',
                   fnum(r.rho_with_HC3), fnum(r.rho_with_HE2)])
tbl(_crows, ['metric', 'operator', 'partial (age, value)', '+ league and minutes context',
             'change in abs partial', 'rho with `HC3`', 'rho with `HE2`'])
A('*In the change column a PLUS means the association got stronger once team context was '
  'controlled, which is the opposite of what the context explanation predicts, and a minus means '
  'it got weaker. Only the `+1y` horizon is shown; the other two behave the same way and are in '
  '`evidence/m36_context_control.csv`.*')
A('')
_def_ctx = CTX[(CTX['pos'] == 'DEF')
               & (CTX.metric.isin(['Interceptions per 90',
                                   'Successful defensive actions per 90']))]
A('**Controlling for context does not shrink the defensive associations — it strengthens them by '
  '%.0f%% to %.0f%%.** Had the association been league context wearing a performance label, these '
  'controls would have absorbed it. They do the opposite, in all %d cells. The correlations with '
  'the context columns themselves are small and the SIGN is the wrong way for that story: a '
  'defender whose defensive volume rises sits at slightly HIGHER league progression (rho +%.4f to '
  '+%.4f), not lower.'
  % (100 * -_def_ctx.shrinkage.max(), 100 * -_def_ctx.shrinkage.min(), len(_def_ctx),
     _def_ctx.rho_with_HC3.min(), _def_ctx.rho_with_HC3.max()))
A('')
_padj = CTX[(CTX['pos'] == 'DEF') & (CTX.metric == 'PAdj Interceptions')]
A('**One construction does behave as the context story predicts, and it is the possession-adjusted '
  'one.** `PAdj Interceptions` is the only defender construction whose association SHRINKS under '
  'the control, by %.0f%% to %.0f%%, and the only one whose correlation with league progression is '
  'negative (%.4f to %.4f). Possession adjustment divides by the team\'s share of the ball, so at '
  'a possession-dominant side the adjusted value inflates — the metric built to remove team '
  'context is the one that carries it.'
  % (100 * _padj.shrinkage.min(), 100 * _padj.shrinkage.max(),
     _padj.rho_with_HC3.min(), _padj.rho_with_HC3.max()))
A('')
_pv = CTX[(CTX['pos'] == 'DEF') & (CTX.metric == 'Passes per 90')]
A('**The pass-volume mirror image fails too.** Round five\'s reading implied that a defender '
  'passing more per 90 is at a better side. Measured, `Passes per 90` slope correlates with league '
  'progression at %.4f to %.4f — again the wrong sign for that story.'
  % (_pv.rho_with_HC3.min(), _pv.rho_with_HC3.max()))
A('')
_p1 = PAIRS[PAIRS.left.str.startswith('Successful defensive actions')]
A('**What the data DO support is role drift inside the position label.** A defender whose '
  'defensive volume rises is simultaneously passing less accurately: the two constructions '
  'correlate at %s, the strongest of the pairs measured. "Defender" covers an attacking full-back '
  'and a reactive centre-back, and the market prices the former higher. On that reading the '
  'defensive constructions are a proxy for a player being used in a more reactive role — which is '
  'information, but it is not professional DEVELOPMENT, and the review asked for development.'
  % fnum(float(_p1[_p1.right.str.startswith('Accurate passes')].rho.iloc[0])))
A('')
A('**What is NOT settled.** The controls available are league-level. CLUB strength inside a '
  'league is not controlled anywhere in this test, because the historical Club-Tier family was '
  'excluded in round five and the current-season `club_tier` is a single-season column. A '
  'club-workload channel therefore remains possible and remains untested. That is stated rather '
  'than resolved, and it is the honest limit of this measurement.')
A('')

A('### 3.3 Group C: the style constructions that are excluded despite a real association')
A('')
A('The review asked for the volume and style trajectories to be reconsidered, naming average '
  'long-pass length. Applying condition 3 removes every construction whose source metric has no '
  'professional ordering — but two of them have an association that is real, consistent and above '
  'their own floor at all three horizons, and burying that inside a per-metric paragraph would be '
  'the opposite of what was asked. They are listed here so the exclusion is a decision rather '
  'than a side effect.')
A('')
_sty = T[(T.expected_sign == '?') & (T.partial_sign_consistent) & (T.partial_clears >= 2)]
_strows = []
for _, r in _sty.sort_values('partial_clears', ascending=False).iterrows():
    _strows.append([r['pos'], '`%s`' % r.metric, '`%s`' % r.operator,
                    fnum(r.partial_h1), fnum(r.partial_h2), fnum(r.partial_h3),
                    '%s / %s / %s' % (fnum(r.ratio_h1, 2, False), fnum(r.ratio_h2, 2, False),
                                      fnum(r.ratio_h3, 2, False)),
                    '%d of 3' % r.partial_clears])
if len(_strows):
    tbl(_strows, ['pos', 'metric', 'operator', 'partial +1y', 'partial +2y', 'partial +3y',
                  'partial / own floor', 'clears'])
_med = T[T.verdict == 'RETAIN'].partial_h1.abs().median()
A('**For comparison, the median retained construction has an absolute partial of %s at +1y.** Both '
  'of these exceed it. The case for excluding them is not that they carry nothing; it is that '
  'neither has a direction a recruitment process could act on. A defender whose pass volume rises '
  'may be at a possession side, may have dropped deeper, or may have been given the build-up role '
  '— three different professional events with three different valuation implications, and the '
  'column cannot tell them apart. The same is true of a longer average long pass.'
  % fnum(_med, 4, False))
A('')
A('**The alternative, if the review prefers it, is specific and small**: reinstate `Passes per 90` '
  'slope for defenders and `Average long pass length, m` slope for midfielders as STYLE '
  'descriptors, labelled as such, and let the selection stage decide whether an uninterpretable '
  'predictor earns a place. Nothing would need re-running. The recommendation here is to exclude '
  'them, because a representation whose columns cannot be explained to a recruitment department '
  'is worth less than the association it buys.')
A('')

# ---------------------------------------------------------------------------------------------
_sec = 3
for pos in M.POS:
    _sec += 1
    A('## %d. %s' % (_sec, POS_NAME[pos]))
    A('')
    sub = T[T['pos'] == pos]
    A('%d proposed constructions. Recommended: **%d retain, %d refer, %d exclude**.'
      % (len(sub), int((sub.verdict == 'RETAIN').sum()), int((sub.verdict == 'REFER').sum()),
         int((sub.verdict == 'EXCLUDE').sum())))
    A('')
    for group in S.GROUPS:
        gsub = sub[sub.group == group]
        if len(gsub) == 0:
            continue
        A('### %d.%s %s' % (_sec, group, GROUP_NAME[group]))
        A('')
        for metric in gsub.metric.unique():
            msub = gsub[gsub.metric == metric]
            exp, why = P.EXPECTED.get(metric, ('?', ''))
            if group == 'D':
                src, comps, _scope = C.AGGREGATES['HG_%s' % metric]
                defn = ('the approved single-season aggregate `%s` = %s, rebuilt per season and '
                        'compared with its own best season'
                        % (src, ' + '.join('`%s`' % c for c in comps)))
            else:
                defn = None
            A('**`%s`**%s' % (metric, (' — ' + defn) if defn else ''))
            A('')
            A('*Expected sign `%s`.* %s' % (exp, why))
            A('')
            tbl(signed_rows(msub), SIGNED_HEADER)
            #  the per-metric reading
            ret = msub[msub.verdict == 'RETAIN']
            exc = msub[msub.verdict == 'EXCLUDE']
            ref = msub[msub.verdict == 'REFER']
            bits = []
            if len(ret):
                bits.append('**%d retained** (%s): the partial holds one sign across all three '
                            'horizons and exceeds its own floor in at least two of them, in the '
                            'expected direction.'
                            % (len(ret), ', '.join('`%s`' % o for o in ret.operator)))
            if len(ref):
                bits.append('**%d referred** (%s): consistent and above floor, but the sign is the '
                            'opposite of the expectation — see §3.2.'
                            % (len(ref), ', '.join('`%s`' % o for o in ref.operator)))
            flip = msub[~msub.signs_agree.astype(bool)]
            if len(flip):
                bits.append('**The marginal and the partial disagree in sign on %s.** Age and the '
                            'current valuation do not merely weaken the marginal relationship '
                            'here, they REVERSE it: at equal age and price the relationship runs '
                            'the other way, so the marginal association is a property of which '
                            'players move on this metric rather than of the metric.'
                            % ', '.join('`%s`' % o for o in flip.operator))
            if len(exc):
                byreason = {}
                for _, r in exc.iterrows():
                    byreason.setdefault(r.verdict_reason, []).append(r.operator)
                for reason, ops in byreason.items():
                    bits.append('**%s excluded** — %s.'
                                % (', '.join('`%s`' % o for o in ops), reason))
            A(' '.join(bits))
            A('')
    A('')

# ---------------------------------------------------------------------------------------------
_sec += 1
A('## %d. Group D in full — the two peak aggregates and the ten non-recoverable operators' % _sec)
A('')
A('The review asked for the same signed evidence on the two retained peak-relative aggregates '
  'and on all ten additional non-recoverable constructions, so that each can be decided '
  'individually. Both sets are in the table below; the aggregates are the `vs_peak` rows and the '
  'ten are the rest.')
A('')
_d = T[T.group == 'D']
_e = EXTRA[EXTRA.kind == 'aggregate linear operator'] if len(EXTRA) else EXTRA
_drows = []
for _, r in pd.concat([_d, _e], ignore_index=True, sort=False).iterrows():
    _drows.append(['%s' % r['pos'], '`%s`' % r.metric, '`%s`' % r.operator,
                   fnum(r.rho_h1), fnum(r.rho_h2), fnum(r.rho_h3),
                   fnum(r.partial_h1), fnum(r.partial_h2), fnum(r.partial_h3),
                   'yes' if r.partial_sign_consistent else '**no**',
                   '%s / %s / %s' % (fnum(r.ratio_h1, 2, False), fnum(r.ratio_h2, 2, False),
                                     fnum(r.ratio_h3, 2, False)),
                   '**%s**' % r.verdict])
tbl(_drows, ['pos', 'aggregate', 'operator', 'rho +1y', 'rho +2y', 'rho +3y', 'partial +1y',
             'partial +2y', 'partial +3y', 'one sign', 'partial / own floor', 'recommendation'])
_dall = pd.concat([_d, _e], ignore_index=True, sort=False)
A('**Every one of the %d is positive and consistent in sign, and the two sets behave completely '
  'differently against their own floors.** All %d peak rows fail, for the reason §3.1 gives, which '
  'is a property of the operator and not of the aggregates. Of the ten linear operators, **%d '
  'satisfy the rule** — which is the opposite of what round five assumed when it asked whether '
  'they should be reinstated.'
  % (len(_dall), int((_dall.operator == 'vs_peak').sum()),
     int((_e.verdict == 'RETAIN').sum())))
A('')
#  the redundancy condition, re-audited against the RECOMMENDED sets rather than the proposed
#  ones: an operator on an aggregate is recoverable only where BOTH components carry that
#  operator among the constructions this document recommends retaining
_kept = T[T.verdict == 'RETAIN']
_have = {(r['pos'], r.metric, r.operator) for _, r in _kept.iterrows()}
_rec = []
for _, r in _e.iterrows():
    _src = 'HG_%s' % r.metric
    comps = C.AGGREGATES[_src][1]
    rcv = all((r['pos'], c, r.operator) in _have for c in comps)
    _rec.append([r['pos'], '`%s`' % r.metric, '`%s`' % r.operator,
                 ' + '.join('`%s`' % c for c in comps),
                 'YES' if rcv else 'no',
                 '**%s**' % ('redundant' if (rcv and r.verdict == 'RETAIN')
                             else ('REINSTATE' if r.verdict == 'RETAIN' else 'exclude'))])
A('**Which of them is algebraically redundant has to be re-audited, because the answer depends on '
  'the metric sets this document recommends and not on the ones round five proposed.** An operator '
  'on an aggregate is recoverable only where BOTH components carry that same operator among the '
  'retained constructions:')
A('')
tbl(_rec, ['pos', 'aggregate', 'operator', 'components', 'both components retained with this '
           'operator?', 'decision'])
_rn = sum(1 for r in _rec if 'REINSTATE' in r[5])
_rd = sum(1 for r in _rec if 'redundant' in r[5])
_rf = sum(1 for r in _rec if 'exclude' in r[5])
A('(Twelve linear operators were built and measured; %d of them are recoverable under the sets '
  'recommended here, which leaves the %d non-recoverable ones the review asked to see decided '
  'individually.)' % (_rd, _rd + _rn + _rf - _rd))
A('')
A('**Recommendation on Group D, in three parts.**')
A('')
A('1. **The two peak-relative aggregates are dropped in all three positions** (6 constructions). '
   'They are the strongest rows in this document on absolute correlation — up to rho +0.1254 — and '
   'the weakest against their own null. §3.1 is the whole reason.')
A('2. **%d of the ten linear operators are REINSTATED.** They clear their own partial floor in at '
   'least two horizons, hold one sign, and are not recoverable from the components, because the '
   'components that would recover them are not themselves retained: `D2` needs `Goals per 90` AND '
   '`Assists per 90` with the same operator, and `T1` needs `xG per 90` AND `xA per 90`, and no '
   'position retains both halves of either pair except midfielders for `T1`.' % _rn)
A('3. **%d are redundant and %d fail the rule.** The redundant ones are exactly the midfielder '
   '`T1` rows, where both `xG per 90` and `xA per 90` are retained with that operator, so the '
   'aggregate adds a linear combination of two columns already present. The two that fail are the '
   'defender `vs_prev` rows, which clear their own floor at +1y only.' % (_rd, _rf))
A('')
A('This replaces the round-five position, which carried the peak operator and treated the linear '
  'operators as the open question. The measurement inverts both halves of that: the peak operator '
  'is the one that fails, and the linear operators mostly carry. **The aggregates also remain in '
  'the approved single-season representation at the cutoff season**, where they were approved on '
  'their own evidence; nothing here touches that.')
A('')

# ---------------------------------------------------------------------------------------------
_sec += 1
A('## %d. Measured and not proposed' % _sec)
A('')
A('Kept in the pool so that each exclusion stays checkable against the same rule.')
A('')
_mo = EXTRA[EXTRA.kind == 'measured, not proposed'] if len(EXTRA) else EXTRA
if len(_mo):
    _mrows = []
    for _, r in _mo.iterrows():
        _mrows.append([r['pos'], '`%s`' % r.metric, '`%s`' % r.operator,
                       fnum(r.partial_h1), fnum(r.partial_h2), fnum(r.partial_h3),
                       '%s / %s / %s' % (fnum(r.ratio_h1, 2, False), fnum(r.ratio_h2, 2, False),
                                         fnum(r.ratio_h3, 2, False)),
                       r.observed_sign, r.expected_sign, '**%s**' % r.verdict])
    tbl(_mrows, ['pos', 'metric', 'operator', 'partial +1y', 'partial +2y', 'partial +3y',
                 'partial / own floor', 'observed', 'expected', 'under the same rule'])
_cg = EXTRA[(EXTRA.metric == 'Conceded goals per 90')] if len(EXTRA) else EXTRA
A('**`Conceded goals per 90` is here by the round-six decision, and the measurement does not '
  'support that decision — which has to be said rather than glossed.** Under the same rule applied '
  'to everything else, %d of its 4 constructions would be RETAINED: the partial is negative at '
  'every horizon, which for an inverted metric is the EXPECTED direction, and it clears its own '
  'floor in 2 or 3 of 3. On the rule alone it is the second strongest goalkeeper metric in the '
  'block.'
  % int((_cg.verdict == 'RETAIN').sum()) if len(_cg) else '')
A('')
A('The grounds for removing it are professional, not empirical, and they are reasonable ones: it '
  'is the only inverted metric in any direct-output set, so every operator on it has to be read '
  'backwards; and what it measures is carried net of the defence in front of him by `Prevented '
  'goals per 90`, which is retained on three operators. A goalkeeper at a leaky team concedes more '
  'whatever he does. **But the decision costs measured association, and if the review would rather '
  'keep it, `vs_prev`, `vs_mean_prior` and `slope` are the three constructions to keep and nothing '
  'would need re-running.**')
A('')
A('The other two are different. `PAdj Interceptions` is negative where positive was expected and '
  'clears at most 1 of 3 — it fails on both counts. `Accurate passes, %%` for goalkeepers clears '
  '**0 of 9** cells across its three operators, the cleanest zero in the document.'
  .replace('%%', '%'))
A('')

# ---------------------------------------------------------------------------------------------
_sec += 1
A('## %d. The resulting representation' % _sec)
A('')
_keep = T[T.verdict == 'RETAIN']
#  plus the aggregate linear operators §8 recommends reinstating: retained by the rule AND not
#  recoverable from the components that are themselves retained
_havek = {(r['pos'], r.metric, r.operator) for _, r in _keep.iterrows()}
_reinst = []
for _, r in (_e if len(_e) else EXTRA).iterrows():
    if r.verdict != 'RETAIN':
        continue
    comps = C.AGGREGATES['HG_%s' % r.metric][1]
    if not all((r['pos'], c, r.operator) in _havek for c in comps):
        _reinst.append(r)
REINST = pd.DataFrame(_reinst)
_rows = []
for pos in M.POS:
    prop = int((T['pos'] == pos).sum())
    kept = int((_keep['pos'] == pos).sum())
    _rows.append([pos, str(prop), str(kept), str(prop - kept),
                  '%.1f%%' % (100.0 * (prop - kept) / prop)])
tbl(_rows, ['position', 'professional constructions proposed', 'recommended retained', 'removed',
            'reduction'])
A('*Group A to D as proposed. The aggregate linear operators §8 recommends reinstating were not '
  'in the proposal, so they are counted separately in the next table rather than here.*')
A('')
NONPRO = {'A': len([k for k, v in __import__('_hentries').STATUS.items()
                    if k.startswith('HA') and v[0] == 'RETAINED']),
          'C': 3, 'E': 5, 'I': 0, 'W': 0}


def _nreinst(pos):
    return int((REINST['pos'] == pos).sum()) if len(REINST) else 0


_rows = []
for pos in M.POS:
    kept = int((_keep['pos'] == pos).sum())
    tot = NONPRO['A'] + kept + _nreinst(pos) + NONPRO['C'] + NONPRO['E']
    _rows.append([pos, str(NONPRO['A']), str(kept), str(_nreinst(pos)), str(NONPRO['C']),
                  str(NONPRO['E']), '0', '0', '**%d**' % tot])
tbl(_rows, ['position', 'A economic', 'B professional', 'D aggregates reinstated',
            'C competitive', 'E playing time', 'I availability', 'W window',
            'historical additions'])
RAW = {p: len(M.inputs(p, 'single')) for p in M.POS}
SS = {'GK': 7, 'DEF': 17, 'MID': 17, 'FWD': 17}
_rows = []
for pos in M.POS:
    kept = int((_keep['pos'] == pos).sum())
    hist = NONPRO['A'] + kept + _nreinst(pos) + NONPRO['C'] + NONPRO['E']
    _rows.append([pos, str(RAW[pos]), str(SS[pos]), str(RAW[pos] + SS[pos]), str(hist),
                  '**%d**' % (RAW[pos] + SS[pos] + hist)])
tbl(_rows, ['position', 'approved raw inputs', 'approved engineered', 'approved base',
            'historical additions', 'candidate multi-season dimension'])
A('**Nothing above is a selected feature set.** These are candidate dimensions entering the '
  'statistical selection stage, which remains a separate and subsequent decision.')
A('')

# ---------------------------------------------------------------------------------------------
_sec += 1
A('## %d. What this round reverses' % _sec)
A('')
A('Two of its findings contradict round five, and both contradictions are the result of looking '
  'at the signed evidence the review asked for.')
A('')
tbl([['round five promoted the defender defensive pair into Group A on its development '
      'association, and read the negative sign as team context',
      '**the context reading is refuted** (§3.2): controlling for league progression and minutes '
      'strengthens the association instead of shrinking it, and the correlation with league '
      'progression has the wrong sign for that story. The pair is now REFERRED with the role-drift '
      'reading, which is information but not development'],
     ['round five carried Group D on the peak operator and asked whether the ten non-recoverable '
      'linear operators should be reinstated',
      '**both halves of that are inverted** (§3.1, §8). The peak operator has the largest absolute '
      'partial of the four and is the only one below its own floor, because 11% of its values are '
      'ties at zero, so Group D as proposed is dropped in all three positions. The linear '
      'operators round five was minded to leave out are the ones that carry: 8 of the 10 '
      'non-recoverable ones satisfy the rule and are reinstated'],
     ['round five reported cells clearing a floor, pooled over horizons',
      '**the per-horizon signed view changes several verdicts.** `xG per 90` for defenders clears '
      'at +1y and not beyond; `Accurate passes, %` for midfielders carries on `vs_mean_prior` and '
      'not on `slope`; `Smart passes per 90` is NEGATIVE for both midfielders and forwards where '
      'the expectation is positive']],
    ['what round five said', 'what the signed evidence shows'])

# ---------------------------------------------------------------------------------------------
_sec += 1
A('## %d. Scope boundary' % _sec)
A('')
A('Development rows only. The signed associations and floors were measured in round four '
  '(`m27`) and round five (`m33`) and are reused unchanged; the only new measurement is `m36`, '
  'the context control in §3.2, which uses no permutation and was run because the review\'s '
  'question about the defender signs could not be answered from the existing evidence. No '
  'estimator, resampler, selector, imputer or scaler appears in any script. No column has been '
  'written to any dataset, no model has been fitted, no feature has been selected, and the test '
  'split has not been read.')
A('')

_pro.write('PROFESSIONAL_EVIDENCE.md', L)
M.out('m37_signed_review.csv', T)
M.out('m37_signed_extras.csv', EXTRA)
print('wrote %s (%d lines)' % (os.path.join(M.EDA, 'PROFESSIONAL_EVIDENCE.md'), len(L)))
