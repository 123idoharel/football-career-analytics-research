# -*- coding: utf-8 -*-
"""
_c44 -- THE 44 APPROVED CANDIDATES, DEFINED ONCE.

Every j-script imports its definitions from here, so that the validity audit, the incremental
measurement, the evidence tables, the figures and the final proposal all score EXACTLY the same
arithmetic. The Part III round learned this the hard way: h03 and h10 each carried their own copy
of the pool and could have drifted apart silently.

WHAT A CANDIDATE RECORD CARRIES
  id          the reviewer's own identifier, kept verbatim so the proposal can be read against the
              approval list line by line. The two additions are NEW1 and NEW2.
  cat         the reviewer's category number (1-11); category 8 is deliberately empty.
  name        a short professional name.
  kind        ratio | product | sum | difference | quotient | square | count -- drives the validity
              audit, because the checks that apply depend on the arithmetic form.
  num/den     for ratios, so the audit can test NUMERATOR-IS-PART-OF-DENOMINATOR directly.
  comps       the constituent columns. THE INCREMENTAL TEST IS RUN AGAINST EXACTLY THESE.
  fn          the arithmetic, as a function of the loaded frame.
  needs       every column that must exist for the candidate to be definable in a cell.
  unit        the resulting unit, for the compatible-units audit.

A NOTE ON POSITIONS
  `positions` is COMPUTED, never asserted: a candidate applies to a cell exactly when every column
  in `needs` is present in that cell's approved vocabulary. Three facts that follow from the data
  and not from any assumption, and that the proposal states explicitly:
    * GK has `Passes per 90`, `Forward passes per 90`, `Aerial duels per 90`, `Accurate passes, %`
      and `Aerial duels won, %`, so F024, F035 and F036 ARE goalkeeper-definable.
    * GK has NO `Duels per 90`, so the three duel shares are not.
    * `Interceptions`, `Sliding tackles` and `Shots blocked` are DEF/MID only, so F052 is not a
      forward feature.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from _deep import mcol, metrics, POS, VER

PER90 = 'per 90'
PCT = '%'


def _r(d, a, b):
    """A ratio with a GENUINE-ZERO-DENOMINATOR rule: 0/0 and x/0 are UNDEFINED, never 0.

    A player who attempted no through balls has no through-ball accuracy; recording that as 0
    would assert a failure he never had the chance to commit. The undefined rows are counted and
    reported by j01; the imputation decision is explicitly NOT taken here.
    """
    num, den = mcol(d, a), mcol(d, b)
    out = np.full(len(num), np.nan)
    ok = np.isfinite(num) & np.isfinite(den) & (np.abs(den) > 1e-12)
    out[ok] = num[ok] / den[ok]
    return out


def _vol_eff(d, vol, pct):
    """volume x success% / 100 -- the SUCCESSFUL ACTION VOLUME, in the same per-90 unit as `vol`."""
    v, p = mcol(d, vol), mcol(d, pct)
    return v * p / 100.0


def _pos_list_n(d, groups=False):
    """Count distinct positions, or distinct positional GROUPS, listed for the player."""
    GRP = {'GK': 'GK',
           'LCB': 'CB', 'RCB': 'CB', 'CB': 'CB', 'LCB3': 'CB', 'RCB3': 'CB', 'CB3': 'CB',
           'LB': 'FB', 'RB': 'FB', 'LWB': 'FB', 'RWB': 'FB', 'LB5': 'FB', 'RB5': 'FB',
           'DMF': 'DM', 'LDMF': 'DM', 'RDMF': 'DM',
           'CMF': 'CM', 'LCMF': 'CM', 'RCMF': 'CM', 'LCMF3': 'CM', 'RCMF3': 'CM',
           'AMF': 'AM', 'LAMF': 'AM', 'RAMF': 'AM',
           'LW': 'W', 'RW': 'W', 'LWF': 'W', 'RWF': 'W',
           'CF': 'CF'}
    out = np.full(len(d), np.nan)
    for i, s in enumerate(d.pos_list.values):
        if not isinstance(s, str) or not s.strip():
            continue
        toks = [t.strip().upper() for t in s.replace('|', ',').split(',') if t.strip()]
        if not toks:
            continue
        out[i] = len({GRP.get(t, t) for t in toks}) if groups else len(set(toks))
    return out


# --------------------------------------------------------------------------------------------
# The composition shares (category 2) and the successful-action volumes (category 3) are written
# as tables rather than as 20 near-identical lambdas, so that the CONSISTENT PROFESSIONAL
# REPRESENTATION the reviewer asked for -- volume, share, success %, successful volume -- can be
# audited as data in j01 rather than taken on trust.
# --------------------------------------------------------------------------------------------
SHARES = [  # (id, short name, numerator, denominator)
    ('F005', 'offensive duel share', 'Offensive duels per 90', 'Duels per 90'),
    ('F021', 'aerial duel share', 'Aerial duels per 90', 'Duels per 90'),
    ('F023', 'defensive duel share', 'Defensive duels per 90', 'Duels per 90'),
    ('F024', 'forward pass share', 'Forward passes per 90', 'Passes per 90'),
    ('F048', 'progressive pass share', 'Progressive passes per 90', 'Passes per 90'),
    ('F049', 'final-third pass share', 'Passes to final third per 90', 'Passes per 90'),
    ('F086', 'smart pass share', 'Smart passes per 90', 'Passes per 90'),
    ('F087', 'through pass share', 'Through passes per 90', 'Passes per 90'),
    ('F089', 'key pass share', 'Key passes per 90', 'Passes per 90'),
]

VOLEFF = [  # (id, short name, volume, success percentage)
    ('F006', 'offensive duels won', 'Offensive duels per 90', 'Offensive duels won, %'),
    ('F027', 'shots on target', 'Shots per 90', 'Shots on target, %'),
    ('F028', 'successful dribbles', 'Dribbles per 90', 'Successful dribbles, %'),
    ('F035', 'aerial duels won', 'Aerial duels per 90', 'Aerial duels won, %'),
    ('F097', 'defensive duels won', 'Defensive duels per 90', 'Defensive duels won, %'),
    ('F029', 'accurate through passes', 'Through passes per 90', 'Accurate through passes, %'),
    ('F034', 'accurate smart passes', 'Smart passes per 90', 'Accurate smart passes, %'),
    ('F036', 'accurate passes', 'Passes per 90', 'Accurate passes, %'),
    ('F037', 'accurate progressive passes', 'Progressive passes per 90',
     'Accurate progressive passes, %'),
    ('F096', 'accurate passes to final third', 'Passes to final third per 90',
     'Accurate passes to final third, %'),
    ('F099', 'accurate forward passes', 'Forward passes per 90', 'Accurate forward passes, %'),
]

RATIOS = [  # (id, short name, numerator, denominator)
    ('F044', 'deep completion rate', 'Deep completions per 90', 'Passes to final third per 90'),
    ('F046', 'chance quality', 'xG per 90', 'Shots per 90'),
    ('F074', 'chance quality created', 'xA per 90', 'Key passes per 90'),
    ('F075', 'assist overperformance ratio', 'Assists per 90', 'xA per 90'),
    ('F077', 'finishing overperformance ratio', 'Goals per 90', 'xG per 90'),
]

SUMS = [  # (id, short name, summands)
    ('F001', 'expected involvement', ['xG per 90', 'xA per 90']),
    ('F009', 'goal involvement', ['Goals per 90', 'Assists per 90']),
    ('F052', 'defensive interventions',
     ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90']),
]

DIFFS = [  # (id, short name, a, b)  ->  a - b
    ('F056', 'assist overperformance', 'Assists per 90', 'xA per 90'),
    ('F057', 'finishing overperformance', 'Goals per 90', 'xG per 90'),
]

INTERACT = [  # (id, short name, a, b)  ->  a * b
    ('F007', 'age x league tier', 'age', 'tier'),
    ('F008', 'age x club tier', 'age', 'club_tier'),
    ('F039', 'minutes x club tier', 'minutes', 'club_tier'),
    ('NEW1', 'minutes x league tier', 'minutes', 'tier'),
]

SQUARES = [  # (id, short name, column, restricted-to-positions or None for all)
    ('F015', 'shot volume squared', 'Shots per 90', ['FWD']),
    ('F017', 'chance volume squared', 'xG per 90', ['FWD']),
    ('F018', 'shot-quality-faced squared', 'xG against per 90', ['GK']),
    ('NEW2', 'age squared', 'age', None),
]


def _build_specs():
    S = []
    for cid, nm, num, den in SHARES:
        S.append(dict(id=cid, cat=2, name=nm, kind='share', num=num, den=den,
                      comps=[num, den], needs=[num, den], unit='dimensionless share',
                      formula='%s / %s' % (num, den),
                      fn=(lambda a, b: (lambda d: _r(d, a, b)))(num, den)))
    for cid, nm, vol, pct in VOLEFF:
        S.append(dict(id=cid, cat=3, name=nm, kind='volume x efficiency', num=None, den=None,
                      comps=[vol, pct], needs=[vol, pct], unit=PER90,
                      formula='%s x %s / 100' % (vol, pct),
                      fn=(lambda a, b: (lambda d: _vol_eff(d, a, b)))(vol, pct)))
    for cid, nm, num, den in RATIOS:
        S.append(dict(id=cid, cat=4, name=nm, kind='ratio', num=num, den=den,
                      comps=[num, den], needs=[num, den],
                      unit='dimensionless' if 'per 90' in num and 'per 90' in den else 'ratio',
                      formula='%s / %s' % (num, den),
                      fn=(lambda a, b: (lambda d: _r(d, a, b)))(num, den)))
    for cid, nm, parts in SUMS:
        S.append(dict(id=cid, cat=1, name=nm, kind='sum', num=None, den=None,
                      comps=list(parts), needs=list(parts), unit=PER90,
                      formula=' + '.join(parts),
                      fn=(lambda ps: (lambda d: np.sum([mcol(d, p) for p in ps], axis=0)))(parts)))
    for cid, nm, a, b in DIFFS:
        S.append(dict(id=cid, cat=5, name=nm, kind='difference', num=None, den=None,
                      comps=[a, b], needs=[a, b], unit=PER90, formula='%s - %s' % (a, b),
                      fn=(lambda x, y: (lambda d: mcol(d, x) - mcol(d, y)))(a, b)))
    for cid, nm, a, b in INTERACT:
        S.append(dict(id=cid, cat=6, name=nm, kind='product', num=None, den=None,
                      comps=[a, b], needs=[a, b], unit='%s x %s' % (a, b),
                      formula='%s x %s' % (a, b),
                      fn=(lambda x, y: (lambda d: mcol(d, x) * mcol(d, y)))(a, b)))
    S += [
        dict(id='F004', cat=7, name='value per year of age', kind='quotient', num='mv_end_eur',
             den='age', comps=['mv_end_eur', 'age'], needs=['mv_end_eur', 'age'],
             unit='EUR per year', formula='mv_end_eur / age',
             fn=lambda d: _r(d, 'mv_end_eur', 'age')),
        dict(id='F041', cat=7, name='valuation change', kind='difference', num=None, den=None,
             comps=['mv_end_eur', 'mv_start_eur'], needs=['mv_end_eur', 'mv_start_eur'],
             unit='EUR', formula='mv_end_eur - mv_start_eur',
             fn=lambda d: mcol(d, 'mv_end_eur') - mcol(d, 'mv_start_eur')),
        dict(id='F042', cat=7, name='valuation growth factor', kind='quotient', num='mv_end_eur',
             den='mv_start_eur', comps=['mv_end_eur', 'mv_start_eur'],
             needs=['mv_end_eur', 'mv_start_eur'], unit='dimensionless',
             formula='mv_end_eur / mv_start_eur',
             fn=lambda d: _r(d, 'mv_end_eur', 'mv_start_eur')),
        dict(id='F013', cat=9, name='minutes per match', kind='quotient', num='minutes',
             den='matches', comps=['minutes', 'matches'], needs=['minutes', 'matches'],
             unit='minutes per match', formula='minutes / matches',
             fn=lambda d: _r(d, 'minutes', 'matches')),
        dict(id='F002', cat=11, name='positions listed', kind='count', num=None, den=None,
             comps=['pos_list'], needs=['pos_list'], unit='count',
             formula='count of distinct positions in pos_list',
             fn=lambda d: _pos_list_n(d, groups=False)),
        dict(id='F003', cat=11, name='positional groups listed', kind='count', num=None, den=None,
             comps=['pos_list'], needs=['pos_list'], unit='count',
             formula='count of distinct positional GROUPS in pos_list',
             fn=lambda d: _pos_list_n(d, groups=True)),
    ]
    for cid, nm, col, restrict in SQUARES:
        S.append(dict(id=cid, cat=10, name=nm, kind='square', num=None, den=None,
                      comps=[col], needs=[col], unit='(%s)^2' % col, restrict=restrict,
                      formula='(%s) ^ 2' % col,
                      fn=(lambda c: (lambda d: mcol(d, c) ** 2))(col)))
    for s in S:
        s.setdefault('restrict', None)
    return S


SPECS = _build_specs()
BY_ID = {s['id']: s for s in SPECS}
NEW_IDS = {'NEW1', 'NEW2'}

CAT_NAME = {
    1: 'Professional aggregates', 2: 'Composition and playing style',
    3: 'Volume x efficiency', 4: 'Professional intensity and efficiency ratios',
    5: 'Absolute overperformance', 6: 'Cross-category interactions',
    7: 'Economic information', 8: 'Economic transformations (none approved)',
    9: 'Playing exposure and injuries', 10: 'Quadratic representations',
    11: 'Categorical and structured information',
}

NONMETRIC_COLS = {'age', 'tier', 'club_tier', 'minutes', 'matches', 'mv_start_eur', 'mv_end_eur',
                  'pos_list', 'height', 'inj_count', 'inj_days_out', 'inj_max_days'}


def available(ver, pos):
    """The columns a candidate may draw on in this cell: approved metrics + approved non-metrics."""
    return set(metrics(ver, pos)) | NONMETRIC_COLS


def definable(spec, ver, pos):
    if spec['restrict'] is not None and pos not in spec['restrict']:
        return False
    return all(n in available(ver, pos) for n in spec['needs'])


def positions_for(spec, ver='classification_B'):
    return [p for p in POS if definable(spec, ver, p)]


def cells():
    """Every (version, position, spec) triple that is actually definable."""
    for ver in VER:
        for pos in POS:
            for s in SPECS:
                if definable(s, ver, pos):
                    yield ver, pos, s


def build_cell(d, ver, pos):
    """{id: values} for every candidate definable in this cell."""
    return {s['id']: np.asarray(s['fn'](d), float) for s in SPECS if definable(s, ver, pos)}
