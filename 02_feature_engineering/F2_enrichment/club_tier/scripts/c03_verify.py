# -*- coding: utf-8 -*-
"""
C03 -- RE-ASSERT EVERY NUMBER QUOTED IN CLUB_TIER_METHODOLOGY.md.

Recomputes each figure from the resource and the evidence files and exits non-zero if any has
drifted, so the documentation cannot silently fall out of step with the build.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
ROOT = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                    'feature_engineering', 'club_tier')
OUT = os.path.join(ROOT, 'evidence')
L, FAIL = [], []


def P(s=''):
    print(s)
    L.append(s)


def chk(name, got, exp, tol=0.0011):
    ok = (abs(got - exp) <= tol) if isinstance(exp, float) else (got == exp)
    P('   [%s] %-56s got %-14s expected %s'
      % ('PASS' if ok else 'FAIL', name,
         ('%.4f' % got) if isinstance(exp, float) else format(got, ',d'),
         ('%.4f' % exp) if isinstance(exp, float) else format(exp, ',d')))
    if not ok:
        FAIL.append(name)


P('=' * 104)
P('C03 -- VERIFYING THE DOCUMENTED FIGURES')
P('=' * 104)

CT = pd.read_parquet(os.path.join(ROOT, 'data', 'club_tier.parquet'))
m = CT.club_tier.notna()

P()
P('-- the resource ------------------------------------------------------------------------')
chk('rows (club-season-competition cells)', len(CT), 21711)
chk('distinct competitions', int(CT.comp.nunique()), 131)
chk('distinct clubs', int(CT.club.nunique()), 3529)
chk('cells carrying a club tier', int(m.sum()), 21571)
chk('coverage of the resource', float(m.mean()), 0.9936)
for t, e in zip([1, 2, 3, 4], [0.1221, 0.2559, 0.3012, 0.3207]):
    chk('realised share, tier %d' % t, float((CT.club_tier == t).sum() / m.sum()), e)

P()
P('-- fallback usage ----------------------------------------------------------------------')
vc = CT.strength_measure.value_counts()
chk('cells ranked on squad market value', int(vc.get('value', 0)), 17286)
chk('cells ranked on goal difference', int(vc.get('goal_difference', 0)), 3738)
chk('cells on the relaxed-coverage value', int(vc.get('value_low_coverage', 0)), 272)
chk('cells with no tier', int(vc.get('none', 0)), 140)
chk('share ranked on a monetary measure',
    float((vc.get('value', 0) + vc.get('value_low_coverage', 0)) / m.sum()), 0.8140)

P()
P('-- the measure decision ----------------------------------------------------------------')
LW = pd.read_csv(os.path.join(OUT, 'c01_measure_by_comp_season.csv'), encoding='utf-8-sig')
chk('competition-seasons', len(LW), 1287)
chk('ranked on value', int((LW.measure == 'value').sum()), 1048)
chk('ranked on goal difference', int((LW.measure == 'goal_difference').sum()), 219)
chk('with no usable measure', int((LW.measure == 'none').sum()), 2)
chk('value used at marginal coverage', int(LW.marginal_value.sum()), 3)

P()
P('-- the coverage threshold (C00) --------------------------------------------------------')
TH = pd.read_csv(os.path.join(OUT, 'c00_threshold.csv'), encoding='utf-8-sig')
r = TH.set_index('bin_lo')
chk('value persistence, coverage [0.00,0.30)', float(r.loc[0.00, 'persist_value']), 0.3005)
chk('GD persistence, coverage [0.00,0.30)', float(r.loc[0.00, 'persist_gd']), 0.4259)
chk('value persistence, coverage [0.95,1.01)', float(r.loc[0.95, 'persist_value']), 0.8118)
chk('GD persistence, coverage [0.95,1.01)', float(r.loc[0.95, 'persist_gd']), 0.5576)
chk('value-vs-GD agreement, coverage [0.00,0.30)', float(r.loc[0.00, 'agree_value_gd']), 0.2700)
chk('value-vs-GD agreement, coverage [0.95,1.01)', float(r.loc[0.95, 'agree_value_gd']), 0.6074)
CR = pd.read_csv(os.path.join(OUT, 'c00_crossover.csv'), encoding='utf-8-sig')
first_win = CR[CR.value_wins].bin_lo.min()
chk('crossover bin where value first out-persists GD', float(first_win), 0.25)

P()
P('-- reliability -------------------------------------------------------------------------')
DS = pd.read_csv(os.path.join(OUT, 'c02_discrimination.csv'), encoding='utf-8-sig')
d = DS.set_index('club_tier')
chk('tier 1 goal difference per match', float(d.loc[1, 'gd_per_match']), 0.742)
chk('tier 4 goal difference per match', float(d.loc[4, 'gd_per_match']), -0.483)
chk('tier 1 to tier 4 gap', float(d.loc[1, 'gd_per_match'] - d.loc[4, 'gd_per_match']), 1.225)
mono = bool((DS.sort_values('club_tier').gd_per_match.diff().dropna() < 0).all())
P('   [%s] %-56s %s' % ('PASS' if mono else 'FAIL', 'goal difference is monotone across tiers',
                        'monotone decreasing'))
if not mono:
    FAIL.append('monotonicity')
nx = CT[['club', 'season', 'comp', 'club_tier']].copy()
nx['season'] = nx.season - 1
PR = (CT.merge(nx.rename(columns={'club_tier': 'nt'}), on=['club', 'season', 'comp'], how='inner')
      .dropna(subset=['club_tier', 'nt']))
chk('consecutive same-competition pairs', len(PR), 15345)
chk('tier unchanged year-on-year', float((PR.club_tier == PR.nt).mean()), 0.7046)
chk('tier within one year-on-year', float(((PR.club_tier - PR.nt).abs() <= 1).mean()), 0.9812)

P()
P('-- mapping across all 32 datasets ------------------------------------------------------')
MP = pd.read_csv(os.path.join(OUT, 'c02_mapping.csv'), encoding='utf-8-sig')
chk('total club references', int(MP.required.sum()), 1242142)
chk('references resolving into the resource', int(MP.in_resource.sum()), 1242142)
chk('references carrying a tier', int(MP.with_tier.sum()), 1239692)
chk('overall mapping rate', float(MP.with_tier.sum() / MP.required.sum()), 0.9980)
for (fam, st), e in [(('classification_A', 'single'), 1.0), (('classification_A', 'multi'), 1.0),
                     (('classification_B', 'single'), 1.0), (('classification_B', 'multi'), 1.0),
                     (('market_value', 'single'), 0.9980), (('market_value', 'multi'), 0.9984),
                     (('destination_performance', 'single'), 0.9919),
                     (('destination_performance', 'multi'), 0.9977)]:
    g = MP[(MP.objective == fam) & (MP.setting == st)]
    chk('%s / %s' % (fam, st), float(g.with_tier.sum() / g.required.sum()), e)

P()
P('-- the identity defect that the country + tier rule fixes -------------------------------')
pl = CT[(CT.comp == 'Premier League') & (CT.season == 2023) & (CT.club_tier == 1)]
t1 = sorted(pl.club.tolist())
exp = ['Arsenal', 'Liverpool', 'Manchester City']
P('   [%s] %-56s %s' % ('PASS' if t1 == exp else 'FAIL',
                        'Premier League 2023 tier 1', ', '.join(t1)))
if t1 != exp:
    FAIL.append('Premier League 2023 tier 1')
lv = CT[(CT.comp == 'Premier League') & (CT.season == 2023) & (CT.club == 'Liverpool')]
# the windowed figure averages 2022/2023/2024, so it exceeds the single-season 42.2M
chk('Liverpool 2023 windowed squad value (EUR millions)',
    float(lv.squad_value_eur.iloc[0] / 1e6), 45.52, tol=0.05)

# ---------------------------------------------------------------- the 2026-12-19 round
P()
P('-- club identity, the goals-scored measure and complete rows ----------------------------')
CORE = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                    'feature_engineering', 'stage_01_data_construction', 'data', '_core')
LGx = pd.read_csv(os.path.join(
    BASE, 'research', 'academic_research', 'full_research', 'professional_level',
    'HANDOVER_SAGI', 'reference', 'leagues.csv'), encoding='utf-8-sig')
LGx = LGx.rename(columns={'competition': 'comp'})
LGx['country'] = LGx.country.replace({'China PR': 'China'})
chk('competitions covered by the country mapping', int(len(set(CT.comp.unique()) & set(LGx.comp))),
    131, tol=0)
chk('distinct countries after normalising China PR', int(LGx.country.nunique()), 78, tol=0)
tcmp = CT.groupby('comp').tier.agg(['min', 'max']).reset_index().merge(LGx, on='comp')
chk('competitions where reference and spells league tier agree',
    int(((tcmp['min'] == tcmp.tier) & (tcmp['max'] == tcmp.tier)).sum()), 131, tol=0)
chk('every resource row carries a country', int(CT.country.isna().sum()), 0, tol=0)

S1x = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                      columns=['season', 'club', 'comp', 'minutes'])
CSx = (S1x.groupby(['club', 'season', 'comp']).minutes.sum().reset_index()
       .merge(LGx[['comp', 'country', 'tier']], on='comp', how='left'))
nc = CSx.groupby('club').country.nunique()
chk('club display names appearing in more than one country', int((nc > 1).sum()), 37, tol=0)
chk('cells carrying a colliding club name', int(CSx.club.isin(nc[nc > 1].index).sum()),
    533, tol=0)
Ax = CSx[['club', 'season', 'country', 'tier']]
Jx = Ax.merge(Ax, on='club', suffixes=('', '_c'))
Jx = Jx[(Jx.season_c - Jx.season).abs() <= 3]
crossx = Jx[Jx.country != Jx.country_c]
chk('adjacent-season candidate pairs spanning two countries', int(len(crossx)), 2520, tol=0)
chk('of those, pairs tier proximity alone cannot separate',
    int((crossx.tier == crossx.tier_c).sum()), 174, tol=0)

GS = CT[CT.strength_measure == 'goals_scored']
chk('cells ranked on goals scored', int(len(GS)), 275, tol=0)
chk('competition-seasons ranked on goals scored', int(GS.groupby(['comp', 'season']).ngroups), 18,
    tol=0)
# A goals-scored competition-season has too few gate-valid clubs to be RANKED on goal difference,
# but a minority of its clubs do have one from an adjacent gate-valid season. Those are an
# independent check on the goals-scored tiers, and they come out monotone.
gsgd = GS.dropna(subset=['gd_per_match'])
chk('goals-scored cells with an independent goal difference', int(len(gsgd)), 79, tol=0)
gdm = gsgd.groupby('club_tier').gd_per_match.mean()
chk('that independent goal difference is monotone across the goals-scored tiers',
    bool(gdm.loc[1] > gdm.loc[2] > gdm.loc[3] > gdm.loc[4]), True)
chk('goals-scored tier 1 independent goal difference', float(gdm.loc[1]), 0.081, tol=0.002)
chk('goals-scored tier 4 independent goal difference', float(gdm.loc[4]), -0.389, tol=0.002)
gsd = GS.groupby('club_tier').gs_per_match.mean()
chk('goals scored is monotone across the goals-scored tiers',
    bool(gsd.loc[1] > gsd.loc[2] > gsd.loc[3] > gsd.loc[4]), True)
rsx = []
for (c_, s_), g_ in GS.groupby(['comp', 'season']):
    v_ = g_.dropna(subset=['squad_value_eur'])
    if len(v_) >= 6:
        rsx.append(v_.gs_per_match.corr(v_.squad_value_eur, method='spearman'))
chk('goals-scored agreement with the independent value signal', float(np.mean(rsx)), 0.2782,
    tol=0.002)
Ap = CT.dropna(subset=['club_tier'])[['club', 'season', 'comp', 'club_tier', 'strength_measure']]
Bp = Ap.copy()
Bp['season'] = Bp.season - 1
Mp = Ap.merge(Bp, on=['club', 'season', 'comp'], suffixes=('', '_n'))
mg = Mp[Mp.strength_measure == 'goals_scored']
chk('goals-scored tier persistence (unchanged)', float((mg.club_tier == mg.club_tier_n).mean()),
    0.5217, tol=0.002)

RWx = pd.read_csv(os.path.join(OUT, 'c02_complete_rows.csv'), encoding='utf-8-sig')
chk('observations with EVERY required club reference tiered',
    float(RWx.complete.sum() / RWx.rows.sum()), 0.9937, tol=0.0002)
chk('complete-row rate, classification objectives',
    float(RWx[RWx.objective.str.startswith('classification')].complete.sum()
          / RWx[RWx.objective.str.startswith('classification')].rows.sum()), 1.0, tol=0.0001)
chk('resource column count', int(CT.shape[1]), 12, tol=0)

P()
P('=' * 104)
npass = sum(1 for x in L if x.strip().startswith('[PASS]'))
if FAIL:
    P('C03 FAILED -- %d assertion(s) drifted: %s' % (len(FAIL), ', '.join(FAIL)))
else:
    P('C03 PASSED -- all %d documented figures reproduce.' % npass)
P('=' * 104)
with open(os.path.join(OUT, 'c03_verify.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
sys.exit(1 if FAIL else 0)
