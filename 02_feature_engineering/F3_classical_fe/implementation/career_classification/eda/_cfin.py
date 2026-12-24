# -*- coding: utf-8 -*-
"""
_cfin -- THE NARROWED CANDIDATE SET, DEFINED ONCE.

Carries the reviewer's category-by-category decisions verbatim, so that what is APPROVED, what is
still OPEN and what has been EXCLUDED is data rather than prose, and the final proposal cannot
quietly disagree with the brief.

  status 'APPROVED'  approved in principle; this round consolidates its justification
  status 'OPEN'      the reviewer has asked a specific question; this round answers it
  status 'EXCLUDED'  removed by the reviewer, kept here only so the proposal can list it

THREE DEFINITION CHANGES THE REVIEWER DIRECTED
  * F074 is REPLACED by F074c = xA per 90 / Shot assists per 90. The old denominator is gone.
  * The quadratics are defined for ALL OUTFIELD positions, not forwards alone, and `xG against`
    squared for goalkeepers is dropped.
  * The two positional-versatility counts are dropped.

ONE RULE THAT GOVERNS THE QUADRATICS
  A squared term on a non-negative variable preserves rank, so Spearman and Cliff's delta are
  IDENTICAL for x and x^2 -- by construction, not by measurement. Those statistics therefore
  cannot justify squaring anything, and this module flags such candidates with rank_invariant=True
  so no script can quote a rank statistic as evidence for them.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from _deep import mcol, metrics, POS, VER

OUTFIELD = ['DEF', 'MID', 'FWD']


def _r(d, a, b):
    """Ratio with a genuine-zero-denominator rule: x/0 is UNDEFINED, never 0."""
    num, den = mcol(d, a), mcol(d, b)
    out = np.full(len(num), np.nan)
    ok = np.isfinite(num) & np.isfinite(den) & (np.abs(den) > 1e-12)
    out[ok] = num[ok] / den[ok]
    return out


def _ve(d, vol, pct):
    return mcol(d, vol) * mcol(d, pct) / 100.0


S = []


def add(cid, cat, name, kind, comps, formula, fn, status, unit, hypothesis,
        restrict=None, num=None, den=None, rank_invariant=False, note=''):
    S.append(dict(id=cid, cat=cat, name=name, kind=kind, comps=list(comps), formula=formula,
                  fn=fn, status=status, unit=unit, hypothesis=hypothesis, restrict=restrict,
                  num=num, den=den, rank_invariant=rank_invariant, note=note))


# ---------------------------------------------------------------- category 1
add('F001', 1, 'expected involvement', 'sum', ['xG per 90', 'xA per 90'],
    'xG per 90 + xA per 90',
    lambda d: mcol(d, 'xG per 90') + mcol(d, 'xA per 90'), 'APPROVED', 'per 90',
    'Total expected goal contribution: a player who creates chances for himself and one who '
    'creates them for others are doing the same professional job by different means, and neither '
    'component alone ranks them together.')
add('F009', 1, 'goal involvement', 'sum', ['Goals per 90', 'Assists per 90'],
    'Goals per 90 + Assists per 90',
    lambda d: mcol(d, 'Goals per 90') + mcol(d, 'Assists per 90'), 'APPROVED', 'per 90',
    'The realised counterpart of F001: total direct contribution to goals scored.')
add('F052', 1, 'defensive interventions', 'sum',
    ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90'],
    'Interceptions per 90 + Sliding tackles per 90 + Shots blocked per 90',
    lambda d: (mcol(d, 'Interceptions per 90') + mcol(d, 'Sliding tackles per 90')
               + mcol(d, 'Shots blocked per 90')), 'OPEN', 'per 90',
    'Three ways of ending an opponent attack. Which one a defender records depends heavily on his '
    'role and his team\'s system, so the total may be role-robust where each part is not.')

# ---------------------------------------------------------------- category 2
_SHARES = [
    ('F005', 'offensive duel share', 'Offensive duels per 90', 'Duels per 90', 'APPROVED',
     'What proportion of a player\'s duelling is done going forward -- a style statement that is '
     'independent of how much duelling he does at all.'),
    ('F086', 'smart pass share', 'Smart passes per 90', 'Passes per 90', 'APPROVED',
     'The proportion of a player\'s distribution that attempts to break lines, rather than how '
     'much he passes.'),
    ('F087', 'through pass share', 'Through passes per 90', 'Passes per 90', 'APPROVED',
     'The proportion of distribution that attempts to play a team-mate in behind.'),
    ('F024', 'forward pass share', 'Forward passes per 90', 'Passes per 90', 'OPEN',
     'Directness of distribution. For a goalkeeper this separates a sweeper-keeper who builds '
     'from one who clears; for outfielders the same ratio may mean something quite different.'),
    ('F023', 'defensive duel share', 'Defensive duels per 90', 'Duels per 90', 'OPEN',
     'The mirror of F005: what proportion of duelling is defensive.'),
    ('F021', 'aerial duel share', 'Aerial duels per 90', 'Duels per 90', 'OPEN',
     'How much of a player\'s contesting happens in the air -- a physical-profile statement.'),
    ('F048', 'progressive pass share', 'Progressive passes per 90', 'Passes per 90', 'OPEN',
     'The proportion of distribution that moves the ball meaningfully upfield.'),
    ('F049', 'final-third pass share', 'Passes to final third per 90', 'Passes per 90', 'OPEN',
     'The proportion of distribution that reaches the final third.'),
    ('F089', 'key pass share', 'Key passes per 90', 'Passes per 90', 'OPEN',
     'The proportion of distribution that creates a clear chance.'),
]
for cid, nm, num, den, st, hyp in _SHARES:
    add(cid, 2, nm, 'share', [num, den], '%s / %s' % (num, den),
        (lambda a, b: (lambda d: _r(d, a, b)))(num, den), st, 'dimensionless share', hyp,
        num=num, den=den)

# ---------------------------------------------------------------- category 3
_VE = [
    ('F006', 'offensive duels won', 'Offensive duels per 90', 'Offensive duels won, %',
     'How often the player actually comes away with the ball going forward, which is neither how '
     'often he tries nor what fraction he wins.'),
    ('F027', 'shots on target', 'Shots per 90', 'Shots on target, %',
     'Shots that actually test the goalkeeper per 90.'),
    ('F028', 'successful dribbles', 'Dribbles per 90', 'Successful dribbles, %',
     'Completed take-ons per 90 -- the count of times a defender is actually beaten.'),
    ('F035', 'aerial duels won', 'Aerial duels per 90', 'Aerial duels won, %',
     'Aerial contests actually won per 90.'),
    ('F097', 'defensive duels won', 'Defensive duels per 90', 'Defensive duels won, %',
     'Defensive contests actually won per 90.'),
    ('F029', 'accurate through passes', 'Through passes per 90', 'Accurate through passes, %',
     'Through balls that actually find a team-mate -- a rare, high-value event.'),
    ('F034', 'accurate smart passes', 'Smart passes per 90', 'Accurate smart passes, %',
     'Line-breaking passes that actually come off.'),
    ('F036', 'accurate passes', 'Passes per 90', 'Accurate passes, %',
     'Completed passes per 90.'),
    ('F037', 'accurate progressive passes', 'Progressive passes per 90',
     'Accurate progressive passes, %', 'Progressive passes that actually reach their target.'),
    ('F096', 'accurate passes to final third', 'Passes to final third per 90',
     'Accurate passes to final third, %', 'Completed entries into the final third per 90.'),
    ('F099', 'accurate forward passes', 'Forward passes per 90', 'Accurate forward passes, %',
     'Completed forward passes per 90.'),
]
for cid, nm, vol, pct, hyp in _VE:
    add(cid, 3, nm, 'volume x efficiency', [vol, pct], '%s x %s / 100' % (vol, pct),
        (lambda a, b: (lambda d: _ve(d, a, b)))(vol, pct), 'OPEN', 'per 90', hyp)

# ---------------------------------------------------------------- category 4
add('F046', 4, 'chance quality', 'ratio', ['xG per 90', 'Shots per 90'],
    'xG per 90 / Shots per 90', lambda d: _r(d, 'xG per 90', 'Shots per 90'), 'APPROVED',
    'expected goals per shot',
    'Expected goals per attempt: separates a player who works the ball into good positions from '
    'one who shoots from anywhere.', num='xG per 90', den='Shots per 90')
add('F074c', 4, 'created chance quality', 'ratio', ['xA per 90', 'Shot assists per 90'],
    'xA per 90 / Shot assists per 90',
    lambda d: _r(d, 'xA per 90', 'Shot assists per 90'), 'APPROVED', 'expected assists per '
    'shot assist',
    'The creative counterpart of F046: the quality of the chances a player creates, as opposed '
    'to how many he creates.', num='xA per 90', den='Shot assists per 90',
    note='replaces the withdrawn F074, whose denominator (Key passes) counted a narrower event '
         'set than the numerator accrues over')

# ---------------------------------------------------------------- category 6
for cid, nm, a, b, hyp in [
    ('F007', 'age x league tier', 'age', 'tier',
     'Whether the meaning of a player\'s age depends on the competitive level he is playing at.'),
    ('F008', 'age x club tier', 'age', 'club_tier',
     'The same question against club strength rather than league strength.'),
    ('F039', 'minutes x club tier', 'minutes', 'club_tier',
     'Whether the meaning of playing time depends on the strength of the club providing it.'),
    ('NEW1', 'minutes x league tier', 'minutes', 'tier',
     'The same question against league strength.')]:
    add(cid, 6, nm, 'product', [a, b], '%s x %s' % (a, b),
        (lambda x, y: (lambda d: mcol(d, x) * mcol(d, y)))(a, b), 'OPEN',
        '%s x %s' % (a, b), hyp)

# ---------------------------------------------------------------- category 7
add('F004', 7, 'value per year of age', 'quotient', ['mv_end_eur', 'age'],
    'mv_end_eur / age', lambda d: _r(d, 'mv_end_eur', 'age'), 'APPROVED', 'EUR per year',
    'A valuation read relative to career stage: EUR 5m at 19 and EUR 5m at 31 are different facts.',
    num='mv_end_eur', den='age')
add('F041', 7, 'valuation change', 'difference', ['mv_end_eur', 'mv_start_eur'],
    'mv_end_eur - mv_start_eur',
    lambda d: mcol(d, 'mv_end_eur') - mcol(d, 'mv_start_eur'), 'APPROVED', 'EUR',
    'How much the market re-rated the player over the season, in absolute money.')
add('F042', 7, 'valuation growth factor', 'quotient', ['mv_end_eur', 'mv_start_eur'],
    'mv_end_eur / mv_start_eur', lambda d: _r(d, 'mv_end_eur', 'mv_start_eur'), 'APPROVED',
    'dimensionless',
    'The same re-rating on a multiplicative scale, so a rise from 1M to 2M counts as the same '
    'event as 10M to 20M.', num='mv_end_eur', den='mv_start_eur')

# ---------------------------------------------------------------- category 9
add('F013', 9, 'minutes per match', 'quotient', ['minutes', 'matches'],
    'minutes / matches', lambda d: _r(d, 'minutes', 'matches'), 'OPEN', 'minutes per appearance',
    'How much of a match the player typically plays when he appears. NOT a direct measure of '
    'starting-lineup status: a starter substituted on the hour and a substitute who plays 30 '
    'minutes twice are not distinguished by it.', num='minutes', den='matches')

# ---------------------------------------------------------------- category 10
add('Q_XG', 10, 'chance volume squared', 'square', ['xG per 90'], '(xG per 90) ^ 2',
    lambda d: mcol(d, 'xG per 90') ** 2, 'OPEN', '(xG per 90)^2',
    'Whether the relationship between chance volume and career class accelerates rather than '
    'rising evenly -- carried ALONGSIDE the raw metric, never instead of it.',
    restrict=OUTFIELD, rank_invariant=True)
add('Q_SH', 10, 'shot volume squared', 'square', ['Shots per 90'], '(Shots per 90) ^ 2',
    lambda d: mcol(d, 'Shots per 90') ** 2, 'OPEN', '(Shots per 90)^2',
    'The same question for shot volume.', restrict=OUTFIELD, rank_invariant=True)
add('Q_AGE', 10, 'age squared', 'square', ['age'], '(age) ^ 2',
    lambda d: mcol(d, 'age') ** 2, 'OPEN', 'years^2',
    'Whether the age relationship bends -- the penalty decelerating, or a genuine turning point.',
    rank_invariant=True)

# ---------------------------------------------------------------- withdrawn by the reviewer
WITHDRAWN = [
    ('F044', 4, 'deep completion rate', 'Deep completions / Passes to final third',
     'EXCLUDED by the reviewer: incompatible numerator and denominator. Measured here previously '
     '-- 62 player-seasons exceed the denominator, and Deep completed crosses exceed Deep '
     'completions in 504 of 1,154 defender-seasons, so the denominator is not a parent total.'),
    ('F074', 4, 'chance quality created (old form)', 'xA / Key passes',
     'REPLACED by F074c. 116 player-seasons had zero key passes and positive xA.'),
    ('F075', 4, 'assist overperformance ratio', 'Assists / xA',
     'EXCLUDED by the reviewer. 0 established associations in 18 cell-contrasts, every cell below '
     'its minimum detectable effect.'),
    ('F077', 4, 'finishing overperformance ratio', 'Goals / xG',
     'EXCLUDED by the reviewer, same evidence.'),
    ('F056', 5, 'assist overperformance', 'Assists - xA',
     'EXCLUDED by the reviewer. May be reconsidered for multi-season persistence.'),
    ('F057', 5, 'finishing overperformance', 'Goals - xG',
     'EXCLUDED by the reviewer, same reasoning.'),
    ('F018', 10, 'shot-quality-faced squared', '(xG against per 90) ^ 2',
     'EXCLUDED by the reviewer. The effect reversed sign between versions.'),
    ('F002', 11, 'positions listed', 'count of distinct positions in pos_list',
     'EXCLUDED by the reviewer. The approved original categorical inputs are unchanged.'),
    ('F003', 11, 'positional groups listed', 'count of distinct positional groups',
     'EXCLUDED by the reviewer, same reasoning.'),
]

SPECS = S
BY_ID = {s['id']: s for s in SPECS}
CAT_NAME = {1: 'Professional aggregates', 2: 'Composition and playing style',
            3: 'Successful action volume', 4: 'Professional quality ratios',
            5: 'Absolute overperformance (none retained)', 6: 'Cross-category interactions',
            7: 'Economic information', 8: 'Transformations (none)',
            9: 'Playing exposure', 10: 'Quadratic representations',
            11: 'Positional versatility (none retained)'}
NONMETRIC = {'age', 'tier', 'club_tier', 'minutes', 'matches', 'mv_start_eur', 'mv_end_eur'}


def available(ver, pos):
    return set(metrics(ver, pos)) | NONMETRIC


def definable(spec, ver, pos):
    if spec['restrict'] is not None and pos not in spec['restrict']:
        return False
    return all(c in available(ver, pos) for c in spec['comps'])


def positions_for(spec, ver='classification_B'):
    return [p for p in POS if definable(spec, ver, p)]


def build_cell(d, ver, pos):
    return {s['id']: np.asarray(s['fn'](d), float) for s in SPECS if definable(s, ver, pos)}
