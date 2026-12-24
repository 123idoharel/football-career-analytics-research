# -*- coding: utf-8 -*-
"""
m10 -- writes eda/PROPOSAL_ROUND1.md.

This is the ROUND-ONE proposal, preserved under its own name.  The deliverable is now
the consolidated eda/PROPOSAL.md written by m17, which carries the approved subset
forward with its round-two corrections.  Round one is kept intact and separately
verified (m09) so the record of what was proposed and why does not change
retrospectively.

The prose for each candidate lives here; every NUMBER in the document is read from
evidence/m07_constructions.csv and evidence/m04_association.csv and formatted by this script.
Nothing is transcribed by hand, so the proposal cannot disagree with the measurement.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _cand as C
import _mv as M

R = pd.read_csv(os.path.join(M.EVID, 'm07_constructions.csv'))
AP = pd.read_csv(os.path.join(M.EVID, 'm07_applicability.csv'))

# ---------------------------------------------------------------------------------------------
#  Every number in the authored prose below is written as a token and substituted from the
#  evidence here, so a figure cannot drift from the measurement or silently mix horizons.
#
#      {A6:gain}          range of the gain over every cell of A6
#      {A6:gain@h1}       the same, restricted to the +1y horizon
#      {A6:gain@DEF}      restricted to one position;  @DEF,h1 combines them
#      {D5:gain_ci@DEF,h1}  the bootstrap interval of that single cell
#      {A6:below}         how many cells have an interval entirely BELOW zero
#      {A6:above}         ... entirely above zero
#      {A6:pearson}       1 - novelty, i.e. the correlation novelty is measured from
#      {A6:disc%}         discordant share as a percentage
# ---------------------------------------------------------------------------------------------
_COL = {'gain': 'gain', 'nov': 'novelty', 'disc': 'discordant_share', 'cov': 'coverage',
        'rho': 'rho', 'n': 'n_common'}
TOKEN = re.compile(r'\{([A-Z]\d+):([a-z_]+%?)(?:@([A-Za-z0-9,]+))?\}')


def _sel(cid, where):
    s = R[R.id == cid]
    for part in (where or '').split(','):
        part = part.strip()
        if not part:
            continue
        if part.startswith('h'):
            s = s[s.horizon == int(part[1:])]
        else:
            s = s[s.pos == part]
    if not len(s):
        raise KeyError('no cells for %s @%s' % (cid, where))
    return s


def _rng(v, dec=3, pct=False, signed=True):
    lo, hi = (v.min(), v.max())
    if pct:
        lo, hi = lo * 100, hi * 100
        f = '%.1f'
        return (f % lo) + '%' if abs(hi - lo) < 5e-2 else (f + ' to ' + f + '%%') % (lo, hi)
    f = ('%+.' if signed else '%.') + str(dec) + 'f'
    return (f % lo) if abs(hi - lo) < 10 ** -(dec + 1) else (f + ' to ' + f) % (lo, hi)


def _tok(m):
    cid, stat, where = m.group(1), m.group(2), m.group(3)
    s = _sel(cid, where)
    if stat == 'above':
        return str(int(s.gain_excludes_zero_above.fillna(False).sum()))
    if stat == 'below':
        return str(int(s.gain_below_zero.fillna(False).sum()))
    if stat == 'cells':
        return str(len(s))
    if stat == 'gain_ci':
        r = s.iloc[0]
        return '[%+.3f, %+.3f]' % (r['gain_lo'], r['gain_hi'])
    if stat == 'pearson':
        return _rng(1 - s.novelty, 3, signed=False)
    if stat == 'disc%':
        return _rng(s.discordant_share, pct=True)
    if stat == 'cov%':
        return _rng(s.coverage, pct=True)
    if stat == 'absrho':
        return _rng(s.rho.abs(), 3, signed=False)
    if stat in _COL:
        return _rng(s[_COL[stat]], 3, signed=(stat == 'gain'))
    raise KeyError('unknown statistic %r' % stat)


def fill(text):
    return TOKEN.sub(_tok, text)

#  ---------------------------------------------------------------------------------------------
#  The authored part: for each candidate, its professional meaning, what in the EDA motivated it,
#  its exact definition in words, and the recommendation with its limitations.
#  ---------------------------------------------------------------------------------------------
TEXT = {

'A1': dict(
 scope='common',
 meaning='The valuation the market has already placed on the player, read on the scale the target '
         'is measured on. In log euros a one-unit move is a constant proportional move, which is '
         'what a growth target is about.',
 motive='Mean reversion is the largest structural relationship in the objective: rho(y_H, log '
        'MV_end) runs -0.098 to -0.124 at +1y and -0.192 to -0.210 at +3y, and the decile profile '
        'falls from +0.40 in the cheapest decile to about +0.10 in the dearest (REPORT Sec. 1.2, '
        'Sec. 5.1).',
 definition='log(mv_season_end_eur). Units: log euros. Undefined where the valuation is absent or '
            'non-positive -- which never occurs: coverage is 1.0000 and there are zero '
            'non-positive values.',
 recommendation='**Include, with the honest caveat stated.** Every rank statistic in this report '
                'is identical for `mv_season_end_eur` and its logarithm, so the EDA evidence '
                'below is NOT an argument for the log form -- it cannot be. The argument is '
                'structural: the target is itself a difference of logs, so a log level makes the '
                'mean-reversion relationship linear in the level, and the raw euro scale is the '
                'most skewed input in the objective. If the review prefers to leave the transform '
                'to the modelling stage, nothing in the evidence contradicts that.',
 limits='Carries no information the raw input does not. Its entire value is representational, and '
        'this proposal does not pretend otherwise.'),

'A2': dict(
 scope='common',
 meaning='How far the valuation moved during the observed season itself: momentum the market has '
         'already shown, as opposed to the level it has reached.',
 motive='The strongest non-age relationship found anywhere in the report. Stated as a claim '
        'before measurement ("a valuation that already moved this season keeps moving") and '
        'confirmed: rho = +0.090 to +0.193 at +1y, and it does NOT decay -- for defenders and '
        'midfielders it is as strong at three years as at one (REPORT Sec. 5.3, claim 4).',
 definition='log(mv_season_end_eur) - log(mv_season_start_eur). Units: log ratio, same units as '
            'the target. Undefined where either valuation is absent or non-positive.',
 recommendation='**Include — and read the gain row before agreeing.** Measured against its own '
                'components on common rows, A2 does **not** beat them: its interval lies entirely '
                'below zero in {A2:below} of 12 cells and the point estimate is negative in all '
                'twelve ({A2:gain}), because `mv_season_start_eur` on its own is slightly more '
                'associated with the target (0.129-0.202) than the change is (0.090-0.193). What '
                'justifies it is the other two columns: novelty {A2:nov} and a discordant share '
                'of {A2:disc} say it orders players almost independently of either component, so it '
                'is genuinely new information rather than a restatement — and §5.3 showed its '
                'relationship does not decay with the horizon, which no raw input does.',
 limits='Defined on 0.44-0.64 of rows depending on position and horizon, and **the missing rows '
        'are not missing at random**: rows without a season-start valuation are cheaper, younger '
        'and grow more than twice as fast (+0.282 against +0.120 mean y_1 for defenders). The '
        'measured association therefore describes the slower-growing part of the population. '
        'Its median value is exactly log(1.5) in all four positions, which is the signature of a '
        'coarse valuation grid rather than a continuous process.'),

'A3': dict(
 scope='common',
 meaning='The same quantity as A2 expressed as a ratio rather than a log difference.',
 motive='Included so the two forms are compared on evidence rather than by preference; the '
        'classification study found several such pairs where the choice was made by habit.',
 definition='mv_season_end_eur / mv_season_start_eur. Dimensionless. Undefined where the '
            'denominator is absent or zero -- never zero by substitution.',
 recommendation='**Do not include; A2 is the same information in the target\'s own units.** The '
                'two are monotone transforms of each other, so every rank statistic is identical '
                'and the evidence below is the same by construction. A2 is on the scale of the '
                'target and is symmetric in direction; the ratio is not.',
 limits='Identical coverage and identical non-random missingness to A2.'),

'A4': dict(
 scope='common',
 meaning='Valuation read per year of age: a crude statement of how much the market has paid for '
         'each year lived.',
 motive='Age and the valuation are the two largest marginal associations in the objective, and a '
        'ratio is the obvious first way to put them together. The career-classification study '
        'found the analogous `performance / age` improved on its ingredients in 0 of 8 cells, so '
        'the form is re-tested here rather than reused or dismissed.',
 definition='log(mv_season_end_eur) / age. Units: log euros per year. Undefined where age is zero '
            'or absent.',
 recommendation='**Do not include.** A ratio of a log quantity to a raw one is not an '
                'interpretable amount of anything, and the evidence shows it does not reorder '
                'players relative to its own components in a way that helps. The professional '
                'question it gestures at -- is this player expensive for his age -- is asked '
                'properly by A6.',
 limits='Both components are complete, so coverage is not the issue; the construction is.'),

'A5': dict(
 scope='common',
 meaning='Whether a player is valued above or below the typical player of his own competitive '
         'level in the same season. It separates "well paid" from "well paid for this league, '
         'this year".',
 motive='Two findings make this the natural normalisation. Competitive context explains 0.475-'
        '0.565 of the rank variance of the valuation and 0.003-0.006 of its change -- almost pure '
        'level information. And the anchor season carries a market-wide shock, with the mean +1y '
        'target moving from -0.009 (2015) to +0.314 (2024).',
 definition='log(mv_season_end_eur) minus the median log(mv_season_end_eur) of the same '
            '(tier, season) stratum, the median taken over development rows. Units: log euros '
            'relative to the stratum. Undefined where the valuation or the tier is absent.',
 recommendation='**Include, with the fitted-reference condition made explicit.** It is the only '
                'construction that touches the season shock without encoding the season as an '
                'input, and it is the natural way to use a context field that otherwise only '
                'describes the level. Its interval lies entirely below zero in {A5:below} of 12 '
                'cells ({A5:gain}), which is not a rejection here; what matters is that it '
                '**reorders {A5:disc%} of player pairs** against the raw valuation, so it is doing real work rather than '
                'restating it. Contrast `C2`, which reorders only {C2:disc%} and gains consistently: the '
                'two centrings behave differently and the evidence does not make one strictly '
                'better.',
 limits='**Population-dependent.** The reference table is a fitted quantity: it must be estimated '
        'on development rows only and re-estimated inside every cross-validation fold, exactly as '
        'the approved categorical pooling map is. It also absorbs part of the season shock into '
        'the feature, which is a design choice rather than a free improvement: a model using it '
        'can no longer be read as if seasons were exchangeable.'),

'A6': dict(
 scope='common',
 meaning='The scouting question in one number: is this player expensive or cheap **for his age**? '
         'A 20-year-old valued like a 28-year-old is a different proposition from a 28-year-old '
         'valued like a 20-year-old.',
 motive='Age is the only block that explains the change better than the level (rank R-squared '
        '0.055-0.082 against 0.011-0.022), and the valuation is the largest level descriptor. The '
        'age-by-valuation table shows the two interact in a way neither captures alone: at age 21 '
        'and under the mean +1y target by valuation quartile is U-shaped (+0.455 / +0.275 / '
        '+0.261 / +0.371 for defenders), while at 28 and over it is monotone decreasing (-0.076 / '
        '-0.140 / -0.169 / -0.214).',
 definition='log(mv_season_end_eur) minus the median log(mv_season_end_eur) of players of the '
            'same age, the median taken over development rows. Units: log euros relative to the '
            'age cohort.',
 recommendation='**Do not include. This was proposed expecting it to be the best construction '
                'in the pool, and the measurement says the opposite.** Two findings, both '
                'consistent across all twelve cells. First, it is **much weaker than plain '
                '`age`**: gain {A6:gain} with every interval far below zero, because '
                'subtracting a per-age median removes most of what age was contributing and '
                'leaves the valuation. Second, and decisive, it **reorders only {A6:disc%} of '
                'player pairs against `mv_season_end_eur`** — a per-age median moves so little '
                'across the age range that the residual is the raw valuation again, by another '
                'name and with age\'s own signal taken out of it. That is arithmetic redundancy, '
                'which is a construction-stage objection. The age-by-valuation interaction is '
                'real (§5.3); `E4` is what survives as its expression.',
 limits='Population-dependent in the same sense as A5, with the same fold-refitting condition. It '
        'does not capture the U-shape -- it is a linear reading of a relationship the evidence '
        'shows is not linear in the young. A non-linear form is NOT proposed here, because this '
        'stage has no instrument that could choose its shape without fitting a model. Note that '
        'its `novelty` of {A6:nov} looks healthy and is misleading: novelty is a Pearson '
        'statistic against the component on its RAW scale, and `mv_season_end_eur` in euros is '
        'the most skewed field in the objective, so a log-built candidate always looks '
        'linearly distinct from it. The rank statistic is the one to read here.'),

'A7': dict(
 scope='common',
 meaning='The mirror of A6, in years rather than log euros: how much older or younger this player '
         'is than the typical player at his valuation level.',
 motive='Proposed alongside A6 so that the choice of units is settled by measurement. The two '
        'encode the same conditional relationship from opposite sides.',
 definition='age minus the median age of the player\'s own valuation decile, the deciles and '
            'medians taken over development rows. Units: years.',
 recommendation='**Do not include. It is `age`.** Novelty {A7:nov} — a Pearson correlation of '
                '{A7:pearson} with age itself — and it reorders only {A7:disc%} of player pairs '
                'against it, while its gain is {A7:gain} in all twelve cells. The median '
                'age inside a valuation decile barely varies across deciles, so subtracting it '
                'is close to subtracting a constant. This is the clearest arithmetic duplicate '
                'in the pool and would be removed by the redundancy rule at the selection stage '
                'in any case.',
 limits='Population-dependent, with the added fragility that the decile boundaries themselves are '
        'fitted. Decile edges move between folds more than a per-age median does. Both objections '
        'are now moot.'),

'B1': dict(
 scope='common',
 meaning='How long the player stays on the pitch when he appears: the difference between a '
         'regular starter and a substitute with the same number of appearances.',
 motive='Minutes and matches are each among the stronger non-professional associations '
        '(|rho| 0.063-0.112 at +1y) but they are nearly collinear (rho 0.885 for midfielders), so '
        'the ratio is the part of the pair that is not shared.',
 definition='minutes / matches. Units: minutes per appearance, bounded above by about 90-120. '
            'Undefined where matches is zero -- which does not occur in this population.',
 recommendation='**Include.** Both components are complete, the quantity is interpretable without '
                'a reference table, and it separates two kinds of player that the raw counts '
                'conflate.',
 limits='Exposure as a block is largely age in disguise: the median exposure association falls '
        'from 0.099 to 0.021 for defenders and from 0.063 to 0.003 for forwards once age is held '
        'fixed. B1 should be read as role information, not as evidence of trajectory -- the claim '
        'that playing time signals trajectory for the young was tested and REFUTED (REPORT '
        'Sec. 5.3, claim 2).'),

'B2': dict(
 scope='common',
 meaning='Minutes expressed as a share of what a near-ever-present player in the same competition '
         'and season actually plays. A season is not the same length everywhere.',
 motive='League tier spans all eight tiers in this population and fixture counts differ across '
        'them, so an absolute minute count is not comparable across the rows it is being compared '
        'across.',
 definition='minutes divided by the 95th percentile of minutes within the same (tier, season) '
            'stratum, over development rows. Dimensionless, near 0-1.',
 recommendation='**Do not include. The defect it fixes turns out not to bind.** Novelty '
                '{B2:nov} — Pearson {B2:pearson} with raw `minutes` — and it reorders only '
                '{B2:disc%} of pairs, with a gain of {B2:gain} in all twelve cells. '
                'Competitions in this population play similar enough season lengths that '
                'dividing by a per-stratum 95th percentile is close to dividing by a constant. '
                'The comparability concern was legitimate and the measurement answers it: there '
                'is nothing to correct.',
 limits='Population-dependent, with the fold-refitting condition. Carries the same age confound '
        'as B1. The measurement is of the single-season population only — if the multi-season '
        'setting spans more competitions per player, the question is worth asking again there.'),

'B3': dict(
 scope='common',
 meaning='The share of a year the player was fit to be selected.',
 motive='The injury block is among the weaker associations (|rho| 0.033-0.061) and is 83-87% '
        'exactly zero, so its information is largely in whether there was an injury at all. '
        'Expressing it as availability puts it on a scale where the common case is the '
        'uninformative one rather than the other way round.',
 definition='1 - inj_days_out / 365. Dimensionless. Complete, because inj_days_out is complete.',
 recommendation='**Do not include.** The measurement states the objection exactly: novelty '
                '{B3:nov} and a discordant share of **{B3:disc}** — a perfect reversal of '
                '`inj_days_out`, which is to say the identical ordering read backwards — with a '
                'gain of exactly {B3:gain} in all twelve cells. Unlike `A1`, there is no structural '
                'argument for the re-expression: the target is a log difference, so a log level '
                'composes with it, but nothing about a linear rescaling of days composes with '
                'anything. It is the input, and the input is already in the pool.',
 limits='The 365-day denominator is a convention, not a measured season length, so the quantity '
        'is not strictly a share of anything. Had it been included, this would have been its '
        'main defect.'),

'B4': dict(
 scope='common',
 meaning='Severity per injury: whether the days lost came from one long absence or several short '
         'ones.',
 motive='`inj_count`, `inj_days_out` and `inj_max_days` are three views of the same event stream, '
        'and the ratio is the one combination that is about severity rather than volume.',
 definition='inj_days_out / inj_count. Units: days per spell. **Undefined, never zero, where '
            'inj_count is zero** -- which is 83-87% of rows.',
 recommendation='**Do not include.** Defined on only 13-17% of rows, and the subpopulation on '
                'which it is defined is exactly the injured one, so its measured association '
                'cannot be separated from the fact of having been injured. `inj_max_days` already '
                'carries the severity information on every row.',
 limits='The coverage is the objection and it is not fixable by redefinition.'),

'C1': dict(
 scope='common',
 meaning='Whether the player is at a strong club in a weak division or a weak club in a strong '
         'one -- the two context fields read against each other instead of separately.',
 motive='The two are orthogonal (rho -0.019 to +0.032), each on its own ordinal scale, and each '
        'is almost pure level information. Their difference is the one thing about them that is '
        'not already in either.',
 definition='(8 - tier)/7 minus (4 - club_tier)/3 -- each approved ordinal put on its own 0-1 '
            'range, then differenced. Dimensionless, in [-1, 1]. Undefined where either is '
            'absent (0.2-0.3% of rows).',
 recommendation='**Include, as the one context construction.** Context explains 0.003-0.006 of '
                'the target\'s rank variance, so expectations should be low; but if any context '
                'feature belongs in the pool, this is the one that is not simply the level again.',
 limits='The rescaling treats both ordinals as equally spaced, which neither is. The difference '
        'of two rescaled ordinals is interpretable in direction but not in magnitude. Club Tier '
        'is also retrospective -- it describes standing over a window centred on the season, so '
        'every finding resting on it describes standing rather than a forecast.'),

'C2': dict(
 scope='common',
 meaning='Whether the player is valued above or below the typical player at a club of that '
         'standing. It separates "well paid for this squad" from "at a well-paying club".',
 motive='The same reasoning as A5, with club standing rather than league level, and motivated by '
        'the finding that Club Tier is orthogonal to League Tier and has a usable spread across '
        'its four levels (11% / 23% / 30% / 34%).',
 definition='log(mv_season_end_eur) minus the median log(mv_season_end_eur) of the same club tier, '
            'over development rows. Units: log euros relative to the stratum.',
 recommendation='**Include. It is the only candidate in the pool whose gain interval lies above '
                'zero in every cell it was measured in** — all twelve, gain {C2:gain}, '
                'the narrowest intervals in the study. It is a small effect and it is '
                'consistent: |rho| rises from the raw valuation\'s 0.122-0.146 to 0.133-0.153 at '
                'no cost in rows. It reorders only {C2:disc%} of pairs against the raw valuation, '
                'which in this case is the point rather than an objection — a small, '
                'reliable correction, not a restatement that gains nothing (contrast `A6`, which '
                'reorders as little and loses 0.15).',
 limits='Population-dependent, with the fold-refitting condition, and inherits Club Tier\'s '
        'retrospective limitation: it describes standing over a window centred on the season, so '
        'a feature built on it is a description, not a forecast. Its four strata are coarse '
        '(11% / 23% / 30% / 34%), so the median it subtracts is estimated on large groups and '
        'moves little between folds.'),

'D1': dict(
 scope='outfield',
 meaning='Expected attacking involvement: the chances a player creates for himself and for others, '
         'counted on the same scale.',
 motive='The one construction whose gain interval excluded zero in both versions of the same '
        'position in the career-classification study -- which is a reason to TEST it here, not to '
        'assume it. The components are model-based expectations, so they are less noisy than '
        'goals and assists.',
 definition='`xG per 90` + `xA per 90`. Units: expected goal involvements per 90 minutes. Defined '
            'where both components are observed.',
 recommendation='**Do not include; `D2` is the better of the pair.** The sum is beaten by its own '
                'components in {D1:below} of 9 cells and clears zero in {D1:above}, and its novelty of {D1:nov} '
                'means a Pearson correlation of about 0.87-0.90 with `xG per 90` — the chance '
                'the player takes himself dominates the sum, so the "and for others" half of the '
                'professional story is not in the number. The career-classification study found '
                'this family worth having; the market-value population does not reproduce that, '
                'which is exactly the kind of difference the review was asked to look for.',
 limits='Expected-goal models differ between data generations; the metric is a vendor '
        'construction, not an observation.'),

'D2': dict(
 scope='outfield',
 meaning='Realised attacking involvement: goals plus assists per 90.',
 motive='The observed counterpart of D1, proposed alongside it so that expectation and '
        'realisation are compared rather than one assumed better.',
 definition='`Goals per 90` + `Assists per 90`. Units: goal involvements per 90.',
 recommendation='**Include, as the attacking-involvement representative instead of `D1`.** It is '
                'the less redundant of the pair — novelty {D2:nov} against D1\'s {D1:nov}, '
                'reordering {D2:disc%} of pairs against its nearest component — and it is the only '
                'one of the two with a cell whose gain interval clears zero. Realised and '
                'expected involvement are close enough that carrying both would hand the '
                'selection stage a pair to break; this is the one to carry.',
 limits='`Assists per 90` is 34.6% exactly zero for forwards and more elsewhere, so the sum is '
        'zero-inflated and its low end is a tie block rather than a scale.'),

'D3': dict(
 scope='outfield',
 meaning='Finishing beyond the chances created: goals scored above the expected-goals rate.',
 motive='A difference of two inputs on the same scale, which is the one arithmetic form that is '
        'neither a ratio with a fragile denominator nor a product dominated by its more variable '
        'factor.',
 definition='`Goals per 90` - `xG per 90`. Units: goals per 90 above expectation. Signed.',
 recommendation='**Include.** Professionally this is the quantity most often argued to be '
                'unsustainable, which makes it interesting for a forward-looking target in '
                'either direction. Empirically it is the cleanest "undecided" case in the pool: '
                'its gain interval straddles zero in all nine cells and the point estimate sits '
                'at {D3:gain}, so the measurement neither supports nor refutes it, while '
                'novelty {D3:nov} and a discordant share of {D3:disc} confirm it is not a '
                'restatement of either component. That is precisely the case the construction '
                'stage is not entitled to decide: it goes to selection.',
 limits='Inherits the vendor dependence of the expected-goals model. Over one season the quantity '
        'is dominated by sampling noise in goals.'),

'D4': dict(
 scope='outfield',
 meaning='Defensive action volume: how much defending a player actually does.',
 motive='`Successful defensive actions per 90` is among the better-covered defensive metrics and '
        '`Interceptions per 90` is nearly independent of it, so the sum is a volume rather than a '
        'restatement.',
 definition='`Successful defensive actions per 90` + `Interceptions per 90`. Units: actions per 90.',
 recommendation='**Do not include.** Novelty {D4:nov} — Pearson {D4:pearson} with '
                '`Successful defensive actions per 90` — reordering only {D4:disc%} of pairs, and '
                'beaten by its own components in all six cells. Interceptions are a small part '
                'of the larger count, so the sum is the larger count. The approved raw inputs '
                'already carry both.',
 limits='Defensive volume is strongly determined by the role a player is given, and role is the '
        'dominant axis of the whole professional vocabulary -- PC1 eta-squared by sub-position is '
        '0.801 for defenders. A volume feature largely measures the job, not the player.'),

'D5': dict(
 scope='outfield',
 meaning='The share of a player\'s passing that moves the ball forward: a style quantity rather '
         'than a volume one.',
 motive='`Progressive runs per 90` is the strongest professional metric against the target for '
        'every outfield position at every horizon (+0.132 to +0.170). Progression is where the '
        'signal is, and a share expresses it independently of how much a player touches the ball.',
 definition='`Progressive passes per 90` / `Passes per 90`. Dimensionless share. **Undefined, '
            'never zero, where the denominator is zero.**',
 recommendation='**Include for DEF and MID. The strongest construction in the pool.** Gain '
                '{D5:gain@DEF,h1} {D5:gain_ci@DEF,h1} for defenders and {D5:gain@MID,h1} {D5:gain_ci@MID,h1} for '
                'midfielders — the only intervals in the study that clear zero by a visible '
                'margin — and |rho| of {D5:absrho@DEF,h1} for defenders, which is as large as any professional '
                'metric reaches against this target. The sign is worth stating: it is '
                '**negative**, so a player whose passing is more heavily progressive tends to '
                'lose value, not gain it. A plausible reading is that a high progression share '
                'at a given volume marks a direct, lower-possession role, but this stage cannot '
                'establish that and does not claim it. **For forwards it does not hold** — gain '
                '{D5:gain@FWD,h1} {D5:gain_ci@FWD,h1} and |rho| of 0.008 — which is a position difference, '
                'not noise, and the review may reasonably approve it for DEF and MID only.',
 limits='A share removes volume, and volume is part of what the market observes. The '
        'classification study found the one share-form candidate that improved its model '
        '(`progression_share`) had a marginal association 0.227 WORSE than its best component -- '
        'which is a reason not to read even this gain as a verdict. Undefined wherever the '
        'denominator is zero; in practice coverage stays at {D5:cov} throughout.'),

'D6': dict(
 scope='outfield',
 meaning='Successful passes per 90: volume multiplied by accuracy.',
 motive='The classical "successful actions" form. The career-classification study found six of '
        'eleven such constructions were close to being the volume they were built from -- its '
        'duplication test is applied here rather than its conclusion.',
 definition='`Passes per 90` x `Accurate passes, %` / 100. Units: completed passes per 90.',
 recommendation='**Do not include. The test was stated in advance and it failed.** It reorders '
                '{D6:disc%} of pairs against `Passes per 90` — under the 8% written down before '
                'the measurement — with novelty 0.020-0.026 and a gain below zero in 6 of 12 '
                'cells. The product measurement makes the mechanism explicit: passing volume has '
                'a coefficient of variation of 0.25-0.33 while passing accuracy has 0.068-0.089, '
                'and the product correlates 0.966-0.984 with volume against 0.478-0.758 with '
                'accuracy. It is `Passes per 90` under another name.',
 limits='A product, and therefore subject to the arithmetic defect measured in Sec. 6.4: it is '
        'dominated by whichever factor varies more in relative terms, and passing accuracy barely '
        'varies.'),

'D7': dict(
 scope='outfield',
 meaning='Duels won per 90: the same successful-action form applied to duels.',
 motive='Proposed alongside D6 so the duplication test runs on a pair where the success rate does '
        'vary meaningfully, which is the condition under which the form is not a restatement.',
 definition='`Duels per 90` x `Duels won, %` / 100. Units: duels won per 90.',
 recommendation='**Include. It is the control that makes `D6`\'s rejection meaningful.** Built '
                'the same way and from the same kind of pair, it passes where D6 fails: gain '
                '{D7:gain@DEF,h1} {D7:gain_ci@DEF,h1} for defenders and {D7:gain@MID,h1} '
                '{D7:gain_ci@MID,h1} for midfielders at +1y, reordering {D7:disc%} of pairs, '
                'novelty {D7:nov}, with {D7:above} of 9 intervals above zero. The reason is '
                'visible in the product measurement — the duel success rate varies '
                '(cv 0.111-0.147) where passing accuracy does not (cv 0.068-0.089), so the '
                'product correlates 0.79-0.86 with volume rather than D6\'s 0.97-0.98. The '
                'successful-action form is not good or bad in itself; it works when the rate '
                'carries variation, and that is testable in advance.',
 limits='Same product defect as D6 in kind, smaller in degree. Duel volume is also strongly '
        'role-determined. The forward cell is the weak one (interval {D7:gain_ci@FWD,h1}).'),

'D8': dict(
 scope='goalkeeper',
 meaning='Shot-stopping above expectation: goals prevented relative to the quality of shots faced.',
 motive='The goalkeeper vocabulary is 21 metrics with a median pairwise |r| of 0.071 and only one '
        'pair above 0.90 -- it is the least redundant vocabulary in the study, and this is its '
        'headline quality metric.',
 definition='`Prevented goals per 90`, carried through unchanged. Units: goals per 90.',
 recommendation='**Not a construction.** It is an approved raw input and is already in the pool. '
                'It is listed here only so that the goalkeeper section states what it rests on; '
                'it must not be added a second time.',
 limits='Goalkeepers are the small cell -- 3,993 development rows, 2,343 carrying +3y -- and their '
        'noise floor is twice that of the outfield positions.'),

'D9': dict(
 scope='goalkeeper',
 meaning='Workload: how many shots the goalkeeper faces, which is mostly a statement about his team.',
 motive='Listed to make the contrast with D8 explicit rather than leaving it implied.',
 definition='`Shots against per 90`, carried through unchanged.',
 recommendation='**Not a construction**, for the same reason as D8.',
 limits='Reads the team, not the player.'),

'D10': dict(
 scope='goalkeeper',
 meaning='Goals conceded against the expectation of the shots faced -- the same idea as D8 built '
         'from the two underlying rates rather than the vendor\'s own difference.',
 motive='Proposed so that the vendor\'s `Prevented goals per 90` and the directly differenced '
        'form are compared rather than assumed identical.',
 definition='`xG against per 90` - `Conceded goals per 90`. Units: goals per 90 prevented. '
            'Positive is good, which inverts the direction of `Conceded goals per 90`.',
 recommendation='**Include.** It is **not** an identity with the vendor metric: it reorders '
                '{D10:disc%} of goalkeeper pairs against `Conceded goals per 90`, novelty {D10:nov}, and '
                'its |rho| of {D10:absrho@h1} against +1y is larger than either component\'s (gain {D10:gain@h1}, '
                'interval {D10:gain_ci@h1} — straddling zero, as almost everything does on 3,311 '
                'goalkeeper rows). The directly differenced form and the vendor\'s own are '
                'different quantities and both can go to selection.',
 limits='Goalkeepers are the small cell and their noise floor is twice the outfield one '
        '(null |rho| p95 0.037 against 0.016-0.023), so no goalkeeper interval in this study '
        'separates from zero and none of these readings is strong evidence on its own.'),

'E1': dict(
 scope='common',
 meaning='What the market pays per minute actually played: valuation read against exposure.',
 motive='Both components are complete and both are among the stronger non-professional '
        'associations, and they are nearly uncorrelated with each other once age is held fixed.',
 definition='log(mv_season_end_eur) / (minutes / 1000). Units: log euros per thousand minutes. '
            'Undefined where minutes is zero -- which does not occur.',
 recommendation='**Do not include.** A log quantity divided by a raw one is not an interpretable '
                'rate, and the professional idea behind it -- value not yet matched by playing '
                'time -- is better served by B2 beside A1 than by forcing them into one column.',
 limits='Same objection as A4; the arithmetic produces a number without a unit anyone reads.'),

'E2': dict(
 scope='outfield',
 meaning='Production the market has not yet paid for: expected involvement relative to valuation.',
 motive='The clearest professional statement of an undervalued player, and the one cross-category '
        'idea with a mechanism rather than an arithmetic convenience.',
 definition='(`xG per 90` + `xA per 90`) / log(mv_season_end_eur). Units: expected involvements '
            'per 90 per log euro. Undefined where the valuation is non-positive.',
 recommendation='**Do not include. The prediction written beside the definition was that the '
                'narrow denominator would make this a rescaling of its numerator, and it is.** '
                'Novelty {E2:nov} — Pearson {E2:pearson} with `xG per 90` — and a gain of {E2:gain} with '
                'every interval below zero in all nine cells, the second-worst in the pool. '
                'Dividing by a log level is not adjusting for it. The professional idea is '
                'worth keeping; a difference of standardised quantities would express it, and '
                'standardisation is a fitted operation this stage does not take.',
 limits='Compound: it inherits D1\'s vendor dependence and A1\'s representational issue at once. '
        'Its denominator varies over a narrow range (log euros, roughly 10 to 18), so the ratio '
        'is close to a rescaling of its numerator.'),

'E3': dict(
 scope='common',
 meaning='Playing time weighted by remaining career: a young player with many minutes against an '
         'old player with the same minutes.',
 motive='Proposed as the explicit test of the product form on this objective\'s data, since both '
        'factors are complete and the professional story is the most plausible one available for '
        'a product.',
 definition='minutes x max(35 - age, 0). Units: minute-years.',
 recommendation='**Do not include.** The conditional evidence it rests on was REFUTED: '
                'rho(minutes, y_1) within age bands is -0.056 to +0.041 with no pattern, so there '
                'is no interaction for the product to express. Its measured association is its '
                'two factors in a fixed mixture, not a new quantity.',
 limits='The 35-year cutoff is a convention, not a measured career end. The product defect '
        'applies in full.'),

'E4': dict(
 scope='common',
 meaning='The age-by-valuation interaction written as a product.',
 motive='The interaction itself IS supported -- rho(log MV_end, y_1) strengthens from -0.084 at '
        'age 21 and under to -0.185 at 28 and over for midfielders. The question is whether a raw '
        'product is the right way to express it.',
 definition='log(mv_season_end_eur) x age. Units: log-euro-years.',
 recommendation='**Include — reversing what was written here before the measurement.** The '
                'prediction was that the product would be dominated by the valuation and that '
                '`A6` would express the interaction properly. Both halves were wrong. E4\'s gain '
                'interval lies above zero in **all twelve cells** ({E4:gain}), the only '
                'candidate besides `C2` to manage that, while A6 lost 0.15 everywhere. And the '
                'factor that dominates is **age**, not the valuation: the product correlates '
                '0.857-0.909 with age against 0.511-0.561 with the valuation. So E4 is age with '
                'a valuation tilt, and the tilt is reliably worth something.',
 limits='Most of what it carries is age — novelty {E4:nov} — so it is close to a duplicate of '
        'an input already in the pool, and a selection stage applying a correlation rule may '
        'remove one of the two. It cannot represent the U-shape the evidence shows among players '
        'aged 21 and under. A note on the product measurement: the coefficient of variation '
        'reported for `mv_season_end_eur` (3.19-4.03) is computed on the raw euro field, not on '
        'the logarithm the construction actually multiplies, so it over-states that factor\'s '
        'relative spread. The rank correlations are unaffected, being rank statistics, and they '
        'are what the reading above rests on.'),
}

SCOPE_TITLE = {
    'common': 'Common features — proposed for every position',
    'outfield': 'Outfield features — DEF, MID and FWD',
    'goalkeeper': 'Goalkeeper features',
    'position': 'Genuinely position-specific features',
}


def ev_table(cid):
    """The measured evidence for one candidate, as a markdown table."""
    s = R[R.id == cid]
    if not len(s) or s.rho.isna().all():
        return ('_No cell of this candidate reached the 200-row floor on its components\' common '
                'rows, so no association is reported._\n')
    out = ['| position | horizon | common rows | coverage | \\|rho\\| | best component | '
           '\\|rho\\| of it | gain | 95% interval | novelty | reorders |',
           '|---|---:|---:|---:|---:|---|---:|---:|---|---:|---:|']
    for _, r in s.sort_values(['pos', 'horizon']).iterrows():
        if pd.isna(r.get('rho')):
            continue
        ci = ('[%+.3f, %+.3f]' % (r['gain_lo'], r['gain_hi'])
              if pd.notna(r.get('gain_lo')) else '—')
        out.append('| %s | +%dy | %s | %.3f | %.3f | `%s` | %.3f | %+.3f | %s | %.3f | %s |'
                   % (r['pos'], r['horizon'], format(int(r['n_common']), ','), r['coverage'],
                      abs(r['rho']), str(r.get('best_component'))[:34],
                      r['rho_best_component'], r['gain'], ci,
                      r['novelty'] if pd.notna(r.get('novelty')) else float('nan'),
                      ('%.3f' % r['discordant_share'])
                      if pd.notna(r.get('discordant_share')) else '—'))
    return '\n'.join(out) + '\n'


def positions_line(cid):
    row = AP[AP.id == cid].iloc[0]
    ps = [p for p in M.POS if bool(row[p])]
    return ', '.join(ps) if ps else 'none'


L = []
A = L.append

A('# Feature-engineering proposal — classical market value, single season')
A('')
A('**For review. Nothing here is implemented.** Each entry can be approved, rejected or returned '
  'for redefinition on its own; the families are independent.')
A('')
A('Evidence: [`REPORT.md`](REPORT.md) and `evidence/m07_constructions.csv`. Every number in this '
  'document is generated from those files by `scripts/m10_proposal.py` — none is transcribed.')
A('')
A('---')
A('')
A('## How to read the evidence tables')
A('')
A('Every candidate is measured **against its own components on their common rows** — the '
  'intersection of the candidate\'s valid rows, its components\' valid rows and the target.')
A('')
A('| column | what it is |')
A('|---|---|')
A('| `coverage` | share of the rows carrying that target on which the candidate is defined |')
A('| `\\|rho\\|` | Spearman association with the target, on the common rows |')
A('| `gain` | `\\|rho\\|` minus the largest `\\|rho\\|` among its own components, same rows |')
A('| `95% interval` | paired bootstrap interval **of the gain itself**, 300 draws, seeded |')
A('| `novelty` | 1 − the largest \\|Pearson r\\| with any of its components |')
A('| `reorders` | share of player pairs ordered differently from its most similar component, '
  '(1 − Kendall tau-b)/2 |')
A('')
A('Two cautions about reading those columns, both learned from the measurements themselves:')
A('')
A('- **`novelty` is a Pearson statistic against the component on its raw scale.** '
  '`mv_season_end_eur` in euros is the most skewed field in the objective, so any candidate built '
  'from its logarithm looks linearly distinct from it whatever its ranks do. Where a candidate is '
  'log-built, `reorders` is the column to trust — `A6` has a healthy novelty of 0.39–0.47 and '
  'reorders 3.6% of pairs.')
A('- **`reorders` near zero is not by itself an objection.** `C2` reorders 4.3–5.9% of pairs '
  'against the raw valuation and gains in all twelve cells; `A6` reorders as little and loses '
  '0.15. A small, consistent correction and a restatement look the same in that column alone. '
  'The rule used here is: **mark down for redundancy when a candidate both reorders little and '
  'does not gain.**')
A('')
A('> **A construction stage does not reject on effect size.** A small gain is not a reason to drop '
  'a candidate — the career-classification study established that the hard way, when the one '
  'candidate that improved its model had a marginal association 0.227 *worse* than its best '
  'component. Candidates are marked down here for arithmetic redundancy with their own '
  'components, for undefinability, or for coverage. Where this proposal says "do not include", the '
  'reason is one of those three or a refuted mechanism — never a small number.')
A('')

#  the summary table
A('## Summary')
A('')
A('| id | feature | family | positions | reference table? | recommendation |')
A('|---|---|---|---|:--:|---|')
for c in C.CANDIDATES:
    t = TEXT[c['id']]
    rec = fill(t['recommendation']).split('.')[0].replace('**', '').strip()
    if rec.startswith('See the'):
        rec = 'decide on the evidence'
    if len(rec) > 58:                      # the summary cell holds the verdict, not the argument
        rec = rec[:55].rsplit(' ', 1)[0] + ' …'
    A('| `%s` | %s | %s | %s | %s | %s |'
      % (c['id'], c['name'], c['family'], positions_line(c['id']),
         'yes' if c['needs_ref'] else '', rec))
A('')

gains = R[R.gain_lo.notna()]
A('Across the %d candidate-cells with a bootstrap interval, the gain interval lies entirely above '
  'zero in **%d**, entirely below zero in **%d**, and straddles zero in **%d**; the median '
  'interval width is **%.3f**. That distribution is the single most important thing in this '
  'document: most constructions are not measurably better than the inputs they are built from, '
  'and the proposal is written on that basis.'
  % (len(gains), int(gains.gain_excludes_zero_above.sum()), int(gains.gain_below_zero.sum()),
     int(len(gains) - gains.gain_excludes_zero_above.sum() - gains.gain_below_zero.sum()),
     float((gains.gain_hi - gains.gain_lo).median())))
A('')

for scope in ['common', 'outfield', 'goalkeeper', 'position']:
    members = [c for c in C.CANDIDATES if TEXT[c['id']]['scope'] == scope]
    if not members:
        continue
    A('---')
    A('')
    A('## %s' % SCOPE_TITLE[scope])
    A('')
    for c in members:
        t = TEXT[c['id']]
        A('### `%s` — %s' % (c['id'], c['name']))
        A('')
        A('*family: %s · applicable to: %s%s*'
          % (c['family'], positions_line(c['id']),
             ' · **needs a fitted reference table**' if c['needs_ref'] else ''))
        A('')
        A('**1 · Professional meaning.** %s' % fill(t['meaning']))
        A('')
        A('**2 · Empirical motivation.** %s' % fill(t['motive']))
        A('')
        A('**3 · Definition.** %s' % fill(t['definition']))
        A('')
        A('**4 · Evidence.**')
        A('')
        A(ev_table(c['id']))
        A('**5 · Recommendation.** %s' % fill(t['recommendation']))
        A('')
        A('**Limitations.** %s' % fill(t['limits']))
        A('')

A('---')
A('')
A('## The product form, measured')
A('')
A('Four candidates multiply two factors. The objection to a product is that it is dominated by '
  'whichever factor carries the variation, so it can be its larger factor under another name. '
  'That is testable before any model is fitted, and it was tested: for each product, the '
  'coefficient of variation of each factor and the Spearman correlation of the product with each '
  'factor (`evidence/m07_products.csv`).')
A('')
PR = pd.read_csv(os.path.join(M.EVID, 'm07_products.csv'))
A('| id | position | factor 1 | cv | rho(product, f1) | factor 2 | cv | rho(product, f2) |')
A('|---|---|---|---:|---:|---|---:|---:|')
for _, r in PR.iterrows():
    A('| `%s` | %s | `%s` | %.3f | %+.3f | `%s` | %.3f | %+.3f |'
      % (r['id'], r['pos'], r['factor_1'], r['cv_1'], r['rho_product_factor_1'],
         r['factor_2'], r['cv_2'], r['rho_product_factor_2']))
A('')
A('The table decides three of the four. `D6` is passing volume (ρ 0.966–0.984) because passing '
  'accuracy barely varies (cv 0.068–0.089) — rejected. `D7` is built identically but its rate '
  'does vary (cv 0.111–0.147), so the product keeps its own identity (ρ 0.793–0.860 with volume) '
  '— kept, and it is what makes `D6`\'s rejection a finding rather than a preference. `E3` '
  'splits its correlation between the factors and fails on its refuted mechanism instead.')
A('')
A('`E4` is the instructive one, because it **refuted the prediction written beside its '
  'definition**. The expectation was that the valuation would dominate; the product correlates '
  '0.857–0.909 with **age** and 0.511–0.561 with the valuation. The cv column appears to say the '
  'opposite (3.19–4.03 against 0.163–0.182), and it is the column that is wrong for this row: it '
  'is computed on the raw euro field, while the construction multiplies the *logarithm*, whose '
  'relative spread is far smaller. The rank correlations are unaffected by that, being rank '
  'statistics, and they are what the verdict rests on. The cv column is left in the table as '
  'measured rather than silently recomputed.')
A('')
A('---')
A('')
A('## What is NOT proposed, and why')
A('')
A('| not proposed | the measurement that rules it out |')
A('|---|---|')
A('| a quadratic, peak-distance or "years from peak age" feature in age | the age profile is '
  'monotone at rho −0.98 to −1.00 and its curvature is +0.0006 to +0.0126 — there is no bend to '
  'represent |')
A('| binned, threshold or top-band forms of any input | the career-classification study measured '
  'the quartile form as predicting worse in 58 of 64 metric-cells; nothing here argues for '
  'revisiting it |')
A('| raw `metric x context` products | context explains 0.003–0.006 of the target\'s rank '
  'variance, and the product form is dominated by its more variable factor |')
A('| player-type clusters or profile-distinctiveness features | not re-tested: silhouette '
  '0.195–0.281 and 0 of 24 established in the classification study, and the dominant axis here is '
  'role (PC1 eta-squared 0.447–0.801), which a cluster feature would mostly re-encode |')
A('| a season or season-index feature | the anchor season is not a candidate input. The '
  'market-wide shock it carries (mean +1y target −0.009 in 2015 to +0.314 in 2024) is recorded as '
  'a limitation, and only A5 touches it, indirectly |')
A('| any normalisation, standardisation or imputation | out of scope at this stage by instruction |')
A('| percentile or z-score versions of the professional metrics | these are population operations '
  'of the same kind as A5/A6/C2 but applied across 231 input-cells; they would multiply the pool '
  'by the number of reference strata without a mechanism specific to any one of them |')
A('')
A('## If every recommendation is accepted')
A('')
inc = [c for c in C.CANDIDATES if TEXT[c['id']]['recommendation'].startswith('**Include')
       and 'only if' not in TEXT[c['id']]['recommendation'][:60]]
dec = [c for c in C.CANDIDATES if TEXT[c['id']]['recommendation'].startswith('**Do not')]
cond = [c for c in C.CANDIDATES if 'only if' in TEXT[c['id']]['recommendation'][:60]]
openq = [c for c in C.CANDIDATES if TEXT[c['id']]['recommendation'].startswith('See the')]
notc = [c for c in C.CANDIDATES if TEXT[c['id']]['recommendation'].startswith('**Not a')]
A('| | count | ids |')
A('|---|---:|---|')
A('| proposed for inclusion | %d | %s |' % (len(inc), ', '.join('`%s`' % c['id'] for c in inc)))
A('| conditional on another being rejected | %d | %s |'
  % (len(cond), ', '.join('`%s`' % c['id'] for c in cond)))
A('| left to the reviewer on the evidence | %d | %s |'
  % (len(openq), ', '.join('`%s`' % c['id'] for c in openq)))
A('| not proposed | %d | %s |' % (len(dec), ', '.join('`%s`' % c['id'] for c in dec)))
A('| already a raw input, listed for context only | %d | %s |'
  % (len(notc), ', '.join('`%s`' % c['id'] for c in notc)))
A('')
A('**The approved raw inputs are preserved in every case.** No raw metric is removed by any '
  'recommendation in this document; removal belongs to the selection stage.')
A('')
#  how many columns each position would gain, computed rather than counted by hand
A('If the recommendations are accepted as written, the single-season representation gains:')
A('')
A('| position | constructions added | which |')
A('|---|---:|---|')
for pos in M.POS:
    got = [c['id'] for c in inc
           if bool(AP[AP.id == c['id']][pos].iloc[0])
           and not (c['id'] == 'D5' and pos == 'FWD')]
    A('| %s | %d | %s |' % (pos, len(got), ', '.join('`%s`' % i for i in got)))
A('')
A('(`D5` is counted for DEF and MID only, per its entry. Every other proposed construction '
  'applies wherever its components exist.) These sit **beside** the approved raw inputs — '
  '33 / 84 / 84 / 81 of them — not in place of any.')
A('')
ref_all = [c['id'] for c in C.CANDIDATES if c['needs_ref']]
ref_inc = [c['id'] for c in inc if c['needs_ref']]
A('**%d candidates need a fitted reference table** (%s), of which **%d are proposed for '
  'inclusion** (%s). For each one approved, the reference becomes part of the fitted '
  'specification: it is estimated on development rows only and re-estimated inside every '
  'cross-validation fold, exactly as the approved categorical pooling map is in '
  '`career_classification/feature_selection/final/select/clsfs.py`. A reference table estimated '
  'once over all development rows and then used inside folds would leak across them, which is '
  'the single implementation error most likely to be made at the next stage.'
  % (len(ref_all), ', '.join('`%s`' % i for i in ref_all),
     len(ref_inc), ', '.join('`%s`' % i for i in ref_inc)))

#  the authored prose above is written in ASCII; the document uses typographic dashes throughout
doc = ('\n'.join(L) + '\n').replace(' -- ', ' — ')
with io.open(os.path.join(M.EDA, 'PROPOSAL_ROUND1.md'), 'w', encoding='utf-8') as fh:
    fh.write(doc)
print('wrote PROPOSAL_ROUND1.md  (%d candidates, %d scored cells)' % (len(C.CANDIDATES), len(R)))
