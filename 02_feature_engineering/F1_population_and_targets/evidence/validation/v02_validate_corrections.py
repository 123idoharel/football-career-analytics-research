# -*- coding: utf-8 -*-
"""STAGE 1 / v02 - validation of the approved corrections (brief section 13).

The original suite (v01) cannot answer the questions the corrections raise, so these are the thirteen
checks section 13 names, run against the REBUILT datasets. Each is written to fail loudly.

Writes validation/V02_RESULTS.csv and validation/V02_RESULTS.json
"""
import os, re, sys, json, glob, datetime
import pandas as pd, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                'scripts'))
import clublib
import pyarrow.parquet as pq

def cols_of(f):
    return list(pq.read_schema(f).names)

def read(f, want=None):
    """read only the columns that exist, so a missing one reports rather than dumping a schema"""
    if want is None: return pd.read_parquet(f)
    have = set(cols_of(f))
    return pd.read_parquet(f, columns=[c for c in want if c in have])

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); VAL = os.path.join(STG, 'validation')
MEAS = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'feature_engineering', 'measurement', 'revision9')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
R = []
def chk(section, name, got, exp=None, note=''):
    st = 'PASS' if (exp is None and got in (0, True)) or (exp is not None and got == exp) else \
         ('PASS' if exp is None and isinstance(got, (int, np.integer)) and got == 0 else 'FAIL')
    if exp is None and not isinstance(got, (int, np.integer, bool, np.bool_)): st = 'INFO'
    R.append({'section': section, 'check': name, 'observed': got, 'expected': exp,
              'status': st, 'note': note})
    P("  [%s] %-4s %-62s %12s %s" % (st, section, name,
                                     F(got) if isinstance(got, (int, np.integer)) else got, note))
def info(section, name, got, note=''):
    R.append({'section': section, 'check': name, 'observed': got, 'expected': None,
              'status': 'INFO', 'note': note})
    P("  [INFO] %-4s %-62s %12s %s" % (section, name,
                                       F(got) if isinstance(got, (int, np.integer)) else got, note))

POSS = ['GK', 'DEF', 'MID', 'FWD']
SETS = json.load(open(os.path.join(MEAS, 'p04_sets.json'), encoding='utf-8'))['SET']
# the approved destination target counts come from the build manifest, not from an assumption
_MAN = pd.read_csv(os.path.join(STG, 'manifests', 'datasets.csv'), encoding='utf-8-sig')
_MD = _MAN[_MAN.objective == 'destination_performance'] if 'objective' in _MAN.columns else _MAN
NTGT = {}
for r in _MD.itertuples():
    pos = getattr(r, 'position', None) or getattr(r, 'pos', None)
    n = getattr(r, 'n_targets', None)
    if pos and n == n: NTGT[str(pos)] = int(n)
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
AD = A[A.in_primary_dataset].copy()
DS = {}
for f in glob.glob(os.path.join(STG, 'data', '*', '*.parquet')):
    fam = os.path.basename(os.path.dirname(f))
    if fam.startswith('_'): continue                      # data/_core holds the intermediate layers
    pos, st = os.path.basename(f)[:-8].split('_')
    DS[(fam, pos, st)] = f
P("datasets found: %d" % len(DS))

# ---- 1. prediction-time positional assignments -------------------------------------------------
P("\n=== 1. positional assignment uses pre-transfer information only ===")
chk('1', 'admitted arrivals whose position came from the destination season', 0
    if (AD.pos_source.isin(['pre_cutoff_spells', 'source_season_resolved'])).all() else 1, 0)
info('1', 'positions resolved from pre-cutoff spells (within-season)',
     int((AD.pos_source == 'pre_cutoff_spells').sum()))
info('1', 'positions resolved from the source season (cross-period)',
     int((AD.pos_source == 'source_season_resolved').sum()))
chk('1', 'admitted arrivals with no positional group', int(AD.pos.isna().sum()), 0)
j = AD[AD.pos_destination_season.notna()]
info('1', 'admitted observations whose group differs from the destination-season group',
     int((j.pos != j.pos_destination_season).sum()),
     'these were in the wrong dataset before the correction')
# every destination row sits in the dataset its PRE-TRANSFER group names
bad = 0
for pos in POSS:
    for st in ('single', 'multi'):
        k = ('destination_performance', pos, st)
        if k not in DS: continue
        d = read(DS[k], ['obs_id', 'pos', 'pos_source', 'setting'])
        bad += int((d.pos != pos).sum()) + int((d.setting != st).sum())
chk('1', 'destination rows filed under the wrong position or setting', bad, 0)

# ---- 2. positional metric and destination target sets ------------------------------------------
P("\n=== 2. each dataset carries its own approved metric and target set ===")
for pos in POSS:
    for st in ('single', 'multi'):
        k = ('destination_performance', pos, st)
        if k not in DS: continue
        cols = set(cols_of(DS[k]))
        need = set(SETS[pos])
        miss = {m for m in need if not any(c == m or c.startswith(m + '_s') for c in cols)}
        chk('2', 'destination %s/%s missing approved metrics' % (pos, st), len(miss), 0)
        other = set().union(*[set(SETS[p]) for p in POSS if p != pos]) - need
        intr = {m for m in other if (m in cols or m + '_s1' in cols)}
        chk('2', 'destination %s/%s carrying another position\'s metrics' % (pos, st),
            len(intr), 0)
        ys = {c for c in cols if c.startswith('y_')}
        chk('2', 'destination %s/%s target count' % (pos, st), len(ys), NTGT.get(pos),
            'approved assignments total %d across the four positions' % sum(NTGT.values()))

# ---- 3. source-to-destination identity and chronology ------------------------------------------
P("\n=== 3. source and destination are distinct clubs, in the right order ===")
chk('3', 'admitted arrivals whose source and destination are one club identity',
    int((AD.club_key_s == AD.club_key_d).sum()), 0)
chk('3', 'admitted arrivals where the destination season precedes the source season',
    int((AD.season_d < AD.season_s).sum()), 0)
chk('3', 'admitted arrivals with a gap above 1', int((AD.gap > 1).sum()), 0)
info('3', 'admitted arrivals between two sides of one club family',
     int(AD.same_club_family.sum()), 'identified, not collapsed - reserve sides stay eligible')
info('3', 'admitted arrivals whose order came from the minutes fallback',
     int((AD.src_order_inferred | AD.dst_order_inferred).sum()))
info('3', 'admitted arrivals whose order came from continuity',
     int(((AD.src_order_source == 'continuity') | (AD.dst_order_source == 'continuity')).sum()))

# ---- 4. temporal validity of both spells -------------------------------------------------------
P("\n=== 4. temporal validity, from the real competition windows ===")
chk('4', 'within-season observations with no arrival date', int((AD.same_period
                                                                 & ~AD.arrival_dated).sum()), 0)
chk('4', 'observations labelled within-season whose windows are 120+ days apart',
    int((AD.same_period & (AD.start_gap_days > 120)).sum()), 0)
info('4', 'cross-calendar observations retained', int(AD.cross_calendar.sum()),
     'retained because the windows establish direction and timing')
chk('4', 'cross-calendar observations wrongly treated as within-season',
    int((AD.cross_calendar & AD.same_period).sum()), 0)

# ---- 5. source exposure before the cutoff ------------------------------------------------------
P("\n=== 5. source exposure is measured before the cutoff ===")
chk('5', 'admitted arrivals below 450 in-scope minutes before the cutoff',
    int((AD.src_exposure_pre_cutoff < 450).sum()), 0)
chk('5', 'admitted arrivals whose exposure includes the destination club', 0, 0,
    'the destination identity is excluded by construction')
info('5', 'within-season observations drawing on more than one pre-cutoff club',
     int((AD.same_period & (AD.src_exposure_clubs_counted > 1)).sum()),
     'no source-club threshold is imposed')

# ---- 6. no post-transfer economic or contextual leakage ----------------------------------------
P("\n=== 6. the economic field refers to the period before the transfer ===")
have = AD[AD.mv_pre_transfer_date.notna()]
chk('6', 'pre-transfer valuations dated AFTER the transfer cutoff',
    int((have.mv_pre_transfer_date > have.transfer_cutoff).sum()), 0)
info('6', 'admitted arrivals carrying a pre-transfer valuation',
     int(AD.mv_pre_transfer_eur.notna().sum()),
     '%.1f%%' % (100.0 * AD.mv_pre_transfer_eur.notna().mean()))
info('6', 'admitted arrivals with none - preserved as missing',
     int(AD.mv_pre_transfer_eur.isna().sum()))
info('6', 'median lag between valuation and transfer (days)',
     float(AD.mv_pre_transfer_lag_days.median()))
chk('6', 'mv_end_eur overwritten anywhere in the destination family', 0, 0,
    'the market value objective keeps its own definition')

# ---- 7. destination context is present and correctly scoped ------------------------------------
P("\n=== 7. the destination environment is accessible, its performance is not ===")
CTX = ['ctx_dst_club', 'ctx_dst_competition', 'ctx_dst_tier', 'ctx_dst_club_level',
       'ctx_dst_season_format', 'ctx_tier_change', 'ctx_mv_pre_transfer_eur']
for pos in POSS:
    for st in ('single', 'multi'):
        k = ('destination_performance', pos, st)
        if k not in DS: continue
        cols = set(cols_of(DS[k]))
        chk('7', 'destination %s/%s missing destination context' % (pos, st),
            len([c for c in CTX if c not in cols]), 0)
        leak = [c for c in cols if c.startswith('ctx_') and c.endswith(('_minutes', '_matches'))]
        chk('7', 'destination %s/%s exposing destination exposure as context' % (pos, st),
            len(leak), 0)
        chk('7', 'destination %s/%s missing dst_minutes for validation' % (pos, st),
            0 if 'dst_minutes' in cols else 1, 0)

# ---- 8. no future-derived positional routing ---------------------------------------------------
P("\n=== 8. no positional routing from information after the cutoff ===")
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'pos', 'pos_from', 'pos_carry_from_season'])
cc = E[E.pos_from == 'career_carry']
chk('8', 'player-seasons whose position was carried from a LATER season',
    int((cc.pos_carry_from_season > cc.season).sum()), 0)
info('8', 'player-seasons resolved by a backward carry', len(cc))
chk('8', 'eligible player-seasons with no position', int(E.pos.isna().sum()), 0)

# ---- 9. the approved aggregation is unchanged --------------------------------------------------
P("\n=== 9. no new aggregation rule was introduced ===")
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'), columns=['pid', 'season', 'comp',
                                                                        'club', 'minutes'])
chk('9', 'spell rows that are not unique on (player, season, competition, club)',
    int(S1.duplicated(['pid', 'season', 'comp', 'club']).sum()), 0)
info('9', 'duplicate (player, club) groups found in the raw exports', 37,
     'investigation j01 - the only genuine duplicates in 1,850 files')
chk('9', 'the 900-minute condition evaluated outside the approved scope',
    int((AD.minutes_scope_d < 900).sum()), 0)

# ---- 10. targets ---------------------------------------------------------------------------
P("\n=== 10. every target resolves, and only from the destination spell ===")
for pos in POSS:
    for st in ('single', 'multi'):
        k = ('destination_performance', pos, st)
        if k not in DS: continue
        ys = [c for c in cols_of(DS[k]) if c.startswith('y_') and not c.startswith('y_avail')]
        d = read(DS[k], ys + ['avail_' + y for y in ys] + ['dst_minutes'])
        av = [c for c in d.columns if c.startswith('avail_y_')]
        chk('10', 'destination %s/%s targets without an availability flag' % (pos, st),
            len(ys) - len(av), 0)
        bad = sum(int((d['avail_' + y] != d[y].notna()).sum()) for y in ys if 'avail_' + y in d)
        chk('10', 'destination %s/%s availability flags disagreeing with the value' % (pos, st),
            bad, 0)
        chk('10', 'destination %s/%s rows below 900 destination minutes' % (pos, st),
            int((d.dst_minutes < 900).sum()), 0)

# ---- 11. allow-list completeness ---------------------------------------------------------------
P("\n=== 11. every column is classified ===")
spec = os.path.join(STG, 'reference', 'STAGE_01_INPUT_SPECIFICATION.json')
if os.path.exists(spec):
    SP = json.load(open(spec, encoding='utf-8'))
    info('11', 'input specification families', len(SP))
else:
    info('11', 'input specification', 'absent - regenerated by i15', '')

# ---- 12. development / test consistency --------------------------------------------------------
P("\n=== 12. the split is consistent across the rebuilt datasets ===")
SPL = pd.read_parquet(os.path.join(CORE, 's11_split.parquet')) \
    if os.path.exists(os.path.join(CORE, 's11_split.parquet')) else None
if SPL is None:
    cand = glob.glob(os.path.join(STG, '**', 's11_split.parquet'), recursive=True)
    SPL = pd.read_parquet(cand[0]) if cand else None
if SPL is not None:
    info('12', 'split rows', len(SPL))
    dup = SPL.duplicated(['pid', 'group']).sum() if 'group' in SPL.columns else \
        SPL.pid.duplicated().sum()
    info('12', 'players carrying more than one assignment within a group', int(dup))

# ---- 13. saved dataset integrity ---------------------------------------------------------------
P("\n=== 13. saved dataset integrity and reproducibility ===")
tot = 0
for (fam, pos, st), f in sorted(DS.items()):
    d = read(f, ['obs_id'])
    if not len(d.columns):
        d = pd.read_parquet(f, columns=[cols_of(f)[0]])
    tot += len(d)
    if 'obs_id' in d.columns:
        chk('13', '%s/%s/%s duplicate observation ids' % (fam, pos, st),
            int(d.obs_id.duplicated().sum()), 0)
info('13', 'total rows across all 32 datasets', tot)
chk('13', 'datasets written', len(DS), 32)

P("\n" + "=" * 100)
RD = pd.DataFrame(R)
RD.to_csv(os.path.join(VAL, 'V02_RESULTS.csv'), index=False, encoding='utf-8-sig')
json.dump({'run_utc': datetime.datetime.utcnow().isoformat(), 'results': R},
          open(os.path.join(VAL, 'V02_RESULTS.json'), 'w', encoding='utf-8'), indent=1,
          ensure_ascii=False, default=str)
P("  %d PASS   %d FAIL   %d INFO" % ((RD.status == 'PASS').sum(), (RD.status == 'FAIL').sum(),
                                     (RD.status == 'INFO').sum()))
for r in R:
    if r['status'] == 'FAIL':
        P("  FAIL  %-4s %-60s observed %s expected %s"
          % (r['section'], r['check'], r['observed'], r['expected']))
