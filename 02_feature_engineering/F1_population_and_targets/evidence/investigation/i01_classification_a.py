# -*- coding: utf-8 -*-
"""INVESTIGATION 1 (brief section 1) - Version A verified against the preliminary study itself.

The preliminary study's own 16 pool files carry, per player and per depth, the horizon position, the
dominant-position share and the calendar year of every research season. They are therefore a
player-level reference for far more than the class counts, and this script checks the Stage 1 Version A
datasets against them row by row:

  - 8,404 observations = exactly 2,101 distinct players at each of the four depths
  - the original player population is preserved, with no addition and no loss
  - the research-season definitions are unchanged (calendar year of RS1, and of every RS in the window)
  - labels match the frozen label file at player level
  - the positional assignment matches the original study at EVERY depth, player by player
  - the raw historical information respects each prediction cutoff

Writes investigation/out/i01_*.csv
"""
import os, sys, json, glob
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
POOL = os.path.join(ROOT, 'research', 'academic_research', '01_execution_checkpoint_E00_E07',
                    'data', 'pool')
AUD  = os.path.join(ROOT, 'research', 'career_population_scope_audit', 'data')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT  = os.path.join(STG, 'investigation', 'out'); os.makedirs(OUT, exist_ok=True)
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def chk(name, got, want=None, note=''):
    ok = want is None or got == want
    CH.append({'check': name, 'observed': got, 'expected': want,
               'status': 'INFO' if want is None else ('PASS' if ok else 'FAIL'), 'note': note})
    P("  %-62s %10s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got,
                           '' if want is None else ('PASS' if ok else '*** FAIL ***')))

DEPTHS = [('RS1', 1), ('RS1_2', 2), ('RS1_3', 3), ('RS1_5', 5)]
POSS = ['GK', 'DEF', 'MID', 'FWD']

# ---------------------------------------------------------------- the Stage 1 datasets
CA = []
for p in POSS:
    for s in ('single', 'multi'):
        f = os.path.join(STG, 'data', 'classification_A', '%s_%s.parquet' % (p, s))
        d = pd.read_parquet(f)
        d['_pos_dataset'] = p; d['_setting'] = s
        CA.append(d)
CA = pd.concat(CA, ignore_index=True)
chk('Version A observations on disk', len(CA), 8404)
chk('distinct players', CA.pid.nunique(), 2101)
# the classification_A datasets carry only the canonical key, so the Wyscout id is recovered through
# the same pid map s05 used - the spell table's own wy -> pid pairs, restricted to the frozen population
PM = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                     columns=['wy', 'pid']).drop_duplicates()
Q1 = pd.read_csv(os.path.join(AUD, 'verify_q1_player_level.csv'), encoding='utf-8-sig')
Q1['wy'] = Q1.wyscout_id.astype('Int64').astype(str)
PM = PM[PM.wy.isin(set(Q1.wy))]
chk('canonical keys serving more than one frozen Wyscout id',
    int((PM.groupby('pid').wy.nunique() > 1).sum()), 0)
CA = CA.merge(PM, on='pid', how='left')
chk('Version A rows that could not recover a Wyscout id', int(CA.wy.isna().sum()), 0)
chk('distinct wyscout ids', CA.wy.nunique(), 2101)
per = CA.groupby('depth_name').size().to_dict()
for n, _ in DEPTHS:
    chk('observations at depth %s' % n, int(per.get(n, 0)), 2101)
chk('players present at all four depths',
    int((CA.groupby('pid').depth_name.nunique() == 4).sum()), 2101)
chk('duplicate (player, depth) pairs', int(CA.duplicated(['pid', 'depth_name']).sum()), 0)

# ---------------------------------------------------------------- 1. population preserved
PL = {}
for n, _ in DEPTHS:
    ids = set()
    for p in POSS:
        d = pd.read_csv(os.path.join(POOL, '%s_%s.csv' % (p, n)), encoding='utf-8-sig')
        ids |= set(d.wyscout_id.astype('Int64').astype(str))
    PL[n] = ids
    chk('preliminary study players at depth %s' % n, len(ids), 2101)
allpool = set.union(*PL.values())
chk('preliminary study distinct players over all depths', len(allpool), 2101)
mine = set(CA.wy)
chk('players in Stage 1 but not in the preliminary study', len(mine - allpool), 0)
chk('players in the preliminary study but not in Stage 1', len(allpool - mine), 0)

# ---------------------------------------------------------------- 2. positional assignment
rows = []
mis = 0
for n, H in DEPTHS:
    ref = []
    for p in POSS:
        d = pd.read_csv(os.path.join(POOL, '%s_%s.csv' % (p, n)), encoding='utf-8-sig')
        d['wy'] = d.wyscout_id.astype('Int64').astype(str)
        d['pool_pos'] = p
        ref.append(d[['wy', 'pool_pos', 'pos_horizon', 'pos_dominant_share', 'rs1_calendar_year']])
    ref = pd.concat(ref, ignore_index=True)
    chk('depth %s: pool file position equals its own pos_horizon column' % n,
        int((ref.pool_pos != ref.pos_horizon).sum()), 0)
    j = CA[CA.depth_name == n][['wy', 'pos', 'pos_dominant_share', 'slot_rs1', 'slot_rs%d' % H
                                if H > 1 else 'slot_rs1']].merge(ref, on='wy', how='outer',
                                                                 indicator=True)
    chk('depth %s: players matched between the two sources' % n,
        int((j._merge == 'both').sum()), 2101)
    bad = j[(j._merge == 'both') & (j.pos != j.pool_pos)]
    mis += len(bad)
    chk('depth %s: positional assignments that differ' % n, len(bad), 0)
    d2 = j[j._merge == 'both']
    chk('depth %s: dominant-position shares that differ by more than 1e-6' % n,
        int((np.abs(d2.pos_dominant_share_x - d2.pos_dominant_share_y) > 1e-6).sum()), 0)
    rows.append({'depth': n, 'players': int((j._merge == 'both').sum()),
                 'position_mismatches': len(bad)})
pd.DataFrame(rows).to_csv(os.path.join(OUT, 'i01_positional_by_depth.csv'), index=False,
                          encoding='utf-8-sig')

# ---------------------------------------------------------------- 3. research-season definitions
ref1 = []
for p in POSS:
    d = pd.read_csv(os.path.join(POOL, '%s_RS1_5.csv' % p), encoding='utf-8-sig')
    d['wy'] = d.wyscout_id.astype('Int64').astype(str)
    cols = [c for c in d.columns if c.endswith('_calendar_year')]
    ref1.append(d[['wy'] + cols])
ref1 = pd.concat(ref1, ignore_index=True)
chk('pool RS1-5 calendar-year columns found', len([c for c in ref1.columns if c.endswith('_year')]))
m5 = CA[CA.depth_name == 'RS1_5'].merge(ref1, on='wy', how='inner')
diff = 0
for k in range(1, 6):
    col = 'rs%d_calendar_year' % k
    if col not in m5.columns: continue
    # slot_rs1 is the NEWEST season of the window, so research season k sits in slot 5-k+1
    slot = 'slot_rs%d' % (5 - k + 1)
    diff += int((m5[slot].astype('Float32') != m5[col].astype('Float32')).sum())
chk('RS1-5: research-season calendar years that differ from the original study', diff, 0)
m1 = CA[CA.depth_name == 'RS1'].merge(ref1[['wy', 'rs1_calendar_year']], on='wy', how='inner')
chk('RS1: the single input season differs from the original rs1_calendar_year',
    int((m1.slot_rs1.astype('Float32') != m1.rs1_calendar_year.astype('Float32')).sum()), 0)

# ---------------------------------------------------------------- 4. labels
FZ = pd.read_csv(os.path.join(AUD, 'verify_q1_player_level.csv'), encoding='utf-8-sig')
FZ['wy'] = FZ.wyscout_id.astype('Int64').astype(str)
j = CA.merge(FZ[['wy', 'final_class']].rename(columns={'final_class': 'frozen'}), on='wy')
chk('label rows disagreeing with the frozen file', int((j.final_class != j.frozen).sum()), 0)
chk('players whose label varies across depths',
    int((CA.groupby('pid').final_class.nunique() > 1).sum()), 0)
cd = CA[CA.depth_name == 'RS1'].final_class.value_counts().to_dict()
for k, v in (('Superstar', 74), ('Elite', 374), ('Regular', 1653)):
    chk('class %s' % k, int(cd.get(k, 0)), v)

# ---------------------------------------------------------------- 5. cutoff compliance
viol = 0
for n, H in DEPTHS:
    d = CA[CA.depth_name == n]
    cut = d.slot_rs1.astype('Float32')
    for k in range(2, 6):
        s = d['slot_rs%d' % k].astype('Float32')
        viol += int((s >= cut).sum())
    # nothing beyond the window may be populated
    for k in range(H + 1, 6):
        viol += int(d['slot_rs%d' % k].notna().sum())
chk('history slots at or after the cutoff, or beyond the input window', viol, 0)
# every populated slot must carry a metric block
emp = 0
for p in POSS:
    d = pd.read_parquet(os.path.join(STG, 'data', 'classification_A', '%s_multi.parquet' % p))
    import json as _j
    SET = _j.load(open(os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                                    'feature_engineering', 'measurement', 'revision9',
                                    'p04_sets.json'), encoding='utf-8'))['SET'][p]
    for k in range(1, 6):
        has = d['slot_rs%d' % k].notna()
        av = d[['avail_%s_s%d' % (m, k) for m in SET]].any(axis=1)
        emp += int((has & ~av).sum())
chk('populated slots carrying no metric value at all', emp, 0)

C = pd.DataFrame(CH)
C.to_csv(os.path.join(OUT, 'i01_checks.csv'), index=False, encoding='utf-8-sig')
P("\n  PASS %d  FAIL %d  INFO %d" % ((C.status == 'PASS').sum(), (C.status == 'FAIL').sum(),
                                    (C.status == 'INFO').sum()))
for r in C[C.status == 'FAIL'].itertuples():
    P("  FAIL %s: observed %s expected %s" % (r.check, r.observed, r.expected))
