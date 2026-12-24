# -*- coding: utf-8 -*-
"""INVESTIGATION K04 (brief section 3 / U3, under the approved D2 and D6 principles) - which ordering
rule actually gets the sequence right?

K03 found two symptoms in the rebuilt population:

  (a) 1,633 admitted arrivals have a destination whose real competition window OPENS BEFORE the
      source's - a reversed pair, 1,625 of them inside one season label across a calendar boundary;
  (b) 3,685 admitted arrivals name an endpoint that career continuity contradicts, although s07
      already applies continuity ordering. They escape it because continuity is only consulted for
      periods where NO club is datable: a two-club period with one dated club is treated as
      "orderable" and the dated club is placed FIRST, whatever its date says.

Both follow from the same thing: the sort ranks a Transfermarkt date ahead of an undated spell instead
of placing each spell at the time the evidence actually puts it. D2 approves ordering from "the actual
competition season windows and transfer evidence", so the candidate correction is to give every spell a
position in real time - its recorded arrival date if it has one, otherwise the start of its own
competition season - and to sort on that.

This script does not assume the correction is better. It scores four ordering rules against INDEPENDENT
ground truth: multi-club periods where Transfermarkt records a transfer from one of the period's clubs
directly to another. That evidence is not used by any of the rules being scored except where noted, and
it states the true order outright.

Writes investigation/out/k04_*.csv
READ-ONLY on every source.
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
sys.path.insert(0, os.path.join(STG, 'scripts'))
import clublib
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

# ---------------------------------------------------------------- the club history, as s07 builds it
YOUTH = set(pd.read_csv(os.path.join(ROOT, 'tiers', 'youth_tiers.csv'),
                        encoding='utf-8-sig').competition)
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'))
C = C[~C.comp.isin(YOUTH)].copy()
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'club', 'minutes'])
SC = S1.groupby(['pid', 'season', 'club']).agg(minutes_scope=('minutes', 'sum'))
C = C.join(SC, on=['pid', 'season', 'club'])
C['minutes_scope'] = C.minutes_scope.fillna(0.0)
C['club_key'] = C.club.map(clublib.club_key)
agg = {'minutes': 'sum', 'minutes_scope': 'sum', 'club': 'first', 'comp': 'first',
       'season_start': 'min', 'season_end': 'max', 'fmt': 'first', 'wy': 'first'}
C = (C.sort_values(['pid', 'season', 'club_key', 'minutes'], ascending=[1, 1, 1, 0])
     .groupby(['pid', 'season', 'club_key'], as_index=False).agg(agg))
C['win_start'] = pd.to_datetime(C.season_start, errors='coerce')
C['win_end'] = pd.to_datetime(C.season_end, errors='coerce')
rec('senior club-season spells', len(C))

# ---------------------------------------------------------------- Transfermarkt
TR = pd.read_csv(os.path.join(ROOT, 'Values_Transfers_Injuries', 'transfers.csv'),
                 encoding='utf-8-sig', low_memory=False,
                 usecols=['wyscout_id', 'date', 'from_club', 'to_club', 'is_loan'])
TR['wy'] = TR.wyscout_id.astype('Int64').astype(str)
TR['dt'] = pd.to_datetime(TR.date, format='%d/%m/%Y', errors='coerce')
TR = TR[TR.dt.notna()].copy()
NM = {s: clublib.club_key(s) for s in pd.unique(pd.concat([TR.from_club, TR.to_club]).dropna())}
TR['f_n'] = TR.from_club.map(NM); TR['t_n'] = TR.to_club.map(NM)
PSEUDO = {clublib.club_key(x) for x in ['Without Club', 'Retired', 'Career break', 'Unknown',
                                        'Ban', 'Suspended', 'Pensioner']}
TR = TR[~TR.t_n.isin(PSEUDO) & ~TR.f_n.isin(PSEUDO)]
W2P = C[['wy', 'pid']].drop_duplicates()
TR = TR.merge(W2P, on='wy', how='inner')
rec('dated Transfermarkt transfer records matched to a canonical player', len(TR))
DATED = TR.groupby(['pid', 't_n']).dt.apply(list).to_dict()

def arrival_date(pid, cn, s0, s1):
    cand = [d for d in DATED.get((pid, cn), ())
            if (pd.isna(s0) or d >= s0 - pd.Timedelta(days=90)) and (pd.isna(s1) or d <= s1)]
    return min(cand) if cand else pd.NaT
mc = C.groupby(['pid', 'season']).club_key.transform('size')
C['multi'] = mc > 1
need = C[C.multi]
C['tm_arrival_date'] = pd.NaT
C.loc[need.index, 'tm_arrival_date'] = [arrival_date(p, c, a, b) for p, c, a, b
                                        in zip(need.pid, need.club_key, need.win_start, need.win_end)]
rec('multi-club player-seasons', C[C.multi].groupby(['pid', 'season']).ngroups)

# ---------------------------------------------------------------- ground truth
P("\n=== independent ground truth: a Transfermarkt transfer between two clubs of the same period ===")
PAIR = collections.defaultdict(set)
for p, f, t in zip(TR.pid, TR.f_n, TR.t_n):
    PAIR[p].add((f, t))
CL = C[C.multi].groupby(['pid', 'season']).club_key.apply(list).to_dict()
truth = {}
for (p, y), ks in CL.items():
    if len(ks) != 2: continue
    a, b = ks
    ab = (a, b) in PAIR[p]; ba = (b, a) in PAIR[p]
    if ab and not ba: truth[(p, y)] = (a, b)
    elif ba and not ab: truth[(p, y)] = (b, a)
rec('two-club periods with an unambiguous Transfermarkt order', len(truth))
rec('  as a share of all two-club periods',
    '%.1f%%' % (100.0 * len(truth) / max(1, sum(1 for ks in CL.values() if len(ks) == 2))))

# ---------------------------------------------------------------- the four rules
P("\n=== the four candidate ordering rules ===")
CLS = C[C.multi].set_index(['pid', 'season', 'club_key'])
HELD = C.groupby(['pid', 'season']).club_key.apply(set).to_dict()
def continuity_first(p, y, ks):
    """the club held in the adjacent period, as s07's D6 correction computes it"""
    if len(ks) != 2: return None
    prev = HELD.get((p, y - 1), set()) & set(ks)
    nxt = HELD.get((p, y + 1), set()) & set(ks)
    if len(prev) == 1: return next(iter(prev))
    if len(nxt) == 1:
        last = next(iter(nxt)); return [c for c in ks if c != last][0]
    return None

ROWS = []
for (p, y), ks in CL.items():
    if (p, y) not in truth: continue
    recs = []
    for k in ks:
        r = CLS.loc[(p, y, k)]
        recs.append({'k': k, 'dt': r.tm_arrival_date, 'win': r.win_start,
                     'mn': float(r.minutes or 0)})
    cf = continuity_first(p, y, ks)
    for r in recs:
        r['cont'] = 0 if (cf is not None and r['k'] == cf) else (1 if cf is not None else 0)
        r['dated'] = 0 if pd.notna(r['dt']) else 2
        r['order_time'] = r['dt'] if pd.notna(r['dt']) else r['win']
    RULES = {
        # R0 - what the current build does: dated spells first, then continuity, then minutes
        'R0_current_dated_first': lambda d: (d['dated'], d['dt'] if pd.notna(d['dt'])
                                             else pd.Timestamp.max, d['cont'], -d['mn']),
        # R1 - every spell placed at the time the evidence puts it
        'R1_order_time': lambda d: (d['order_time'] if pd.notna(d['order_time'])
                                    else pd.Timestamp.max, d['cont'], -d['mn']),
        # R2 - continuity outranks the timing evidence
        'R2_continuity_first': lambda d: (d['cont'], d['order_time'] if pd.notna(d['order_time'])
                                          else pd.Timestamp.max, -d['mn']),
        # R3 - minutes alone, the bare fallback
        'R3_minutes_only': lambda d: (-d['mn'],),
    }
    row = {'pid': p, 'season': y, 'truth_first': truth[(p, y)][0],
           'truth_last': truth[(p, y)][1],
           'n_dated': sum(1 for r in recs if pd.notna(r['dt'])),
           'windows_differ': len({str(r['win']) for r in recs}) > 1,
           'continuity_available': cf is not None}
    for name, keyf in RULES.items():
        o = sorted(recs, key=keyf)
        row[name] = (o[0]['k'] == truth[(p, y)][0])
    ROWS.append(row)
R = pd.DataFrame(ROWS)
rec('periods scored', len(R))
P("\n  %-28s %10s %10s" % ('rule', 'correct', 'accuracy'))
for name in ['R0_current_dated_first', 'R1_order_time', 'R2_continuity_first', 'R3_minutes_only']:
    rec('  %s' % name, int(R[name].sum()), '%.2f%% of %s' % (100.0 * R[name].mean(), F(len(R))))

P("\n  broken down by what evidence the period carries:")
for lab, sel in (('both clubs dated', R.n_dated == 2),
                 ('exactly one club dated', R.n_dated == 1),
                 ('no club dated', R.n_dated == 0),
                 ('the two competition windows differ', R.windows_differ),
                 ('the two windows are the same', ~R.windows_differ)):
    s = R[sel]
    if not len(s): continue
    P("      %-34s n=%6s   R0 %.1f%%   R1 %.1f%%   R2 %.1f%%   R3 %.1f%%"
      % (lab, F(len(s)), 100 * s.R0_current_dated_first.mean(), 100 * s.R1_order_time.mean(),
         100 * s.R2_continuity_first.mean(), 100 * s.R3_minutes_only.mean()))
    CH.append({'check': 'accuracy | %s' % lab, 'observed': len(s),
               'note': 'R0 %.1f%% R1 %.1f%% R2 %.1f%% R3 %.1f%%'
                       % (100 * s.R0_current_dated_first.mean(), 100 * s.R1_order_time.mean(),
                          100 * s.R2_continuity_first.mean(), 100 * s.R3_minutes_only.mean())})
R.to_csv(os.path.join(OUT, 'k04_rule_scores.csv'), index=False, encoding='utf-8-sig')

# where R1 and R0 disagree, which is right?
dis = R[R.R0_current_dated_first != R.R1_order_time]
rec('periods where the current rule and the order-time rule disagree', len(dis))
rec('  of those, the order-time rule is the correct one', int(dis.R1_order_time.sum()),
    '%.1f%%' % (100.0 * dis.R1_order_time.mean() if len(dis) else 0))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'k04_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote k04_checks.csv, k04_rule_scores.csv")
