# -*- coding: utf-8 -*-
"""
_feat -- the approved single-season engineered representation for destination performance.

Pure definitions and no side effects, so the build script and the validator can both import this
without one regenerating the other's output.

Seventeen constructions.  Proposal 5 is a per-target block (6 GK / 10 outfield) and the other
sixteen are one feature each; the per-position totals are 11 / 23 / 26 / 24.

Every quantity derived from data -- the proposal 5 norms and the proposal 9 valuation medians --
is estimated on DEVELOPMENT ROWS ONLY and then applied to all rows.  The estimators are built
once by `fit()` and applied by `engineered()`; nothing is fitted inside the per-row path.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#  the EDA loader `_dp` lives one directory across, not under this one
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    'eda', 'scripts'))

import numpy as np
import pandas as pd

import _dp as D

PREFIX = 'fe_'
PROV = 'prov_'
GATE_POS, GATE_POOL, GATE_MV = 5, 10, 10

#  proposal number -> (column suffix, kind, formula, source fields, positions)
#  'positions' is the APPROVED applicability; a construction is never built outside it even if
#  its components happen to be present.
PLAN = [
    (1, 'league_tier_change', 'environment', '`tier_d - tier`',
     ['tier_d', 'tier'], ('GK', 'DEF', 'MID', 'FWD')),
    (4, 'club_tier_change', 'environment', '`club_tier_d - club_tier`',
     ['club_tier_d', 'club_tier'], ('GK', 'DEF', 'MID', 'FWD')),
    (5, 'norm', 'environment',
     'per-target block; see the four-tier estimator in `fit()`',
     ['comp_d', 'season_d'], ('GK', 'DEF', 'MID', 'FWD')),
    (7, 'minutes_per_match', 'playing time', '`minutes / matches`, undefined where `matches = 0`',
     ['minutes', 'matches'], ('GK', 'DEF', 'MID', 'FWD')),
    (9, 'valuation_vs_dest_league', 'economic',
     '`log(1 + mv_pre_transfer_eur)` less the median of that quantity over the destination '
     'competition, taken from the latest season with at least 10 observations strictly before '
     '`season_d`',
     ['mv_pre_transfer_eur', 'comp_d', 'season_d'], ('GK', 'DEF', 'MID', 'FWD')),
    (19, 'mv_within_season_change', 'economic',
     '`log(1 + mv_pre_transfer_eur) - log(1 + mv_season_start_eur)`, defined only where both are '
     'strictly positive',
     ['mv_pre_transfer_eur', 'mv_season_start_eur'], ('GK', 'DEF', 'MID', 'FWD')),
    (16, 'possession_involvement', 'role composition',
     '`Received passes per 90 + Passes per 90`',
     ['Received passes per 90', 'Passes per 90'], ('DEF', 'MID', 'FWD')),
    (20, 'xg_per_shot', 'professional efficiency',
     '`xG per 90 / Shots per 90`, undefined where `Shots per 90 = 0`',
     ['xG per 90', 'Shots per 90'], ('DEF', 'MID', 'FWD')),
    (22, 'progressive_pass_share', 'role composition',
     '`Progressive passes per 90 / Passes per 90`, undefined where `Passes per 90 = 0`',
     ['Progressive passes per 90', 'Passes per 90'], ('DEF', 'MID', 'FWD')),
    (24, 'progressive_run_share', 'role composition',
     '`Progressive runs per 90 / (Progressive runs per 90 + Progressive passes per 90)`, '
     'undefined where the denominator is 0',
     ['Progressive runs per 90', 'Progressive passes per 90'], ('DEF', 'MID', 'FWD')),
    (28, 'expected_involvement', 'professional aggregate', '`xG per 90 + xA per 90`',
     ['xG per 90', 'xA per 90'], ('DEF', 'MID', 'FWD')),
    (18, 'defensive_action_volume', 'professional aggregate',
     '`Interceptions per 90 + Sliding tackles per 90 + Shots blocked per 90`',
     ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90'], ('DEF', 'MID')),
    (27, 'goals_assists', 'professional aggregate', '`Goals per 90 + Assists per 90`',
     ['Goals per 90', 'Assists per 90'], ('MID', 'FWD')),
    (29, 'aerial_duels_won', 'successful-action volume',
     '`Aerial duels per 90 x Aerial duels won, % / 100`',
     ['Aerial duels per 90', 'Aerial duels won, %'], ('DEF', 'MID', 'FWD')),
    (30, 'successful_dribbles', 'successful-action volume',
     '`Dribbles per 90 x Successful dribbles, % / 100`',
     ['Dribbles per 90', 'Successful dribbles, %'], ('MID', 'FWD')),
    (31, 'offensive_duels_won', 'successful-action volume',
     '`Offensive duels per 90 x Offensive duels won, % / 100`',
     ['Offensive duels per 90', 'Offensive duels won, %'], ('MID', 'FWD')),
    (32, 'defensive_action_share', 'role composition',
     '`Successful defensive actions per 90 / (Successful defensive actions per 90 + Successful '
     'attacking actions per 90)`, undefined where the denominator is 0',
     ['Successful defensive actions per 90', 'Successful attacking actions per 90'],
     ('DEF', 'MID')),
]

EXPECTED = {'GK': 11, 'DEF': 23, 'MID': 26, 'FWD': 24}
RAW = {'GK': 35, 'DEF': 86, 'MID': 86, 'FWD': 83}


def _prior_index(col, cnt, gate):
    """{competition: sorted [(season, value)]} over cells meeting the support gate."""
    by = {}
    for key, v in col.items():
        c, s = key
        if np.isfinite(v) and cnt.get(key, 0) >= gate:
            by.setdefault(c, []).append((s, v))
    for c in by:
        by[c].sort()
    return by


def _strict_prior(index, comps, seasons):
    """The value from the latest season of each row's competition STRICTLY BEFORE its season."""
    out = np.full(len(comps), np.nan)
    hit = np.zeros(len(comps), bool)
    for i, (c, s) in enumerate(zip(comps, seasons)):
        if not np.isfinite(s):
            continue
        lst = index.get(c)
        if not lst:
            continue
        pr = [v for ssn, v in lst if ssn < s]
        if pr:
            out[i], hit[i] = pr[-1], True
    return out, hit


def fit(read_full):
    """Build every data-derived estimator from DEVELOPMENT ROWS ONLY.

    `read_full(objective, pos)` returns the untouched single-season frame for that cell; this
    function restricts to `split == 'development'` itself, so the caller cannot forget to.

    Returns a dict of estimators consumed by `engineered()`.
    """
    metrics = sorted({b for pos in D.POS for _, b in D.pairs(pos)})

    #  --- tiers 1 and 3: the full player-season panel -----------------------------------------
    panel = []
    for pos in D.POS:
        d = read_full('market_value', pos)
        d = d[d['split'] == 'development']
        fr = pd.DataFrame({'comp': d['comp'].astype(str).to_numpy(),
                           'season': D.num(d['season']), 'pos': pos})
        for m in metrics:
            fr[m] = D.num(d[m]) if m in d.columns else np.nan
        panel.append(fr)
    PANEL = pd.concat(panel, ignore_index=True)

    #  --- tiers 2 and 4: the transfer source rows ----------------------------------------------
    trans, mvpan = [], []
    for pos in D.POS:
        d = read_full('destination_performance', pos)
        d = d[d['split'] == 'development']
        comp = (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str).to_numpy()
        season = D.num(d['season_s'] if 'season_s' in d.columns else d['season'])
        fr = pd.DataFrame({'comp': comp, 'season': season, 'pos': pos})
        for m in metrics:
            fr[m] = D.num(d[m]) if m in d.columns else np.nan
        trans.append(fr)
        mvpan.append(pd.DataFrame({'comp': comp, 'season': season,
                                   'lmv': np.log1p(D.num(d['mv_pre_transfer_eur']))}))
    TRANS = pd.concat(trans, ignore_index=True)

    def agg(fr, keys):
        return fr.groupby(keys).agg({**{m: 'median' for m in metrics},
                                     'comp': 'size'}).rename(columns={'comp': 'n'})

    est = {'metrics': metrics,
           'panel_pos': agg(PANEL, ['comp', 'pos', 'season']),
           'trans_pos': agg(TRANS, ['comp', 'pos', 'season']),
           'panel_pool': agg(PANEL, ['comp', 'season']),
           'trans_pool': agg(TRANS, ['comp', 'season']),
           'n_panel': len(PANEL), 'n_trans': len(TRANS)}

    #  --- proposal 9: the destination-league valuation median ----------------------------------
    MV = pd.concat(mvpan, ignore_index=True).dropna()
    gm = MV.groupby(['comp', 'season']).lmv.agg(['median', 'size'])
    gm = gm[gm['size'] >= GATE_MV]['median']
    est['mv_prior'] = _prior_index(gm, pd.Series(1, index=gm.index), 1)
    est['n_mv_cells'] = len(gm)
    return est


def norm_block(pos, d, est):
    """Proposal 5: {metric: (values, tier code 1-4, 0 = none)} under the four-tier estimator."""
    comps = d['comp_d'].astype(str).to_numpy()
    seasons = D.num(d['season_d'])
    out = {}
    order = [('panel_pos', GATE_POS, True), ('trans_pos', GATE_POS, True),
             ('panel_pool', GATE_POOL, False), ('trans_pool', GATE_POOL, False)]
    for t, base in D.pairs(pos):
        vals = np.full(len(d), np.nan)
        tier = np.zeros(len(d), int)
        for k, (name, gate, bypos) in enumerate(order, start=1):
            tb = est[name]
            if bypos:
                try:
                    tb = tb.xs(pos, level='pos')
                except KeyError:
                    continue
            idx = _prior_index(tb[base], tb.n, gate)
            v, hit = _strict_prior(idx, comps, seasons)
            take = hit & ~np.isfinite(vals)
            vals[take] = v[take]
            tier[take] = k
        out[base] = (vals, tier)
    return out


def engineered(pos, d, est):
    """All approved engineered features for one position, as an ordered list of
    (column, values, proposal, kind, formula, sources)."""
    have = set(D.metrics(pos))
    cols = set(d.columns)
    n = len(d)
    out = []

    def num(c):
        return D.num(d[c])

    def ratio(a, b):
        va, vb = num(a), num(b)
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(vb > 0, va / vb, np.nan)

    for prop, suffix, kind, formula, src, poss in PLAN:
        if pos not in poss:
            continue
        #  professional components must be APPROVED metrics of this position
        promiss = [c for c in src if c not in have and c not in D.NONPRO and c not in cols]
        if promiss:
            raise SystemExit('%s proposal %d: missing source field(s) %s' % (pos, prop, promiss))

        if prop == 5:
            for base, (v, tier) in norm_block(pos, d, est).items():
                out.append((PREFIX + 'norm__' + base, v, 5, kind,
                            'median of `%s` over source player-seasons of this positional group '
                            'in the destination competition, latest qualifying season strictly '
                            'before `season_d` (four-tier estimator)' % base,
                            ['comp_d', 'season_d', base]))
                out.append((PROV + 'norm_tier__' + base, tier.astype(float), 5, 'provenance',
                            'which tier of the estimator served this row (1-4; 0 = none)',
                            ['comp_d', 'season_d']))
            continue

        if prop == 1:
            v = num('tier_d') - num('tier')
        elif prop == 4:
            v = num('club_tier_d') - num('club_tier')
        elif prop == 7:
            v = ratio('minutes', 'matches')
        elif prop == 9:
            mv = np.log1p(num('mv_pre_transfer_eur'))
            prior, _ = _strict_prior(est['mv_prior'], d['comp_d'].astype(str).to_numpy(),
                                     D.num(d['season_d']))
            v = mv - prior
        elif prop == 19:
            a, b = num('mv_pre_transfer_eur'), num('mv_season_start_eur')
            with np.errstate(invalid='ignore'):
                v = (np.log1p(np.where(a > 0, a, np.nan))
                     - np.log1p(np.where(b > 0, b, np.nan)))
        elif prop == 16:
            v = num('Received passes per 90') + num('Passes per 90')
        elif prop == 20:
            v = ratio('xG per 90', 'Shots per 90')
        elif prop == 22:
            v = ratio('Progressive passes per 90', 'Passes per 90')
        elif prop == 24:
            a, b = num('Progressive runs per 90'), num('Progressive passes per 90')
            with np.errstate(invalid='ignore', divide='ignore'):
                v = np.where((a + b) > 0, a / (a + b), np.nan)
        elif prop == 28:
            v = num('xG per 90') + num('xA per 90')
        elif prop == 18:
            v = (num('Interceptions per 90') + num('Sliding tackles per 90')
                 + num('Shots blocked per 90'))
        elif prop == 27:
            v = num('Goals per 90') + num('Assists per 90')
        elif prop == 29:
            v = num('Aerial duels per 90') * num('Aerial duels won, %') / 100.0
        elif prop == 30:
            v = num('Dribbles per 90') * num('Successful dribbles, %') / 100.0
        elif prop == 31:
            v = num('Offensive duels per 90') * num('Offensive duels won, %') / 100.0
        elif prop == 32:
            a = num('Successful defensive actions per 90')
            b = num('Successful attacking actions per 90')
            with np.errstate(invalid='ignore', divide='ignore'):
                v = np.where((a + b) > 0, a / (a + b), np.nan)
        else:
            raise SystemExit('no implementation for proposal %d' % prop)

        assert len(v) == n, 'proposal %d returned %d values for %d rows' % (prop, len(v), n)
        out.append((PREFIX + suffix, np.asarray(v, float), prop, kind, formula, src))
    return out


def feature_columns(pos, d, est):
    """The CANDIDATE engineered columns -- provenance columns excluded."""
    return [c for c, _, _, k, _, _ in engineered(pos, d, est) if k != 'provenance']
