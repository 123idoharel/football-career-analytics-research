# -*- coding: utf-8 -*-
"""STAGE 1 / s03 - the resolved season-end valuation panel.

Section 4.3: a player-season-label cell may hold more than one valuation row, because a player
can appear in two competitions with different calendars. The APPROVED resolution is: keep the
row from the competition in which the player played the MOST MINUTES that season; ties broken by
the later season end, then by league name. Applied identically to anchors and to targets.

Section 4.7 / 4.4: anchors are restricted to the 131 approved competitions, but TARGET valuations
are NOT restricted to the common league scope. This panel therefore spans EVERY Combined Data
export, so that a target at season label Y+H can be found for a player who left the scope.

`mv_end_eur` is the approved season-end representation (section 4.1). No valuation-date exclusion,
no timestamp window and no alternative valuation-selection rule is introduced.

Output: data/_core/s03_valuations.parquet  one row per (pid, season label)
READ-ONLY on every source.
"""
import os, re, sys, glob, json, hashlib, datetime
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD   = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's03_valuations.py', 'run_utc': datetime.datetime.utcnow().isoformat(), 'checks': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-34s %12s %s" % (n, F(g), '' if e is None else '[expect %s]%s'
                           % (F(e), '' if g == e else '  <-- DIFF')))

LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition)
SW = pd.read_csv(os.path.join(HO, 'season_windows.csv'), encoding='utf-8-sig')
# keyed on the FILE: three competition-seasons are served by two exports (see s01)
KNOWN_END = {r.file: r.season_end for r in SW.itertuples()}

COLS = ['Wyscout id', 'tm_id', 'Minutes played', 'Matches played',
        'mv_start_eur', 'mv_start_date', 'mv_end_eur', 'mv_end_date', 'Age']
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
rows, nf, nout = [], 0, 0
for f in sorted(glob.glob(os.path.join(CD, '*.csv'))):
    stem = os.path.splitext(os.path.basename(f))[0]
    m = pat2.match(stem); fmt = 'european'
    if m: comp, y1 = m.group(1), 2000 + int(m.group(2))
    else:
        m = pat1.match(stem); fmt = 'calendar'
        if not m: continue
        comp, y1 = m.group(1), int(m.group(2))
    if y1 > 2025: continue
    d = pd.read_csv(f, usecols=lambda c: c in COLS, encoding='utf-8-sig', low_memory=False)
    for c in COLS:
        if c not in d.columns: d[c] = np.nan
    d = d[COLS]; d['comp'] = comp; d['season'] = np.int16(y1); d['fmt'] = fmt
    d['in_scope'] = comp in SCOPE; d['src_file'] = os.path.basename(f)
    rows.append(d); nf += 1
    if comp not in SCOPE: nout += 1
P("files read: %d  (of which outside the 131-competition scope: %d)" % (nf, nout))
V = pd.concat(rows, ignore_index=True); del rows
chk('source_rows_all_competitions', len(V))
chk('source_rows_in_scope', int(V.in_scope.sum()))

for c in ['Minutes played', 'Matches played', 'mv_start_eur', 'mv_end_eur', 'Age']:
    V[c] = pd.to_numeric(V[c], errors='coerce').astype('float32')
V['wy'] = V['Wyscout id'].astype('Int64').astype(str)

# identity: the same rule and exceptions as s01
tm = V.loc[V.tm_id.notna(), ['wy', 'tm_id']].drop_duplicates()
TM = dict(zip(tm.wy, tm.tm_id.astype('Int64').astype(str)))
EX = pd.read_csv(os.path.join(HO, 'identity_exceptions.csv'), encoding='utf-8-sig')
EX['wy'] = EX.wyscout_id.astype('Int64').astype(str)
RM = dict(zip(EX.loc[EX.status == 'REMAP', 'wy'], EX.loc[EX.status == 'REMAP', 'production_player_id'].astype(str)))
EXCL = set(EX.loc[EX.status == 'EXCLUDE', 'wy'])
V = V[~V.wy.isin(EXCL)].copy()
V['pid'] = ['TM' + TM[w] if w in TM else 'WY' + w for w in V.wy]
V['pid'] = np.where(V.wy.isin(RM), V.wy.map(RM), V.pid)
chk('players_all_competitions', V.pid.nunique())

# season end, for the tie-break and for the section 4.4 correspondence check
V['season_end'] = [KNOWN_END.get(f) for f in V.src_file]
inferred = V.season_end.isna()
V.loc[inferred, 'season_end'] = np.where(
    V.loc[inferred, 'fmt'].values == 'european',
    [('%d-06-30' % (s + 1)) for s in V.loc[inferred, 'season']],
    [('%d-12-31' % s) for s in V.loc[inferred, 'season']])
chk('rows_with_a_published_season_window', int((~inferred).sum()))
chk('rows_with_an_inferred_season_window', int(inferred.sum()))
# the inference is checked against the published windows where both exist
both = V[~inferred].copy()
exp = np.where(both.fmt.values == 'european',
               [('%d-06-30' % (s + 1)) for s in both.season], [('%d-12-31' % s) for s in both.season])
chk('published_windows_the_inference_reproduces', int((both.season_end.values == exp).sum()), len(both))

# ---------------------------------------------------------------- resolve the cell
Vv = V[V.mv_end_eur.notna()].copy()
chk('rows_carrying_a_season_end_valuation', len(Vv))
chk('player_season_cells_with_a_valuation', Vv.groupby(['pid', 'season']).ngroups, 471472)
multi = Vv.groupby(['pid', 'season']).size()
chk('cells_holding_more_than_one_row', int((multi > 1).sum()))
agree = (Vv.groupby(['pid', 'season']).mv_end_eur.nunique() == 1)
chk('multi_row_cells_where_every_row_agrees', int((agree & (multi > 1)).sum()))
Vv['mn'] = Vv['Minutes played'].fillna(0.0)
R = (Vv.sort_values(['mn', 'season_end', 'comp'], ascending=[False, False, True])
       .drop_duplicates(['pid', 'season'], keep='first'))
chk('resolved_cells', len(R), int(Vv.groupby(['pid', 'season']).ngroups))
assert R.groupby(['pid', 'season']).size().max() == 1

R = R.rename(columns={'Minutes played': 'val_minutes', 'Age': 'val_age'})
R = R[['pid', 'season', 'mv_end_eur', 'mv_end_date', 'mv_start_eur', 'mv_start_date',
       'comp', 'in_scope', 'fmt', 'season_end', 'val_minutes', 'val_age']]
R = R.rename(columns={'comp': 'val_comp', 'in_scope': 'val_comp_in_scope'})
chk('resolved_cells_inside_the_scope', int(R.val_comp_in_scope.sum()))
P("  share inside the common scope: %.2f%%" % (100 * R.val_comp_in_scope.mean()))

f = os.path.join(CORE, 's03_valuations.parquet')
R.to_parquet(f, index=False, compression='zstd')
P("saved s03_valuations.parquet  %.1f MB  %s x %d" % (os.path.getsize(f) / 1e6, F(len(R)), R.shape[1]))
LOG['output'] = {'rows': int(len(R)), 'cols': int(R.shape[1]), 'bytes': int(os.path.getsize(f)),
                 'sha256': hashlib.sha256(open(f, 'rb').read()).hexdigest()}
json.dump(LOG, open(os.path.join(LOGS, 's03_valuations.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("\nchecks: %d MATCH, %d DIFF" % (len(LOG['checks']) - len(bad), len(bad)))
for c in bad: P("  DIFF %s: observed %s expected %s" % (c['check'], c['observed'], c['expected']))
