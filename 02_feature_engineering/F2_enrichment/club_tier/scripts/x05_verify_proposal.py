# -*- coding: utf-8 -*-
"""
X05 -- RE-ASSERTING EVERY NUMBER QUOTED IN CLUB_TIER_PROPOSAL.md THAT X04 DOES NOT COVER.

X04 verifies 20 headline numbers held in the evidence CSVs. The proposal also quotes figures that
are derived directly from the datasets -- coverage per objective, the multi-club distribution, the
cutoff/season-start identity, the promoted-club spread, tier stability. This script recomputes
those from source and fails if any has drifted, so the document stays reproducible.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
CORE = os.path.join(STG, 'data', '_core')
ENR = os.path.join(STG, 'enriched', 'data')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'club_tier', 'evidence')
L, FAIL = [], []


def P(s=''):
    print(s)
    L.append(s)


def chk(name, got, exp, tol=0.0051):
    ok = (abs(got - exp) <= tol) if isinstance(exp, float) else (got == exp)
    P('   [%s] %-58s got %-12s expected %s'
      % ('PASS' if ok else 'FAIL', name,
         ('%.4f' % got) if isinstance(exp, float) else format(got, ',d'),
         ('%.4f' % exp) if isinstance(exp, float) else format(exp, ',d')))
    if not ok:
        FAIL.append(name)


P('=' * 104)
P('X05 -- VERIFYING THE PROPOSAL\'S DATASET-DERIVED CLAIMS')
P('=' * 104)

X = pd.read_parquet(os.path.join(OUT, 'x02_signals.parquet'))
X['t_attack'] = X.groupby(['comp', 'season']).gpm.rank(pct=True)

P()
P('-- Section 2.1: the universe ------------------------------------------------------------')
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'comp', 'minutes', 'matches'])
chk('club-season-competition cells', len(S1.groupby(['comp', 'season', 'club']).size()), 21711)
chk('club-seasons', len(S1.groupby(['club', 'season']).size()), 21491)
chk('distinct clubs', int(S1.club.nunique()), 3529)
chk('distinct competitions', int(S1.comp.nunique()), 131)
chk('club-seasons spanning two competitions',
    len(X) - len(X.drop_duplicates(['club', 'season'])), 220)

P()
P('-- Section 4.3 / 4.5: the own-season reference and multi-club seasons --------------------')
X['r_value_own'] = X.groupby(['comp', 'season'])['sv_mean'].rank(pct=True)
chk('own-season signal coverage', float(X.r_value_own.notna().mean()), 0.9648)
X['h'] = X.r_value.where(X.r_value.notna(), X.r_attack)
comb = (X.r_value.notna() | X.r_attack.notna() | X.r_value_own.notna())
chk('combined availability (prior OR own-season)', float(comb.mean()), 0.9834)

S6 = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                     columns=['pid', 'season', 'club', 'minutes'])
nc = S6.groupby(['pid', 'season']).club.nunique()
chk('player-seasons', len(nc), 839785)
chk('player-seasons with >1 club', float((nc > 1).mean()), 0.0815)
chk('player-seasons with >=3 clubs', float((nc > 2).mean()), 0.0033)
multi = S6[S6.set_index(['pid', 'season']).index.isin(nc[nc > 1].index)]
top = (multi.sort_values('minutes', ascending=False)
       .drop_duplicates(['pid', 'season'], keep='first')
       .merge(multi.groupby(['pid', 'season']).minutes.sum().rename('tot'),
              on=['pid', 'season']))
top['share'] = top.minutes / top.tot.replace(0, np.nan)
chk('median minutes share at the most-played club', float(top.share.median()), 0.7902)
chk('share of cases with >=60% at one club', float((top.share >= 0.60).mean()), 0.8166)

P()
P('-- Section 4.3: the transfer_cutoff / season_start_d identity ----------------------------')
dd = []
for pos in ['GK', 'DEF', 'MID', 'FWD']:
    dd.append(pd.read_parquet(os.path.join(ENR, 'destination_performance', '%s_single.parquet' % pos),
                              columns=['transfer_cutoff', 'season_start_d', 'season_s', 'season_d']))
D = pd.concat(dd)
D['transfer_cutoff'] = pd.to_datetime(D.transfer_cutoff, errors='coerce')
D['season_start_d'] = pd.to_datetime(D.season_start_d, errors='coerce')
chk('destination observations (all positions)', len(D), 20091)
chk('transfer_cutoff == season_start_d', float((D.transfer_cutoff == D.season_start_d).mean()),
    0.9558)

P()
P('-- Section 3.5: promoted and relegated clubs --------------------------------------------')
pr = X[X.promoted]
chk('promoted club-seasons', len(pr), 1047)
chk('relegated club-seasons', int(X.relegated.sum()), 1191)
chk('new to the universe', int(X.new_to_universe.sum()), 4217)
chk('promoted: mean prior value rank', float(pr.r_value.mean()), 0.1636)
chk('relegated: mean prior value rank', float(X[X.relegated].r_value.mean()), 0.8745)
chk('promoted: median attack rank in S', float(pr.t_attack.median()), 0.3636)
chk('promoted: share in the bottom third', float((pr.t_attack <= 1 / 3).mean()), 0.4804)
chk('promoted: share in the TOP third', float((pr.t_attack >= 2 / 3).mean()), 0.1882)

P()
P('-- Section 3.8 / 4.4: tier stability, shares and league sizes ----------------------------')
T = pd.read_parquet(os.path.join(OUT, 'x03_candidate_tiers.parquet'))
vc = T.ct_V.value_counts(normalize=True).sort_index()
for t, e in zip([1, 2, 3, 4], [0.120, 0.255, 0.297, 0.328]):
    chk('RULE V realised share, tier %d' % t, float(vc.loc[t]), e)
vq = T.ct_Q.value_counts(normalize=True).sort_index()
for t, e in zip([1, 2, 3, 4], [0.228, 0.260, 0.239, 0.273]):
    chk('RULE Q realised share, tier %d' % t, float(vq.loc[t]), e)
T = T.sort_values(['club', 'season'])
T['pv'] = T.groupby('club').ct_V.shift(1)
T['ps'] = T.groupby('club').season.shift(1)
cc = T[(T.ps == T.season - 1) & T.ct_V.notna() & T.pv.notna()]
chk('tier unchanged year-on-year', float((cc.ct_V == cc.pv).mean()), 0.4726)
chk('tier within one year-on-year', float(((cc.ct_V - cc.pv).abs() <= 1).mean()), 0.8478)
sz = X.groupby(['comp', 'season']).club.nunique()
chk('competition-seasons', len(sz), 1287)
chk('median clubs per competition-season', float(sz.median()), 16.0)
chk('max clubs in a competition-season', int(sz.max()), 92)
chk('share with <12 clubs', float((sz < 12).mean()), 0.1616)
chk('share with >=30 clubs', float((sz >= 30).mean()), 0.0373)

P()
P('-- Section 3.1: squad coverage and the defensive gate by tier ----------------------------')
cov = pd.read_parquet(os.path.join(OUT, 'x01_club_seasons.parquet')) \
    if os.path.exists(os.path.join(OUT, 'x01_club_seasons.parquet')) else None
if cov is not None and 'coverage' in cov.columns:
    chk('squad coverage median', float(cov.coverage.median()), 1.0925)
    chk('squad coverage share >= 0.80', float((cov.coverage >= 0.80).mean()), 0.9845)
g = pd.read_csv(os.path.join(OUT, 'x02_def_gate.csv'), encoding='utf-8-sig')
tt = S1.groupby(['comp', 'season']).size().rename('n').reset_index()
chk('defensive gate: valid competition-seasons', int(g.def_valid.sum()), 1111)

P()
P('-- Section 6: realised coverage per objective --------------------------------------------')
# Build EXACTLY what the proposal defines in 4.3, so the coverage table is the coverage of the
# proposed resource rather than of an intermediate frame:
#   club_tier_season -- own-season value, fallback own-season goals scored   (as-of season end)
#   club_tier_prior  -- prior-season value, fallback prior-season goals      (as-of season start)
CUTS = (.15, .40, .70, 1.0)


def cut(rank_desc):
    return np.select([rank_desc <= CUTS[0], rank_desc <= CUTS[1], rank_desc <= CUTS[2],
                      rank_desc <= CUTS[3]], [1, 2, 3, 4], default=np.nan)


T['own_strength'] = T.sv_mean
T['own_fallback'] = T.gpm.where(T.sv_mean.isna())
T['s_rank'] = T.groupby(['comp', 'season']).own_strength.rank(pct=True, ascending=False)
T['f_rank'] = T.groupby(['comp', 'season']).own_fallback.rank(pct=True, ascending=False)
T['ct_season'] = np.where(T.s_rank.notna(), cut(T.s_rank), cut(T.f_rank))
T['src_season'] = np.where(T.s_rank.notna(), 'value', np.where(T.f_rank.notna(), 'attack', 'none'))
T['p_strength'] = T.p_sv_mean
T['p_fallback'] = T.p_gpm.where(T.p_sv_mean.isna())
T['ps_rank'] = T.groupby(['comp', 'season']).p_strength.rank(pct=True, ascending=False)
T['pf_rank'] = T.groupby(['comp', 'season']).p_fallback.rank(pct=True, ascending=False)
T['ct_prior'] = np.where(T.ps_rank.notna(), cut(T.ps_rank), cut(T.pf_rank))
T['src_prior'] = np.where(T.ps_rank.notna(), 'value', np.where(T.pf_rank.notna(), 'attack', 'none'))
P()
P('   Coverage BY SOURCE -- a tier resting on the weak fallback is reported separately, since')
P('   goals scored validates at 0.364 against the 0.437 of market value:')
for nm, c in [('club_tier_season', 'src_season'), ('club_tier_prior', 'src_prior')]:
    vc = T[c].value_counts(normalize=True)
    P('      %-18s value %.4f | attack fallback %.4f | none %.4f'
      % (nm, vc.get('value', 0.0), vc.get('attack', 0.0), vc.get('none', 0.0)))
P()
P('   club_tier_season available on %.4f of cells; club_tier_prior on %.4f'
  % (pd.notna(T.ct_season).mean(), pd.notna(T.ct_prior).mean()))
cs_own = (T.loc[pd.notna(T.ct_season), ['club', 'season', 'ct_season', 'src_season']]
          .drop_duplicates(['club', 'season']))
cs_pri = (T.loc[pd.notna(T.ct_prior), ['club', 'season', 'ct_prior']]
          .drop_duplicates(['club', 'season']))
exp = {'classification_A': 1.0000, 'classification_B': 0.9845, 'market_value': 1.0000}
for fam, e in exp.items():
    tot_n, got, val = 0, 0, 0
    for pos in ['GK', 'DEF', 'MID', 'FWD']:
        f = os.path.join(ENR, fam, '%s_single.parquet' % pos)
        cols = list(pd.read_parquet(f).columns)
        sc = ('season' if 'season' in cols
              else 'cutoff_season' if 'cutoff_season' in cols else 'window_last')
        d = pd.read_parquet(f, columns=['club', sc]).rename(columns={sc: 'season'})
        d['season'] = d.season.astype('int64')
        j = d.merge(cs_own, on=['club', 'season'], how='left')
        tot_n += len(j)
        got += int(j.ct_season.notna().sum())
        val += int((j.src_season == 'value').sum())
    chk('coverage: %s' % fam, got / tot_n, e)
    P('          of which from market value: %.4f' % (val / tot_n))
for pos, es, ed in [('GK', 1.0000, 0.8340), ('DEF', 1.0000, 0.8246),
                    ('MID', 1.0000, 0.8347), ('FWD', 1.0000, 0.8265)]:
    f = os.path.join(ENR, 'destination_performance', '%s_single.parquet' % pos)
    d = pd.read_parquet(f, columns=['club_s', 'season_s', 'club_d', 'season_d'])
    for c in ['season_s', 'season_d']:
        d[c] = d[c].astype('int64')
    a = d.merge(cs_own.rename(columns={'club': 'club_s', 'season': 'season_s',
                                       'ct_season': 'ct_s'}),
                on=['club_s', 'season_s'], how='left')
    a = a.merge(cs_pri.rename(columns={'club': 'club_d', 'season': 'season_d',
                                       'ct_prior': 'ct_d'}),
                on=['club_d', 'season_d'], how='left')
    chk('coverage: destination/%s source' % pos, float(a.ct_s.notna().mean()), es)
    chk('coverage: destination/%s destination' % pos, float(a.ct_d.notna().mean()), ed)
    chk('coverage: destination/%s BOTH' % pos,
        float((a.ct_s.notna() & a.ct_d.notna()).mean()), ed)

P()
P('=' * 104)
npass = sum(1 for x in L if x.strip().startswith('[PASS]'))
if FAIL:
    P('X05 FAILED -- %d assertion(s) drifted: %s' % (len(FAIL), ', '.join(FAIL)))
else:
    P('X05 PASSED -- all %d proposal assertions reproduce.' % npass)
P('=' * 104)
with open(os.path.join(OUT, 'x05_verify.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
sys.exit(1 if FAIL else 0)
