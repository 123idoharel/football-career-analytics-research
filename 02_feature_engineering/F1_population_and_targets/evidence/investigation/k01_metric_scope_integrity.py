# -*- coding: utf-8 -*-
"""INVESTIGATION K01 (brief section 4 / D4 extended) - does the competition fold reach the METRICS?

The approved correction moved the >=900-minute destination condition onto in-scope minutes, because
s06_club_seasons folds a club-season's competitions and keeps ONE representative in_scope flag. The
brief now asks the harder question: does the same fold contaminate the professional metric VALUES -
source performance, the historical slots and the destination targets - and not merely eligibility?

The claim under test is structural: every metric-bearing panel is built from s01_spells, and s01 reads
ONLY the approved competition exports, so competition filtering precedes every aggregation. A
structural claim is not evidence. This script tests it against the ORIGINAL competition-level export
files, on the observations where it would fail most visibly: the admitted arrivals whose source or
destination club-season also holds football outside the approved scope.

Five verifications, each against the raw CSVs:
  V1  s01's competition universe is exactly the approved scope.
  V2  for every admitted arrival whose destination club-season carries out-of-scope minutes, the
      stored destination TARGET values are reproduced from the approved rows alone, and differ from
      what the full consolidated record would give.
  V3  the same for the source spell, which fills slot s1.
  V4  the same for the historical slots s2..s5, which read the player-season panel.
  V5  the contextual labels - representative competition, tier, tier_best, primary position - are
      examined for the same fold, because those are NOT taken from s01.

Writes investigation/out/k01_*.csv
READ-ONLY on every source.
"""
import os, re, sys, glob, json
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD   = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
os.makedirs(OUT, exist_ok=True)
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-64s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer, float)) and not
                            isinstance(got, bool) else got, note))

LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition); TIER = dict(zip(LG.competition, LG.tier))

# the 36 approved destination targets, by position
TGT = {
 'GK': ['Conceded goals per 90', 'Shots against per 90', 'Exits per 90', 'Accurate passes, %',
        'Passes per 90', 'Forward passes per 90'],
 'DEF': ['Accurate passes, %', 'Progressive passes per 90', 'Passes per 90',
         'Forward passes per 90', 'Defensive duels per 90', 'Defensive duels won, %',
         'Aerial duels per 90', 'Aerial duels won, %', 'Interceptions per 90',
         'Sliding tackles per 90'],
 'MID': ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
         'Key passes per 90', 'Smart passes per 90', 'Progressive runs per 90',
         'Defensive duels per 90', 'Defensive duels won, %', 'Interceptions per 90',
         'Duels won, %'],
 'FWD': ['xG per 90', 'Goals per 90', 'Shots per 90', 'Touches in box per 90', 'xA per 90',
         'Key passes per 90', 'Dribbles per 90', 'Progressive runs per 90',
         'Offensive duels per 90', 'Offensive duels won, %']}
TGT_ALL = sorted(set().union(*[set(v) for v in TGT.values()]))

# ------------------------------------------------------------------ V1. s01's competition universe
P("\n=== V1. the competition universe of the metric-bearing layer ===")
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'wy', 'season', 'comp', 'club', 'minutes', 'matches',
                              'tier', 'src_file'] + TGT_ALL)
u = set(S1.comp)
rec('distinct competitions present in s01_spells', len(u))
rec('  of those, outside the approved scope', len(u - SCOPE),
    'must be 0 - s01 filters the FILE before reading it')
rec('s01 spells whose competition is outside the approved scope',
    int((~S1.comp.isin(SCOPE)).sum()), 'must be 0')
rec('s01 spells whose competition has no approved tier', int(S1.tier.isna().sum()), 'must be 0')
# every export file s01 read must name an approved competition
rec('distinct export files behind s01_spells', S1.src_file.nunique())

# ------------------------------------------------------------------ the affected observations
P("\n=== the observations where the fold could bite ===")
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
AD = A[A.in_primary_dataset].copy()
rec('admitted destination-performance observations', len(AD))
AD['oos_d'] = AD.minutes_d - AD.minutes_scope_d
AD['oos_s'] = AD.minutes_s - AD.minutes_scope_s
tgt_d = AD[AD.oos_d > 0.5]
tgt_s = AD[AD.oos_s > 0.5]
rec('  whose DESTINATION club-season also holds out-of-scope football', len(tgt_d))
rec('  whose SOURCE club-season also holds out-of-scope football', len(tgt_s))
rec('  out-of-scope minutes inside those destination spells', float(tgt_d.oos_d.sum()))
rec('  out-of-scope minutes inside those source spells', float(tgt_s.oos_s.sum()))

# the player-seasons behind the historical slots, for V4
D = pd.read_parquet(os.path.join(CORE, 's02_depth.parquet'))
C6 = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                     columns=['pid', 'season', 'club', 'comp', 'minutes', 'in_scope'])
oos_ps = (C6[~C6.in_scope].groupby(['pid', 'season']).minutes.sum())
PS = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'minutes', 'matches', 'n_comps'] + TGT_ALL)
PS = PS.join(oos_ps.rename('oos_minutes'), on=['pid', 'season'])
PS['oos_minutes'] = PS.oos_minutes.fillna(0.0)
rec('eligible player-seasons that also hold out-of-scope football',
    int((PS.oos_minutes > 0.5).sum()))

# which (pid, season, club) triples must be reconstructed from the raw exports
need = set()
for p, s, c in zip(tgt_d.pid, tgt_d.season_d, tgt_d.club_d): need.add((p, int(s), c))
for p, s, c in zip(tgt_s.pid, tgt_s.season_s, tgt_s.club_s): need.add((p, int(s), c))
need_ps = set()
sl = [c for c in D.columns if c.startswith('slot_s')]
AD_ps = AD[['pid'] + []].copy()
Dm = D.rename(columns={'season': 'season_s'})
M = AD[['pid', 'season_s']].drop_duplicates().merge(Dm[['pid', 'season_s'] + sl],
                                                    on=['pid', 'season_s'], how='left')
for c in sl[1:]:
    for p, y in zip(M.pid, M[c]):
        if pd.notna(y): need_ps.add((p, int(y)))
need_ps = {(p, y) for p, y in need_ps
           if float(PS.set_index(['pid', 'season']).oos_minutes.get((p, y), 0.0) or 0.0) > 0.5} \
    if False else need_ps
POOS = PS[PS.oos_minutes > 0.5].set_index(['pid', 'season'])
need_ps = {k for k in need_ps if k in POOS.index}
rec('historical slot player-seasons that hold out-of-scope football', len(need_ps))
rec('distinct (player, season, club) spells to rebuild from the raw exports', len(need))

S1x = S1.set_index(['pid', 'season', 'club'])
wy_of = dict(zip(S1.pid, S1.wy))
pids = {p for p, _, _ in need} | {p for p, _ in need_ps}
P("  players to extract: %s" % F(len(pids)))

# ------------------------------------------------------------------ raw extraction
P("\n=== reading the ORIGINAL competition-level exports for those players ===")
PID = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'), columns=['pid', 'wy'])
WY = set(PID[PID.pid.isin(pids)].wy.astype(str))
P("  wyscout ids: %s" % F(len(WY)))
NEEDC = ['Wyscout id', 'Team', 'Team within selected timeframe', 'Minutes played',
         'Matches played', 'Primary position'] + TGT_ALL
# the numerator/denominator partners the percentage targets are rebuilt from
SPECIAL = {'Accurate passes, %': 'Passes per 90', 'Defensive duels won, %': 'Defensive duels per 90',
           'Aerial duels won, %': 'Aerial duels per 90', 'Duels won, %': 'Duels per 90',
           'Offensive duels won, %': 'Offensive duels per 90'}
NEEDC += list(SPECIAL.values())
NEEDC = sorted(set(NEEDC))
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
CACHE = os.path.join(OUT, 'k01_raw_extract.parquet')
rows = []
nf = 0
if os.path.exists(CACHE):
    _c = pd.read_parquet(CACHE)
    # the cache is only usable if it already covers every player this run needs - the admitted
    # population changes between rebuilds, and silently reusing a short cache would understate the
    # verification
    if WY <= set(_c.wy.astype(str)):
        RAW = _c
        nf = int(RAW.src_file.nunique())
        P("  reusing the cached raw extract (%s rows, %s files)" % (F(len(RAW)), F(nf)))
        rows = None
    else:
        P("  the cached extract is missing %s of the players this run needs - rescanning"
          % F(len(WY - set(_c.wy.astype(str)))))
        del _c
for f in ([] if rows is None else sorted(glob.glob(os.path.join(CD, '*.csv')))):
    stem = os.path.splitext(os.path.basename(f))[0]
    m = pat2.match(stem)
    if m: comp, y1 = m.group(1), 2000 + int(m.group(2))
    else:
        m = pat1.match(stem)
        if not m: continue
        comp, y1 = m.group(1), int(m.group(2))
    if y1 > 2025: continue
    d = pd.read_csv(f, usecols=lambda c: c in NEEDC, encoding='utf-8-sig', low_memory=False)
    if 'Wyscout id' not in d.columns: continue
    d['wy'] = d['Wyscout id'].astype('Int64').astype(str)
    d = d[d.wy.isin(WY)]
    nf += 1
    if not len(d): continue
    for c in NEEDC:
        if c not in d.columns: d[c] = np.nan
    d = d[NEEDC + ['wy']].copy()
    d['comp'] = comp; d['season'] = int(y1); d['src_file'] = os.path.basename(f)
    d['in_scope'] = comp in SCOPE
    rows.append(d)
W2P = dict(zip(PID.wy.astype(str), PID.pid))
if rows is not None:
    RAW = pd.concat(rows, ignore_index=True); del rows
    for c in NEEDC:
        if c not in ('Team', 'Team within selected timeframe', 'Primary position'):
            RAW[c] = pd.to_numeric(RAW[c], errors='coerce')
    RAW['club'] = RAW['Team within selected timeframe'].fillna(RAW['Team'])
    RAW = RAW.rename(columns={'Minutes played': 'minutes', 'Matches played': 'matches'})
    RAW['pid'] = RAW.wy.map(W2P)
    # the approved duplicate-spell rule, exactly as s01 applies it - on the CANONICAL player, because
    # s01 de-duplicates after the identity remap, and two wyscout ids can resolve to one pid
    RAW = (RAW.sort_values(['minutes', 'matches'], ascending=False)
              .drop_duplicates(['pid', 'season', 'comp', 'club'], keep='first'))
    RAW.to_parquet(CACHE, index=False, compression='zstd')
P("  files scanned %s   raw competition-level rows for those players: %s" % (F(nf), F(len(RAW))))
rec('raw rows in an approved competition', int(RAW.in_scope.sum()))
rec('raw rows outside the approved scope', int((~RAW.in_scope).sum()))

# ------------------------------------------------------------------ the approved aggregation
ACCL = []            # none of the 25 targets is an accumulator
def agg_rows(d, cols):
    """section 7.8 aggregation over the given raw rows, for the target columns only."""
    out = {}
    mn = d.minutes.fillna(0.0)
    out['minutes'] = float(mn.sum()); out['matches'] = float(d.matches.fillna(0).sum())
    for c in cols:
        if c.endswith(', %'):
            p = SPECIAL.get(c)
            den = (d[p] * mn / 90.0).where(d[c].notna())
            num = d[c] / 100.0 * den
            dn = den.sum(min_count=1)
            out[c] = float(100.0 * num.sum(min_count=1) / dn) if dn and dn > 0 else np.nan
        else:
            num = float((d[c].fillna(0.0) * mn).sum())
            den = float((d[c].notna() * mn).sum())
            out[c] = num / den if den > 0 else np.nan
    return out

def compare(label, keys, grain, stored, cols_by_key, tol=1e-3):
    """rebuild each key from the raw rows, in scope and consolidated, and compare with what is stored."""
    res = []
    for key in sorted(keys):
        if grain == 'spell':
            p, y, c = key
            d = RAW[(RAW.pid == p) & (RAW.season == y) & (RAW.club == c)]
        else:
            p, y = key
            d = RAW[(RAW.pid == p) & (RAW.season == y)]
        if not len(d): continue
        ins = d[d.in_scope]
        cols = cols_by_key(key)
        a = agg_rows(ins, cols) if len(ins) else {}
        b = agg_rows(d, cols)
        try:
            st = stored.loc[key]
        except KeyError:
            continue
        for c in cols:
            sv = float(st[c]) if c in st.index and pd.notna(st[c]) else np.nan
            av = a.get(c, np.nan); bv = b.get(c, np.nan)
            def close(x, y):
                if pd.isna(x) and pd.isna(y): return True
                if pd.isna(x) or pd.isna(y): return False
                return abs(x - y) <= tol * max(1.0, abs(y))
            res.append({'level': label, 'key': '|'.join(str(k) for k in key), 'metric': c,
                        'stored': sv, 'in_scope_only': av, 'all_competitions': bv,
                        'matches_in_scope': close(sv, av),
                        'matches_all_competitions': close(sv, bv),
                        'scope_filter_changes_the_value': not close(av, bv)})
    return pd.DataFrame(res)

# ------------------------------------------------------------------ V2/V3. the spell panel
P("\n=== V2/V3. destination targets and the source slot, against the raw exports ===")
SP = pd.read_parquet(os.path.join(CORE, 's09_spell_panel.parquet'))
SPi = SP.set_index(['pid', 'season', 'club'])
pos_of = dict(zip(AD.obs_id, AD.pos))
keys_d = {}
for r in tgt_d.itertuples():
    keys_d[(r.pid, int(r.season_d), r.club_d)] = TGT[r.pos]
keys_s = {}
for r in tgt_s.itertuples():
    keys_s[(r.pid, int(r.season_s), r.club_s)] = TGT[r.pos]
R2 = compare('destination_target', set(keys_d), 'spell', SPi, lambda k: keys_d[k])
R3 = compare('source_slot_s1', set(keys_s), 'spell', SPi, lambda k: keys_s[k])
for lab, R in (('destination targets', R2), ('source slot s1', R3)):
    if not len(R):
        rec('%s - comparisons made' % lab, 0, 'no affected spell found'); continue
    rec('%s - metric values compared' % lab, len(R))
    rec('  reproduced from the APPROVED rows alone' % (), int(R.matches_in_scope.sum()),
        '%.1f%%' % (100.0 * R.matches_in_scope.mean()))
    rec('  equal to the CONSOLIDATED all-competition value', int(R.matches_all_competitions.sum()),
        'these are the values where the two readings coincide')
    rec('  where the scope filter genuinely changes the value',
        int(R.scope_filter_changes_the_value.sum()))
    bad = R[~R.matches_in_scope]
    rec('  NOT reproduced from the approved rows - CONTAMINATED', len(bad),
        'must be 0' if not len(bad) else 'INVESTIGATE')

# ------------------------------------------------------------------ V4. the historical slots
P("\n=== V4. historical slots s2..s5, against the raw exports ===")
PSi = PS.set_index(['pid', 'season'])
keys_p = {k: TGT_ALL for k in need_ps}
R4 = compare('historical_slot', set(keys_p), 'player_season', PSi, lambda k: TGT_ALL)
if len(R4):
    rec('historical slot metric values compared', len(R4))
    rec('  reproduced from the APPROVED rows alone', int(R4.matches_in_scope.sum()),
        '%.1f%%' % (100.0 * R4.matches_in_scope.mean()))
    rec('  where the scope filter genuinely changes the value',
        int(R4.scope_filter_changes_the_value.sum()))
    rec('  NOT reproduced - CONTAMINATED', int((~R4.matches_in_scope).sum()), 'must be 0')
    mm = R4[~R4.matches_in_scope]
    if len(mm):
        P("\n  the mismatches, examined individually:")
        for r in mm.itertuples():
            p, y = r.key.split('|'); y = int(y)
            d = RAW[(RAW.pid == p) & (RAW.season == y)]
            ins = d[d.in_scope]
            P("    %-22s %-30s stored %10.4f  approved-only %10.4f  all %10.4f"
              % (r.key, r.metric[:30], r.stored, r.in_scope_only, r.all_competitions))
            P("        approved rows: %s" % [(q.comp, q.club, float(q.minutes or 0))
                                             for q in ins.itertuples()])
            s1rows = S1[(S1.pid == p) & (S1.season == y)]
            P("        s01 rows     : %s" % [(q.comp, q.club, float(q.minutes or 0))
                                             for q in s1rows.itertuples()])
        mm.to_csv(os.path.join(OUT, 'k01_slot_mismatches.csv'), index=False, encoding='utf-8-sig')

ALL = pd.concat([R2, R3, R4], ignore_index=True)
ALL.to_csv(os.path.join(OUT, 'k01_metric_verification.csv'), index=False, encoding='utf-8-sig')
P("  wrote k01_metric_verification.csv (%s comparisons)" % F(len(ALL)))

# ------------------------------------------------------------------ V5. the contextual labels
P("\n=== V5. the contextual labels, which are NOT taken from s01 ===")
# comp / tier / tier_best / pos_primary on the arrival rows come from s06's representative fold:
# the competition with the most minutes in the consolidated club-season, in scope or not.
AD['comp_d_in_scope'] = AD.comp_d.isin(SCOPE)
AD['comp_s_in_scope'] = AD.comp_s.isin(SCOPE)
rec('admitted observations whose representative DESTINATION competition is out of scope',
    int((~AD.comp_d_in_scope).sum()), 'ctx_dst_competition / ctx_dst_tier')
rec('admitted observations whose representative SOURCE competition is out of scope',
    int((~AD.comp_s_in_scope).sum()), 'ctx_src_competition / ctx_src_tier')
rec('  of those destination cases, tier_d is therefore missing',
    int((~AD.comp_d_in_scope & AD.tier_d.isna()).sum()))
# tier_best is the MIN tier over the fold; out-of-scope competitions carry no tier, so they cannot
# lower it - but that is an accident of the mapping, so it is measured rather than assumed
S1t = S1.groupby(['pid', 'season', 'club']).tier.min().rename('tier_best_scope')
AD = AD.join(S1t, on=['pid', 'season_d', 'club_d'])
rec('admitted observations where tier_best_d differs from the in-scope best tier',
    int((AD.tier_best_d.astype('Float32') != AD.tier_best_scope.astype('Float32')).fillna(False).sum()))
# the true in-scope representative competition: the approved competition with the most minutes
S1r = (S1.sort_values('minutes').groupby(['pid', 'season', 'club']).tail(1)
       .set_index(['pid', 'season', 'club'])[['comp']].rename(
           columns={'comp': 'comp_scope_repr'}))
AD = AD.join(S1r, on=['pid', 'season_d', 'club_d'])
diff = AD[AD.comp_scope_repr.notna() & (AD.comp_scope_repr != AD.comp_d)]
rec('admitted observations whose representative destination competition is NOT the approved one',
    len(diff), 'the fold picked an out-of-scope or lower-minute competition')
diff[['obs_id', 'pid', 'season_d', 'club_d', 'comp_d', 'comp_scope_repr', 'minutes_d',
      'minutes_scope_d', 'n_comps_d', 'tier_d', 'pos']].to_csv(
    os.path.join(OUT, 'k01_ctx_competition_mislabel.csv'), index=False, encoding='utf-8-sig')
S1rs = S1r.rename(columns={'comp_scope_repr': 'comp_scope_repr_s'})
AD = AD.join(S1rs, on=['pid', 'season_s', 'club_s'])
diffs = AD[AD.comp_scope_repr_s.notna() & (AD.comp_scope_repr_s != AD.comp_s)]
rec('admitted observations whose representative SOURCE competition is NOT the approved one',
    len(diffs))
pd.concat([
    diff.assign(side='destination')[['obs_id', 'pid', 'side', 'season_d', 'club_d', 'comp_d',
                                     'comp_scope_repr', 'n_comps_d']].rename(
        columns={'season_d': 'season', 'club_d': 'club', 'comp_d': 'stored_comp',
                 'comp_scope_repr': 'approved_comp', 'n_comps_d': 'n_comps'}),
    diffs.assign(side='source')[['obs_id', 'pid', 'side', 'season_s', 'club_s', 'comp_s',
                                 'comp_scope_repr_s', 'n_comps_s']].rename(
        columns={'season_s': 'season', 'club_s': 'club', 'comp_s': 'stored_comp',
                 'comp_scope_repr_s': 'approved_comp', 'n_comps_s': 'n_comps'})],
    ignore_index=True).to_csv(os.path.join(OUT, 'k01_ctx_mislabel_all.csv'),
                              index=False, encoding='utf-8-sig')

# a concrete worked example, as the brief asks
P("\n  worked examples - a club-season holding approved and excluded football side by side:")
shown = 0
for r in tgt_d.sort_values('oos_d', ascending=False).itertuples():
    d = RAW[(RAW.pid == r.pid) & (RAW.season == int(r.season_d)) & (RAW.club == r.club_d)]
    if not len(d) or d.in_scope.all(): continue
    P("    %s  %s  %s" % (r.pid, r.season_d, r.club_d))
    for q in d.sort_values('minutes', ascending=False).itertuples():
        P("        %-42s %-9s %6.0f min  %3.0f mp   %s"
          % (q.comp[:42], 'APPROVED' if q.in_scope else 'EXCLUDED', q.minutes or 0,
             q.matches or 0, q.src_file))
    cols = TGT[r.pos][:3]
    a = agg_rows(d[d.in_scope], cols); b = agg_rows(d, cols)
    try: st = SPi.loc[(r.pid, int(r.season_d), r.club_d)]
    except KeyError: st = None
    for c in cols:
        P("        %-34s stored %9.3f | approved only %9.3f | all competitions %9.3f"
          % (c[:34], float(st[c]) if st is not None and pd.notna(st[c]) else float('nan'),
             a.get(c, float('nan')), b.get(c, float('nan'))))
    shown += 1
    if shown >= 3: break

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'k01_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote k01_checks.csv")
