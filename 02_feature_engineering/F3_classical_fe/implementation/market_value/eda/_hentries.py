# -*- coding: utf-8 -*-
"""
The authored text of every historical proposal entry, read by `m29_hist_proposal.py`.

Same rule as `_entries.py`, which holds the single-season text: **prose is authored, every number
is a token.**  A token names a feature, a quantity and an optional scope, and is resolved against
the `m26_*` and `m27_*` evidence tables at generation time.  An unresolved token is a hard error.

Each entry is (name, formula, professional reading, limitations).  The empirical paragraph is
assembled by the generator from the measurement tables, because an authored sentence about a
measurement is exactly the thing that drifts out of date when the measurement is re-run.

NOTATION.  `m_t` is the value at the cutoff season Y.  `m_{t-1}` is the value at the previous
OBSERVED season, which is not necessarily Y-1 -- a gap season is skipped, not interpolated.
`prior` means the observed seasons strictly before the cutoff.  `d` is the window depth, the
number of observed seasons, which is 2, 3, 4 or 5.  Every operator is defined on the occupied
part of the window only and is UNDEFINED where the window does not support it; nothing is filled
in, and a construction that needs two seasons is absent at depth 1 rather than set to zero.
"""

#  ---------------------------------------------------------------------------------------------
#  The four development operators.  One definition, applied across blocks, is what makes the
#  representation one representation rather than a collection.
#  ---------------------------------------------------------------------------------------------
OPERATORS = [
    ('vs_prev', 'm_t - m_{t-1}',
     'What changed in the most recent step. The sharpest reading of momentum, and the noisiest: '
     'it is a difference of two single-season observations, so it inherits both of their '
     'sampling errors.'),
    ('vs_mean_prior', 'm_t - mean(m over the prior observed seasons)',
     'Where the current season sits against the player\'s own recent normal. Averaging the prior '
     'seasons is what separates a genuine step from a one-season fluctuation, and it is the '
     'reason this operator and `vs_prev` are both carried rather than one standing in for the '
     'other -- except at depth 2, where they are the same number by construction.'),
    ('vs_peak', 'direction * (m_t - best(m over the whole window))',
     'Distance from the player\'s own best season, signed so that 0 always means "at his own '
     'best" and a negative value means short of it. For a metric where a lower value is better, '
     'the best is the minimum and the difference is negated, so the reading never flips.'),
    ('slope', 'OLS slope of m on the OBSERVED-SEASON index',
     'The direction and steepness of the whole window in one number. The index counts observed '
     'seasons rather than calendar years, so a gap season does not stretch the denominator; '
     'elapsed calendar time is carried separately by the window block, which is the same '
     'separation the classification specification made.'),
]

#  ---------------------------------------------------------------------------------------------
#  Block A -- economic development
#  ---------------------------------------------------------------------------------------------
A = {
    'HA1': ('market value against its own historical peak',
            'log MV_t - max(log MV over the window)',
            'How far below his own best valuation the player is priced now. Zero means he has '
            'never been worth more; a large negative value means the market has already marked '
            'him down from a level it once paid. This is the historical analogue of the '
            'single-season `A1`, and the classification study found the same construction to be '
            'among its stronger economic features.',
            'Bounded above at zero by construction, so the distribution is one-sided and the '
            'mass at exactly zero is large -- it is every row whose cutoff season IS the peak. '
            'It is also mechanically related to the target\'s own baseline: the target subtracts '
            'log MV_t, and so does this feature.'),
    #  HA2 is WITHDRAWN (m32 section 1).  Its entry is removed from the proposal rather than
    #  rewritten, and the withdrawal with its evidence is printed in the negative section.
    '_HA2_WITHDRAWN': ('market value against the previous observed season',
            'log MV_t - log MV_{t-1}',
            'The most recent repricing, in log units. A player the market moved up last year and '
            'a player it moved down last year are in materially different negotiating positions '
            'even at the same current valuation.',
            'Undefined where the previous season carries no valuation, which is not rare: the '
            'market-value slot has genuine missingness beyond window depth, most visibly at '
            '`_s2`.'),
    'HA3': ('the trajectory of the valuation across the window',
            'OLS slope of log MV on the observed-season index',
            'Whether the market has been revaluing the player upward or downward over his whole '
            'observed history, and how fast. In classification this was the strongest of the '
            'economic trajectory measures.',
            'Needs at least two valued seasons. **At depth 2 it is the one-step change rescaled, '
            'and that change is the approved single-season `A2`** (m32 section 1), so it '
            'carries nothing new for those rows. It separates from depth 3 upward.'),
    'HA4': ('observed seasons since the valuation peak',
            'number of observed seasons between the peak season and the cutoff',
            'Recency of the player\'s best price. A player at his peak now and a player four '
            'seasons past it can be at the same distance from it and mean very different things.',
            'Where the maximum is attained in several seasons the MOST RECENT occurrence is used '
            '-- a player who reached a level, dipped and returned to exactly it is at his peak '
            'now, not several seasons past it. This is the tie rule the classification study '
            'adopted after measuring that the alternative moved the association materially. It '
            'is also bounded by the window depth, which is the condition under which the '
            'restricted permutation cannot fully break the association (see the floor section).'),
    'HA5': ('market value against the mean of the prior seasons',
            'log MV_t - mean(log MV over the prior observed seasons)',
            'The current price against the player\'s own recent normal, which smooths the '
            'single-season noise a one-step change carries in full.',
            '**At depth 2 this is the one-step change, which is itself the approved single-season `A2`** -- because the start-of-season valuation is literally the previous season"s closing valuation for 87.5-92.0% of rows (m32 section 1). For the depth-2 rows it therefore adds nothing over an approved column; it separates from depth 3 upward, which is where it is carried for.'),
    'HA6': ('the depth of the valuation drawdown within the window',
            'max(log MV) - min(log MV) over the window',
            'The total range the market has priced this player across, in log units. A wide '
            'range is a player the market has repeatedly changed its mind about; a narrow one is '
            'a player it has been consistent on. Unlike every other feature in this block it is '
            'not anchored to the cutoff season, so it describes the career rather than the '
            'present position.',
            'Mechanically increasing in depth: a wider window has more chances to contain both a '
            'high and a low. The depth block is carried alongside so that a model can condition '
            'on it, but the feature itself does not correct for it.'),
    'HA7': ('the largest transfer fee ever paid for the player, in log units',
            'log1p(max prior transfer fee at the cutoff)',
            'The clearest externally validated statement of what a buying club has actually '
            'committed for this player. A valuation is an estimate; a fee is a realised price. '
            'In the classification study the equivalent construction was the single strongest '
            'feature in the entire historical representation.',
            'Absent for every player who has never moved for a fee, which is the majority of the '
            'population; `log1p` maps a recorded fee of zero to zero rather than discarding it, '
            'so a free move and an unrecorded move are NOT the same value. The field is '
            'Transfermarkt-sourced and its coverage is better for expensive players than for '
            'cheap ones, which is a selection effect on the feature, not only on its coverage.'),
    'HA8': ('years since that largest fee',
            'season year - year(date of the largest prior fee)',
            'How stale the external price signal is. A record fee two years old says something '
            'about the player now; the same fee eight years old says something about who he was.',
            'Carries the coverage of `HA7` and additionally needs the fee to be dated. The round-'
            'two work established that all dated fees in this layer fall at or before the cutoff, '
            'so the field introduces no look-ahead.'),
    'HA9': ('the fee record against the current valuation',
            'log1p(max prior fee) - log MV_t',
            'Whether the player is currently valued above or below what someone once paid for '
            'him. The gap between a realised price and a current estimate is the quantity a '
            'selling club argues over.',
            'The two sides are not the same kind of quantity -- one is a transaction, the other '
            'an estimate -- and they are not deflated to a common year, so part of the spread is '
            'football-wide price inflation between the fee date and the cutoff season.'),
    'HA10': ('the number of paid transfers in the player\'s history',
            'prior paid-transfer count at the cutoff',
            'How often a club has been willing to pay for this player. A count of realised '
            'transactions is a different statement from the size of the largest one.',
            'Accumulates with career length, so it is partly an age measure. It is also one of '
            'the features whose association the restricted permutation cannot fully break.'),
    'HA11': ('growth in the fee record across the window',
            'log1p(fee record at cutoff) - log1p(fee record at the oldest observed season)',
            'Whether the external price ceiling moved during the window. Zero means the record '
            'is older than the window; positive means a new record was set inside it.',
            'Zero both when no new record was set and when the player has no fee history at all '
            'above the window\'s start; those two cases are not distinguished by the value, only '
            'by `HA7`\'s availability alongside it.'),
    'HA12': ('moves made inside the window',
            'move count at cutoff - move count at the oldest observed season',
            'Mobility during the observed period, counting moves with and without a fee. A '
            'player who has changed club three times in four seasons is a different proposition '
            'from one who has not moved at all.',
            'Counts the move, not its direction or quality: a loan return and a step up read the '
            'same. The competitive block is what carries direction.'),
}

#  ---------------------------------------------------------------------------------------------
#  Block C -- competitive-level development.  TIERS ARE ORDINAL AND LOWER IS STRONGER.
#  ---------------------------------------------------------------------------------------------
C_NOTE = """
Both level families are ordinal: `tier` is the league's standing and `club_tier` the club's, and
in both a LOWER number is the stronger level.  No construction here subtracts one tier from
another or treats the steps as equally spaced -- the distance from tier 1 to tier 2 is not the
distance from tier 7 to tier 8, and nothing in the data says it is.  Every feature below is a
membership statement, a sign, or a share.  That is the same restriction the classification
specification imposed, and it is the reason this block has five constructions rather than the
dozen an interval reading would permit.

The block is instantiated TWICE, once on each family: `HC*` on the league tier and `HK*` on the
club tier.  They are not interchangeable.  A player can hold his league level while moving
between a title contender and a relegation candidate inside it, and the two families separate
exactly those cases.
"""
C = {
    '1': ('at the best level of the window',
          '1 if the cutoff level is at least as strong as the best level in the window, else 0',
          'Whether the player is currently playing at the highest level he has reached. A yes is '
          'a player who has not slipped back; a no is one who has.',
          'Binary, so it carries a large tie mass and cannot express HOW far below his best he '
          'is. That distinction is deliberate: the ordinal scale does not support a distance.'),
    '2': ('the direction of the most recent level step',
          'sign(level_{t-1} - level_t), so +1 is a move UP',
          'Whether the player\'s last move was upward, sideways or downward. The sign is the only '
          'part of an ordinal step that is meaningful.',
          'Three-valued, and the overwhelming majority of rows are 0 because most players do not '
          'change level between consecutive seasons. The information is concentrated in a small '
          'minority of rows.'),
    '3': ('net level progression across the window',
          'number of upward steps minus number of downward steps, counted chronologically',
          'The overall direction of the player\'s competitive path. A player who stepped up twice '
          'and down once has risen on net.',
          'Counts steps without weighting them: a move from tier 4 to tier 3 and a move from '
          'tier 2 to tier 1 both count as one. Again, this is the ordinal restriction, not an '
          'oversight. Mechanically bounded by depth.'),
    '4': ('the share of window MINUTES played at the best level',
          'minutes in seasons at the best level / total window minutes',
          'How much of his actual playing time the player spent at his highest level. A player '
          'who reached the top level and sat on the bench there is distinguished from one who '
          'played there.',
          'Undefined where the window carries no minutes. A player with one heavy season at a '
          'lower level and a light season at a higher one reads low, which is the intended '
          'reading but is easy to misread as "never reached the level".'),
    '5': ('the share of window SEASONS at the best level',
          'seasons at the best level / observed seasons',
          'The same question weighted by seasons rather than minutes. Carried alongside `4` '
          'because the two separate exactly when playing time is uneven, which is the case worth '
          'seeing.',
          'Mechanically coupled to depth: at depth 2 the value can only be 0.5 or 1.0.'),
}

#  ---------------------------------------------------------------------------------------------
#  Block E -- playing-time and role development
#  ---------------------------------------------------------------------------------------------
E = {
    'HE1': ('minutes against the previous observed season',
            'minutes_t - minutes_{t-1}',
            'The most recent change in playing exposure. A player breaking into a side and a '
            'player losing his place can be at the same absolute minutes and moving in opposite '
            'directions. This is the one playing-time construction the classification '
            'specification carried, and it is carried here for the same reason.',
            'A difference of two season totals, so it is contaminated by anything that shortens '
            'a season: injury, a January move, a competition change.'),
    'HE2': ('the trajectory of minutes across the window',
            'OLS slope of minutes on the observed-season index',
            'Whether the player has been playing more or less over his whole observed history. '
            'The slope is what separates a one-season dip from a sustained decline.',
            'At depth 2 it is `HE1` halved and carries nothing further.'),
    'HE3': ('total minutes in the window',
            'sum of minutes over the observed seasons',
            'The accumulated body of senior football behind the player. A level, not a '
            'development measure, and carried deliberately as the base the development measures '
            'are read against.',
            'Mechanically increasing in depth and strongly related to age. It is one of the '
            'features the restricted permutation cannot fully break, and its association has to '
            'be read against its own null rather than against a cell-wide floor.'),
    'HE4': ('the worst season in the window',
            'min(minutes over the observed seasons)',
            'The floor of the player\'s exposure. A player who has never had a season below 2,000 '
            'minutes is a different risk from one who has had a season of 300, even at the same '
            'average.',
            'Mechanically DECREASING in depth: a longer window has more chances to contain a bad '
            'season. Comparing it across depths without conditioning on depth is a mistake.'),
    'HE5': ('minutes against the best season of the window',
            'minutes_t - max(minutes over the window)',
            'How far below his own busiest season the player is now. Zero means this is the most '
            'he has ever played.',
            'One-sided and zero-heavy, like every `vs_peak` construction.'),
    'HE6': ('the share of window minutes played in the cutoff season',
            'minutes_t / total window minutes',
            'Whether the player\'s career so far is concentrated in the present. A high share is '
            'a player who has only recently started playing; a low one is a player whose '
            'playing time is behind him.',
            'Bounded in (0, 1] and mechanically decreasing in depth, since a deeper window '
            'divides by more seasons. At depth 2 the possible range is narrow.'),
    'HE7': ('minutes per appearance against the previous season',
            '(minutes/matches)_t - (minutes/matches)_{t-1}',
            'The change in the player\'s ROLE rather than his volume. Minutes per appearance '
            'separates a starter from a substitute at equal total minutes, and a player moving '
            'from the bench into the side moves on this measure before he moves on the total.',
            'Undefined where either season has no appearances. Bounded above by the match length '
            'and therefore compressed at the top: an ever-present starter cannot improve on it.'),
    'HE8': ('the trajectory of minutes per appearance',
            'OLS slope of minutes/matches on the observed-season index',
            'The same role question across the whole window.',
            'Carries the saturation of `HE7` in full.'),
    'HE9': ('appearances against the previous season',
            'matches_t - matches_{t-1}',
            'The change in selection count, which moves with squad status rather than with '
            'minutes played.',
            'Nearly collinear with `HE1` for players whose role is stable; the pair separates '
            'only where minutes and appearances move differently, which is exactly the '
            'role-change case `HE7` also addresses.'),
}

I = {
    'HI1': ('total days out injured across the window',
            'sum of injury days over the observed seasons',
            'The accumulated availability record. Injury history is the standard professional '
            'discount applied to a transfer valuation, and it is a history question rather than '
            'a single-season one.',
            'Mechanically increasing in depth. The underlying field is Transfermarkt-sourced and '
            'under-records minor absences, so a zero is "nothing recorded", not "never injured".'),
    'HI2': ('days out against the previous season',
            'injury days_t - injury days_{t-1}',
            'Whether the availability problem is getting worse or receding.',
            'Zero-dominated: most consecutive season pairs carry no recorded injury at either '
            'end, so the feature is zero for a large majority of rows.'),
    'HI3': ('the share of window seasons with a recorded injury',
            'seasons with injury count > 0 / observed seasons',
            'Chronic versus incidental. A player with one long absence and a player with an '
            'absence every season are different risks at the same total.',
            'Depth-coupled in the same way as the other share features.'),
    'HI4': ('the trajectory of days out',
            'OLS slope of injury days on the observed-season index',
            'The direction of the availability record across the window.',
            'Fitted on a zero-dominated series, so the slope is driven by whichever seasons '
            'happen to carry a recorded absence.'),
}

#  ---------------------------------------------------------------------------------------------
#  Block W -- window bookkeeping
#  ---------------------------------------------------------------------------------------------
W = {
    'HW1': ('observed seasons in the window',
            'the window depth: 2, 3, 4 or 5',
            'How much history the other features in this vector were computed from. Every '
            'depth-coupled construction above is read differently at depth 2 and at depth 5, and '
            'this is the column that lets a model make that distinction instead of averaging '
            'over it.',
            'It is not a statement about the player so much as about the record: a short window '
            'can mean a young player, a late entrant to the covered leagues, or a gap in '
            'coverage, and the feature cannot tell those apart.'),
    'HW2': ('calendar years spanned',
            'last season year - first season year',
            'Elapsed time, as distinct from observed seasons. The two differ exactly when the '
            'player has a gap season.',
            'Equals `HW1 - 1` for every player without a gap, which is the large majority, so '
            'the pair is nearly collinear on most of the population and separates only on the '
            'minority that makes it worth carrying.'),
    'HW3': ('gap seasons inside the window',
            'calendar span + 1 - observed seasons',
            'A direct count of the missing years. A gap is a professionally meaningful event -- '
            'a serious injury, a move outside the covered leagues, a spell without a club -- and '
            'it is also the condition under which the observed-season index and the calendar '
            'diverge.',
            'The cause of the gap is not recorded, and the three causes above have opposite '
            'implications for a valuation.'),
}

#  ---------------------------------------------------------------------------------------------
#  Cross-block hypotheses.  Measured, and proposed ONLY if the measurement supports them.
#  ---------------------------------------------------------------------------------------------
#  ---------------------------------------------------------------------------------------------
#  ROUND-FIVE STATUS.  The review read the full proposal and refined it.  This dict is the single
#  place that records what survived, and it is what `m34_hist_inventory.py` reads to build the
#  consolidated inventory and `m35_verify5.py` reads to check it.  `m29` still prints the FULL
#  proposal with every construction's entry and evidence, because the evidence for an excluded
#  construction is part of the research record -- the same treatment `D10` and `HA2` got.
#
#  Three statuses, and the difference between them is the difference between three claims:
#
#    RETAINED   -- in the consolidated historical representation.
#    EXCLUDED   -- measured, documented, and left out at the CONSTRUCTION stage by the review.
#                  This is a judgement about what the representation should contain, not a
#                  statement that the construction carries nothing; where the measurement says
#                  it carries something, the entry says so.
#    WITHDRAWN  -- removed because a MEASUREMENT showed it duplicates something already approved.
#                  `HA2` is the only one in this block.
#  ---------------------------------------------------------------------------------------------
STATUS = {
    #  Block A -- economic
    'HA1': ('RETAINED', 'distance from the player own valuation peak'),
    'HA2': ('WITHDRAWN', 'substantially duplicates the approved single-season `A2`'),
    'HA3': ('RETAINED', 'the valuation trajectory'),
    'HA4': ('RETAINED', 'recency of the valuation peak'),
    'HA5': ('RETAINED', 'the current price against the player own prior normal -- retained on the '
                        'measured distinction from `HA1` and `HA3`, m33 section 1'),
    'HA6': ('EXCLUDED', 'describes the career rather than the present position, and is '
                        'mechanically increasing in depth'),
    'HA7': ('RETAINED', 'the largest realised transfer fee'),
    'HA8': ('EXCLUDED', 'REVIEW DECISION, round six. The fee record is retained as a level '
                        '(`HA7`); its recency is not. Measured 7 of 12 marginal and 2 of 12 '
                        'partial, and absent for every player who never moved for a fee'),
    'HA9': ('EXCLUDED', 'differences a transaction from an estimate without deflating either to '
                        'a common year'),
    'HA10': ('EXCLUDED', 'accumulates with career length, so it is partly an age measure'),
    'HA11': ('EXCLUDED', 'zero both when no new record was set and when there is no fee history, '
                         'and the value does not separate the two'),
    'HA12': ('EXCLUDED', 'counts moves without direction or quality; the competitive block is '
                         'what carries direction'),
    #  Block C -- competitive level, LEAGUE TIER ONLY
    'HC1': ('RETAINED', 'at the best league level of the window'),
    'HC2': ('RETAINED', 'direction of the most recent league-level step'),
    'HC3': ('RETAINED', 'net league-level progression across the window'),
    'HC4': ('EXCLUDED', 'a minutes-weighted share, which mixes the competitive question with the '
                        'exposure block'),
    'HC5': ('EXCLUDED', 'mechanically coupled to depth; at depth 2 it can only be 0.5 or 1.0'),
    'HK1': ('EXCLUDED', 'the historical Club-Tier family is excluded in full; the CURRENT-season '
                        '`club_tier` remains part of the approved base representation'),
    'HK2': ('EXCLUDED', 'the historical Club-Tier family is excluded in full'),
    'HK3': ('EXCLUDED', 'the historical Club-Tier family is excluded in full'),
    'HK4': ('EXCLUDED', 'the historical Club-Tier family is excluded in full'),
    'HK5': ('EXCLUDED', 'the historical Club-Tier family is excluded in full'),
    #  Block E -- playing time and role
    'HE1': ('RETAINED', 'the most recent change in playing exposure'),
    'HE2': ('RETAINED', 'the exposure trajectory'),
    'HE3': ('EXCLUDED', 'a cumulative quantity that primarily reflects the length of the '
                        'observed window'),
    'HE4': ('EXCLUDED', 'mechanically DECREASING in depth, so it is not comparable across '
                        'windows without conditioning'),
    'HE5': ('RETAINED', 'distance from the player own busiest season'),
    'HE6': ('EXCLUDED', 'a share of a cumulative total, so it inherits the depth coupling of the '
                        'total it divides by'),
    'HE7': ('RETAINED', 'the change in ROLE rather than in volume'),
    'HE8': ('RETAINED', 'the role trajectory'),
    'HE9': ('EXCLUDED', 'nearly collinear with `HE1` except where minutes and appearances move '
                        'differently, which is the case `HE7` already addresses'),
    #  Block I -- availability
    'HI1': ('EXCLUDED', 'REVIEW DECISION, round six: the historical injury block is excluded '
                        'in full. Measured 12 of 12 marginal and 0 of 12 partial -- the marginal '
                        'association is age and window length. See the inventory on recorded '
                        'against actual injury history'),
    'HI2': ('EXCLUDED', 'zero-dominated: most consecutive season pairs carry no recorded injury '
                        'at either end'),
    'HI3': ('EXCLUDED', 'REVIEW DECISION, round six: the historical injury block is excluded '
                        'in full. Measured 12 of 12 marginal and 1 of 12 partial'),
    'HI4': ('EXCLUDED', 'an OLS slope fitted on a zero-dominated series'),
    #  Block W -- window structure.  All three are PRESERVED as structural data; the status here
    #  is whether the column is also offered as a PREDICTIVE candidate.  See m33 section 4.
    'HW1': ('EXCLUDED', 'REVIEW DECISION, round six: the window block is excluded from the '
                        'PREDICTIVE candidate representation and preserved as structural '
                        'metadata only. It clears 0 of 12 partial cells; its conditioning role '
                        'is served by the column being present in the data, which it still is'),
    'HW2': ('EXCLUDED', 'exactly determined by the other two (span == depth + gaps - 1), and '
                        'weaker than `HW1` on the partial in all twelve cells; preserved as '
                        'structural data, not offered as a predictive candidate'),
    'HW3': ('EXCLUDED', 'REVIEW DECISION, round six: the window block is excluded from the '
                        'PREDICTIVE candidate representation and preserved as structural '
                        'metadata only'),
    #  Block X -- cross-block hypotheses
    'HX1': ('EXCLUDED', 'the hypothesis is retained in the record; the formulation discards both '
                        'magnitudes and depends on a chosen lead metric'),
    'HX2': ('EXCLUDED', 'a binary cut of a continuous pair, with a base rate that depends on how '
                        'the lead metric was chosen'),
    'HX3': ('EXCLUDED', 'the same depth-2 degeneracy as `HX1`, on a sign summary of a trajectory '
                        'with few points behind it'),
}

X = {
    'HX1': ('price trajectory against performance trajectory',
            'sign(slope of log MV) - sign(slope of the position\'s lead metric)',
            'Whether the market has been moving the player in the same direction as his '
            'performance. A player improving while being marked down, and a player declining '
            'while being marked up, are the two cases a recruitment process most wants to find, '
            'and both are off-diagonal on this feature.',
            'Built from two slopes, so it inherits both of their depth-2 degeneracies; and the '
            'choice of a single lead metric per position is a judgement, not a measurement.'),
    'HX2': ('priced up without performing up',
            '1 where the valuation slope is positive and the performance slope is negative',
            'The specific quadrant of `HX1` that a buying club should be most cautious about.',
            'A binary cut of a continuous pair, so it discards the magnitude of both sides, and '
            'its base rate depends on how the lead metric was chosen.'),
    'HX3': ('performance trajectory against exposure trajectory',
            'sign(performance slope) - sign(minutes slope)',
            'Whether an improving per-90 record is being accompanied by more football or less. '
            'Per-90 metrics improve when a player is used in favourable situations, and this is '
            'the cheapest available check on that.',
            'Same depth-2 degeneracy as `HX1`; and the sign of a slope is a weak summary of a '
            'trajectory with only a few points behind it.'),
}
