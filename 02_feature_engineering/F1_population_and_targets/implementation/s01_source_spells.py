# -*- coding: utf-8 -*-
"""STAGE 1 / s01 - the SPELL-LEVEL source layer.

Reads the authoritative Combined Data exports for the 131 approved competitions, seasons
2015-2025, applies the approved identity rule and the 595 adjudicated exceptions, and the
approved duplicate-spell rule. Writes ONE row per (pid, season, competition, club) spell,
carrying every performance column, the economic columns and the contextual columns.

This is the provenance layer required by the Stage-1 brief section 4: no aggregation is
performed here, so any later consolidation can be reconstructed from these records.

Binding specification: FEATURE_ENGINEERING_REVIEW.md revision 10, sections 2.1-2.6.
Reused logic: measurement/revision9/p01_pop.py and p03_panel.py (verified against the
Professional Level Index reconciliation gate - all 15 checkpoints).

READ-ONLY on every source. Writes only under stage_01_data_construction/.
"""
import os, re, sys, glob, json, hashlib, datetime
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD   = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
REF  = os.path.join(STG, 'reference')
LOGS = os.path.join(STG, 'logs')
for d in (CORE, REF, LOGS): os.makedirs(d, exist_ok=True)

def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')

GATE = {'files': 1290, 'src_rows': 632231, 'wy': 163531, 'pid_after_exc': 162095,
        'club_fallback': 93, 'dup_spells': 2012, 'spells': 629633,
        'player_seasons': 589542, 'screened': 427782, 'screened_pl': 112159,
        'eligible': 427558, 'eligible_pl': 111935}
LOG = {'script': 's01_source_spells.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'gate_expected': GATE, 'observed': {}, 'checks': []}
def chk(name, got, exp=None):
    ok = (exp is None) or (got == exp)
    LOG['observed'][name] = int(got) if isinstance(got, (int, np.integer)) else got
    LOG['checks'].append({'check': name, 'observed': got, 'expected': exp,
                          'status': 'MATCH' if ok else ('INFO' if exp is None else 'DIFF')})
    P("  %-28s %14s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got,
                           '' if exp is None else ('[gate %s]%s' % (F(exp), '' if ok else '  <-- DIFF'))))

# ------------------------------------------------------------------ 1. scope
LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition); TIER = dict(zip(LG.competition, LG.tier))
CTRY = dict(zip(LG.competition, LG.country)) if 'country' in LG.columns else {}
SW = pd.read_csv(os.path.join(HO, 'season_windows.csv'), encoding='utf-8-sig')
SW = SW[SW.in_scope == True]
# Keyed on the FILE, which is season_windows.csv's own key. Three competitions carry BOTH a
# European-format and a calendar-format export for the same season label - Argentina LPF 2016,
# Argentina Primera Nacional 2016 and V.League 1 2023, the seasons in which those leagues changed
# calendar - so a (competition, season) key silently collides and attaches the wrong window.
WIN = {r.file: (r.season_start, r.season_end, r.fmt) for r in SW.itertuples()}
DUPKEY = SW[SW.duplicated(['competition', 'season'], keep=False)]
P("competition-seasons served by two exports: %d files  %s"
  % (len(DUPKEY), sorted(set(zip(DUPKEY.competition, DUPKEY.season)))))
P("scope: %d competitions, %d in-scope competition-seasons" % (len(SCOPE), len(SW)))

# ------------------------------------------------------------------ 2. columns
hdr = pd.read_csv(os.path.join(CD, '1. HNL 24-25.csv'), nrows=0, encoding='utf-8-sig')
ALL = list(hdr.columns)
PERF = ALL[19:25] + ALL[31:125]                      # exactly p03_panel.py's definition
IDC  = ['Player', 'Wyscout id', 'tm_id', 'Team', 'Team within selected timeframe',
        'Primary position', 'Position', 'Minutes played', 'Matches played']
CTX  = ['Age', 'Birthday', 'Height', 'Weight', 'Foot', 'Birth country', 'Passport country',
        'Contract expires', 'On loan']
ECO  = ['mv_start_eur', 'mv_start_date', 'mv_end_eur', 'mv_end_date']
NEED = IDC + CTX + ECO + PERF
P("performance columns: %d   contextual: %d   economic: %d" % (len(PERF), len(CTX), len(ECO)))

# ------------------------------------------------------------------ 3. read
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
rows, kept, skipped = [], 0, 0
for f in sorted(glob.glob(os.path.join(CD, '*.csv'))):
    stem = os.path.splitext(os.path.basename(f))[0]
    m = pat2.match(stem)
    if m: comp, y1 = m.group(1), 2000 + int(m.group(2))
    else:
        m = pat1.match(stem)
        if not m: skipped += 1; continue
        comp, y1 = m.group(1), int(m.group(2))
    if comp not in SCOPE: skipped += 1; continue
    if y1 > 2025: skipped += 1; continue
    d = pd.read_csv(f, usecols=lambda c: c in NEED, encoding='utf-8-sig', low_memory=False)
    for c in NEED:
        if c not in d.columns: d[c] = np.nan
    d = d[NEED]; d['comp'] = comp; d['season'] = np.int16(y1)
    d['src_file'] = os.path.basename(f)
    rows.append(d); kept += 1
P("files read: %d   (skipped out-of-scope/2026: %d)" % (kept, skipped))
chk('in_scope_files', kept, GATE['files'])

X = pd.concat(rows, ignore_index=True); del rows
chk('in_scope_source_rows', len(X), GATE['src_rows'])

for c in PERF + ['Minutes played', 'Matches played', 'Age', 'Height', 'Weight',
                 'mv_start_eur', 'mv_end_eur']:
    X[c] = pd.to_numeric(X[c], errors='coerce').astype('float32')
X['wy'] = X['Wyscout id'].astype('Int64').astype(str)
chk('distinct_wyscout_ids', X.wy.nunique(), GATE['wy'])

# ------------------------------------------------------------------ 4. identity
tm = X.loc[X.tm_id.notna(), ['wy', 'tm_id']].drop_duplicates()
chk('wy_with_two_tm_ids', int((tm.groupby('wy').tm_id.nunique() > 1).sum()), None)
TM = dict(zip(tm.wy, tm.tm_id.astype('Int64').astype(str)))
EX = pd.read_csv(os.path.join(HO, 'identity_exceptions.csv'), encoding='utf-8-sig')
EX['wy'] = EX.wyscout_id.astype('Int64').astype(str)
chk('identity_exceptions_total', len(EX), 595)
RM = dict(zip(EX.loc[EX.status == 'REMAP', 'wy'], EX.loc[EX.status == 'REMAP', 'production_player_id'].astype(str)))
EXCL = set(EX.loc[EX.status == 'EXCLUDE', 'wy'])
chk('exceptions_REMAP', len(RM), None); chk('exceptions_EXCLUDE', len(EXCL), None)
chk('rows_dropped_by_EXCLUDE', int(X.wy.isin(EXCL).sum()), None)
X = X[~X.wy.isin(EXCL)].copy()
X['pid'] = ['TM' + TM[w] if w in TM else 'WY' + w for w in X.wy]
X['pid'] = np.where(X.wy.isin(RM), X.wy.map(RM), X.pid)
chk('players_after_rule_and_exceptions', X.pid.nunique(), GATE['pid_after_exc'])

# ------------------------------------------------------------------ 5. club and spells
nfall = int(X['Team within selected timeframe'].isna().sum())
chk('club_fallback_to_Team', nfall, GATE['club_fallback'])
X['club'] = X['Team within selected timeframe'].fillna(X['Team'])
n0 = len(X)
X = (X.sort_values(['Minutes played', 'Matches played'], ascending=False)
       .drop_duplicates(['pid', 'season', 'comp', 'club'], keep='first'))
chk('duplicate_spells_dropped', n0 - len(X), GATE['dup_spells'])
chk('spells', len(X), GATE['spells'])

# the duplicate export column (section 7.8) - verified, then dropped
a, b = X['Aerial duels per 90'], X['Aerial duels per 90.1']
m = a.notna() & b.notna()
chk('aerial_dup_both_present', int(m.sum()), None)
chk('aerial_dup_identical', int((a[m] == b[m]).sum()), None)
X = X.drop(columns=['Aerial duels per 90.1'])

# ------------------------------------------------------------------ 6. context
X['tier'] = X['comp'].map(TIER).astype('float32')
w = [WIN.get(f, (None, None, None)) for f in X.src_file]
X['season_start'] = [t[0] for t in w]
X['season_end']   = [t[1] for t in w]
X['fmt']          = [t[2] for t in w]
chk('spells_with_season_window', int(X.season_start.notna().sum()), len(X))
chk('spells_from_a_shared_season_label_export',
    int(X.src_file.isin(set(DUPKEY.file)).sum()), None)
chk('spells_with_tier', int(X.tier.notna().sum()), len(X))
chk('spell_minutes_ge_450', int((X['Minutes played'] >= 450).sum()), None)
chk('spells_with_mv_end', int(X.mv_end_eur.notna().sum()), None)

# ------------------------------------------------------------------ 7. write
X = X.rename(columns={'Minutes played': 'minutes', 'Matches played': 'matches',
                      'Primary position': 'pos_primary', 'Position': 'pos_list',
                      'Age': 'age', 'Height': 'height', 'Weight': 'weight',
                      'Foot': 'foot', 'Birthday': 'birthday', 'Player': 'player_name',
                      'Birth country': 'birth_country', 'Passport country': 'passport_country',
                      'Contract expires': 'contract_expires', 'On loan': 'on_loan'})
X = X.drop(columns=['Wyscout id', 'Team', 'Team within selected timeframe'])
FIRST = ['pid', 'wy', 'tm_id', 'player_name', 'season', 'comp', 'club', 'tier', 'fmt',
         'season_start', 'season_end', 'src_file', 'minutes', 'matches',
         'pos_primary', 'pos_list', 'age', 'birthday', 'height', 'weight', 'foot',
         'birth_country', 'passport_country', 'contract_expires', 'on_loan',
         'mv_start_eur', 'mv_start_date', 'mv_end_eur', 'mv_end_date']
X = X[FIRST + [c for c in X.columns if c not in FIRST]]
out = os.path.join(CORE, 's01_spells.parquet')
X.to_parquet(out, index=False, compression='zstd')
P("saved %s  (%.1f MB, %s rows x %d cols)"
  % (os.path.basename(out), os.path.getsize(out) / 1e6, F(len(X)), X.shape[1]))
LOG['output'] = {'path': 'data/_core/s01_spells.parquet', 'rows': int(len(X)),
                 'cols': int(X.shape[1]), 'bytes': int(os.path.getsize(out)),
                 'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest()}
LOG['performance_columns'] = [c for c in PERF if c != 'Aerial duels per 90.1']
json.dump(LOG, open(os.path.join(LOGS, 's01_source_spells.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("\nchecks: %d MATCH, %d INFO, %d DIFF"
  % (sum(1 for c in LOG['checks'] if c['status'] == 'MATCH'),
     sum(1 for c in LOG['checks'] if c['status'] == 'INFO'), len(bad)))
for c in bad: P("  DIFF %s: observed %s expected %s" % (c['check'], c['observed'], c['expected']))
