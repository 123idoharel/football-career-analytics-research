# -*- coding: utf-8 -*-
"""INVESTIGATION M01 (brief section 3) - representation of transfers between competitive levels.

An assessment of the FINAL destination population as it stands. No balancing, sampling or exclusion
rule is proposed or applied anywhere in this script.

Produces:
  the source-tier x destination-tier matrix across tiers 1-8
  upward / downward / same-tier counts and shares
  the distribution by magnitude of the tier difference
  those distributions by position and by history setting
  representation across leagues, countries and seasons
  unique players as well as observations
  evidence grade by transfer category
  same-tier moves split into same-league and different-league
  concentration measures and the sparse cells

Writes investigation/out/m01_*.csv
READ-ONLY on every source.
"""
import os, sys, glob
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(STG, 'data'); OUT = os.path.join(STG, 'investigation', 'out')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research', 'professional_level',
                    'HANDOVER_SAGI', 'reference')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

# ---------------------------------------------------------------- the final population
cols = ['obs_id', 'pid', 'pos', 'season_s', 'season_d', 'club_s', 'club_d',
        'ctx_src_competition', 'ctx_src_tier', 'ctx_dst_competition', 'ctx_dst_tier',
        'ctx_dst_tier_best', 'ctx_tier_change', 'ctx_cross_calendar', 'ctx_within_season',
        'ctx_is_return', 'ctx_transfer_evidence', 'dst_minutes']
D = []
for f in sorted(glob.glob(os.path.join(DATA, 'destination_performance', '*.parquet'))):
    b = os.path.basename(f)[:-8]; pos, setting = b.split('_')
    import pyarrow.parquet as pq
    have = set(pq.ParquetFile(f).schema.names)
    t = pd.read_parquet(f, columns=[c for c in cols if c in have])
    t['pos'] = pos; t['setting'] = setting
    D.append(t)
D = pd.concat(D, ignore_index=True)
P("=== 1. the final destination-performance population ===")
rec('observations', len(D))
rec('distinct players', D.pid.nunique())
rec('observations with a source tier', int(D.ctx_src_tier.notna().sum()))
rec('observations with a destination tier', int(D.ctx_dst_tier.notna().sum()))
rec('observations with BOTH tiers', int((D.ctx_src_tier.notna() & D.ctx_dst_tier.notna()).sum()))

D['ts'] = pd.to_numeric(D.ctx_src_tier, errors='coerce')
D['td'] = pd.to_numeric(D.ctx_dst_tier, errors='coerce')
D['diff'] = D.td - D.ts                      # positive = a LOWER tier number is better, so + is DOWN
B = D[D.ts.notna() & D.td.notna()].copy()

# ---------------------------------------------------------------- 2. the tier x tier matrix
P("\n=== 2. the source-tier x destination-tier matrix, tiers 1-8 ===")
MX = pd.crosstab(B.ts.astype(int), B.td.astype(int))
MX = MX.reindex(index=range(1, 9), columns=range(1, 9), fill_value=0)
MX.index.name = 'source_tier'; MX.columns.name = 'destination_tier'
P(MX.to_string())
MX.to_csv(os.path.join(OUT, 'm01_tier_matrix.csv'), encoding='utf-8-sig')
PX = (100.0 * MX / len(B)).round(2)
P("\n  as a percentage of the %s observations carrying both tiers:" % F(len(B)))
P(PX.to_string())
PX.to_csv(os.path.join(OUT, 'm01_tier_matrix_pct.csv'), encoding='utf-8-sig')
MXP = B.groupby([B.ts.astype(int), B.td.astype(int)]).pid.nunique().unstack(fill_value=0)
MXP = MXP.reindex(index=range(1, 9), columns=range(1, 9), fill_value=0)
P("\n  unique players per cell:")
P(MXP.to_string())
MXP.to_csv(os.path.join(OUT, 'm01_tier_matrix_players.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 3. direction
P("\n=== 3. upward, downward and same-tier transfers ===")
def direction(x):
    return np.where(x < 0, 'upward', np.where(x > 0, 'downward', 'same_tier'))
B['direction'] = direction(B['diff'])
for k in ('upward', 'same_tier', 'downward'):
    s = B[B.direction == k]
    rec('%-10s observations' % k, len(s), '%5.2f%% | %s players'
        % (100.0 * len(s) / len(B), F(s.pid.nunique())))
rec('observations without a tier on one or both sides', int(len(D) - len(B)),
    'excluded from the direction tables, retained in the population')

# ---------------------------------------------------------------- 4. magnitude
P("\n=== 4. the distribution by magnitude of the tier difference ===")
MG = (B.groupby(B['diff'].astype(int))
        .agg(observations=('obs_id', 'size'), players=('pid', 'nunique')))
MG['share_pct'] = (100.0 * MG.observations / len(B)).round(2)
MG.index.name = 'tier_difference  (negative = upward)'
P(MG.to_string())
MG.to_csv(os.path.join(OUT, 'm01_tier_difference.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 5. by position and setting
P("\n=== 5. direction by position and by history setting ===")
for by in ('pos', 'setting'):
    T = pd.crosstab(B[by], B.direction)
    T = T.reindex(columns=['upward', 'same_tier', 'downward'], fill_value=0)
    T['total'] = T.sum(axis=1)
    for c in ('upward', 'same_tier', 'downward'):
        T[c + '_pct'] = (100.0 * T[c] / T.total).round(1)
    P("\n  by %s:" % by); P(T.to_string())
    T.to_csv(os.path.join(OUT, 'm01_direction_by_%s.csv' % by), encoding='utf-8-sig')
P("\n  position x setting x direction, observations:")
T3 = B.groupby(['pos', 'setting', 'direction']).agg(obs=('obs_id', 'size'),
                                                    plyr=('pid', 'nunique')).unstack(fill_value=0)
P(T3.to_string())
T3.to_csv(os.path.join(OUT, 'm01_direction_by_pos_setting.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 6. same tier: same vs other league
P("\n=== 6. same-tier transfers: the same league, or a different league at the same tier ===")
ST = B[B.direction == 'same_tier'].copy()
ST['same_league'] = ST.ctx_src_competition == ST.ctx_dst_competition
rec('same-tier observations', len(ST))
rec('  within the SAME league', int(ST.same_league.sum()),
    '%5.2f%% of same-tier | %s players'
    % (100.0 * ST.same_league.mean(), F(ST[ST.same_league].pid.nunique())))
rec('  between DIFFERENT leagues at the same tier', int((~ST.same_league).sum()),
    '%5.2f%% of same-tier | %s players'
    % (100.0 * (~ST.same_league).mean(), F(ST[~ST.same_league].pid.nunique())))
P("\n  the same-tier split by tier:")
TS = ST.groupby(ST.ts.astype(int)).agg(observations=('obs_id', 'size'),
                                       same_league=('same_league', 'sum'))
TS['different_league'] = TS.observations - TS.same_league
TS['same_league_pct'] = (100.0 * TS.same_league / TS.observations).round(1)
P(TS.to_string())
TS.to_csv(os.path.join(OUT, 'm01_same_tier_split.csv'), encoding='utf-8-sig')
P("\n  and across the whole population, not only same-tier moves:")
B['same_league_move'] = B.ctx_src_competition == B.ctx_dst_competition
rec('observations inside one league', int(B.same_league_move.sum()),
    '%5.2f%%' % (100.0 * B.same_league_move.mean()))
rec('observations between two different leagues', int((~B.same_league_move).sum()),
    '%5.2f%%' % (100.0 * (~B.same_league_move).mean()))

# ---------------------------------------------------------------- 7. leagues, countries, seasons
P("\n=== 7. representation across leagues, countries and seasons ===")
LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
ccol = next((c for c in ('country', 'nation', 'Country') if c in LG.columns), None)
ncol = next((c for c in ('competition', 'league', 'name', 'Competition') if c in LG.columns), None)
CMAP = dict(zip(LG[ncol], LG[ccol])) if ccol and ncol else {}
rec('leagues.csv rows', len(LG), 'country column: %s' % (ccol or 'NONE FOUND'))
D['country_s'] = D.ctx_src_competition.map(CMAP)
D['country_d'] = D.ctx_dst_competition.map(CMAP)
rec('distinct SOURCE competitions represented', int(D.ctx_src_competition.nunique()))
rec('distinct DESTINATION competitions represented', int(D.ctx_dst_competition.nunique()))
rec('distinct source countries', int(D.country_s.nunique()))
rec('distinct destination countries', int(D.country_d.nunique()))
rec('observations whose country could not be mapped',
    int(D.country_d.isna().sum() + D.country_s.isna().sum()))

def concentration(s, label):
    v = s.value_counts()
    tot = v.sum()
    P("\n  %s - %s distinct, top 10:" % (label, F(len(v))))
    for k, n in v.head(10).items():
        P("      %-40s %8s  %5.2f%%" % (str(k)[:40], F(n), 100.0 * n / tot))
    for k in (1, 3, 5, 10, 20):
        P("      share held by the top %-3d %s" % (k, '%6.2f%%' % (100.0 * v.head(k).sum() / tot)))
    hhi = float(((v / tot) ** 2).sum())
    P("      Herfindahl index %.4f  (1/%d = perfectly even would be %.4f)"
      % (hhi, len(v), 1.0 / len(v)))
    return v

VD = concentration(D.ctx_dst_competition, 'destination competitions')
VS = concentration(D.ctx_src_competition, 'source competitions')
if CMAP: concentration(D.country_d.dropna(), 'destination countries')
VD.rename('observations').to_csv(os.path.join(OUT, 'm01_destination_competitions.csv'),
                                 encoding='utf-8-sig')
VS.rename('observations').to_csv(os.path.join(OUT, 'm01_source_competitions.csv'),
                                 encoding='utf-8-sig')

P("\n  by destination season:")
SE = D.groupby('season_d').agg(observations=('obs_id', 'size'), players=('pid', 'nunique'))
SE['share_pct'] = (100.0 * SE.observations / len(D)).round(2)
P(SE.to_string())
SE.to_csv(os.path.join(OUT, 'm01_by_season.csv'), encoding='utf-8-sig')

P("\n  direction by destination season:")
SD = pd.crosstab(B.season_d, B.direction).reindex(
    columns=['upward', 'same_tier', 'downward'], fill_value=0)
SD['upward_pct'] = (100.0 * SD.upward / SD.sum(axis=1)).round(1)
P(SD.to_string())
SD.to_csv(os.path.join(OUT, 'm01_direction_by_season.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 8. evidence by category
P("\n=== 8. transfer evidence by category ===")
EV = pd.crosstab(B.direction, B.ctx_transfer_evidence)
EV = EV.reindex(columns=[c for c in ('verified', 'corroborated', 'inferred') if c in EV.columns],
                fill_value=0)
EV['total'] = EV.sum(axis=1)
for c in EV.columns[:-1]:
    EV[c + '_pct'] = (100.0 * EV[c] / EV.total).round(1)
P(EV.to_string())
EV.to_csv(os.path.join(OUT, 'm01_evidence_by_direction.csv'), encoding='utf-8-sig')
P("\n  evidence by magnitude of the tier difference:")
EM = pd.crosstab(B['diff'].astype(int), B.ctx_transfer_evidence)
EM = EM.reindex(columns=[c for c in ('verified', 'corroborated', 'inferred') if c in EM.columns],
                fill_value=0)
EM['total'] = EM.sum(axis=1)
EM['verified_pct'] = (100.0 * EM.get('verified', 0) / EM.total).round(1)
P(EM.to_string())
EM.to_csv(os.path.join(OUT, 'm01_evidence_by_magnitude.csv'), encoding='utf-8-sig')
P("\n  evidence for same-league against cross-league moves:")
EL = pd.crosstab(B.same_league_move, B.ctx_transfer_evidence)
P(EL.to_string())
P("\n  evidence for within-season against cross-season moves:")
P(pd.crosstab(D.ctx_within_season, D.ctx_transfer_evidence).to_string())

# ---------------------------------------------------------------- 9. the sparse transitions
P("\n=== 9. which competitive transitions are poorly represented ===")
flat = MX.stack().rename('observations').reset_index()
flat = flat.rename(columns={'source_tier': 'ts', 'destination_tier': 'td'})
flat['players'] = [int(MXP.loc[a, b]) for a, b in zip(flat.ts, flat.td)]
flat['direction'] = direction(flat.td - flat.ts)
flat['magnitude'] = flat.td - flat.ts
rec('tier-pair cells in the 8x8 grid', len(flat))
rec('  cells that are EMPTY', int((flat.observations == 0).sum()))
rec('  cells with fewer than 30 observations', int(((flat.observations > 0)
                                                    & (flat.observations < 30)).sum()))
rec('  cells with fewer than 100 observations', int(((flat.observations > 0)
                                                     & (flat.observations < 100)).sum()))
rec('  cells with at least 500 observations', int((flat.observations >= 500).sum()))
rec('  cells with at least 1,000 observations', int((flat.observations >= 1000).sum()))
P("\n  every non-empty cell holding fewer than 100 observations:")
sp = flat[(flat.observations > 0) & (flat.observations < 100)].sort_values('observations')
P(sp.to_string(index=False))
flat.sort_values('observations', ascending=False).to_csv(
    os.path.join(OUT, 'm01_tier_cells.csv'), index=False, encoding='utf-8-sig')

P("\n  the same question inside each position x setting cell - the smallest unit a model would see:")
rows = []
for (p, st), g in B.groupby(['pos', 'setting']):
    for k in ('upward', 'same_tier', 'downward'):
        s = g[g.direction == k]
        rows.append({'pos': p, 'setting': st, 'direction': k, 'observations': len(s),
                     'players': s.pid.nunique(),
                     'share_pct': round(100.0 * len(s) / max(len(g), 1), 1)})
R = pd.DataFrame(rows)
P(R.pivot_table(index=['pos', 'setting'], columns='direction',
                values='observations', fill_value=0).to_string())
R.to_csv(os.path.join(OUT, 'm01_direction_cells.csv'), index=False, encoding='utf-8-sig')
rec('position x setting x direction cells below 500 observations',
    int((R.observations < 500).sum()), 'out of %d' % len(R))
rec('  below 100 observations', int((R.observations < 100).sum()))

# ---------------------------------------------------------------- 10. the learning question
P("\n=== 10. is there enough to learn a performance change ACROSS environments? ===")
rec('observations that change tier at all', int((B['diff'] != 0).sum()),
    '%5.2f%% of the population carrying both tiers' % (100.0 * (B['diff'] != 0).mean()))
rec('  of those, with verified or corroborated evidence',
    int((B['diff'] != 0).sum() - int(((B['diff'] != 0)
                                      & (B.ctx_transfer_evidence == 'inferred')).sum())))
rec('players observed moving in BOTH directions at some point',
    int((B.groupby('pid').direction.nunique() > 1).sum()))
rec('players with more than one observation', int((B.groupby('pid').size() > 1).sum()))
rec('  their observations', int(B.groupby('pid').size().pipe(lambda s: s[s > 1]).sum()))
P("\n  observations per player:")
P(B.groupby('pid').size().value_counts().sort_index().rename('players').to_string())

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'm01_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote m01_checks.csv and the supporting tables")
