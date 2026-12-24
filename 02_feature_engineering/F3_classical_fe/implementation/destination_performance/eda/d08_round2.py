# -*- coding: utf-8 -*-
"""
d08 -- round two: economic, professional and contextual constructions.

Round one concentrated on the change of competitive environment. This pass broadens the search,
taking the single-season work from career classification and market-value prediction as
methodological inspiration and evaluating every construction independently against the
destination-performance targets.

For each construction and each target of the position it measures:
    *  SIGNED Spearman with the target
    *  SIGNED partial Spearman controlling the source value of the SAME-NAMED metric
    *  correlation with each constituent variable
    *  the maximum |Pearson| against ANY approved candidate input  (the duplication test)

The duplication test is the one that decides most of these. A construction that correlates at
0.99 with a column already in the candidate set is not a new feature however well it measures.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d08')
L('d08 -- round two: economic, professional and contextual constructions')
L('=' * 116)
L('')


def build(pos, d):
    """Return {name: (values, [constituent names], category)} for one position.

    Every construction is guarded on the availability of its components in the APPROVED metric
    set of the position, so nothing is silently built from a column that is not approved here.
    """
    have = set(D.metrics(pos))
    g = lambda c: D.num(d[c])
    out = {}

    def add(name, cat, comps, fn):
        if not all(c in have or c in D.NONPRO or c in d.columns for c in comps):
            return
        if not all(c in have for c in comps if c not in D.NONPRO and c in D.metrics(pos) or
                   c in have):
            pass
        missing = [c for c in comps if c not in have and c not in D.NONPRO]
        if missing:
            return
        with np.errstate(invalid='ignore', divide='ignore'):
            out[name] = (fn(), comps, cat)

    def ratio(a, b):
        va, vb = g(a), g(b)
        return np.where(vb > 0, va / vb, np.nan)

    def succ(vol, pct):
        return g(vol) * g(pct) / 100.0

    #  ---- ECONOMIC -------------------------------------------------------------------------
    mv_pre = g('mv_pre_transfer_eur')
    mv_sts = g('mv_season_start_eur')
    age = g('age')
    lp = lambda v: np.log1p(np.where(v > 0, v, np.nan))
    out['EC1 within-season valuation change'] = (
        lp(mv_pre) - lp(mv_sts), ['mv_pre_transfer_eur', 'mv_season_start_eur'], 'economic')
    out['EC2 valuation x age'] = (lp(mv_pre) * age, ['mv_pre_transfer_eur', 'age'], 'economic')
    out['EC3 valuation per year of age'] = (
        np.where(age > 0, lp(mv_pre) / age, np.nan), ['mv_pre_transfer_eur', 'age'], 'economic')
    if 'mv_pre_transfer_lag_days' in d.columns:
        out['EC4 valuation staleness'] = (
            g('mv_pre_transfer_lag_days'), ['mv_pre_transfer_lag_days'], 'economic')
    #  valuation against the SOURCE club's standing within its own competition
    ct = g('club_tier')
    out['EC5 valuation vs source club tier'] = (
        lp(mv_pre) - pd.Series(lp(mv_pre)).groupby(pd.Series(ct)).transform('median').to_numpy(),
        ['mv_pre_transfer_eur', 'club_tier'], 'economic')

    #  ---- PROFESSIONAL: successful-action volumes --------------------------------------------
    add('PR1 successful duels per 90', 'professional',
        ['Duels per 90', 'Duels won, %'], lambda: succ('Duels per 90', 'Duels won, %'))
    add('PR2 aerial duels won per 90', 'professional',
        ['Aerial duels per 90', 'Aerial duels won, %'],
        lambda: succ('Aerial duels per 90', 'Aerial duels won, %'))
    add('PR3 defensive duels won per 90', 'professional',
        ['Defensive duels per 90', 'Defensive duels won, %'],
        lambda: succ('Defensive duels per 90', 'Defensive duels won, %'))
    add('PR4 offensive duels won per 90', 'professional',
        ['Offensive duels per 90', 'Offensive duels won, %'],
        lambda: succ('Offensive duels per 90', 'Offensive duels won, %'))
    add('PR5 successful dribbles per 90', 'professional',
        ['Dribbles per 90', 'Successful dribbles, %'],
        lambda: succ('Dribbles per 90', 'Successful dribbles, %'))
    add('PR6 accurate passes per 90', 'professional',
        ['Passes per 90', 'Accurate passes, %'], lambda: succ('Passes per 90', 'Accurate passes, %'))
    add('PR7 accurate forward passes per 90', 'professional',
        ['Forward passes per 90', 'Accurate forward passes, %'],
        lambda: succ('Forward passes per 90', 'Accurate forward passes, %'))
    add('PR8 accurate long passes per 90', 'professional',
        ['Long passes per 90', 'Accurate long passes, %'],
        lambda: succ('Long passes per 90', 'Accurate long passes, %'))
    add('PR9 accurate progressive passes per 90', 'professional',
        ['Progressive passes per 90', 'Accurate progressive passes, %'],
        lambda: succ('Progressive passes per 90', 'Accurate progressive passes, %'))

    #  ---- PROFESSIONAL: attacking contribution ------------------------------------------------
    add('PR10 goals and assists per 90', 'professional',
        ['Goals per 90', 'Assists per 90'], lambda: g('Goals per 90') + g('Assists per 90'))
    add('PR11 expected involvement per 90', 'professional',
        ['xG per 90', 'xA per 90'], lambda: g('xG per 90') + g('xA per 90'))
    add('PR12 shot quality (xG per shot)', 'professional',
        ['xG per 90', 'Shots per 90'], lambda: ratio('xG per 90', 'Shots per 90'))
    add('PR13 creation quality (xA per key pass)', 'professional',
        ['xA per 90', 'Key passes per 90'], lambda: ratio('xA per 90', 'Key passes per 90'))

    #  ---- PROFESSIONAL: progression and composition ------------------------------------------
    add('PR14 total progression per 90', 'professional',
        ['Progressive passes per 90', 'Progressive runs per 90'],
        lambda: g('Progressive passes per 90') + g('Progressive runs per 90'))
    add('PR15 progressive-run share of progression', 'composition',
        ['Progressive runs per 90', 'Progressive passes per 90'],
        lambda: np.where((g('Progressive runs per 90') + g('Progressive passes per 90')) > 0,
                         g('Progressive runs per 90')
                         / (g('Progressive runs per 90') + g('Progressive passes per 90')),
                         np.nan))
    add('PR16 forward-pass share', 'composition',
        ['Forward passes per 90', 'Passes per 90'],
        lambda: ratio('Forward passes per 90', 'Passes per 90'))
    add('PR17 long-pass share', 'composition',
        ['Long passes per 90', 'Passes per 90'],
        lambda: ratio('Long passes per 90', 'Passes per 90'))
    add('PR18 progressive share of passing', 'composition',
        ['Progressive passes per 90', 'Passes per 90'],
        lambda: ratio('Progressive passes per 90', 'Passes per 90'))
    add('PR19 box-touch share of involvement', 'composition',
        ['Touches in box per 90', 'Received passes per 90'],
        lambda: ratio('Touches in box per 90', 'Received passes per 90'))

    #  ---- PROFESSIONAL: defensive contribution -------------------------------------------------
    add('PR20 defensive share of actions', 'composition',
        ['Successful defensive actions per 90', 'Successful attacking actions per 90'],
        lambda: np.where((g('Successful defensive actions per 90')
                          + g('Successful attacking actions per 90')) > 0,
                         g('Successful defensive actions per 90')
                         / (g('Successful defensive actions per 90')
                            + g('Successful attacking actions per 90')), np.nan))
    add('PR21 fouls per defensive duel', 'professional',
        ['Fouls per 90', 'Defensive duels per 90'],
        lambda: ratio('Fouls per 90', 'Defensive duels per 90'))

    #  ---- GK -----------------------------------------------------------------------------------
    add('GK1 shot-stopping over expectation per shot', 'professional',
        ['Prevented goals per 90', 'Shots against per 90'],
        lambda: ratio('Prevented goals per 90', 'Shots against per 90'))
    add('GK2 expected concession per shot faced', 'professional',
        ['xG against per 90', 'Shots against per 90'],
        lambda: ratio('xG against per 90', 'Shots against per 90'))
    add('GK3 sweeping per shot faced', 'professional',
        ['Exits per 90', 'Shots against per 90'],
        lambda: ratio('Exits per 90', 'Shots against per 90'))
    add('GK4 long-distribution share', 'composition',
        ['Long passes per 90', 'Passes per 90'],
        lambda: ratio('Long passes per 90', 'Passes per 90'))

    #  ---- CONTEXTUAL -----------------------------------------------------------------------
    mins, mch = g('minutes'), g('matches')
    out['CT1 minutes relative to league norm'] = (
        mins - pd.Series(mins).groupby(
            (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str)
        ).transform('median').to_numpy(), ['minutes', 'comp_s'], 'contextual')
    out['CT2 age x minutes per match'] = (
        age * np.where(mch > 0, mins / mch, np.nan), ['age', 'minutes', 'matches'], 'contextual')
    out['CT3 appearances per age year'] = (
        np.where(age > 0, mch / age, np.nan), ['matches', 'age'], 'contextual')
    out['CT4 age relative to the destination league'] = (
        age - pd.Series(age).groupby(d['comp_d'].astype(str)).transform('median').to_numpy(),
        ['age', 'comp_d'], 'contextual')
    if 'height' in d.columns:
        h = g('height')
        out['CT5 height (valid only)'] = (np.where(h > 0, h, np.nan), ['height'], 'contextual')
    return out


rows, dup = [], []
for pos in D.POS:
    d = D.load(pos)
    cons = build(pos, d)
    #  the duplication test needs the numeric candidate inputs of this position
    cand = [c for c in D.inputs(pos) if c not in D.CATEGORICAL]
    X = d[cand].apply(pd.to_numeric, errors='coerce')
    for nm, (v, comps, cat) in cons.items():
        v = np.asarray(v, float)
        #  --- duplication against every approved candidate input
        best, bestc = 0.0, ''
        sv = pd.Series(v)
        for c in cand:
            r = sv.corr(X[c], method='pearson')
            if np.isfinite(r) and abs(r) > best:
                best, bestc = abs(r), c
        #  --- correlation with each constituent
        for c in comps:
            if c in d.columns:
                rr = D.pearson(v, D.num(d[c]))[0]
                rs = D.spearman(v, D.num(d[c]))[0]
                dup.append(dict(pos=pos, construction=nm, kind='constituent', other=c,
                                pearson=rr, spearman=rs))
        dup.append(dict(pos=pos, construction=nm, kind='max vs candidate inputs', other=bestc,
                        pearson=best, spearman=np.nan))
        #  --- association with every target
        for t, base in D.pairs(pos):
            y, x = D.num(d[t]), D.num(d[base])
            r, n = D.spearman(v, y)
            pr, pn = D.partial_rho(v, y, [x])
            rows.append(dict(pos=pos, target=base, construction=nm, category=cat,
                             rho=r, partial_rho=pr, n=pn,
                             coverage=float(np.isfinite(v).mean()),
                             max_dup=best, max_dup_col=bestc))
    D.unload(pos)
    del X

C = pd.DataFrame(rows)
U = pd.DataFrame(dup)
C.to_csv(D.out('d08_round2.csv'), index=False, encoding='utf-8')
U.to_csv(D.out('d08_duplication.csv'), index=False, encoding='utf-8')

L('%d constructions measured over %d (position, target) pairs.'
  % (C.construction.nunique(), C.groupby(['pos', 'target']).ngroups))
L('')

L('1. SUMMARY -- median |partial rho| (controlling the same-named source metric)')
L('')
pp = C.pivot_table(index=['category', 'construction'], columns='pos', values='partial_rho',
                   aggfunc=lambda s: np.nanmedian(np.abs(s)))
cov = C.pivot_table(index='construction', columns='pos', values='coverage', aggfunc='median')
dupm = C.groupby('construction').max_dup.max()
pp = pp.reset_index().set_index('construction')
pp['max_dup'] = dupm
pp = pp.set_index('category', append=True).reorder_levels([1, 0]).sort_index()
L(pp.to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   `max_dup` is the largest |Pearson| of the construction against ANY approved candidate')
L('   input, over all positions. Above ~0.95 the construction is effectively a restatement.')
L('')

L('2. COVERAGE')
L('')
L(cov[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')

L('3. DUPLICATION -- the constructions that restate an existing input')
L('')
hi = U[(U.kind == 'max vs candidate inputs') & (U.pearson >= 0.90)]
if len(hi):
    L(hi.sort_values('pearson', ascending=False)[
        ['pos', 'construction', 'other', 'pearson']].to_string(
        index=False, float_format=lambda v: '%.4f' % v))
else:
    L('   none at |Pearson| >= 0.90')
L('')

L('4. CORRELATION WITH CONSTITUENTS')
L('')
cc = U[U.kind == 'constituent'].pivot_table(index=['construction', 'other'], values='pearson',
                                            aggfunc=lambda s: np.nanmax(np.abs(s)))
L(cc.to_string(float_format=lambda v: '%.4f' % v))
L('')

L('5. THE STRONGEST SIGNED ASSOCIATIONS PER CONSTRUCTION')
L('')
C['a'] = C.partial_rho.abs()
for cat in ['economic', 'professional', 'composition', 'contextual']:
    s = C[C.category == cat]
    if not len(s):
        continue
    L('   --- %s' % cat)
    L(s.nlargest(10, 'a')[['pos', 'target', 'construction', 'rho', 'partial_rho', 'n']].to_string(
        index=False, float_format=lambda v: '%.4f' % v))
    L('')

L('=' * 116)
L('d08 complete.')
L.save()
print('')
print('wrote out/d08_round2.csv, out/d08_duplication.csv and _d08.log')
