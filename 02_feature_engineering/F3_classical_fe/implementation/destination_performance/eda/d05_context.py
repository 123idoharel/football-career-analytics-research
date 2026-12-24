# -*- coding: utf-8 -*-
"""
d05 -- transfer context, the economic block, age and availability.

Completes the picture for the non-professional side: what the circumstances of the move, the
player's price, his age and his availability carry about the destination value, once the source
value of the same metric is already known.

Also settles two housekeeping questions the earlier passes raised:
    *  whether the linkage columns are usable at all on this population (several are constant);
    *  whether `minutes per match` and `playing-time share` are the same feature (they are).

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d05')
L('d05 -- transfer context, economics, age and availability')
L('=' * 108)
L('')

#  ---------------------------------------------------------------------------------------- 1
L('1. ARE THE LINKAGE COLUMNS USABLE?')
L('')
L('   A column that takes one value on the development population cannot support a feature.')
L('')
rows = []
for pos in D.POS:
    d = D.load(pos)
    for c in D.LINK:
        if c not in d.columns:
            rows.append(dict(pos=pos, column=c, status='absent', n_values=0, minority=np.nan))
            continue
        s = d[c]
        nv = int(s.nunique(dropna=True))
        if nv <= 1:
            st = 'CONSTANT'
            mi = 0.0
        else:
            vc = s.astype(str).value_counts(normalize=True)
            mi = float(1.0 - vc.iloc[0])
            st = 'usable' if mi >= 0.01 else 'near-constant'
        rows.append(dict(pos=pos, column=c, status=st, n_values=nv, minority=mi))
    D.unload(pos)
LKU = pd.DataFrame(rows)
LKU.to_csv(D.out('d05_linkage_usability.csv'), index=False, encoding='utf-8')
piv = LKU.pivot_table(index='column', columns='pos', values='minority', aggfunc='first')
st = LKU.pivot_table(index='column', columns='pos', values='status', aggfunc='first')
L('   minority share (0 = constant); a column needs at least 1% in the minority to be usable')
L(piv[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')
dead = sorted(set(LKU[LKU.status.isin(['CONSTANT', 'absent', 'near-constant'])].column))
L('   NOT usable on this population: %s' % ', '.join(dead))
L('   usable: %s' % ', '.join(sorted(set(LKU[LKU.status == 'usable'].column))))
L('')

#  ---------------------------------------------------------------------------------------- 2
L('2. CONTEXT, ECONOMIC AND AVAILABILITY CONSTRUCTIONS')
L('')
L('   C1  mid-season arrival           same_period            (the source season still running)')
L('   C2  calendar-format change       fmt_d != fmt_s         (a changed season calendar)')
L('   C3  returning to a former club   is_return')
L('   C4  days between season starts   start_gap_days')
L('   C5  destination club not a first team   club_level_d != "first"')
L('   M1  pre-transfer valuation       log(1 + mv_pre_transfer_eur)')
L('   M2  valuation against the destination league   log1p(mv) - median log1p(mv) of the')
L('                                    destination competition\'s PRIOR season')
L('   A1  age at the transfer          age')
L('   A2  age squared                  (age - 27)^2        (a stated centre, not a fitted one)')
L('   V1  injury days lost             inj_days_out')
L('   V2  injury episodes              inj_count')
L('   V3  longest single absence       inj_max_days')
L('')

#  prior-season valuation norm per destination competition, cutoff-respecting
pan = []
for pos in D.POS:
    d = D.load(pos)
    pan.append(pd.DataFrame({
        'comp': (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str),
        'season': D.num(d['season_s'] if 'season_s' in d.columns else d['season']),
        'lmv': np.log1p(D.num(d['mv_pre_transfer_eur']))}))
    D.unload(pos)
PAN = pd.concat(pan, ignore_index=True).dropna()
G = PAN.groupby(['comp', 'season']).lmv.agg(['median', 'size'])
G = G[G['size'] >= 10]['median']
BY = {}
for (c, s), v in G.items():
    BY.setdefault(c, []).append((s, v))
BY = {c: sorted(v) for c, v in BY.items()}

rows = []
for pos in D.POS:
    d = D.load(pos)
    cd = d['comp_d'].astype(str).to_numpy()
    sd = D.num(d['season_d'])
    mv = np.log1p(D.num(d['mv_pre_transfer_eur']))
    prior = np.full(len(d), np.nan)
    for i, (c, s) in enumerate(zip(cd, sd)):
        lst = BY.get(c)
        if not lst or not np.isfinite(s):
            continue
        p = [v for ssn, v in lst if ssn < s]
        if p:
            prior[i] = p[-1]
    age = D.num(d['age'])

    def b(col):
        return pd.Series(d[col]).astype('boolean').astype('float64').to_numpy() \
            if col in d.columns else np.full(len(d), np.nan)

    cons = {
        'C1 mid-season arrival': b('same_period'),
        'C2 calendar-format change': ((d['fmt_d'].astype(str) != d['fmt_s'].astype(str))
                                      .astype(float).to_numpy()
                                      if 'fmt_s' in d.columns else np.full(len(d), np.nan)),
        'C3 returning club': b('is_return'),
        'C4 days between season starts': D.num(d['start_gap_days']),
        'C5 destination not first team': ((d['club_level_d'].astype(str) != 'first')
                                          .astype(float).to_numpy()),
        'M1 pre-transfer valuation': mv,
        'M2 valuation vs destination league': mv - prior,
        'A1 age at transfer': age,
        'A2 age distance from 27': (age - 27.0) ** 2,
        'V1 injury days lost': D.num(d['inj_days_out']),
        'V2 injury episodes': D.num(d['inj_count']),
        'V3 longest absence': D.num(d['inj_max_days']),
    }
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        for nm, v in cons.items():
            r, n = D.spearman(v, y)
            pr, pn = D.partial_rho(v, y, [x])
            rows.append(dict(pos=pos, target=base, construction=nm, rho=r, partial_rho=pr,
                             n=pn, coverage=float(np.isfinite(v).mean())))
    D.unload(pos)

CX = pd.DataFrame(rows)
CX.to_csv(D.out('d05_context.csv'), index=False, encoding='utf-8')
pp = CX.pivot_table(index='construction', columns='pos', values='partial_rho',
                    aggfunc=lambda s: np.nanmedian(np.abs(s)))
cv = CX.pivot_table(index='construction', columns='pos', values='coverage', aggfunc='median')
L('   median |PARTIAL Spearman| over each position\'s targets, controlling the source value')
L(pp[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   coverage')
L(cv[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   the twelve strongest (position, target, construction) partials:')
CX['a'] = CX.partial_rho.abs()
L(CX.nlargest(12, 'a')[['pos', 'target', 'construction', 'rho', 'partial_rho', 'n']].to_string(
    index=False, float_format=lambda v: '%.4f' % v))
L('')

#  ---------------------------------------------------------------------------------------- 3
L('3. ARE `minutes per match` AND `playing-time share` THE SAME FEATURE?')
L('')
d = D.load('MID')
mins, mch = D.num(d['minutes']), D.num(d['matches'])
with np.errstate(invalid='ignore', divide='ignore'):
    r1 = np.where(mch > 0, mins / mch, np.nan)
    r2 = np.where(mch > 0, mins / (mch * 90.0), np.nan)
ok = np.isfinite(r1) & np.isfinite(r2)
L('   Spearman between them: %.6f on %d rows -- they differ by the constant factor 90, so they'
  % (D.spearman(r1, r2)[0], int(ok.sum())))
L('   are one feature, not two. Only `minutes per match` is proposed.')
D.unload('MID')
L('')

L('=' * 108)
L('d05 complete.')
L.save()
print('')
print('wrote out/d05_*.csv and _d05.log')
