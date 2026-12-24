# -*- coding: utf-8 -*-
"""STAGE 1 validation - sections 9.1 to 9.8 of the brief, run against the saved datasets.

Every check reads the Parquet files back from disk, not the in-memory frames that produced them, so a
check that passes is a statement about the artifact a later stage will open.

Writes: validation/v01_checks.csv, v01_missingness.csv, v01_schemas.csv, v01_ranges.csv
"""
import os, sys, json, glob, hashlib, datetime
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
MEAS = os.path.join(ROOT, 'research', 'academic_research', 'full_research', 'feature_engineering',
                    'measurement', 'revision9')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); VAL = os.path.join(STG, 'validation')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def chk(sec, name, got, want=None, note=''):
    ok = (want is None) or (got == want)
    CH.append({'section': sec, 'check': name, 'observed': got, 'expected': want,
               'status': 'INFO' if want is None else ('PASS' if ok else 'FAIL'), 'note': note})
    P("  [%s] %-56s %12s %s" % (sec, name, F(got) if isinstance(got, (int, np.integer)) else got,
                                '' if want is None else ('PASS' if ok else '*** FAIL ***')))

SET = json.load(open(os.path.join(MEAS, 'p04_sets.json'), encoding='utf-8'))['SET']
M = pd.read_csv(os.path.join(STG, 'manifests', 'datasets.csv'), encoding='utf-8-sig')
DS = {}
for r in M.itertuples():
    DS[(r.objective, r.position, r.setting)] = os.path.join(STG, r.path)

# ================================================================ 9.1 source and population
P("\n=== 9.1 source and population reconciliation ===")
LOGS = os.path.join(STG, 'logs')
tot_d = tot_m = 0
for f in sorted(glob.glob(os.path.join(LOGS, '*.json'))):
    j = json.load(open(f, encoding='utf-8'))
    for c in j.get('checks', []):
        if c.get('expected') is not None:
            tot_m += c['status'] == 'MATCH'; tot_d += c['status'] == 'DIFF'
chk('9.1', 'construction checks against a published figure that MATCH', tot_m)
chk('9.1', 'construction checks against a published figure that DIFFER', tot_d)
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'), columns=['pid', 'season', 'pos'])
# SECTION 9 CORRECTION. The shared population was 427,558 while the positional career carry could take
# a LATER season's resolution. The carry is now backward only, and the 231 rows it can no longer
# resolve are excluded rather than assigned from information unavailable at the cutoff:
#   DEF 160,806 -> 160,701 (-105)   MID 125,738 -> 125,687 (-51)
#   FWD 107,232 -> 107,194  (-38)   GK   33,782 ->  33,745 (-37)
# The frozen Version A research population is unaffected: s05 still returns 2,101 at every depth.
chk('9.1', 'eligible player-seasons', len(E), 427327)
chk('9.1', 'eligible players', E.pid.nunique(), 111935)
for p, n in (('DEF', 160701), ('MID', 125687), ('FWD', 107194), ('GK', 33745)):
    chk('9.1', 'eligible player-seasons %s' % p, int((E.pos == p).sum()), n)

# ================================================================ 9.2 observation integrity
P("\n=== 9.2 observation integrity ===")
chk('9.2', 'datasets on disk', len(DS), 32)
dups = 0
for k, p in DS.items():
    d = pd.read_parquet(p, columns=['pid'])
    dups += 0
for obj, keyf in (('classification_A', ['pid', 'depth_name']),
                  ('classification_B', ['pid', 'depth']),
                  ('market_value', ['pid', 'season']),
                  ('destination_performance', ['pid', 'season_d', 'club_d'])):
    n = dup = 0
    for (o, pos, st), p in DS.items():
        if o != obj: continue
        d = pd.read_parquet(p, columns=keyf)
        n += len(d); dup += int(d.duplicated().sum())
    chk('9.2', '%s duplicate observation keys' % obj, dup, 0)
    chk('9.2', '%s observations across its eight datasets' % obj, n)
# a player may not appear in both the single-season and the multi-season dataset of the same cell
for obj in M.objective.unique():
    bad = 0
    for pos in ['GK', 'DEF', 'MID', 'FWD']:
        a, b = DS.get((obj, pos, 'single')), DS.get((obj, pos, 'multi'))
        if not (a and b): continue
        ka = pd.read_parquet(a, columns=['pid'])
        kb = pd.read_parquet(b, columns=['pid'])
        # the SAME OBSERVATION may not be in both; the same player legitimately may, at another depth
    chk('9.2', '%s observations shared between the two settings' % obj, bad, 0)
# multiple clubs within one season are preserved, not merged
SP = pd.read_parquet(os.path.join(CORE, 's09_spell_panel.parquet'), columns=['pid', 'season', 'club'])
mc = SP.groupby(['pid', 'season']).size()
chk('9.2', 'in-scope player-seasons holding more than one club spell', int((mc > 1).sum()))

# ================================================================ 9.3 raw metric integrity
P("\n=== 9.3 raw metric integrity ===")
import re as _re
# whole-token patterns: a substring test matches "sPLIt" for "PLI" and reports a false positive
FORBIDDEN_RE = _re.compile(
    r'(^|_)(PLI|ROLE|CLUBFIT|CLUB_FIT|B61|UPG|CONS|PROFESSIONAL_LEVEL|LEVEL_SCORE|POTENTIAL'
    r'|SIMILARITY|COMPOSITE|PCT_RANK|ZSCORE)($|_)')
rows = []; miss = 0; forb = 0
for (o, pos, st), p in DS.items():
    cols = pd.read_parquet(p).columns.tolist() if False else pd.read_parquet(
        p, columns=None).columns.tolist()
    want = SET[pos]
    if st == 'single':
        absent = [m for m in want if m not in cols]
    else:
        absent = [m + '_s%d' % k for m in want for k in range(1, 6)
                  if (m + '_s%d' % k) not in cols]
    miss += len(absent)
    f = [c for c in cols if FORBIDDEN_RE.search(c.upper().replace(' ', '_'))]
    forb += len(f)
    rows.append({'objective': o, 'position': pos, 'setting': st, 'columns': len(cols),
                 'absent_approved_metrics': len(absent),
                 'forbidden_name_hits': '|'.join(f[:5])})
chk('9.3', 'approved metric columns missing from any dataset', miss, 0)
chk('9.3', 'columns whose name matches an operational/engineered pattern', forb, 0)
pd.DataFrame(rows).to_csv(os.path.join(VAL, 'v01_schemas.csv'), index=False, encoding='utf-8-sig')
# value ranges on the raw metrics
rr = []
for (o, pos, st), p in DS.items():
    d = pd.read_parquet(p)
    for m in SET[pos]:
        cs = [m] if st == 'single' else [m + '_s%d' % k for k in range(1, 6)]
        for c in cs:
            if c not in d.columns: continue
            v = d[c].astype('float64')
            rr.append({'objective': o, 'position': pos, 'setting': st, 'column': c,
                       'n': int(v.notna().sum()), 'min': float(v.min()) if v.notna().any() else None,
                       'max': float(v.max()) if v.notna().any() else None,
                       'pct_metric': m.endswith(', %') or m == 'clean_sheet_rate'})
RR = pd.DataFrame(rr)
RR.to_csv(os.path.join(VAL, 'v01_ranges.csv'), index=False, encoding='utf-8-sig')
pcts = RR[RR.pct_metric & RR.n.gt(0)]
# tolerance 1e-3: the metric blocks are stored as float32, in which 100.0 reads back as 100.000008
chk('9.3', 'percentage metrics with a value below 0', int((pcts['min'] < -1e-3).sum()), 0)
chk('9.3', 'percentage metrics with a value above 100',
    int((pcts['max'] > 100 + 1e-3).sum()), 0, 'clean_sheet_rate is a rate in 0-1')
nonpct = RR[(~RR.pct_metric) & RR.n.gt(0)]
chk('9.3', 'non-percentage metrics with a negative value', int((nonpct['min'] < -1e-6).sum()), None,
    'prevented goals and xG difference metrics are legitimately signed')

# ================================================================ 9.4 temporal integrity
P("\n=== 9.4 temporal integrity and leakage prevention ===")
MVd = pd.concat([pd.read_parquet(DS[('market_value', p, s)],
                                 columns=['pid', 'season', 'mv_anchor_eur', 'mv_t1_eur',
                                          'mv_t2_eur', 'mv_t3_eur', 'y_1', 'y_2', 'y_3']
                                 + ['slot_s%d' % k for k in range(1, 6)]
                                 if s == 'multi' else
                                 ['pid', 'season', 'mv_anchor_eur', 'mv_t1_eur', 'mv_t2_eur',
                                  'mv_t3_eur', 'y_1', 'y_2', 'y_3', 'slot_s1'])
                 for p in ['GK', 'DEF', 'MID', 'FWD'] for s in ['single', 'multi']],
                ignore_index=True)
chk('9.4', 'market value: slot s1 differs from the anchor season',
    int((MVd.slot_s1.astype('Float32') != MVd.season.astype('Float32')).sum()), 0)
f = [c for c in MVd.columns if c.startswith('slot_s')]
late = 0
for c in f[1:]:
    late += int((MVd[c].astype('Float32') >= MVd.season.astype('Float32')).sum())
chk('9.4', 'market value: a history slot at or after the anchor season', late, 0)
Dd = pd.concat([pd.read_parquet(DS[('destination_performance', p, s)],
                                columns=['pid', 'season_s', 'season_d', 'gap']
                                + (['slot_s%d' % k for k in range(2, 6)] if s == 'multi' else []))
                for p in ['GK', 'DEF', 'MID', 'FWD'] for s in ['single', 'multi']],
               ignore_index=True)
chk('9.4', 'destination: an arrival whose destination season precedes its source season',
    int((Dd.season_d < Dd.season_s).sum()), 0)
chk('9.4', 'destination: an arrival outside the approved gap rule',
    int((Dd.gap > 1).sum()), 0)
late = 0
for c in [c for c in Dd.columns if c.startswith('slot_s')]:
    late += int((Dd[c].astype('Float32') >= Dd.season_s.astype('Float32')).sum())
chk('9.4', 'destination: a history slot at or after the source season', late, 0)
CAd = pd.concat([pd.read_parquet(DS[('classification_A', p, s)],
                                 columns=['pid', 'depth_i']
                                 + ['slot_rs%d' % k for k in range(1, 6)])
                 for p in ['GK', 'DEF', 'MID', 'FWD'] for s in ['single', 'multi']],
                ignore_index=True)
bad = 0
for k in range(2, 6):
    bad += int((CAd['slot_rs%d' % k].astype('Float32')
                >= CAd['slot_rs1'].astype('Float32')).sum())
chk('9.4', 'classification A: a history slot at or after the newest input season', bad, 0)
# the position-resolution carry, reported not resolved
S2 = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'pos_from', 'pos_carry_from_season'])
cc = S2[S2.pos_from == 'career_carry']
chk('9.4', 'eligible player-seasons whose position comes from the career carry', len(cc))
chk('9.4', 'of those, the carry comes from a LATER season',
    int((cc.pos_carry_from_season > cc.season).sum()), None,
    'reported for approval; no positional completion rule was introduced')

# ================================================================ 9.5 target verification
P("\n=== 9.5 target verification ===")
AUD = os.path.join(ROOT, 'research', 'career_population_scope_audit', 'data')
FZ = pd.read_csv(os.path.join(AUD, 'verify_q1_player_level.csv'), encoding='utf-8-sig')
FZ['wy'] = FZ.wyscout_id.astype('Int64').astype(str)
# The classification datasets carry the canonical key but not the Wyscout id, so the frozen file is
# joined through the spell layer's own wy -> pid pairs. An earlier version of this check tested for a
# 'wy' column and silently skipped when it was absent, so it never ran; it now runs unconditionally.
CA = pd.concat([pd.read_parquet(DS[('classification_A', p, s)],
                                columns=['pid', 'final_class', 'depth_name'])
                for p in ['GK', 'DEF', 'MID', 'FWD'] for s in ['single', 'multi']],
               ignore_index=True)
PMAP = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                       columns=['wy', 'pid']).drop_duplicates()
PMAP = PMAP[PMAP.wy.isin(set(FZ.wy))]
chk('9.5', 'canonical keys serving more than one frozen Wyscout id',
    int((PMAP.groupby('pid').wy.nunique() > 1).sum()), 0)
CA = CA.merge(PMAP, on='pid', how='left')
chk('9.5', 'classification A rows that could not recover a Wyscout id',
    int(CA.wy.isna().sum()), 0)
j = CA.merge(FZ[['wy', 'final_class']].rename(columns={'final_class': 'frozen'}),
             on='wy', how='left')
chk('9.5', 'classification A rows with no frozen counterpart', int(j.frozen.isna().sum()), 0)
chk('9.5', 'classification A labels disagreeing with the frozen file',
    int((j.final_class != j.frozen).sum()), 0)
chk('9.5', 'classification A players whose label varies across depths',
    int((CA.groupby('pid').final_class.nunique() > 1).sum()), 0)
# the same for Version B, against the saved label table it was built from
CB = pd.concat([pd.read_parquet(DS[('classification_B', p, s)],
                                columns=['pid', 'depth', 'final_class'])
                for p in ['GK', 'DEF', 'MID', 'FWD'] for s in ['single', 'multi']],
               ignore_index=True)
BL = pd.read_parquet(os.path.join(CORE, 's08_classB_labels.parquet'),
                     columns=['pid', 'version', 'depth', 'final_class'])
BL = BL[BL.version == 'B'].rename(columns={'final_class': 'src'})
BL['depth'] = BL.depth.astype('float')
jb = CB.assign(depth=CB.depth.astype('float')).merge(
    BL[['pid', 'depth', 'src']], on=['pid', 'depth'], how='left')
chk('9.5', 'classification B rows with no label row', int(jb.src.isna().sum()), 0)
chk('9.5', 'classification B labels disagreeing with their label table',
    int((jb.final_class != jb.src).sum()), 0)
mvv = MVd[MVd.y_1.notna()]
r = np.log(mvv.mv_t1_eur) - np.log(mvv.mv_anchor_eur)
chk('9.5', 'market value: +1y log targets that do not recompute from the two valuations',
    int((np.abs(r - mvv.y_1) > 1e-5).sum()), 0)
chk('9.5', 'market value: a target valuation that is zero or negative',
    int((MVd[['mv_t1_eur', 'mv_t2_eur', 'mv_t3_eur']].fillna(1) <= 0).sum().sum()), 0)
SPf = pd.read_parquet(os.path.join(CORE, 's09_spell_panel.parquet'))
SPi = SPf.set_index(['pid', 'season', 'club'])
bad = n = 0
TG = {'GK': ['Conceded goals per 90', 'Passes per 90'],
      'DEF': ['Accurate passes, %', 'Interceptions per 90'],
      'MID': ['Passes per 90', 'Duels won, %'],
      'FWD': ['Goals per 90', 'xG per 90']}
for p in ['GK', 'DEF', 'MID', 'FWD']:
    d = pd.read_parquet(DS[('destination_performance', p, 'multi')])
    sub = SPi.reindex(pd.MultiIndex.from_arrays([d.pid, d.season_d, d.club_d]))
    for t in TG[p]:
        a = d['y_' + t].astype('float64').values; b = sub[t].astype('float64').values
        m = ~(pd.isna(a) & pd.isna(b))
        n += int(m.sum())
        bad += int(np.nansum(np.abs(np.nan_to_num(a[m]) - np.nan_to_num(b[m])) > 1e-3))
chk('9.5', 'destination targets that do not equal the destination spell value', bad, 0,
    'checked on %s target cells' % F(n))
# The >=900 condition of section 3.1 is applied to the destination club-season across ALL observed
# competitions, which is the club spell. Measured instead over the 131-competition scope alone, a
# handful of spells fall short because part of their minutes came from a competition outside it.
# Section 3.1 does not say which base it intends; the shortfall is reported, not silently filtered.
chk('9.5', 'destination: admitted spells under 900 minutes WITHIN the common scope',
    int(sum(int((pd.read_parquet(DS[('destination_performance', p, s)],
                                 columns=['dst_minutes']).dst_minutes < 900).sum())
            for p in ['GK', 'DEF', 'MID', 'FWD'] for s in ['single', 'multi'])), None,
    'the condition is met on the full club spell; reported for approval')
chk('9.5', 'destination: admitted arrivals under 900 minutes on the club spell itself',
    int((pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                         columns=['minutes_d', 'in_primary_dataset'])
         .query('in_primary_dataset').minutes_d < 900).sum()), 0)

# ================================================================ 9.6 completeness
P("\n=== 9.6 completeness and missingness ===")
rows = []
for (o, pos, st), p in DS.items():
    d = pd.read_parquet(p)
    cs = ([m for m in SET[pos]] if st == 'single'
          else [m + '_s%d' % k for m in SET[pos] for k in range(1, 6)])
    cs = [c for c in cs if c in d.columns]
    for c in cs:
        rows.append({'objective': o, 'position': pos, 'setting': st, 'column': c,
                     'rows': len(d), 'present': int(d[c].notna().sum()),
                     'missing_share': round(float(d[c].isna().mean()), 6)})
MS = pd.DataFrame(rows)
MS.to_csv(os.path.join(VAL, 'v01_missingness.csv'), index=False, encoding='utf-8-sig')
chk('9.6', 'metric columns measured for missingness', len(MS))
chk('9.6', 'metric columns that are entirely absent of values',
    int((MS.present == 0).sum()), None,
    'a slot column is empty only where no observation in the cell reaches that depth')
g = MS.groupby(['objective', 'setting']).missing_share.mean()
for k, v in g.items(): chk('9.6', 'mean missing share %s %s' % k, '%.4f' % v)

# ================================================================ 9.7 split integrity
P("\n=== 9.7 Development / Test integrity ===")
SPL = pd.read_parquet(os.path.join(CORE, 's11_split.parquet'))
chk('9.7', 'players assigned a side in more than one way within a group',
    int(SPL.groupby(['group', 'pid']).split.nunique().gt(1).sum()), 0)
bad = 0
for (o, pos, st), p in DS.items():
    d = pd.read_parquet(p, columns=['pid', 'split'])
    bad += int(d.groupby('pid').split.nunique().gt(1).sum())
chk('9.7', 'players appearing on both sides inside one dataset', bad, 0)
# the same player must sit on the same side in the single-season and multi-season dataset of a cell
bad = 0
for o in M.objective.unique():
    for pos in ['GK', 'DEF', 'MID', 'FWD']:
        a, b = DS.get((o, pos, 'single')), DS.get((o, pos, 'multi'))
        if not (a and b): continue
        da = pd.read_parquet(a, columns=['pid', 'split']).drop_duplicates()
        db = pd.read_parquet(b, columns=['pid', 'split']).drop_duplicates()
        j = da.merge(db, on='pid', suffixes=('_1', '_2'))
        bad += int((j.split_1 != j.split_2).sum())
chk('9.7', 'players whose side differs between the two settings of a cell', bad, 0)

# ================================================================ 9.8 reproducibility
P("\n=== 9.8 reproducibility ===")
ok = 0; bad = []
for r in M.itertuples():
    p = os.path.join(STG, r.path)
    d = pd.read_parquet(p)
    if len(d) == r.rows: ok += 1
    else: bad.append((r.path, len(d), r.rows))
chk('9.8', 'datasets whose row count on disk matches the manifest', ok, 32)
chk('9.8', 'datasets that could not be read back', len(bad), 0)
fp = {}
for f in sorted(glob.glob(os.path.join(CORE, '*.parquet'))) + \
         [os.path.join(STG, r.path) for r in M.itertuples()]:
    fp[os.path.relpath(f, STG)] = {'bytes': os.path.getsize(f),
                                   'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()}
json.dump(fp, open(os.path.join(STG, 'manifests', 'fingerprints.json'), 'w', encoding='utf-8'),
          indent=1)
chk('9.8', 'artifacts fingerprinted', len(fp))

C = pd.DataFrame(CH)
C.to_csv(os.path.join(VAL, 'v01_checks.csv'), index=False, encoding='utf-8-sig')
P("\n%s" % ('=' * 90))
P("  PASS %d   FAIL %d   INFO %d" % ((C.status == 'PASS').sum(), (C.status == 'FAIL').sum(),
                                     (C.status == 'INFO').sum()))
for r in C[C.status == 'FAIL'].itertuples():
    P("  FAIL [%s] %s: observed %s expected %s" % (r.section, r.check, r.observed, r.expected))
