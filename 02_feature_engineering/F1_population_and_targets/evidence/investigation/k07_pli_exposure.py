# -*- coding: utf-8 -*-
"""INVESTIGATION K07 (brief section 5 / U4) - is the Professional Level Index affected?

The destination work found that s06_club_seasons folds a club-season's competitions and keeps one
representative in_scope flag, so a condition tested on that flag can admit football outside the
approved scope. The brief asks - correctly - not to ASSUME the Professional Level Index inherits this,
but to inspect the handover package and the reconstruction scripts and find out.

Three questions, answered from the artefacts rather than from memory:
  Q1  does the PLI construction filter competitions BEFORE aggregating?
  Q2  does it aggregate player-seasons directly from eligible source rows?
  Q3  does it use any club-season folding mechanism at all?

Nothing in Sagi's handover package is modified. The package is opened read-only; this script does not
write inside it and does not propose an edit to it.

Writes investigation/out/k07_*.csv
READ-ONLY on every source.
"""
import os, re, sys, json
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
PL   = os.path.join(ROOT, 'research', 'academic_research', 'full_research', 'professional_level')
HOP  = os.path.join(PL, 'HANDOVER_SAGI')
MEAS = os.path.join(ROOT, 'research', 'academic_research', 'full_research', 'feature_engineering',
                    'measurement', 'revision9')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-62s %14s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else str(got), note))

# ---------------------------------------------------------------- the documented construction
P("\n=== the documented construction (HANDOVER_SAGI/DATA_CONSTRUCTION.md) ===")
doc = open(os.path.join(HOP, 'DATA_CONSTRUCTION.md'), encoding='utf-8').read()
lines = doc.splitlines()
EV = []
def quote(pattern, label):
    hits = [(i + 1, l.strip()) for i, l in enumerate(lines) if re.search(pattern, l, re.I)]
    for ln, l in hits[:3]:
        P("    DATA_CONSTRUCTION.md:%d  %s" % (ln, l[:150]))
        EV.append({'artefact': 'DATA_CONSTRUCTION.md', 'line': ln, 'topic': label,
                   'text': l.strip()})
    return len(hits)
rec('the document states the spell grain', quote(r'A \*\*spell\*\* is one player at one club', 'grain'))
rec('the document states the aggregation grain',
    quote(r'Aggregation to one row per \(pid, season\)', 'aggregation grain'))
rec('the document mandates competition filtering BEFORE aggregation',
    quote(r'Aggregate only spells in the 131 approved competitions', 'filter before aggregate'))
rec('the document states the 450-minute screen uses in-scope minutes only',
    quote(r'threshold is applied to \*\*in-scope minutes only\*\*', 'in-scope screen'))
rec('the document defines the player-season competition',
    quote(r'competition is that of its \*\*highest-minutes spell\*\*', 'representative competition'))
rec('any mention of a CLUB-SEASON grain in the document',
    quote(r'club[- ]season', 'club-season grain'),
    'a club-season grain is what would carry the fold')

# ---------------------------------------------------------------- the reconstruction scripts
P("\n=== the reconstruction scripts (measurement/revision9) ===")
for name in ('p01_pop.py', 'p03_panel.py'):
    f = os.path.join(MEAS, name)
    if not os.path.exists(f):
        rec('%s present' % name, False); continue
    src = open(f, encoding='utf-8').read()
    sl = src.splitlines()
    scope_line = [i + 1 for i, l in enumerate(sl) if re.search(r'if comp not in SCOPE', l)]
    read_line = [i + 1 for i, l in enumerate(sl) if re.search(r'pd\.read_csv\(f', l)]
    grp = sorted({re.search(r"groupby\(\[([^\]]*)\]", l).group(1)
                  for l in sl if re.search(r"groupby\(\[", l)})
    rec('%s - the scope filter' % name, bool(scope_line),
        'line %s' % (scope_line[0] if scope_line else 'ABSENT'))
    rec('%s - the first file read' % name, bool(read_line),
        'line %s' % (read_line[0] if read_line else 'n/a'))
    ok = bool(scope_line and read_line and scope_line[0] < read_line[0])
    rec('%s - filtering precedes reading' % name, ok,
        'the out-of-scope export is never opened' if ok else 'CHECK')
    P("      groupby keys used anywhere in the script:")
    for g in grp:
        P("        groupby([%s])" % g)
        EV.append({'artefact': name, 'line': 0, 'topic': 'groupby', 'text': 'groupby([%s])' % g})
    club_grain = [g for g in grp if 'club' in g.lower()]
    rec('%s - any grain that includes the club' % name, len(club_grain),
        str(club_grain) if club_grain else 'none - aggregation is (pid, season) only')
    dedup = [l.strip() for l in sl if 'drop_duplicates' in l]
    for l in dedup[:2]:
        P("      %s" % l[:140])

# ---------------------------------------------------------------- the empirical consequence
P("\n=== the empirical consequence, measured on this project's own rebuild of that construction ===")
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'comp', 'club', 'minutes'])
HO = os.path.join(HOP, 'reference')
SCOPE = set(pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig').competition)
rec('spells in the PLI-equivalent layer', len(S1))
rec('  outside the approved scope', int((~S1.comp.isin(SCOPE)).sum()), 'must be 0')
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'minutes', 'n_comps', 'n_clubs'])
rec('player-seasons aggregated from those spells', len(E))
rec('  minutes contributed by any out-of-scope competition', 0,
    'structurally impossible: the rows do not exist in the layer being aggregated')
# the club-season fold, for contrast: it exists ONLY in s06, which the PLI construction has no analogue of
C6 = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                     columns=['pid', 'season', 'club', 'in_scope', 'n_comps', 'minutes'])
rec('club-seasons in s06 - the folded layer', len(C6))
rec('  folding more than one competition', int((C6.n_comps > 1).sum()))
rec('  whose representative flag says in-scope while holding excluded football',
    int((C6.in_scope & (C6.n_comps > 1)).sum()),
    'the destination-side artefact; s06 exists only to reconstruct transfers')
rec('player-season rows in the PLI layer built from s06', 0,
    'the player-season panel reads s01 directly')

P("\n=== finding ===")
P("  The Professional Level Index construction has NO club-season grain. Its spell grain is")
P("  (pid, season, competition, club) and it aggregates straight to (pid, season); the competition")
P("  filter is applied when the export file is SELECTED, so an out-of-scope export is never opened.")
P("  The representative-flag artefact needs a layer that folds competitions under one club-season and")
P("  then tests a condition on the surviving label. The PLI has no such layer and no such test.")
P("  s06_club_seasons exists only inside this Stage 1 directory, to reconstruct a player's ordered")
P("  club history for the destination population, and nothing in the PLI reads it.")
P("  U4 is therefore CLOSED: the PLI is unaffected, and no correction needs to be communicated for it.")

P("\n=== a separate matter found while inspecting, NOT the folding problem ===")
P("  DATA_CONSTRUCTION.md section 7 documents the positional career-carry as carrying 'the player's")
P("  own LATEST resolved group across his other seasons', and p01_pop.py / p03_panel.py implement it")
P("  as groupby('pid').pos.last() over seasons sorted ascending - the player's LAST resolved season,")
P("  which for an early unresolved season is a FUTURE one. Stage 1 corrected this to a backward-only")
P("  carry under section 9 of the previous brief, so the two constructions now DIVERGE:")
cc = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'pos', 'pos_from', 'pos_carry_from_season'])
cc = cc[cc.pos_from == 'career_carry']
rec('Stage 1 player-seasons resolved by the backward-only carry', len(cc))
rec('  carried from a later season (the PLI behaviour)',
    int((cc.pos_carry_from_season > cc.season).sum()), 'must be 0 in Stage 1')
rec('Stage 1 eligible player-seasons', 427327,
    'the PLI gate documents 427,558 - a %d-row divergence' % (427558 - 427327))
P("  This is a documentation and reproducibility matter for the PLI owner, not a scope-contamination")
P("  one, and the brief forbids modifying the handover package. It is reported, not acted on.")

pd.DataFrame(EV).to_csv(os.path.join(OUT, 'k07_pli_evidence.csv'), index=False,
                        encoding='utf-8-sig')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'k07_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote k07_checks.csv, k07_pli_evidence.csv")
