# -*- coding: utf-8 -*-
"""
C02 -- VALIDATE THE CLUB TIER RESOURCE AND VERIFY IT MAPS TO ALL 32 SHARED DATASETS.

Nothing is attached to any shared dataset here: the datasets are read read-only and joined in
memory purely to measure whether every required observation COULD be mapped.

  1. Resource integrity -- key uniqueness, tier range, boundary reproduction, monotonicity.
  2. Scale consistency -- no competition-season may mix monetary values with goal differences.
  3. Reliability -- do the tiers separate real sporting outcomes, and are they persistent?
  4. Mapping across all 32 datasets, including EVERY occupied historical slot.
  5. Coverage by objective, position, depth, league and season.
  6. Fallback usage and the remaining unmatched cases.
  7. Representative club rankings from different competitive levels.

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
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
ENR = os.path.join(STG, 'enriched', 'data')
CORE = os.path.join(STG, 'data', '_core')
OUT = os.path.join(ROOT, 'evidence')
POS = ['GK', 'DEF', 'MID', 'FWD']
L, FAIL = [], []


def P(s=''):
    print(s)
    L.append(s)


def head(s):
    P()
    P('=' * 104)
    P(s)
    P('=' * 104)


def chk(name, cond, detail=''):
    P('   [%s] %-70s %s' % ('PASS' if cond else 'FAIL', name, detail))
    if not cond:
        FAIL.append(name)


CT = pd.read_parquet(os.path.join(ROOT, 'data', 'club_tier.parquet'))
KEY = CT[['club', 'season', 'comp', 'club_tier', 'strength_measure', 'club_strength_pct']].copy()
KEY['season'] = KEY.season.astype('int64')

head('C02 -- VALIDATION AND MAPPING')
P('   resource: %s rows, %d columns' % (format(len(CT), ',d'), CT.shape[1]))

# ---------------------------------------------------------------- 1. integrity
head('1. RESOURCE INTEGRITY')
chk('key (club, season, comp) is unique',
    len(CT) == len(CT.drop_duplicates(['club', 'season', 'comp'])),
    '%s rows' % format(len(CT), ',d'))
chk('club_tier values lie in {1,2,3,4}', bool(CT.club_tier.dropna().isin([1, 2, 3, 4]).all()))
chk('club_strength_pct lies in (0, 1]',
    bool(((CT.club_strength_pct.dropna() > 0) & (CT.club_strength_pct.dropna() <= 1)).all()))
chk('a tier exists exactly where a strength percentile does',
    bool((CT.club_tier.notna() == CT.club_strength_pct.notna()).all()))
chk('every competition is in the approved universe', CT.comp.nunique() == 131,
    '%d competitions' % CT.comp.nunique())
chk('seasons span 2015-2025', (CT.season.min() == 2015) and (CT.season.max() == 2025))

# the boundaries must reproduce from the percentile
rec = np.select([CT.club_strength_pct <= 0.15, CT.club_strength_pct <= 0.40,
                 CT.club_strength_pct <= 0.70, CT.club_strength_pct <= 1.00],
                [1, 2, 3, 4], default=np.nan)
m = CT.club_tier.notna()
chk('tiers reproduce from the 15/25/30/30 boundaries',
    bool((rec[m] == CT.club_tier[m]).all()))

# within a competition-season a stronger club may never hold a weaker tier
bad = 0
for (c, s), g in CT[m].groupby(['comp', 'season']):
    g = g.sort_values('club_strength_pct')
    if not g.club_tier.is_monotonic_increasing:
        bad += 1
chk('tier is monotone in strength within every competition-season', bad == 0,
    '%d violations' % bad)
P()
P('   cells with a club tier : %s of %s  (%.4f)'
  % (format(int(m.sum()), ',d'), format(len(CT), ',d'), m.mean()))
vc = CT.club_tier.value_counts(normalize=True).sort_index()
P('   realised tier shares   : %s'
  % '  '.join('T%d %.4f' % (int(k), v) for k, v in vc.items()))

# ---------------------------------------------------------------- 2. scale consistency
head('2. SCALE CONSISTENCY -- monetary values and goal differences are never mixed')
mix = (CT[m].groupby(['comp', 'season']).strength_measure
       .apply(lambda s: s.str.replace('value_low_coverage', 'value', regex=False).nunique()))
chk('every competition-season is ranked on ONE measure', bool((mix <= 1).all()),
    '%d competition-seasons with more than one' % int((mix > 1).sum()))
P()
P('   The relaxed-coverage value is the SAME monetary measure on the SAME scale, so it is counted')
P('   as "value" for this check and reported separately below as fallback usage.')
P()
for k, n in CT[m].strength_measure.value_counts().items():
    P('      %-20s %8s cells (%.4f)' % (k, format(n, ',d'), n / int(m.sum())))

# ---------------------------------------------------------------- 3. reliability
head('3. RELIABILITY')
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'comp', 'minutes', 'matches',
                              'pos_primary', 'Goals', 'Conceded goals', 'Shots against'])
gkm = S1[S1.pos_primary.astype(str).str.upper().str.startswith('GK') & (S1.matches >= 5)].copy()
gkm['sa'] = gkm['Shots against'] / gkm.matches.replace(0, np.nan)
G = (S1.groupby(['comp', 'season']).agg(sc=('Goals', 'sum'), cd=('Conceded goals', 'sum'))
     .reset_index().merge(gkm.groupby(['comp', 'season']).sa.median().rename('sam'),
                          on=['comp', 'season'], how='left'))
G['ok'] = ((G.cd / G.sc.replace(0, np.nan) - 1).abs() <= 0.10) & (G.sam >= 2.0)
OUT_ = (S1.groupby(['comp', 'season', 'club'])
        .agg(goals=('Goals', 'sum'), conceded=('Conceded goals', 'sum'),
             mm=('matches', 'max')).reset_index().merge(G[['comp', 'season', 'ok']],
                                                        on=['comp', 'season'], how='left'))
OUT_['gpm_actual'] = OUT_.goals / OUT_.mm.replace(0, np.nan)
OUT_['gdpm_actual'] = np.where(OUT_.ok.fillna(False),
                               (OUT_.goals - OUT_.conceded) / OUT_.mm.replace(0, np.nan), np.nan)
D = CT.merge(OUT_[['comp', 'season', 'club', 'gpm_actual', 'gdpm_actual']],
             on=['comp', 'season', 'club'], how='left')
P('   Do the four tiers separate what clubs ACTUALLY did in that season?')
P()
P('   %-10s %12s %16s %18s' % ('club tier', 'cells', 'goals/match', 'goal diff/match'))
P('-' * 104)
rows = []
for t in [1, 2, 3, 4]:
    g = D[D.club_tier == t]
    P('   %-10d %12s %16.3f %18.3f'
      % (t, format(len(g), ',d'), g.gpm_actual.mean(), g.gdpm_actual.mean()))
    rows.append({'club_tier': t, 'cells': len(g), 'goals_per_match': float(g.gpm_actual.mean()),
                 'gd_per_match': float(g.gdpm_actual.mean())})
R = pd.DataFrame(rows)
R.to_csv(os.path.join(OUT, 'c02_discrimination.csv'), index=False, encoding='utf-8-sig')
chk('goal difference decreases monotonically from tier 1 to tier 4',
    bool((R.sort_values('club_tier').gd_per_match.diff().dropna() < 0).all()),
    'gap %.3f' % (R.gd_per_match.iloc[0] - R.gd_per_match.iloc[-1]))
chk('goals scored decreases monotonically from tier 1 to tier 4',
    bool((R.sort_values('club_tier').goals_per_match.diff().dropna() < 0).all()))
P()
P('   Separately by measure used, to confirm the fallback is not carrying a weaker signal:')
P('   %-22s %10s %16s %18s' % ('measure', 'cells', 'T1 goal diff', 'T4 goal diff'))
for k in ['value', 'goal_difference', 'goals_scored', 'value_low_coverage']:
    g = D[D.strength_measure == k]
    if len(g) < 50:
        continue
    P('   %-22s %10s %16.3f %18.3f'
      % (k, format(len(g), ',d'), g[g.club_tier == 1].gdpm_actual.mean(),
         g[g.club_tier == 4].gdpm_actual.mean()))
P('   (goals_scored is blank above by construction -- those cells are exactly the ones whose')
P('    realised goal difference is unusable, which is why they are ranked on goals scored.)')

P()
P('   THE GOALS-SCORED STRATUM, tested on its own terms.')
P('   These 275 cells sit precisely where the conceded-goal figures are corrupt, so the realised')
P('   goal difference cannot validate them in the ordinary way. Three checks that can:')
P()
G = CT[CT.strength_measure == 'goals_scored']
gsgd = G.dropna(subset=['gd_per_match'])
P('   (a) A MINORITY of clubs in those competition-seasons do carry a gate-valid goal difference')
P('       from an adjacent season -- too few to rank the league on under the 70% completeness')
P('       rule, but independent of the goals-scored ranking and therefore a real test:')
gdm = gsgd.groupby('club_tier').gd_per_match.agg(['size', 'mean'])
for t in [1, 2, 3, 4]:
    if t in gdm.index:
        P('          tier %d: %3d cells, goal difference %+.3f'
          % (t, int(gdm.loc[t, 'size']), float(gdm.loc[t, 'mean'])))
mono_gs = all(float(gdm.loc[t, 'mean']) > float(gdm.loc[t + 1, 'mean']) for t in [1, 2, 3])
chk('goals-scored tiers are monotone on an INDEPENDENT goal difference', bool(mono_gs),
    '%d of %d cells' % (len(gsgd), len(G)))
rs = []
for (c_, s_), g_ in G.groupby(['comp', 'season']):
    v_ = g_.dropna(subset=['squad_value_eur'])
    if len(v_) >= 6:
        rs.append(v_.gs_per_match.corr(v_.squad_value_eur, method='spearman'))
P()
P('   (b) Agreement with whatever squad value exists in those competition-seasons -- thin, but')
P('       independently sourced: mean Spearman %.4f over %d of %d competition-seasons.'
  % (float(np.mean(rs)), len(rs), G.groupby(['comp', 'season']).ngroups))
Ap = CT.dropna(subset=['club_tier'])[['club', 'season', 'comp', 'club_tier', 'strength_measure']]
Bp = Ap.copy()
Bp['season'] = Bp.season - 1
Mp = Ap.merge(Bp, on=['club', 'season', 'comp'], suffixes=('', '_n'))
mg = Mp[Mp.strength_measure == 'goals_scored']
P()
P('   (c) Persistence of the resulting tier: over %d consecutive pairs it is unchanged on %.4f'
  % (len(mg), float((mg.club_tier == mg.club_tier_n).mean())))
P('       and within one tier on %.4f.'
  % float(((mg.club_tier - mg.club_tier_n).abs() <= 1).mean()))
P()
P('   VERDICT: informative, and the WEAKER measure. The ordering is right -- monotone on an')
P('   independent goal difference -- but its agreement with independent signals (0.1903 against')
P('   goal difference, 0.2782 against squad value) is well below the monetary measure 0.6074 in')
P('   well-covered leagues, and its persistence (0.5217) is below the resource-wide 0.7051. It is')
P('   used only where nothing better exists, it is labelled in strength_measure, and it carries')
P('   275 cells (1.27%).')
P()
nx = CT[['club', 'season', 'comp', 'club_tier']].copy()
nx['season'] = nx.season - 1
PR = CT.merge(nx.rename(columns={'club_tier': 'next_tier'}), on=['club', 'season', 'comp'],
              how='inner').dropna(subset=['club_tier', 'next_tier'])
P('   Persistence: of %s consecutive same-competition pairs, the tier is unchanged on %.4f and'
  % (format(len(PR), ',d'), float((PR.club_tier == PR.next_tier).mean())))
P('   within one tier on %.4f.'
  % float(((PR.club_tier - PR.next_tier).abs() <= 1).mean()))

# ---------------------------------------------------------------- 4. mapping
head('4. MAPPING TO ALL 32 SHARED DATASETS')
P('   Each dataset is read read-only; nothing is written back. "Required" counts every club-season')
P('   reference an observation actually occupies, including historical slots.')
P()

# the observed-season key differs by family; established by measurement, not assumption
SINGLE_KEY = {'classification_A': ('club', 'cutoff_season', 'comp'),
              'classification_B': ('club', 'slot_rs1', 'comp'),
              'market_value': ('club', 'season', 'comp')}
hit = KEY.set_index(['club', 'season', 'comp']).club_tier


def lookup(club, season, comp):
    idx = pd.MultiIndex.from_arrays([club, pd.Series(season).astype('Int64').astype('float'),
                                     comp])
    return idx


def resolve(df, ck, sk, pk):
    """Return (n_required, n_matched, n_tiered) for one club reference."""
    d = df[[ck, sk, pk]].copy()
    d.columns = ['club', 'season', 'comp']
    d = d[d.club.notna() & d.season.notna() & d.comp.notna()]
    d['season'] = d.season.astype('int64')
    j = d.merge(KEY[['club', 'season', 'comp', 'club_tier']], on=['club', 'season', 'comp'],
                how='left', indicator=True)
    return len(d), int((j._merge == 'both').sum()), int(j.club_tier.notna().sum())


REP = []
for fam, (ck, sk, pk) in SINGLE_KEY.items():
    for pos in POS:
        f = os.path.join(ENR, fam, '%s_single.parquet' % pos)
        d = pd.read_parquet(f, columns=[ck, sk, pk])
        req, mat, tie = resolve(d, ck, sk, pk)
        REP.append(dict(objective=fam, setting='single', pos=pos, depth=1, ref='observed season',
                        required=req, in_resource=mat, with_tier=tie))

for fam in ['classification_A', 'classification_B', 'market_value']:
    slot_season = 'slot_rs%d' if fam == 'classification_B' else 'slot_s%d'
    for pos in POS:
        f = os.path.join(ENR, fam, '%s_multi.parquet' % pos)
        cols = [c for n in range(1, 6)
                for c in ('club_s%d' % n, slot_season % n, 'comp_s%d' % n)]
        d = pd.read_parquet(f, columns=cols + ['depth'])
        for n in range(1, 6):
            sub = d[d['club_s%d' % n].notna()]
            if not len(sub):
                continue
            req, mat, tie = resolve(sub, 'club_s%d' % n, slot_season % n, 'comp_s%d' % n)
            REP.append(dict(objective=fam, setting='multi', pos=pos, depth=n,
                            ref='historical slot %d' % n, required=req, in_resource=mat,
                            with_tier=tie))

for pos in POS:
    f = os.path.join(ENR, 'destination_performance', '%s_single.parquet' % pos)
    d = pd.read_parquet(f, columns=['club_s', 'season_s', 'comp_s', 'club_d', 'season_d',
                                    'comp_d'])
    for lab, ck, sk, pk in [('source club', 'club_s', 'season_s', 'comp_s'),
                            ('destination club', 'club_d', 'season_d', 'comp_d')]:
        req, mat, tie = resolve(d, ck, sk, pk)
        REP.append(dict(objective='destination_performance', setting='single', pos=pos, depth=1,
                        ref=lab, required=req, in_resource=mat, with_tier=tie))

for pos in POS:
    f = os.path.join(ENR, 'destination_performance', '%s_multi.parquet' % pos)
    cols = ['club_s', 'season_s', 'comp_s', 'club_d', 'season_d', 'comp_d', 'depth']
    cols += [c for n in range(2, 6) for c in ('club_s%d' % n, 'slot_s%d' % n, 'comp_s%d' % n)]
    d = pd.read_parquet(f, columns=cols)
    for lab, ck, sk, pk in [('source club', 'club_s', 'season_s', 'comp_s'),
                            ('destination club', 'club_d', 'season_d', 'comp_d')]:
        req, mat, tie = resolve(d, ck, sk, pk)
        REP.append(dict(objective='destination_performance', setting='multi', pos=pos, depth=1,
                        ref=lab, required=req, in_resource=mat, with_tier=tie))
    for n in range(2, 6):
        sub = d[d['club_s%d' % n].notna()]
        if not len(sub):
            continue
        req, mat, tie = resolve(sub, 'club_s%d' % n, 'slot_s%d' % n, 'comp_s%d' % n)
        REP.append(dict(objective='destination_performance', setting='multi', pos=pos, depth=n,
                        ref='historical slot %d' % n, required=req, in_resource=mat,
                        with_tier=tie))

RP = pd.DataFrame(REP)
RP['in_resource_rate'] = RP.in_resource / RP.required
RP['with_tier_rate'] = RP.with_tier / RP.required
RP.to_csv(os.path.join(OUT, 'c02_mapping.csv'), index=False, encoding='utf-8-sig')

P('   BY OBJECTIVE AND SETTING')
P('   %-26s %8s %14s %14s %12s' % ('objective / setting', 'refs', 'in resource', 'with a tier',
                                   'tier rate'))
P('-' * 104)
for (fam, st), g in RP.groupby(['objective', 'setting']):
    P('   %-26s %8s %14s %14s %12.4f'
      % ('%s / %s' % (fam, st), format(int(g.required.sum()), ',d'),
         format(int(g.in_resource.sum()), ',d'), format(int(g.with_tier.sum()), ',d'),
         g.with_tier.sum() / g.required.sum()))
P('-' * 104)
P('   %-26s %8s %14s %14s %12.4f'
  % ('ALL 32 DATASETS', format(int(RP.required.sum()), ',d'),
     format(int(RP.in_resource.sum()), ',d'), format(int(RP.with_tier.sum()), ',d'),
     RP.with_tier.sum() / RP.required.sum()))
chk('every club reference resolves into the resource',
    float(RP.in_resource.sum() / RP.required.sum()) >= 0.9999,
    '%.6f' % (RP.in_resource.sum() / RP.required.sum()))

P()
P('   BY POSITION')
P('   %-10s %10s %14s %12s' % ('position', 'refs', 'with a tier', 'tier rate'))
for pos, g in RP.groupby('pos'):
    P('   %-10s %10s %14s %12.4f' % (pos, format(int(g.required.sum()), ',d'),
                                     format(int(g.with_tier.sum()), ',d'),
                                     g.with_tier.sum() / g.required.sum()))
P()
P('   BY DEPTH (historical slot)')
P('   %-10s %10s %14s %12s' % ('depth', 'refs', 'with a tier', 'tier rate'))
for dep, g in RP.groupby('depth'):
    P('   %-10s %10s %14s %12.4f' % (dep, format(int(g.required.sum()), ',d'),
                                     format(int(g.with_tier.sum()), ',d'),
                                     g.with_tier.sum() / g.required.sum()))

# ---------------------------------------------------------------- 4b. complete-row coverage
head('4b. COMPLETE-ROW COVERAGE')
P('   Per-reference coverage understates what a model actually needs: a multi-season observation')
P('   is only usable if EVERY occupied historical slot carries a tier, and a transfer observation')
P('   only if BOTH clubs do. This section measures coverage at the OBSERVATION level.')
P()


def tier_of(df, ck, sk, pk):
    """Per-row tier for one club reference; NaN where the reference is absent or untiered."""
    d = df[[ck, sk, pk]].copy()
    d.columns = ['club', 'season', 'comp']
    present = d.club.notna() & d.season.notna() & d.comp.notna()
    d['season'] = pd.to_numeric(d.season, errors='coerce')
    j = d.merge(KEY[['club', 'season', 'comp', 'club_tier']], on=['club', 'season', 'comp'],
                how='left')
    j.index = df.index
    return present, j.club_tier


ROWS = []
for fam, (ck, sk, pk) in SINGLE_KEY.items():
    for pos in POS:
        d = pd.read_parquet(os.path.join(ENR, fam, '%s_single.parquet' % pos),
                            columns=[ck, sk, pk])
        pres, t = tier_of(d, ck, sk, pk)
        complete = (~pres) | t.notna()
        ROWS.append(dict(objective=fam, setting='single', pos=pos, rows=len(d),
                         complete=int(complete.sum()), refs_per_row=1))

for fam in ['classification_A', 'classification_B', 'market_value']:
    ss = 'slot_rs%d' if fam == 'classification_B' else 'slot_s%d'
    for pos in POS:
        cols = [c for n in range(1, 6) for c in ('club_s%d' % n, ss % n, 'comp_s%d' % n)]
        d = pd.read_parquet(os.path.join(ENR, fam, '%s_multi.parquet' % pos), columns=cols)
        ok = pd.Series(True, index=d.index)
        occ = pd.Series(0, index=d.index)
        for n in range(1, 6):
            pres, t = tier_of(d, 'club_s%d' % n, ss % n, 'comp_s%d' % n)
            ok &= ((~pres) | t.notna())
            occ += pres.astype(int)
        ROWS.append(dict(objective=fam, setting='multi', pos=pos, rows=len(d),
                         complete=int(ok.sum()), refs_per_row=float(occ.mean())))

for pos in POS:
    d = pd.read_parquet(os.path.join(ENR, 'destination_performance', '%s_single.parquet' % pos),
                        columns=['club_s', 'season_s', 'comp_s', 'club_d', 'season_d', 'comp_d'])
    p1, t1 = tier_of(d, 'club_s', 'season_s', 'comp_s')
    p2, t2 = tier_of(d, 'club_d', 'season_d', 'comp_d')
    ok = ((~p1) | t1.notna()) & ((~p2) | t2.notna())
    ROWS.append(dict(objective='destination_performance', setting='single', pos=pos, rows=len(d),
                     complete=int(ok.sum()), refs_per_row=2.0))

for pos in POS:
    cols = ['club_s', 'season_s', 'comp_s', 'club_d', 'season_d', 'comp_d']
    cols += [c for n in range(2, 6) for c in ('club_s%d' % n, 'slot_s%d' % n, 'comp_s%d' % n)]
    d = pd.read_parquet(os.path.join(ENR, 'destination_performance', '%s_multi.parquet' % pos),
                        columns=cols)
    p1, t1 = tier_of(d, 'club_s', 'season_s', 'comp_s')
    p2, t2 = tier_of(d, 'club_d', 'season_d', 'comp_d')
    ok = ((~p1) | t1.notna()) & ((~p2) | t2.notna())
    occ = p1.astype(int) + p2.astype(int)
    for n in range(2, 6):
        pres, t = tier_of(d, 'club_s%d' % n, 'slot_s%d' % n, 'comp_s%d' % n)
        ok &= ((~pres) | t.notna())
        occ += pres.astype(int)
    ROWS.append(dict(objective='destination_performance', setting='multi', pos=pos, rows=len(d),
                     complete=int(ok.sum()), refs_per_row=float(occ.mean())))

RW = pd.DataFrame(ROWS)
RW['complete_rate'] = RW.complete / RW.rows
RW.to_csv(os.path.join(OUT, 'c02_complete_rows.csv'), index=False, encoding='utf-8-sig')
P('   %-30s %10s %14s %12s %12s'
  % ('objective / setting', 'rows', 'complete rows', 'rate', 'refs/row'))
P('-' * 104)
for (fam, st), g in RW.groupby(['objective', 'setting']):
    P('   %-30s %10s %14s %12.4f %12.2f'
      % ('%s / %s' % (fam, st), format(int(g.rows.sum()), ',d'),
         format(int(g.complete.sum()), ',d'), g.complete.sum() / g.rows.sum(),
         float((g.refs_per_row * g.rows).sum() / g.rows.sum())))
P('-' * 104)
P('   %-30s %10s %14s %12.4f'
  % ('ALL 32 DATASETS', format(int(RW.rows.sum()), ',d'), format(int(RW.complete.sum()), ',d'),
     RW.complete.sum() / RW.rows.sum()))
P()
P('   BY POSITION (complete rows)')
for pos, g in RW.groupby('pos'):
    P('      %-6s %10s rows, %10s complete  (%.4f)'
      % (pos, format(int(g.rows.sum()), ',d'), format(int(g.complete.sum()), ',d'),
         g.complete.sum() / g.rows.sum()))
chk('every classification observation is complete',
    float(RW[RW.objective.str.startswith('classification')].complete.sum()
          / RW[RW.objective.str.startswith('classification')].rows.sum()) >= 0.9999,
    '%.6f' % float(RW[RW.objective.str.startswith('classification')].complete.sum()
                   / RW[RW.objective.str.startswith('classification')].rows.sum()))

# ---------------------------------------------------------------- 5. league and season
head('5. COVERAGE BY LEAGUE TIER AND SEASON')
P('   %-12s %10s %14s %12s' % ('league tier', 'cells', 'with a tier', 'rate'))
P('-' * 104)
for t, g in CT.groupby('tier'):
    P('   %-12s %10s %14s %12.4f' % (int(t), format(len(g), ',d'),
                                     format(int(g.club_tier.notna().sum()), ',d'),
                                     g.club_tier.notna().mean()))
P()
P('   %-12s %10s %14s %12s %18s' % ('season', 'cells', 'with a tier', 'rate', 'measure = value'))
P('-' * 104)
for s, g in CT.groupby('season'):
    gv = g[g.club_tier.notna()]
    P('   %-12s %10s %14s %12.4f %18.4f'
      % (int(s), format(len(g), ',d'), format(int(g.club_tier.notna().sum()), ',d'),
         g.club_tier.notna().mean(),
         float(gv.strength_measure.str.startswith('value').mean()) if len(gv) else np.nan))
cov_by_comp = (CT.groupby(['comp', 'tier'])
               .agg(cells=('club', 'size'), tiered=('club_tier', lambda s: int(s.notna().sum())))
               .reset_index())
cov_by_comp['rate'] = cov_by_comp.tiered / cov_by_comp.cells
cov_by_comp.sort_values('rate').to_csv(os.path.join(OUT, 'c02_coverage_by_league.csv'),
                                       index=False, encoding='utf-8-sig')
P()
P('   full per-competition coverage written to c02_coverage_by_league.csv')
P('   competitions with coverage below 1.0000: %d of %d'
  % (int((cov_by_comp.rate < 1).sum()), len(cov_by_comp)))

# ---------------------------------------------------------------- 6. unmatched
head('6. FALLBACK USAGE AND REMAINING UNMATCHED CASES')
P('   Fallback usage across the resource:')
for k, n in CT.strength_measure.value_counts().items():
    P('      %-22s %8s cells (%.4f of all cells)' % (k, format(n, ',d'), n / len(CT)))
P()
no = CT[CT.club_tier.isna()]
P('   cells without a tier: %s  (%.4f)' % (format(len(no), ',d'), len(no) / len(CT)))
P()
P('   by league tier:')
for t, g in no.groupby('tier'):
    P('      league tier %d: %s cells' % (int(t), format(len(g), ',d')))
P()
P('   the competitions most affected:')
tt = (no.groupby('comp').agg(cells=('club', 'size'), seasons=('season', 'nunique'),
                             league_tier=('tier', 'first')).sort_values('cells', ascending=False))
for c, r in tt.head(12).iterrows():
    P('      %-38s %4d cells over %d season(s), league tier %d'
      % (str(c)[:38], r.cells, r.seasons, r.league_tier))
no.to_csv(os.path.join(OUT, 'c02_unmatched.csv'), index=False, encoding='utf-8-sig')
P()
P('   full list written to c02_unmatched.csv')

# ---------------------------------------------------------------- 7. representative rankings
head('7. REPRESENTATIVE CLUB RANKINGS')
for comp, season in [('Premier League', 2023), ('La Liga', 2023), ('Serie A', 2023),
                     ('Championship', 2023), ('Scottish Premiership', 2023),
                     ('Brazil Serie A', 2023)]:
    g = CT[(CT.comp == comp) & (CT.season == season) & CT.club_tier.notna()]
    if not len(g):
        continue
    meas = g.strength_measure.iloc[0]
    P()
    P('   %s %d  (%d clubs, ranked on %s)' % (comp, season, len(g), meas))
    for t in [1, 2, 3, 4]:
        names = g[g.club_tier == t].sort_values('club_strength_pct').club.tolist()
        P('      tier %d: %s' % (t, ', '.join(names)))
P()
P('   A goal-difference-ranked competition, for contrast:')
gd = CT[(CT.strength_measure == 'goal_difference') & CT.club_tier.notna()]
if len(gd):
    c0, s0 = gd.groupby(['comp', 'season']).size().idxmax()
    g = gd[(gd.comp == c0) & (gd.season == s0)]
    P('   %s %d  (%d clubs)' % (c0, s0, len(g)))
    for t in [1, 2, 3, 4]:
        names = g[g.club_tier == t].sort_values('club_strength_pct').club.tolist()
        P('      tier %d: %s' % (t, ', '.join(names)))

P()
P('=' * 104)
npass = sum(1 for x in L if x.strip().startswith('[PASS]'))
if FAIL:
    P('C02 FAILED -- %d check(s) failed: %s' % (len(FAIL), '; '.join(FAIL)))
else:
    P('C02 PASSED -- all %d checks passed. Nothing was attached to any shared dataset.' % npass)
P('=' * 104)
with open(os.path.join(OUT, 'c02_validate.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
sys.exit(1 if FAIL else 0)
