# -*- coding: utf-8 -*-
"""STAGE 1 / s09 - the two further metric panels the assembly needs.

s02 already carries the approved aggregation at the (player, season) grain over the 131 competitions.
Two objectives read a different grain:

  A. CLASSIFICATION (both versions) reads the frozen EIGHT-LEAGUE universe at the (player, research
     season) grain. s05 built that panel for Version A's 2,101 players only; Version B reaches 3,755,
     so the panel is rebuilt here for every player with at least four qualifying eight-league seasons
     (the loosest Version B eligibility).

  B. DESTINATION PERFORMANCE reads the SPELL - one continuous stay at one club - on both sides: the
     source spell because section 3.4 truncates source performance at the transfer, and the
     destination spell because the labels come from it and never from an aggregated player-season.

Both use the approved aggregation of section 7.8 verbatim: accumulators summed, per-90 rates weighted
by the minutes of the spells that carry a value, average lengths weighted by volume, percentages
rebuilt from numerator and denominator and never averaged.

Outputs: data/_core/s09_u8_rs_panel.parquet, data/_core/s09_spell_panel.parquet
READ-ONLY on every source.
"""
import os, sys, json, pickle, hashlib, datetime, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
LOG = {'script': 's09_metric_panels.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'checks': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': int(g), 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-44s %10s %s" % (n, F(g), '' if e is None else '[expect %s]%s'
                           % (F(e), '' if g == e else '  <-- DIFF')))

META = ['pid', 'wy', 'tm_id', 'player_name', 'season', 'comp', 'club', 'tier', 'fmt',
        'season_start', 'season_end', 'src_file', 'minutes', 'matches', 'pos_primary',
        'pos_list', 'age', 'birthday', 'height', 'weight', 'foot', 'birth_country',
        'passport_country', 'contract_expires', 'on_loan', 'mv_start_eur', 'mv_start_date',
        'mv_end_eur', 'mv_end_date']
ACC = ['Goals', 'Assists', 'xG', 'xA', 'Non-penalty goals', 'Head goals', 'Shots',
       'Yellow cards', 'Red cards', 'Conceded goals', 'Shots against', 'Clean sheets',
       'xG against', 'Prevented goals', 'Penalties taken']
AVG = ['Average pass length, m', 'Average long pass length, m']
SPECIAL = {'Goal conversion, %': 'Shots per 90', 'Shots on target, %': 'Shots per 90',
           'Save rate, %': 'Shots against per 90', 'Penalty conversion, %': 'Penalties taken',
           'Direct free kicks on target, %': 'Direct free kicks per 90'}
def partner(c):
    if c in SPECIAL: return SPECIAL[c]
    b = c[:-3]
    for p in ('Accurate ', 'Successful '):
        if b.startswith(p): b = b[len(p):]
    if b.endswith(' won'): b = b[:-4]
    return b[0].upper() + b[1:] + ' per 90'

def aggregate(R, keys):
    """The approved aggregation of section 7.8 at the given grain."""
    PERF = [c for c in R.columns
            if c not in META and c not in keys and not c.startswith('_')
            and R[c].dtype.kind in 'fiu']
    PCT = [c for c in PERF if c.endswith(', %')]
    PER90 = [c for c in PERF if c not in ACC and c not in PCT and c not in AVG]
    R = R.copy(); R['_mn'] = R.minutes.fillna(0.0)
    K = [R[k] for k in keys]
    g = R.groupby(keys, sort=False)
    out = {'minutes': g['_mn'].sum(), 'matches': g['matches'].sum(min_count=1),
           'n_rows': g.size(), 'n_comps': g['comp'].nunique()}
    for c in ACC: out[c] = g[c].sum(min_count=1)
    for c in PER90:
        out[c] = ((R[c].fillna(0.0) * R['_mn']).groupby(K).sum()
                  / (R[c].notna() * R['_mn']).groupby(K).sum().replace(0, np.nan))
    for c in AVG:
        vol = (R['Long passes per 90'] if 'long' in c else R['Passes per 90']) * R['_mn'] / 90.0
        out[c] = ((R[c].fillna(0.0) * vol.fillna(0.0)).groupby(K).sum()
                  / (R[c].notna() * vol).groupby(K).sum().replace(0, np.nan))
    for c in PCT:
        p = partner(c)
        if p not in R.columns: out[c] = g[c].mean(); continue
        den = (R[p] if p in ACC else R[p] * R['_mn'] / 90.0).where(R[c].notna())
        num = R[c] / 100.0 * den
        out[c] = (100.0 * num.groupby(K).sum(min_count=1)
                  / den.groupby(K).sum(min_count=1).replace(0, np.nan))
    D = pd.DataFrame(out)
    D['clean_sheet_rate'] = D['Clean sheets'] / D['matches'].replace(0, np.nan)
    return D

X = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'))
chk('in_scope_spells', len(X), 629633)

# ---------------------------------------------------------------- A. the eight-league RS panel
U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
R = X[X.comp.isin(U8) & (X.minutes >= 450)].copy()        # the frozen row-level qualifying bar
chk('U8_qualifying_rows', len(R))
yr = R.groupby(['pid', 'season'], as_index=False).size()
yr['rs'] = yr.groupby('pid').season.rank(method='dense').astype(int)
nrs = yr.groupby('pid').rs.max()
keep = set(nrs[nrs >= 4].index)                            # loosest Version B eligibility: >= 1 + 3
chk('players_with_at_least_4_qualifying_U8_seasons', len(keep))
R = R[R.pid.isin(keep)].merge(yr[['pid', 'season', 'rs']], on=['pid', 'season'], how='left')
chk('U8_qualifying_rows_for_the_classification_population', len(R))
PAN = aggregate(R, ['pid', 'rs'])
top = R.sort_values('minutes').groupby(['pid', 'rs']).tail(1).set_index(['pid', 'rs'])
for c in ['season', 'comp', 'club', 'tier', 'age', 'height', 'weight', 'foot', 'pos_primary',
          'mv_end_eur', 'mv_start_eur', 'season_end', 'player_name', 'contract_expires',
          'birth_country', 'passport_country']:
    PAN[c] = top[c]
PAN['tier_best'] = R.groupby(['pid', 'rs']).tier.min()
PAN['n_clubs'] = R.groupby(['pid', 'rs']).club.nunique()
PAN = PAN.reset_index()
chk('U8_RS_PANEL_rows', len(PAN)); chk('U8_RS_PANEL_players', PAN.pid.nunique())
f = os.path.join(CORE, 's09_u8_rs_panel.parquet')
PAN.to_parquet(f, index=False, compression='zstd')
P("saved s09_u8_rs_panel.parquet   %6.1f MB  %s x %d"
  % (os.path.getsize(f) / 1e6, F(len(PAN)), PAN.shape[1]))

# ---------------------------------------------------------------- B. the spell panel
SP = aggregate(X, ['pid', 'season', 'club'])
top = X.sort_values('minutes').groupby(['pid', 'season', 'club']).tail(1) \
       .set_index(['pid', 'season', 'club'])
for c in ['comp', 'tier', 'age', 'height', 'weight', 'foot', 'pos_primary', 'pos_list',
          'mv_end_eur', 'mv_start_eur', 'season_start', 'season_end', 'player_name',
          'contract_expires', 'on_loan', 'birth_country', 'passport_country']:
    SP[c] = top[c]
SP['tier_best'] = X.groupby(['pid', 'season', 'club']).tier.min()
SP = SP.reset_index()
chk('SPELL_PANEL_rows', len(SP))
chk('spell_panel_rows_with_900_or_more_minutes', int((SP.minutes >= 900).sum()))
f = os.path.join(CORE, 's09_spell_panel.parquet')
SP.to_parquet(f, index=False, compression='zstd')
P("saved s09_spell_panel.parquet   %6.1f MB  %s x %d"
  % (os.path.getsize(f) / 1e6, F(len(SP)), SP.shape[1]))

# the arrivals must all find their two spells
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'),
                    columns=['pid', 'season_s', 'club_s', 'season_d', 'club_d',
                             'in_primary_dataset'])
K = set(zip(SP.pid, SP.season, SP.club))
A['has_src'] = [(p, s, c) in K for p, s, c in zip(A.pid, A.season_s, A.club_s)]
A['has_dst'] = [(p, s, c) in K for p, s, c in zip(A.pid, A.season_d, A.club_d)]
pr = A[A.in_primary_dataset]
chk('admitted_arrivals_whose_source_spell_is_absent', int((~pr.has_src).sum()), 0)
chk('admitted_arrivals_whose_destination_spell_is_absent', int((~pr.has_dst).sum()), 0)

LOG['outputs'] = {}
for p in ('s09_u8_rs_panel.parquet', 's09_spell_panel.parquet'):
    q = os.path.join(CORE, p)
    LOG['outputs'][p] = {'bytes': os.path.getsize(q),
                         'sha256': hashlib.sha256(open(q, 'rb').read()).hexdigest()}
json.dump(LOG, open(os.path.join(LOGS, 's09_metric_panels.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("\nchecks: %d MATCH, %d DIFF" % (len(LOG['checks']) - len(bad), len(bad)))
