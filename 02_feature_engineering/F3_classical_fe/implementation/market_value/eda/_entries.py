# -*- coding: utf-8 -*-
"""
The authored text of every proposal entry, held in ONE place.

`m17_proposal.py` builds the consolidated proposal from these; `m22_inventory.py` builds the
approved inventory from the same strings.  The alternative -- restating a feature's professional
motivation in a second document -- is how two documents come to disagree about the same feature,
and this study has already corrected enough of that.

The numbers are NOT here.  Every `{ID:quantity@scope}` token is substituted from an evidence CSV
at generation time by `_pro.Evidence`, so a figure that changes in the evidence changes in both
documents or fails the run.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

#  Part A -- the constructions the review approved.  Each entry is (id, heading, formula, source
#  fields, professional reading, evidence note, recommendation).
APPROVED = [
    ('A1', 'Economic', 'log season-end market value',
     'A1 = log(mv_season_end_eur)',
     '`mv_season_end_eur`',
     """The price the market has settled on at the moment the season ends, on the scale the target
     is measured in.""",
     """The target is a difference of logs, so a log level is the quantity that composes with it;
     this is a structural argument, not an empirical one, and §6.5 of `REPORT.md` records that A1
     reproduces `mv_season_end_eur` exactly in rank terms (tau_b = +1.000, exact discordant share
     {A1:exact_discordant_share}). Its value is the scale change, which no rank statistic can
     see. **Round two adds one correction**: the negative association of the valuation with the
     target is NOT established to be mean reversion. `REPORT.md` §3.5 shows the data carries the
     signature of both genuine reversion and transient pricing error, so the coefficient a model
     learns here must not be read as an economic estimate of reversion.""",
     'Include. Structural, not empirical; the reversion reading is withdrawn.'),

    ('A2', 'Economic', 'within-season log change in market value',
     'A2 = log(mv_season_end_eur) - log(mv_season_start_eur)',
     '`mv_season_end_eur`, `mv_season_start_eur`',
     """Whether the market was already revaluing the player during the observed season. Momentum
     in the valuation itself, measured on the target's own scale.""",
     """rho with the +1y target {A2:rho@h1}, gain over its strongest component
     {A2:gain@h1} with interval {A2:gain_ci@h1}. **The coverage figures are reconciled in round
     two** (`REPORT.md` §2.1): the field is present on 0.679-0.755 of development rows, the
     evidence tables' coverage column reads {A2:coverage@h1} because its denominator is rows
     already carrying the target, and the share of the cell an A2 measurement actually speaks for
     is **0.435-0.637**. The absent rows are cheaper, younger and grow more than twice as fast
     (§2.2), so an A2 association is measured on a systematically lower-growth subpopulation.""",
     'Include, with the subpopulation caveat stated wherever it is read.'),

    ('A5', 'Economic', 'market value relative to the typical valuation in the player\'s own league',
     'A5 = log(mv_season_end_eur) - median[ log(mv_season_end_eur) ] over development rows of the '
     'SAME league (mv_anchor_comp) in seasons <= Y; UNDEFINED where that league has fewer than '
     '10 such rows',
     '`mv_season_end_eur`, `mv_anchor_comp` (market_value supporting field)',
     """Whether a player is priced above or below the norm of the division he actually plays in. A
     player expensive for his league is a different proposition from a player expensive in
     absolute terms, and the review asked for the former.""",
     """**Redefined in round two** from the League-Tier reference to the player's actual league,
     with the reference-period rule the review asked for. The reference uses only seasons <= Y, so
     it is temporally valid by construction. min_n = 10 and a trailing window of all prior seasons
     were chosen by coverage sweep, not by association (rho is flat across the whole sweep).
     **Round four removes the League-Tier fallback.** The standing instruction is that A5 uses the
     actual league "rather than substituting the league tier", and the round-two build still
     substituted tier x season on the rows whose own league was too thin -- which meant the
     documented rule and the measured quantity were not the same thing on part of the population.
     Under the corrected rule those rows carry **no A5 value**: a structural absence, recorded as
     absence rather than filled with a different quantity. The cost is coverage and nothing else.
     Coverage falls from {A5:coverage_with_fallback@GK} to {A5:coverage_league_only@GK} for
     goalkeepers -- the cell where thin leagues bite -- and from 1.0000 to
     {A5:coverage_league_only@DEF}/{A5:coverage_league_only@MID}/{A5:coverage_league_only@FWD}
     outfield; on the rows both rules define, the two versions are **identical to the last bit**,
     and the association moves by at most +0.0116 in any of the twelve cells (median |move|
     0.0044).
     Measured on the corrected definition: rho {A5:rho@h1} at +1y, {A5:rho@h3} at +3y. At +1y the
     median gain is {A5:gain@h1} with interval {A5:gain_ci@h1}; **the interval lies strictly below
     zero in 10 of the twelve cells and straddles it in the remaining two, and in none is it
     above.** It does not beat raw log MV anywhere.
     It is nonetheless retained, on three grounds set out in `REPORT_EXTENDED.md` §6.1: the review's
     own complementarity standard; it reorders {A5:exact_discordant_share@h1} of pairs
     against its component and is nowhere near a duplicate of any approved input
     ({A5:nearest_input@GK} at rho {A5:rho_nearest@GK}, reordering
     {A5:discordant_vs_nearest@GK}); and it survives the adjustment that matters, retaining
     partial rho {A5:partial_age_value@h1} once age AND the absolute valuation are held fixed.
     That last is the economic content: **being expensive relative to your own league predicts
     decline over and above being expensive outright.**""",
     'Include as redefined, league-only. Negative gain recorded; retained on complementarity, not '
     'on gain. The goalkeeper cell loses 11.9% of its rows to structural absence.'),

    ('B1', 'Playing exposure', 'minutes per appearance',
     'B1 = minutes / matches',
     '`minutes`, `matches`',
     """Whether a player who appears is a starter or a substitute. Squad status rather than squad
     membership, and the one exposure quantity the raw counts do not already express.""",
     """rho {B1:rho@h1} at +1y, gain {B1:gain@h1} with interval {B1:gain_ci@h1}; it reorders
     {B1:discordant_share@h1} of pairs against its strongest component, well clear of the
     duplicate band, and `m15` confirms its nearest approved input over the WHOLE vocabulary is
     `minutes` itself, reordering 22.2% of pairs.""",
     'Include.'),

    ('C2', 'Competitive context', 'market value relative to the Club Tier median',
     'C2 = log(mv_season_end_eur) - median[ log(mv_season_end_eur) ] within club_tier over '
     'development rows of seasons <= Y',
     '`mv_season_end_eur`, `club_tier`',
     """How a player is priced against the players of comparable clubs. A cheap player at a strong
     club and an expensive player at a weak one are different recruitment propositions and this
     separates them.""",
     """**Round four corrects the reference period, and the correction costs C2 its headline
     result.** A5 was given a `seasons <= Y` reference rule in round two; C2's Club-Tier median was
     left as a median over EVERY development row of the cell, so a row in season Y was positioned
     against prices from seasons that had not happened yet. The reference is now trailing, on the
     same rule and the same min_n = 10 floor as A5's. The leak was not cosmetic: the reference
     moves by a median {C2:median_abs_reference_shift@DEF} log units (p95
     {C2:p95_abs_reference_shift@DEF} on defenders), **{C2:share_moving_over_0p05@DEF} of
     defender rows move by more than 0.05**, and the two versions reorder
     {C2:exact_discordant_old_vs_new@DEF} of all player pairs. Coverage is unaffected
     ({C2:rows_lost@DEF} rows lost).
     **What that removes.** Round one called C2 one of only two constructions whose gain interval
     cleared zero in all twelve cells. On the temporally valid reference the gain interval is
     above zero in **0 of 12** cells and below zero in 11 ({C2:gain@h1} at +1y, interval
     {C2:gain_ci@h1}). The apparent advantage over raw log MV was the leak: a reference built from
     future prices carries future information, and the target is a future price. That claim is
     withdrawn.
     **What it adds.** The round-two caution was that C2 reorders only 3.1-4.7% of pairs against
     raw `mv_season_end_eur` -- inside the 5% duplicate band. On the corrected reference it
     reorders {C2:discordant_vs_nearest@DEF} (DEF), {C2:discordant_vs_nearest@MID} (MID),
     {C2:discordant_vs_nearest@GK} (GK), {C2:discordant_vs_nearest@FWD} (FWD) -- outside the band
     in every cell. It also retains a partial association of {C2:partial_age_value@h3} at +3y once
     age and the absolute valuation are held fixed. **C2 and A1 remain close to collinear** and
     that is handed to the selection stage explicitly rather than inherited silently.""",
     'Include as corrected. The round-one gain claim is withdrawn; the feature is retained on its '
     'professional reading and its partial association, and the A1 collinearity is recorded for '
     'the selection stage.'),

    ('D2', 'Professional performance', 'goals and assists per 90',
     'D2 = `Goals per 90` + `Assists per 90`',
     '`Goals per 90`, `Assists per 90`',
     """Direct attacking output, the quantity the transfer market prices most visibly.""",
     """Goals and assists are the two halves of the same professional statement -- a contribution
     to a goal -- and the raw vocabulary splits them. The sum was approved in round one on a gain
     measurement; **round four supplies the four documentation items the round-one instrument
     could not produce**: the partial association, the exact discordant share, the
     whole-vocabulary nearest-input screen and per-horizon coverage. The approval is not
     reopened. What the new measurements show is that D2's marginal association is **negative and
     near zero** while its partial association is positive in all nine cells -- the sum is one of
     the constructions whose content only appears once age and price are held fixed.""",
     """Its nearest approved input is one of its own components in every cell, and on defenders it
     reorders {D2:discordant_vs_nearest@DEF} of pairs against `Assists per 90` -- outside the 5%
     duplicate band, but the closest margin of any approved professional construction. Goals and
     assists are summed with equal weight by fiat; the market does not necessarily price them
     equally."""),

    ('D3', 'Professional performance', 'finishing over expectation per 90',
     'D3 = `Goals per 90` - `xG per 90`',
     '`Goals per 90`, `xG per 90`',
     """Whether a player scores more than the chances he takes are worth. The market pays for goals;
     this separates the goals from the chance quality that produced them.""",
     """Finishing over expectation is the standard way the professional literature separates a
     goalscorer from a chance-taker, and both components are in the approved vocabulary. **Round
     four supplies the missing documentation items.** The whole-vocabulary screen puts D3's
     nearest approved input at `Goal conversion, %` -- not at either component -- reordering
     {D3:discordant_vs_nearest@DEF} to {D3:discordant_vs_nearest@FWD} of pairs, which is the
     intended outcome: conversion is a ratio and D3 a difference, so they rank players differently
     at the same raw inputs. Its partial association is positive in all nine cells and larger than
     its marginal in eight.""",
     """A difference of two small per-90 quantities, so it is noisy and heavily concentrated near
     zero for defenders. The exact discordant share against its strongest component runs past 0.5
     in the cells where that component is `xG per 90` ({D3:exact_discordant_share@DEF,h1} on
     defenders at +1y): D3 subtracts xG, so against xG itself the two orderings are largely
     opposed by construction. The duplication question is settled by the nearest-input screen, not
     by that column. `Goals per 90` includes penalties while `xG per 90` is the open-play
     expectation, so the difference carries a penalty-taking asymmetry; S3 measured the
     penalty-free version and was not approved."""),

    ('D7', 'Professional performance', 'successful duels per 90',
     'D7 = `Duels per 90` x `Duels won, %` / 100',
     '`Duels per 90`, `Duels won, %`',
     """Contests actually won, rather than contests entered. Volume and success rate carry different
     information about a player and the product is the one a recruiter reads.""",
     """**Round two vindicates the form rather than only the instance**: the pre-screen of all 59
     volume/rate pairs (`REPORT_EXTENDED.md` §5) shows duels x won-% reorders 0.163-0.201 of pairs
     against its volume, in the top tier of the screen, while the pairs round one rejected (all
     passes x accuracy, 0.054-0.079) sit below the 8% band. The screen now runs BEFORE proposal,
     not after. **Round four adds the partial association**, and D7 is the strongest professional
     construction in the inventory on it: {D7:partial_age_value@DEF,h3} on defenders at +3y,
     {D7:partial_age_value@MID,h3} on midfielders, {D7:partial_age_value@FWD,h3} on forwards --
     larger than its own marginal in every one of the nine cells.""",
     """Overlaps U1, U2 and U3, which are the aerial, offensive and defensive sub-totals of the
     same contests; the four together are expected to be mutually redundant and the selection
     stage receives that expectation explicitly. `Duels won, %` and `Duels per 90` are both
     approved inputs, so D7 is a product of two things already present."""),

    ('E4', 'Cross-category', 'log market value interacted with age',
     'E4 = log(mv_season_end_eur) x age',
     '`mv_season_end_eur`, `age`',
     """What a given price means depends on how old the player carrying it is: EUR 5m at 19 and
     EUR 5m at 31 are opposite recruitment situations.""",
     """The other of the two universal gainers: gain {E4:gain@h1} at +1y with interval
     {E4:gain_ci@h1}, clearing zero in all twelve cells. The prediction written beside its
     definition -- that a product is dominated by whichever factor varies more, so the valuation
     would swamp age -- was **wrong**: the product correlates 0.857-0.909 with age and 0.511-0.561
     with the valuation (`REPORT.md` §6.3(b)).""",
     'Include.'),
]

#  The one-line verdict for the summary table.  D2, D3 and D7 carry LIMITATIONS in the eighth
#  slot of their tuple rather than a recommendation, because round four gave them the full
#  seven-item entry; the summary table needs a sentence they no longer start with.
SHORT = {
    'D2': 'Include. Approved at review one; full documentation supplied at review four',
    'D3': 'Include. Approved at review one; full documentation supplied at review four',
    'D7': 'Include. Approved at review one; full documentation supplied at review four',
}


#  Part A2 -- the transfer candidate approved at review three.  It is held in the same structure
#  as Part B so the generator gives it the same seven documentation items.
T = {
'T1': ('T1 = `xG per 90` + `xA per 90`',
 """Expected involvement in goals: the chance quality a player generates for himself and for
 others, added together. The underlying version of the approved D2, which counts the outcomes
 rather than the chances.""",
 """Carried over from the career-classification specification, where the same construction is
 `F001` and applies to every outfield position. It arrives here with no presumption: it was
 measured on this objective's development data with the round-two instrument before being
 proposed. **Its case is made entirely on the partial association.** Marginally it is
 indistinguishable from zero and changes sign across cells ({T1:rho_range}); after
 rank-residualising on age and log current valuation it clears the cell's permutation floor in
 **9 of 9** cells and reaches {T1:partial_age_value@FWD,h3} on forwards at +3y, against a floor of
 0.0184 -- and it grows with the horizon in every position. Expected involvement looks worthless
 until price and age are held fixed, which is what a measure of underlying rather than realised
 output should do: the market has already paid for the goals, and what is left is the evidence
 that the chances were real.""",
 """Its gain over its strongest component is at or below zero in 8 of 9 cells, so it does not
 replace `xG per 90` or `xA per 90` and is not proposed as a replacement. xG and xA are vendor
 models whose definitions are outside this study's control, and summing them weights a chance a
 player takes himself equally with one he creates for someone else. On defenders the nearest
 approved input is `xA per 90` at rho {T1:rho_nearest@DEF}, the loosest of the three cells; on
 midfielders and forwards it is `xG per 90` at {T1:rho_nearest@MID} and {T1:rho_nearest@FWD},
 reordering {T1:discordant_vs_nearest@MID} and {T1:discordant_vs_nearest@FWD} of pairs."""),
}

WITHDRAWN = [
    ('D10', 'the goalkeeper shot-stopping residual',
     'D10 = `xG against per 90` - `Conceded goals per 90`',
     """**Withdrawn in round two.** The review asked that D10 be verified directly against the
     approved input `Prevented goals per 90`. Measured on all 3,993 goalkeeper development rows:
     Pearson **0.999684**, Spearman **0.999709**, exact discordant share **0.004327**, 99.82% of
     rows equal within 0.01, median absolute difference 0.003. **D10 is that metric**, and the
     residual disagreement is rounding in the published per-90 figures. The instrument was at
     fault, not the review: round one compared a candidate only against its own components, and
     D10 is genuinely novel against those. The round-two instrument screens every candidate
     against the entire approved vocabulary of its cell."""),
]

REJECTED = [
    ('C1', 'club strength ordinal relative to league tier',
     """Rejected by the review. The re-screen adds a supporting measurement: C1's nearest approved
     input is `club_tier` at rho +0.807, reordering 7.4% of pairs -- outside the duplicate band but
     the second-closest of any round-one proposal."""),
    ('D5', 'progressive share of passing',
     """Rejected by the review "because its observed direction currently lacks a convincing
     professional justification". **Round two supplies the justification and upholds the
     rejection** (`REPORT_EXTENDED.md` §2). D5 is a long-ball indicator, not a progression
     indicator: it correlates +0.610 to +0.637 with the long-pass share in every position, +0.414
     to +0.596 with mean pass length, and **-0.555 (DEF)** with passing accuracy. Its holders are
     older (rho +0.247 to +0.293 outfield). It is flat against price (-0.014 to +0.040) and against
     competitive level (-0.043 to +0.015), so the "cheap player in a weak league" reading is
     **refuted**. Holding age and price fixed removes half the association on defenders and 81% of
     it on midfielders. The direction is coherent -- directness by long ball in ageing players --
     which is exactly why it is a poor expression of ball progression. The replacement is the R
     family in Part B, whose progression measures do not reduce to long passing, plus V2 where the
     long-ball content is the thing being measured rather than a confound."""),
]


# =============================================================================================
#  The decision rule for Part B, stated BEFORE the round-two measurements were read.
#
#  Round one decided candidate by candidate and the reasoning drifted: D10 was recommended on a
#  gain that cleared zero while being a duplicate of an input nobody had compared it to.  A rule
#  fixed in advance cannot drift, and where judgement overrides it the override is visible as an
#  override.
#
#    REJECT (duplicate)   -- reorders under 5% of pairs against SOME approved input of its cell
#    REJECT (coverage)    -- defined on under half the rows of its applicable cells
#    PROPOSE              -- either the gain interval is above zero in most of its cells,
#                            OR its partial association clears the cell's permutation floor in
#                            most of its cells.  The second arm is the review's own standard:
#                            "it does not have to exceed the strongest component's marginal
#                            association to merit consideration".
#    HOLD                 -- neither; recorded with its measurements, not proposed.
# =============================================================================================
DUP_BAND = 0.05
COV_FLOOR = 0.50


def verdict(cid, R2, NN, floors):
    c = R2[R2.id == cid].dropna(subset=['rho'])
    if c.empty:
        return 'HOLD', 'no cell reached the 200-row floor'
    nn = NN[(NN.id == cid) & NN.nearest_input.notna()]
    worst = nn.discordant_vs_nearest.min() if not nn.empty else np.nan
    if np.isfinite(worst) and worst < DUP_BAND:
        row = nn.loc[nn.discordant_vs_nearest.idxmin()]
        return 'REJECT', ('duplicates the approved input `%s` (%s: rho %+.4f, reorders %.4f)'
                          % (row['nearest_input'], row['pos'], row['rho_nearest'], worst))
    cov = c.coverage.median()
    if np.isfinite(cov) and cov < COV_FLOOR:
        return 'REJECT', 'coverage %.3f, below the %.2f floor' % (cov, COV_FLOOR)
    above = int(c.gain_excludes_zero_above.sum())
    clears = int(sum(abs(r.partial_age_value) > floors[r['pos']] for _, r in c.iterrows()
                     if np.isfinite(r.partial_age_value)))
    half = len(c) / 2.0
    if above > half:
        return 'PROPOSE', 'gain above zero in %d of %d cells' % (above, len(c))
    if clears > half:
        return 'PROPOSE', ('complements rather than replaces: partial association clears the '
                           'permutation floor in %d of %d cells, gain above zero in %d'
                           % (clears, len(c), above))
    return 'HOLD', ('gain above zero in %d of %d cells, partial clears the floor in %d'
                    % (above, len(c), clears))


def strength(cid, R2):
    """How a PROPOSE was earned.  The rule itself is NOT changed by this -- it was fixed before
    the measurements were read -- but 'cleared the floor' and 'beat its own components' are very
    different grades of evidence and the reviewer is entitled to see which one applies."""
    c = R2[R2.id == cid].dropna(subset=['rho'])
    if c.empty:
        return '-'
    half = len(c) / 2.0
    if int(c.gain_excludes_zero_above.sum()) > half:
        return 'A'          # beats its strongest component in most cells
    if int(c.gain_below_zero.sum()) > half:
        return 'C'          # clears the floor, but is beaten by its component in most cells
    return 'B'              # clears the floor; gain indistinguishable from zero


# =============================================================================================
#  Part B -- the round-two candidates.  Per entry: (formula, professional reading, the empirical
#  relationship that motivated it, limitations).  The measurements and the verdict are generated.
# =============================================================================================
B = {
'R1': ('R1 = `Progressive passes per 90` + `Progressive runs per 90`',
 """Total ball progression, however achieved. A midfielder who moves the ball forward twenty times
 a game is doing the same job whether he passes it or carries it, and the two raw metrics split
 that job in half.""",
 """`Progressive runs per 90` is among the strongest professional metrics in the study -- top-five
 marginal association in DEF, MID and FWD (`REPORT.md` §3.3) and a top-three partial association in
 MID and FWD (`REPORT_EXTENDED.md` §1.2). `Progressive passes per 90` is one of the metrics that
 REVERSES sign once age and price are removed (MID -0.058 -> +0.050). Summing them tests whether
 the market prices progression as a whole or only the carrying half.""",
 """The two components are on the same per-90 scale but are not interchangeable: a run and a pass
 are different actions, and the sum weights them equally by fiat."""),

'R2': ('R2 = `Progressive runs per 90` / (`Progressive passes per 90` + `Progressive runs per 90`)',
 """How a player progresses the ball -- by carrying it or by passing it. A style axis, not a
 quality axis.""",
 """The direct answer to what went wrong with D5. D5 was a share of PASSING and turned out to be
 the long-ball share (§2). R2 is a share of PROGRESSION and involves no comparison to passing
 volume at all, so it cannot inherit that confound. Whether it carries signal is an open question
 the measurement answers.""",
 """Undefined where a player neither passes progressively nor runs progressively. A style measure
 is expected to be strongly role-dependent, and §3.1 shows role strata are too small here to
 resolve that."""),

'R3': ('R3 = `Dribbles per 90` x `Successful dribbles, %` / 100',
 """Take-ons actually completed. Beating an opponent is the action; attempting and failing is not
 the same product.""",
 """The volume/rate pre-screen (§5) puts dribbles x success at 0.077 (DEF), 0.086 (MID), 0.097
 (FWD) -- just over the 8% band for the two positions where dribbling is a primary skill and just
 under it for defenders. `Dribbles per 90` is a top-five partial association for forwards
 (+0.092).""",
 """Borderline on the pre-screen for defenders, where the success rate adds least. The positional
 split is reported rather than smoothed over."""),

'R4': ('R4 = `Accelerations per 90` / `Dribbles per 90`',
 """Whether a player's threat is running past opponents or taking them on. Two different ways of
 being hard to contain.""",
 """`Accelerations per 90` is a top-five marginal association for forwards at +3y (+0.128) and
 appears among the monotone tier gradients for defenders. The ratio separates it from take-on
 volume, which the raw pair does not.""",
 """Undefined where a player attempts no dribbles -- the coverage column reports how often. A ratio
 of two noisy per-90 counts is itself noisy at low minutes."""),

'R5': ('R5 = `Accurate progressive passes, %` - `Accurate passes, %`',
 """How much accuracy a player keeps when he plays forward rather than sideways. Progression
 without turnovers -- the thing D5 was reaching for and missed.""",
 """**This is the construction §2 argues for.** D5 failed because a share of passing is a long-ball
 proxy. R5 is not a share: it is the accuracy penalty a player pays for progressing, and a player
 who progresses at no cost in accuracy is doing something a long-ball player is not. Both components
 reverse sign on the partial (`Accurate progressive passes, %` MID -0.052 -> +0.061; `Accurate
 forward passes, %` DEF -0.002 -> +0.066), which is why the difference is measured on the partial
 as well as the margin.""",
 """A difference of two percentages, so it inherits both their denominators; a player with very few
 progressive passes has a noisy first term."""),

'R6': ('R6 = `Through passes per 90` x `Accurate through passes, %` / 100',
 """Completed balls played through a defensive line -- the single hardest pass in the vocabulary
 and the one most likely to produce a chance.""",
 """**The strongest pair in the whole volume/rate pre-screen**: the product reorders 0.197-0.237 of
 pairs against its own volume, the highest of 59 pairs in every position. Completion is genuinely
 in doubt for a through ball in a way it is not for a short pass, so the rate carries real
 information.""",
 """Through-ball volume is low and zero-inflated for defenders, so the product is heavily tied at
 zero there; the tie-mass column reports it."""),

'N1': ('N1 = `Passes to penalty area per 90` x `Accurate passes to penalty area, %` / 100',
 """Completed deliveries into the box. The last pass before a shot, counted only when it arrives.""",
 """Pre-screen 0.111-0.144, comfortably over the band. `Touches in box per 90` is a top-four partial
 association for forwards (+0.097), so the box is where the priced action is; this is the supply
 side of it.""",
 """Correlated with crossing volume for wide players, which N3 measures separately."""),

'N2': ('N2 = `Smart passes per 90` x `Accurate smart passes, %` / 100',
 """Completed line-breaking passes -- the creative, high-risk ball, counted only when it works.""",
 """Pre-screen 0.131-0.158. `Smart passes per 90` is the one metric in the whole conditional scan
 with a clean monotone gradient on BOTH ordered conditioners (§3.2): midfielders +0.037 at age <=21
 falling to -0.088 at 28+, and +0.011 for the cheapest quartile falling to -0.102 for the dearest.
 It is also a top-five marginal association for midfielders in round one, with a NEGATIVE sign
 (-0.086) that the age gradient now explains.""",
 """Vendor-defined 'smart pass' is a judgement category, not a geometric one, so its definition is
 outside this study's control."""),

'N3': ('N3 = `Crosses per 90` x `Accurate crosses, %` / 100',
 """Completed crosses. Volume alone rewards a player for hitting the first defender.""",
 """Pre-screen 0.107-0.154. The flank-specific accuracy metrics appear in the conditional scan's
 widest role spreads, which §3.1 reads as small-cell artefacts -- the combined measure avoids
 splitting the sample by flank.""",
 """Strongly role-dependent: a centre-back's cross count is near zero and the product with it."""),

'N4': ('N4 = `Assists per 90` - `xA per 90`',
 """Whether a player's creation converts into assists beyond what the chances he made were worth.
 The creative mirror of the approved D3.""",
 """D3 (goals minus xG) was approved on a measured gain. N4 applies the same form to creation,
 where the components exist in the same vocabulary. Because an assist depends on a team-mate
 finishing, N4 is expected to be noisier than D3 and that expectation is stated before the
 measurement.""",
 """Contains a team-mate's finishing, so it is only partly the player's own. A difference of two
 small per-90 quantities, heavily tied near zero."""),

'S1': ('S1 = `Shots per 90` x `Shots on target, %` / 100',
 """Shots that actually test the goalkeeper.""",
 """Pre-screen 0.172-0.228, second-highest of the 59 pairs. `Shots per 90` is the second-strongest
 partial association for forwards (+0.0995).""",
 """On-target percentage is low-variance for defenders, where shot volume is small."""),

'S2': ('S2 = `xG per 90` / `Shots per 90`',
 """The average quality of the chances a player gets into. A striker taking six shots from distance
 and one taking two from the six-yard box are different players.""",
 """`xG per 90` is one of the metrics that reverses sign on the partial for forwards (-0.017 ->
 +0.045), which says the raw volume was carrying price. Dividing by shots removes the volume and
 leaves position quality.""",
 """Undefined where a player takes no shots -- a large share of defenders. Reported in the coverage
 column rather than imputed."""),

'S3': ('S3 = `Non-penalty goals per 90` - `xG per 90`',
 """Finishing over expectation with penalties removed. A penalty taker accumulates goals the market
 may price differently from open-play finishing.""",
 """The approved D3 uses `Goals per 90`, which includes penalties, while `xG per 90` in this
 vocabulary is the open-play expectation. S3 removes that asymmetry. It is proposed as a companion
 to D3, not a replacement, and the redundancy measurement against D3 is the point of the entry.""",
 """Expected to be highly correlated with D3; whether it is distinct enough is exactly what the
 nearest-input screen reports."""),

'S4': ('S4 = (`Goals per 90` + `Assists per 90`) - (`xG per 90` + `xA per 90`)',
 """Total attacking over-delivery: both halves of the approved D2, measured against what the
 underlying chances were worth.""",
 """D2 (goals + assists) and D3 (goals - xG) are both approved. S4 is their combination and tests
 whether over-delivery in the two channels is one quantity or two.""",
 """Four components, so the most compound construction proposed; its gain is measured against the
 strongest of the four, which is a demanding comparison."""),

'U1': ('U1 = `Aerial duels per 90` x `Aerial duels won, %` / 100',
 """Aerial contests won. The approved D7 does this for all duels; the aerial ones are a separate
 physical skill.""",
 """Pre-screen 0.107-0.154. `Aerial duels won, %` is one of the largest sign reversals in the study
 for defenders: marginal +0.006, partial **+0.0735**, a shrink factor of 12.1. Winning headers
 looks worthless until you hold age and price fixed.""",
 """Overlaps D7, which already includes aerial duels in its total; the redundancy measurement
 against D7 is reported."""),

'U2': ('U2 = `Offensive duels per 90` x `Offensive duels won, %` / 100',
 """Contests won while in possession -- beating a man with the ball at your feet.""",
 """Pre-screen 0.087-0.170, strongest for forwards. Related to dribbling but not identical: an
 offensive duel includes shielding and holding the ball up.""",
 """Overlaps R3 and D7."""),

'U3': ('U3 = `Defensive duels per 90` x `Defensive duels won, %` / 100',
 """Contests won while out of possession.""",
 """Pre-screen 0.109-0.131. The defending family is the one family whose partial association is
 SMALLER than its marginal in every position (shrink 0.33-0.94, §1) -- defensive output is the part
 of the vocabulary most explained by age and price, which makes a cleanly-measured version of it
 worth testing.""",
 """Overlaps D7 and U1; the three duel products together are expected to be mutually redundant and
 the measurement says by how much."""),

'U4': ('U4 = `Defensive duels per 90` / `Duels per 90`',
 """What share of a player's contests are defensive. A role axis: how much of his game is spent
 without the ball.""",
 """Proposed as a style measure rather than a quality one, to test whether the market prices role
 composition directly. §4.2 of `REPORT.md` found role to be the dominant axis of the input space
 (PC1 eta-squared 0.45-0.80), so a compact role descriptor is worth one entry.""",
 """A pure style measure with no quality content; if it associates with the target it is because
 role is priced, which is already available through `pos_primary`."""),

'U5': ('U5 = `Aerial duels won, %` - median[ `Aerial duels won, %` ] within the height decile',
 """Winning more in the air than a player of that height usually does. Timing and leap rather than
 stature.""",
 """`height` is the only non-age block whose target association exceeds its level association
 (`REPORT.md` §3.1), and `Aerial duels won, %` is a large defender sign reversal. The residual
 asks whether the aerial signal is height or skill.""",
 """**needs_ref**: the height-decile median is computed on development rows and must be recomputed
 under the build's own row-set rule. §5 of m12 measured the stratum-median movement for metrics
 generally at 0.08-0.16 of the metric's own spread; if height moves the aerial median less than
 that, U5 largely returns its own component."""),

'V1': ('V1 = `Forward passes per 90` / `Passes per 90`',
 """What share of a player's passing goes forward. Directness.""",
 """Proposed WITH its confound measured, not in spite of it. §2 showed D5 -- the progressive share
 -- is 0.61-0.64 correlated with the long share. V1, V2 and V3 are measured against each other and
 against `Average pass length` so the family's internal structure is visible rather than
 assumed.""",
 """Expected to share D5's long-ball content. The entry reports it rather than hiding it."""),

'V2': ('V2 = `Long passes per 90` / `Passes per 90`',
 """What share of a player's passing is long. The quantity §2 found hiding inside D5.""",
 """Proposed as the honest version of the D5 finding: if the market is pricing long-ball style, the
 long-ball share should be the feature carrying it, not a progression measure that happens to
 correlate with it.""",
 """A pure style measure. Outfield only -- the goalkeeper version is G3, and proposing both would
 duplicate."""),

'V3': ('V3 = `Passes to final third per 90` / `Passes per 90`',
 """What share of a player's passing reaches the final third. Territory rather than direction.""",
 """`Passes to final third per 90` is a MID sign reversal (-0.045 -> +0.046) and one of the largest
 age-median movers in the m12 stratum-spread pre-check (0.429 of its own spread for midfielders).""",
 """Shares a denominator with V1 and V2; the three cannot all be independent."""),

'V4': ('V4 = `Accurate forward passes, %` - `Accurate passes, %`',
 """The accuracy a player gives up by playing forward. R5's sibling, on forward rather than
 progressive passes.""",
 """`Accurate forward passes, %` is the largest DEF sign reversal in the study: marginal -0.0016,
 partial **+0.0656**, a shrink factor of 40.6. The difference form asks whether it is forward
 accuracy that matters or simply accuracy.""",
 """Highly correlated with R5 by construction, since progressive passes are a subset of forward
 passes; the redundancy measurement between them is the deciding evidence."""),

'V5': ('V5 = `Accurate long passes, %` - `Accurate passes, %`',
 """How well a player hits long balls relative to his passing generally. Range as a skill rather
 than as a style.""",
 """§2 established that long passing is what D5 was measuring and that it goes with LOW overall
 accuracy (-0.555 on defenders). V5 separates the two: a player who is accurate long AND accurate
 short is a different proposition from one who is long because he cannot keep the ball.""",
 """Outfield only; G4 is the goalkeeper version."""),

'V6': ('V6 = `Passes per 90` / `Received passes per 90`',
 """Whether a player gives more passes than he receives. A circulation measure: above one he is a
 distributor, below one an end point.""",
 """`Passes per 90` is a top-three partial association for goalkeepers (+0.073) and midfielders
 (+0.081), and `Received passes per 90` is in the same vocabulary, so the ratio costs nothing new.
 It tests whether involvement is about volume or about direction of flow.""",
 """Near one for most outfield players by construction, so its spread may be too small to carry
 information; the tie-mass and spread columns report it."""),

'W1': ('W1 = `PAdj Interceptions` + `PAdj Sliding tackles`',
 """Possession-adjusted defensive volume. Both components are already adjusted for how much of the
 ball the player's team has, so the sum is comparable across teams of different styles.""",
 """The defending family shrinks on the partial rather than growing (§1), which says its raw
 versions are the most contaminated by age and price. The possession-adjusted pair is the part of
 the family already corrected for team context, and summing them tests whether defensive volume
 survives that correction.""",
 """The vendor's possession adjustment is outside this study's control. Interceptions and tackles
 are different actions summed by fiat."""),

'W2': ('W2 = `Fouls per 90` / `Defensive duels per 90`',
 """How often a defender has to foul to win the ball back. The discipline cost of defending.""",
 """Neither component is strong on its own, which is precisely why the ratio is worth a test:
 fouls are only interpretable against the defensive volume that produced them, and the market
 arguably prices the cleanliness rather than the count.""",
 """Undefined where a player contests no defensive duels. Refereeing standards vary by competition
 and the ratio inherits that."""),

'W3': ('W3 = `Yellow cards per 90` / `Fouls per 90`',
 """How severe a player's fouls are -- what share of them are punished.""",
 """A severity measure that neither raw count expresses. Proposed with low expectations and the
 expectation stated: card rates are small, noisy and refereeing-dependent.""",
 """Heavily zero-inflated and undefined where a player commits no fouls. Expected to fail the tie-
 mass and coverage checks; included so the failure is on the record rather than assumed."""),

'G1': ('G1 = `Prevented goals per 90` / `Shots against per 90`',
 """Goals prevented per shot faced. A goalkeeper behind a bad defence faces more shots and
 accumulates more prevented goals without being better; dividing removes the workload.""",
 """**This is the correct version of what D10 was trying to be.** D10 turned out to be `Prevented
 goals per 90` itself (§0.4). G1 divides that approved input by an approved input, which is a
 genuinely different quantity rather than a restatement -- and the nearest-input screen over the
 whole goalkeeper vocabulary is the test it must pass.""",
 """Undefined where a goalkeeper faces no shots. The goalkeeper cell is the small one (3,993
 development rows) with the highest noise floor (0.037)."""),

'G2': ('G2 = `Save rate, %`/100 - (1 - `xG against per 90` / `Shots against per 90`)',
 """Save rate above the save rate the shots faced deserved. The expected save rate is one minus the
 average quality of the shots arriving.""",
 """`Save rate, %` is the strongest partial association in the goalkeeper cell (+0.0799) and
 `Prevented goals per 90` the third (+0.0716). G2 expresses the same idea on a rate scale rather
 than a count scale, which is why it is measured against G1 for redundancy as well as against its
 own components.""",
 """Three components, so the most compound goalkeeper construction. Expected to be close to G1;
 the entry reports how close."""),

'G3': ('G3 = `Long passes per 90` / `Passes per 90`  (goalkeepers)',
 """How much of a goalkeeper's distribution is long. Whether he plays out or kicks.""",
 """`Average long pass length, m` is a goalkeeper sign reversal (-0.024 -> +0.052) and `Passes per
 90` is a top-three goalkeeper partial (+0.073), so distribution style is where the goalkeeper
 signal sits. The modern goalkeeper market prices playing out, and this is the direct measure of
 it.""",
 """Goalkeeper only -- V2 is the outfield version and proposing both for the same position would
 duplicate."""),

'G4': ('G4 = `Accurate long passes, %` - `Accurate passes, %`  (goalkeepers)',
 """Whether a goalkeeper's long distribution finds its target relative to his passing generally.""",
 """The companion to G3: style and execution separated. `Average long pass length, m` reverses sign
 on the partial, which says long distribution is priced once age and price are held fixed.""",
 """Goalkeeper only; V5 is the outfield version."""),

'X1': ('X1 = `Progressive runs per 90` - median[ `Progressive runs per 90` ] within the age',
 """Carrying output relative to players of the same age. A 19-year-old and a 31-year-old who run
 the ball forward equally often are not doing equally remarkable things.""",
 """§3.2 established that age genuinely modulates what performance is worth -- monotone gradients at
 **3.81x** the chance rate, the strongest conditioner by a distance. The cohort residual is the
 form that encodes it without an interaction term per metric. `Progressive runs per 90` is chosen
 because it is the strongest professional metric in the study and because m12's stratum-spread
 pre-check puts its age-median movement at 0.350 of its own spread for defenders -- above the 0.25
 line below which a residual largely returns its own component.""",
 """**needs_ref.** A6 failed in round one because the per-age valuation median barely moves. The
 pre-check says this metric's median does move, but the residual is still mostly the metric and
 the redundancy measurement against the raw component is the deciding evidence."""),

'X2': ('X2 = `Smart passes per 90` - median[ `Smart passes per 90` ] within the valuation decile',
 """Creative risk-taking relative to players at the same price point.""",
 """The single best-evidenced conditional relationship in the study: `Smart passes per 90` on
 midfielders runs +0.011 for the cheapest valuation quartile to **-0.102** for the dearest, and
 +0.037 to -0.088 across age bands (§3.2) -- monotone on both. m12's pre-check puts its
 valuation-decile median movement at 0.356 of its own spread, the largest of any metric.""",
 """**needs_ref.** Valuation deciles are computed within the cell on development rows."""),

'X3': ('X3 = `Accurate progressive passes, %` - median[ ... ] within the valuation decile',
 """Progressive passing accuracy relative to players at the same price.""",
 """The metric with the clearest sign reversal in the midfield cell (-0.052 -> +0.061) and a
 valuation-decile median movement of 0.316 (MID) and 0.310 (DEF) in the pre-check -- both above the
 0.25 line.""",
 """**needs_ref.** A percentage residual, so bounded and compressed at the extremes."""),

'X4': ('X4 = `Progressive passes per 90` - median[ `Progressive passes per 90` ] within the age',
 """Progressive passing volume relative to players of the same age.""",
 """The largest age-median mover in the pre-check: 0.487 of its own spread for midfielders, the
 highest ratio measured. It is also a MID sign reversal (-0.058 -> +0.050). If any cohort residual
 is going to be more than its component, the pre-check says this is the one.""",
 """**needs_ref.** Shares a component family with X1 and R1; mutual redundancy reported."""),
}
