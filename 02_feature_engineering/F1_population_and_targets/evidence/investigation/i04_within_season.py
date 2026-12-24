# -*- coding: utf-8 -*-
"""INVESTIGATION 4 (brief section 5) - the within-season population, reconciled step by step.

Five figures have to be reconciled:
    12,988  previously reported usable within-season candidates (two clubs each >=450 minutes)
    10,961  of those, datable (84.39%)
    13,318  within-season arrivals in the previously reported primary population
    10,433  Stage 1's within-season arrivals before the dating restriction
     2,543  Stage 1's within-season arrivals after it

The candidate count depends on which universe the two clubs are counted in, so every plausible universe
is measured rather than assumed. The datable share depends on the club matcher, so it is measured under
the Stage 1 normalisation and under the team-level-preserving one that i03 showed to be necessary.

Writes investigation/out/i04_*.csv
"""
import os, re, sys, json, unicodedata, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    P("  %-62s %10s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got,
                              '' if pub is None else '[published %s]' % F(pub), note))

YOUTH = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'),
                        encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'))
S = C[~C.comp.isin(YOUTH)].copy()

# ---------------------------------------------------------------- 1. the candidate count
P("\n=== 1. which universe produces 12,988 usable candidates? ===")
def cand(df, lab, minmin=450):
    g = df.groupby(['pid', 'season'])
    n_clubs = g.club.nunique()
    n_ok = df[df.minutes >= minmin].groupby(['pid', 'season']).club.nunique()
    k = int((n_ok.reindex(n_clubs.index).fillna(0) >= 2).sum())
    rec('%s: player-seasons with two clubs each >= %d minutes' % (lab, minmin), k,
        12988 if minmin == 450 else None)
    return k
cand(C, 'all competitions')
cand(S, 'senior universe')
cand(S[S.in_scope.astype(bool)], 'senior AND inside the 131-competition scope')
cand(C[C.in_scope.astype(bool)], 'inside the scope, youth included')
for mm in (500, 600, 900):
    cand(S, 'senior universe', mm)
# the two-club restriction read literally: EXACTLY two clubs
g = S.groupby(['pid', 'season'])
nc = g.club.nunique()
ok = S[S.minutes >= 450].groupby(['pid', 'season']).club.nunique().reindex(nc.index).fillna(0)
rec('senior universe: EXACTLY two clubs, both >= 450 minutes',
    int(((nc == 2) & (ok == 2)).sum()), 12988)
rec('senior universe AND in scope: EXACTLY two clubs, both >= 450 minutes',
    int(((S[S.in_scope.astype(bool)].groupby(['pid', 'season']).club.nunique() == 2)
         & (S[S.in_scope.astype(bool) & (S.minutes >= 450)]
            .groupby(['pid', 'season']).club.nunique() == 2)).sum()), 12988)

# ---------------------------------------------------------------- 2. the dating, two matchers
P("\n=== 2. the dating rate under two club matchers ===")
def norm_s1(s):
    if s is None or (isinstance(s, float) and np.isnan(s)): return ''
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii').lower()
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'[^a-z0-9 ]', ' ', s)
    t = [x for x in s.split() if x not in {
        'fc', 'cf', 'sc', 'ac', 'cd', 'ad', 'sv', 'tsv', 'vfl', 'vfb', 'fk', 'nk', 'hk', 'ks',
        'as', 'ss', 'us', 'rc', 'sk', 'if', 'bk', 'ik', 'aif', 'club', 'de', 'futbol', 'calcio',
        'city', 'the', 'u21', 'u23', 'u19', 'ii', 'b', 'reserves', 'reserve', 'youth'}]
    return ' '.join(t) if t else re.sub(r'[^a-z0-9]', '', s)
def norm_lv(s):
    """team-level-preserving: keeps II / B / U-levels, so a reserve side stays its own club"""
    if s is None or (isinstance(s, float) and np.isnan(s)): return ''
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii').lower()
    s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'[^a-z0-9 ]', ' ', s)
    t = [x for x in s.split() if x not in {'fc', 'cf', 'sc', 'ac', 'club', 'the'}]
    return ' '.join(t) if t else re.sub(r'[^a-z0-9]', '', s)

TR = pd.read_csv(os.path.join(ROOT, 'Values_Transfers_Injuries', 'transfers.csv'),
                 encoding='utf-8-sig', low_memory=False,
                 usecols=['wyscout_id', 'date', 'from_club', 'from_club_id', 'to_club',
                          'to_club_id', 'is_loan'])
TR['wy'] = TR.wyscout_id.astype('Int64').astype(str)
TR['dt'] = pd.to_datetime(TR.date, format='%d/%m/%Y', errors='coerce')
TR = TR[TR.dt.notna()].merge(C[['wy', 'pid']].drop_duplicates(), on='wy', how='inner')
PSEUDO_IDS = {515, 123, 75, 377}            # Without Club / Retired / Unknown / Career break
rec('transfer rows after removing pseudo-club endpoints',
    int((~TR.to_club_id.isin(PSEUDO_IDS) & ~TR.from_club_id.isin(PSEUDO_IDS)).sum()))
TRr = TR[~TR.to_club_id.isin(PSEUDO_IDS) & ~TR.from_club_id.isin(PSEUDO_IDS)].copy()

S['sstart'] = pd.to_datetime(S.season_start, errors='coerce')
S['send'] = pd.to_datetime(S.season_end, errors='coerce')
mc = S.groupby(['pid', 'season']).club.transform('size')
MS = S[mc > 1].copy()
rec('multi-club senior player-seasons', MS.groupby(['pid', 'season']).ngroups, 52148)

out = {}
for nm, fn in (('stage_1', norm_s1), ('team_level_preserving', norm_lv)):
    TRr['tn'] = TRr.to_club.map(fn)
    D = collections.defaultdict(list)
    for p, t, d in zip(TRr.pid, TRr.tn, TRr.dt): D[(p, t)].append(d)
    MS['cn'] = MS.club.map(fn)
    def adate(p, c, a, b):
        cand = [d for d in D.get((p, c), ())
                if (pd.isna(a) or d >= a - pd.Timedelta(days=90)) and (pd.isna(b) or d <= b)]
        return min(cand) if cand else pd.NaT
    MS['ad_%s' % nm] = [adate(p, c, a, b) for p, c, a, b
                        in zip(MS.pid, MS.cn, MS.sstart, MS.send)]
    dat = MS.groupby(['pid', 'season'])['ad_%s' % nm].apply(lambda s: s.notna().sum())
    tot = MS.groupby(['pid', 'season']).size()
    ordr = (dat >= tot - 1)
    rec('%s: multi-club seasons where every club is datable' % nm, int((dat == tot).sum()))
    rec('%s: multi-club seasons that are ORDERABLE (n-1 dated)' % nm, int(ordr.sum()))
    rec('%s: orderable share of all multi-club seasons' % nm, '%.2f%%' % (100.0 * ordr.mean()))
    # on section 3.4's own candidate definition
    nok = MS[MS.minutes >= 450].groupby(['pid', 'season']).club.nunique()
    CAND = set(nok[nok >= 2].index)
    sub = ordr[ordr.index.isin(CAND)]
    rec('%s: of the usable candidates, orderable' % nm, int(sub.sum()),
        10961, '%.2f%% [published 84.39%%]' % (100.0 * sub.mean()))
    out[nm] = set(ordr[ordr].index)
MS.to_csv(os.path.join(OUT, 'i04_multiclub_seasons.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 3. the arrival ladder
P("\n=== 3. the within-season arrival ladder, step by step ===")
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
W = A[A.gap == 0]
rec('within-season arrivals in the starting population', len(W))
rec('  after the 900-minute destination condition', int((W.minutes_d >= 900).sum()))
w2 = W[W.minutes_d >= 900]
rec('  and both competitions in the common scope',
    int((w2.in_scope_s.astype(bool) & w2.in_scope_d.astype(bool)).sum()), 13318)
w3 = w2[w2.in_scope_s.astype(bool) & w2.in_scope_d.astype(bool)]
rec('  of those, datable under the Stage 1 matcher', int(w3.within_season_datable.sum()))
k = [(p, s) in out['team_level_preserving'] for p, s in zip(w3.pid, w3.season_d)]
rec('  of those, orderable under the team-level-preserving matcher', int(sum(k)))
rec('  and with an eligible source season',
    int((w3.src_season_eligible & w3.within_season_datable).sum()))
rec('  admitted to the datasets (reading A)', int(w3.in_primary_dataset.sum()))

# ---------------------------------------------------------------- 4. identifiability categories
P("\n=== 4. how identifiable is each within-season transition? ===")
W4 = w3.copy()
W4['n_clubs_in_season'] = W4.groupby(['pid', 'season_d']).pid.transform('size') + 1
cat = []
for r in W4.itertuples():
    if r.within_season_datable and r.transfer_evidence == 'verified':
        cat.append('1_dated_and_pair_on_record')
    elif r.within_season_datable:
        cat.append('2_dated_but_pair_not_on_record')
    elif r.transfer_evidence in ('verified', 'corroborated'):
        cat.append('3_on_record_but_not_datable')
    else:
        cat.append('4_neither_dated_nor_on_record')
W4['identifiability'] = cat
tb = W4.identifiability.value_counts().sort_index()
for k2, v in tb.items():
    rec('  %s' % k2, int(v), None, '%.1f%%' % (100.0 * v / len(W4)))
rec('within-season arrivals in a season with THREE or more clubs',
    int((W4.n_clubs_in_season >= 3).sum()))
ret = W4[W4.is_return]
rec('within-season arrivals that are a RETURN to a previous club', len(ret))
cal = W4[W4.fmt_s != W4.fmt_d]
rec('within-season arrivals whose two spells use different season calendars', len(cal))
W4[['pid', 'season_s', 'club_s', 'comp_s', 'minutes_s', 'season_d', 'club_d', 'comp_d',
    'minutes_d', 'transfer_evidence', 'within_season_datable', 'is_return',
    'src_season_eligible', 'identifiability']].to_csv(
    os.path.join(OUT, 'i04_within_season_arrivals.csv'), index=False, encoding='utf-8-sig')
P("\n  representative observations, one per category:")
for c in sorted(W4.identifiability.unique()):
    r = W4[W4.identifiability == c].iloc[0]
    P("    %s" % c)
    P("      %s  %s (%s, %.0f min) -> %s (%s, %.0f min)  season %d"
      % (r.pid, r.club_s, r.comp_s, r.minutes_s, r.club_d, r.comp_d, r.minutes_d, r.season_d))

# ---------------------------------------------------------------- 5. does the source spell isolate?
P("\n=== 5. does the source spell genuinely isolate pre-transfer performance? ===")
# a within-season source spell is one club-season row; it cannot contain the destination's minutes.
# but a player with THREE clubs in a season has an intermediate spell that is neither endpoint
three = S.groupby(['pid', 'season']).club.nunique()
rec('senior player-seasons with three or more clubs', int((three >= 3).sum()))
sub = W4[W4.n_clubs_in_season >= 3]
rec('  admitted within-season arrivals sitting in such a season', int(sub.in_primary_dataset.sum()))
rec('  of those, where the source is NOT the season-opening club',
    int(sub.src_order_inferred.sum()), None, 'ordering came from the minutes fallback')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i04_checks.csv'), index=False, encoding='utf-8-sig')
