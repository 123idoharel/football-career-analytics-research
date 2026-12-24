# -*- coding: utf-8 -*-
"""INVESTIGATION J01 (brief section 6 / D4) - what the "duplicate records" actually are.

The previous review reported that the approved duplicate-record rule discards 542,331 minutes by
dropping a genuine second tournament. That diagnosis was WRONG, and this script establishes what the
records really are by reading the original exports.

The error: s06_club_seasons has grain (player, season, club) and AGGREGATES that club-season's
competitions, keeping only the representative competition's label, src_file and in_scope flag
(n_comps records how many were folded in). Grouping s06 by (pid, season, comp, club) therefore sums
every competition under one label, and comparing that against the spell layer's one row per
(pid, season, competition, club) measures the OTHER COMPETITIONS, not duplicate records.

This script rebuilds the picture at true source grain, from the raw exports.

Writes investigation/out/j01_*.csv
"""
import os, re, sys, glob, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD   = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out'); os.makedirs(OUT, exist_ok=True)
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-62s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

LG = pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig')
SCOPE = set(LG.competition)
rec('approved competitions in scope', len(SCOPE))

pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})$'); pat1 = re.compile(r'^(.*) (\d{4})$')
def parse(fn):
    b = os.path.basename(fn)[:-4]
    m = pat2.match(b)
    if m: return m.group(1), 2000 + int(m.group(2)), 'european'
    m = pat1.match(b)
    if m: return m.group(1), int(m.group(2)), 'calendar'
    return None, None, None

# ---------------------------------------------------------------- 1. are there duplicates at source?
P("\n=== 1. does any export hold two rows for the same player at the same club? ===")
COLS = ['Wyscout id', 'Player', 'Team', 'Team within selected timeframe', 'Competition',
        'Matches played', 'Minutes played', 'Position']
rows = []
ndup = 0; nfile = 0
for f in sorted(glob.glob(os.path.join(CD, '*.csv'))):
    comp, yr, fmt = parse(f)
    if comp is None: continue
    try:
        d = pd.read_csv(f, encoding='utf-8-sig', low_memory=False,
                        usecols=lambda c: c in COLS)
    except Exception as e:
        P("    could not read %s: %s" % (os.path.basename(f), e)); continue
    nfile += 1
    if 'Wyscout id' not in d.columns or 'Team' not in d.columns: continue
    g = d.groupby(['Wyscout id', 'Team']).size()
    k = int((g > 1).sum())
    if k:
        ndup += k
        rows.append({'file': os.path.basename(f), 'competition': comp, 'season': yr,
                     'in_scope': comp in SCOPE, 'duplicate_player_team_groups': k,
                     'rows': len(d)})
rec('export files read', nfile)
rec('export files holding a duplicate (player, club) pair', len(rows))
rec('duplicate (player, club) groups across all exports', ndup)
D = pd.DataFrame(rows)
if len(D):
    D.to_csv(os.path.join(OUT, 'j01_source_duplicates.csv'), index=False, encoding='utf-8-sig')
    P("\n%s" % D.sort_values('duplicate_player_team_groups', ascending=False).head(15)
      .to_string(index=False))
else:
    P("\n  NO export file contains two rows for the same player at the same club.")
    P("  The 'duplicate records' the previous review reported do not exist at source grain.")
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'j01_checks.csv'), index=False, encoding='utf-8-sig')
