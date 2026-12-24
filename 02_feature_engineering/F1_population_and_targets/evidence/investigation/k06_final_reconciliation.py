# -*- coding: utf-8 -*-
"""INVESTIGATION K06 (brief section 9) - the final population reconciliation, read off the datasets.

The brief requires that every reported population and positional table refer to the correct
construction stage and match the SAVED datasets, and gives an example of where that failed: the D1
positional redistribution table described 96,555 observations, an intermediate count, rather than the
admitted population. Every figure here is therefore read from the saved parquet files or from the
arrival frame at an explicitly named stage, and intermediate counts are labelled as such.

Produces:
  the sequential reconciliation from the starting universe to the final datasets
  final observations, players, positional and history-setting distributions
  final transfer-type distributions
  final target availability
  final economic coverage
  the inventory of all 32 datasets
  the D1 positional redistribution, restated on the final admitted population

Writes investigation/out/k06_*.csv
READ-ONLY on every source.
"""
import os, sys, json, glob, hashlib
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); DATA = os.path.join(STG, 'data')
MAN  = os.path.join(STG, 'manifests'); LOGS = os.path.join(STG, 'logs')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-68s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

L7 = json.load(open(os.path.join(LOGS, 's07_destination.json'), encoding='utf-8'))
G = {c['check']: c['observed'] for c in L7['checks']}
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
AD = A[A.in_primary_dataset].copy()

# ---------------------------------------------------------------- 1. sequential reconciliation
P("\n=== 1. sequential reconciliation, each step applied to the survivors of the previous ===")
STEPS = []
def step(label, n, note=''):
    prev = STEPS[-1][1] if STEPS else None
    STEPS.append((label, int(n), note))
    P("  %-62s %10s  %s%s" % (label, F(n),
                              '' if prev is None else '%+d' % (n - prev),
                              ('   ' + note) if note else ''))
step('club-seasons across every competition (s06)', G['club_seasons_all_competitions'])
step('senior club-seasons, youth competitions removed', G['club_seasons_senior_universe'])
step('all distinct consecutive club transitions', G['STARTING_POPULATION_all_distinct_club_transitions'],
     'the starting population')
step('reaching 900 destination minutes in the APPROVED scope (D4)',
     G['after_the_900_minute_destination_condition_IN_SCOPE'])
step('both sides holding football in an approved competition',
     G['both_competitions_in_the_common_scope'])
# the remaining conditions, applied sequentially rather than reported as independent losses
m = A.in_scope_true_s & A.in_scope_true_d & (A.minutes_scope_d >= 900)
cur = A.copy()
for lab, cond, note in (
        ('within one season of each other (the primary stratum)', cur.stratum == 'primary', ''),
        ('meeting D2 Rule 1 - arrival evidence where the spells are concurrent', cur.rule1_ok, ''),
        ('whose source season is an eligible player-season (>=450 min)', cur.src_season_eligible, ''),
        ('with >=450 approved minutes BEFORE the cutoff (D3)', cur.src_exposure_ok, ''),
        ('whose positional group resolves from pre-transfer information (D1)', cur.pos.notna(), ''),
        ('excluding internal first-team / reserve-team movements (U1)', ~cur.internal_club_move, ''),
        ('excluding internal movements between two NAMED sides of one club (U6)',
         ~cur.internal_club_alias_move, ''),
        ('excluding contradicted or unsupported reconstructions (U7)',
         ~cur.ord_unsupported_or_contradicted, '')):
    cur = cur[cond.reindex(cur.index).fillna(False)]
    step('  ' + lab, len(cur), note)
assert len(cur) == len(AD), (len(cur), len(AD))
step('admitted arrivals, before the target-measurability rule', len(AD),
     'matches in_primary_dataset')
# U9 lives in s10, because target measurability is only known once the targets are attached
_fin = 0
for _f in sorted(glob.glob(os.path.join(DATA, 'destination_performance', '*.parquet'))):
    _fin += len(pd.read_parquet(_f, columns=['pid']))
step('  excluding observations with no measurable target at all (U9)', _fin, '')
step('FINAL destination-performance observations in the saved datasets', _fin,
     'the authoritative count')
pd.DataFrame(STEPS, columns=['step', 'observations', 'note']).to_csv(
    os.path.join(OUT, 'k06_sequential_reconciliation.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 2. the saved datasets
P("\n=== 2. the inventory of all 32 datasets, read from disk ===")
M = pd.read_csv(os.path.join(MAN, 'datasets.csv'), encoding='utf-8-sig')
rows = []
for f in sorted(glob.glob(os.path.join(DATA, '*', '*.parquet'))):
    fam = os.path.basename(os.path.dirname(f))
    if fam.startswith('_'): continue
    pos, setting = os.path.splitext(os.path.basename(f))[0].split('_')
    d = pd.read_parquet(f, columns=['pid'])
    rows.append({'family': fam, 'position': pos, 'setting': setting, 'rows': len(d),
                 'players': d.pid.nunique(), 'bytes': os.path.getsize(f),
                 'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]})
INV = pd.DataFrame(rows)
rec('datasets on disk', len(INV), 'expected 32')
rec('total rows across the 32 datasets', int(INV.rows.sum()))
P(INV.pivot_table(index=['family'], columns=['position', 'setting'], values='rows',
                  aggfunc='sum', fill_value=0).to_string())
INV.to_csv(os.path.join(OUT, 'k06_dataset_inventory.csv'), index=False, encoding='utf-8-sig')
chk = M.merge(INV, on=['family' if 'family' in M.columns else 'objective', 'position', 'setting'],
              how='outer', suffixes=('_manifest', '_disk')) \
    if 'family' in M.columns else \
    M.rename(columns={'objective': 'family'}).merge(INV, on=['family', 'position', 'setting'],
                                                    how='outer', suffixes=('_manifest', '_disk'))
bad = chk[chk.rows_manifest != chk.rows_disk]
rec('datasets whose manifest row count disagrees with the file', len(bad), 'must be 0')

# ---------------------------------------------------------------- 3. final distributions
P("\n=== 3. final distributions, read from the saved destination datasets ===")
DP = []
for f in sorted(glob.glob(os.path.join(DATA, 'destination_performance', '*.parquet'))):
    pos, setting = os.path.splitext(os.path.basename(f))[0].split('_')
    cols = list(pd.read_parquet(f, columns=None).columns)
    want = [c for c in ['pid', 'obs_id', 'season_s', 'season_d', 'gap', 'same_period',
                        'cross_calendar', 'transfer_evidence', 'is_return', 'stratum',
                        'ctx_mv_pre_transfer_eur', 'dst_minutes', 'depth',
                        'src_order_inferred', 'dst_order_inferred', 'internal_club_move']
            if c in cols]
    d = pd.read_parquet(f, columns=want)
    d['position'] = pos; d['setting'] = setting
    d['n_targets'] = sum(1 for c in cols if c.startswith('y_') and not c.startswith('avail_'))
    d['targets_present'] = 0
    av = [c for c in cols if c.startswith('avail_y_')]
    if av:
        a = pd.read_parquet(f, columns=av)
        d['targets_present'] = a.sum(axis=1).values
    DP.append(d)
DP = pd.concat(DP, ignore_index=True)
rec('destination-performance rows across the 8 saved datasets', len(DP))
rec('  distinct players', DP.pid.nunique())
rec('  distinct observation ids', DP.obs_id.nunique(), 'must equal the row count')
rec('  rows that are an internal club movement', int(DP.internal_club_move.sum()), 'must be 0')
P("\n  positional x history setting:")
pt = DP.pivot_table(index='position', columns='setting', values='obs_id', aggfunc='count',
                    fill_value=0, margins=True)
P(pt.to_string())
pt.to_csv(os.path.join(OUT, 'k06_position_setting.csv'), encoding='utf-8-sig')
P("\n  players per positional group (a player may appear in more than one):")
for p, g in DP.groupby('position'):
    rec('  %s' % p, len(g), '%s players' % F(g.pid.nunique()))

P("\n  transfer-type distribution:")
TT = pd.DataFrame({
    'within-season (one competition season in real time)': [int(DP.same_period.sum())],
    'cross-season': [int((~DP.same_period).sum())],
    'cross-calendar (different season formats)': [int(DP.cross_calendar.sum())],
    'a return to a previously held club': [int(DP.is_return.sum())],
    'ordering used the minutes fallback at one end':
        [int((DP.src_order_inferred | DP.dst_order_inferred).sum())],
}).T.rename(columns={0: 'observations'})
TT['share_pct'] = (100.0 * TT.observations / len(DP)).round(2)
P(TT.to_string())
TT.to_csv(os.path.join(OUT, 'k06_transfer_types.csv'), encoding='utf-8-sig')
P("\n  by transfer evidence: %s" % DP.transfer_evidence.value_counts().to_dict())
P("  by season gap:        %s" % DP.gap.value_counts().sort_index().to_dict())

P("\n  target availability (the 36 approved destination targets):")
TA = (DP.groupby(['position', 'setting'])
      .agg(observations=('obs_id', 'size'), targets_defined=('n_targets', 'first'),
           mean_targets_present=('targets_present', 'mean'),
           rows_with_every_target=('targets_present', lambda s: int((s == s.max()).sum())),
           rows_with_no_target=('targets_present', lambda s: int((s == 0).sum()))))
TA['mean_targets_present'] = TA.mean_targets_present.round(3)
P(TA.to_string())
TA.reset_index().to_csv(os.path.join(OUT, 'k06_target_availability.csv'), index=False,
                        encoding='utf-8-sig')
rec('destination observations with no measurable target at all',
    int((DP.targets_present == 0).sum()))

P("\n  economic information coverage on the saved datasets:")
EC = (DP.assign(has=DP.ctx_mv_pre_transfer_eur.notna())
      .groupby(['position', 'setting']).agg(observations=('obs_id', 'size'),
                                            with_valuation=('has', 'sum')))
EC['coverage_pct'] = (100.0 * EC.with_valuation / EC.observations).round(2)
P(EC.to_string())
rec('observations with a pre-transfer valuation', int(DP.ctx_mv_pre_transfer_eur.notna().sum()),
    '%.2f%%' % (100.0 * DP.ctx_mv_pre_transfer_eur.notna().mean()))
rec('observations without one - preserved missing',
    int(DP.ctx_mv_pre_transfer_eur.isna().sum()))
EC.reset_index().to_csv(os.path.join(OUT, 'k06_economic_coverage.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 4. D1 redistribution, restated
P("\n=== 4. the D1 positional redistribution, restated on the FINAL saved population ===")
# restricted to the observations that actually reach the datasets, so the table matches them
_ids = set()
for _f in sorted(glob.glob(os.path.join(DATA, 'destination_performance', '*.parquet'))):
    _ids |= set(pd.read_parquet(_f, columns=['obs_id']).obs_id)
FIN = AD[AD.obs_id.isin(_ids)].copy()
rec('observations in the saved destination datasets', len(FIN), 'must equal the dataset row count')
both = FIN[FIN.pos.notna() & FIN.pos_destination_season.notna()]
rec('saved observations where both groups are resolvable', len(both),
    'the earlier table reported 96,555, an intermediate count')
rec('  whose pre-transfer group DIFFERS from the destination-season group',
    int((both.pos != both.pos_destination_season).sum()),
    '%.2f%%' % (100.0 * (both.pos != both.pos_destination_season).mean()))
X = pd.crosstab(both.pos_destination_season, both.pos, margins=True)
P("\n  rows: the destination-season group the previous build used")
P("  columns: the pre-transfer group now used")
P(X.to_string())
X.to_csv(os.path.join(OUT, 'k06_d1_redistribution.csv'), encoding='utf-8-sig')
rec('admitted observations with no destination-season group to compare against',
    int(FIN.pos_destination_season.isna().sum()))

# ---------------------------------------------------------------- 5. the other three families
P("\n=== 5. the other three objective families, unchanged by these corrections ===")
for fam, exp in (('classification_A', None), ('classification_B', None), ('market_value', None)):
    tot = int(INV[INV.family == fam].rows.sum())
    pl = set()
    for f in sorted(glob.glob(os.path.join(DATA, fam, '*.parquet'))):
        pl |= set(pd.read_parquet(f, columns=['pid']).pid)
    rec('%s observations' % fam, tot, '%s distinct players' % F(len(pl)))
CA = pd.read_parquet(os.path.join(CORE, 's05_classA_observations.parquet'))
rec('Version A observations', len(CA))
rec('  distinct players', CA.pid.nunique(), 'the frozen 2,101')
for d, n in CA.depth.value_counts().sort_index().items():
    rec('  depth %s' % d, int(n))
P("  Version A class distribution: %s"
  % CA[[c for c in CA.columns if c in ('final_class', 'cls', 'label')][0]].value_counts().to_dict()
  if any(c in CA.columns for c in ('final_class', 'cls', 'label')) else '  (no class column)')

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'k06_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote k06_checks.csv and the supporting tables")
