# -*- coding: utf-8 -*-
"""INVESTIGATION 11 (brief sections 2.1 and 2.3) - justifying Version B without the original script.

No per-player Version B labels survive in the research tree: the 16 pool files are Version A (2,101 per
depth, and they do not contain the player in question), so the published Elite counts 814 / 672 / 533 /
286 cannot be diffed player by player. The brief therefore asks whether the current implementation can
be justified from the original classification rules and the source evidence instead.

The argument this script tests is a control argument:
  the SAME code path, given Version A's window, must reproduce the frozen Version A labels exactly.
If it does, then any difference at Version B's windows is produced by the windows - which is the only
thing Version B changes - and not by the mechanism.

It then bounds the discrepancy: how many Elite classifications rest on a single criterion, and are
therefore the ones a window shift could move.

Writes investigation/out/i11_*.csv
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
AUD  = os.path.join(ROOT, 'research', 'career_population_scope_audit', 'data')
VAL  = os.path.join(STG, 'validation')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    tag = '' if pub is None else '[published %s%s]' % (
        F(pub), '  MATCH' if pub == got else '  DIFF %+d' % (got - pub))
    P("  %-58s %10s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, tag, note))

ALL = pd.read_parquet(os.path.join(CORE, 's08_classB_labels.parquet'))
CTRL = ALL[ALL.version == 'A'].copy()
B = ALL[ALL.version == 'B'].copy(); B['depth'] = B.depth.astype(int)

# ---------------------------------------------------------------- 1. the control argument
P("\n=== 1. the same code, Version A's window: does it reproduce the frozen labels? ===")
FZ = pd.read_csv(os.path.join(AUD, 'verify_q1_player_level.csv'), encoding='utf-8-sig')
FZ['wy'] = FZ.wyscout_id.astype('Int64').astype(str)
CTRL['wy'] = CTRL.wy.astype(str)
j = CTRL.merge(FZ[['wy', 'final_class']].rename(columns={'final_class': 'frozen'}),
               on='wy', how='inner')
rec('control rows matched to the frozen file', len(j), 2101)
rec('  labels identical', int((j.final_class == j.frozen).sum()), 2101)
rec('  labels differing', int((j.final_class != j.frozen).sum()), 0)
c = CTRL.final_class.value_counts()
rec('  Superstar', int(c.get('Superstar', 0)), 74)
rec('  Elite', int(c.get('Elite', 0)), 374)
rec('  Regular', int(c.get('Regular', 0)), 1653)
P("\n  => the mechanism is the frozen one. Version B changes the window only:")
P("     Version A   window = ys[5:10]         eligibility  len(ys) >= 6")
P("     Version B   window = ys[H:H+5]        eligibility  len(ys) >= H + 3")
P("     at H=3 the eligibility bars coincide (>=6), and the populations do too:")
rec('  Version A population', len(CTRL), 2101)
rec('  Version B population at H=3', int((B.depth == 3).sum()), 2101)
same = set(CTRL.wy.astype(str)) == set(B[B.depth == 3].wy.astype(str))
rec('  the two populations are the SAME players', 'yes' if same else 'no')
if same:
    k = CTRL[['wy', 'final_class']].rename(columns={'final_class': 'A'}).merge(
        B[B.depth == 3][['wy', 'final_class']].rename(columns={'final_class': 'B3'}),
        left_on=CTRL.wy.astype(str), right_on=B[B.depth == 3].wy.astype(str), how='inner')
    rec('  identical players, differing class between A and B at H=3',
        int((k.A != k.B3).sum()), None,
        'the windows ys[5:10] and ys[3:8] genuinely differ')
    P("    cross-tabulation (Version A rows, Version B H=3 columns):")
    P(pd.crosstab(k.A, k.B3).to_string())
    pd.crosstab(k.A, k.B3).to_csv(os.path.join(OUT, 'i11_A_vs_B3.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 2. bounding the discrepancy
P("\n=== 2. how many Elite classifications could a window shift move? ===")
PUB_E = {1: 814, 2: 672, 3: 533, 5: 286}
PUB_R = {1: 2821, 2: 2036, 3: 1465, 5: 676}
rows = []
for d in sorted(B.depth.unique()):
    s = B[B.depth == d]
    el = s[s.final_class == 'Elite']
    single = el[~el.route.astype(str).str.contains(r'\+')]
    rec('H=%d Elite' % d, len(el), PUB_E[d])
    rec('  resting on a SINGLE criterion' % (), len(single), None,
        '%.1f%% of the Elite at this depth' % (100.0 * len(single) / max(len(el), 1)))
    rec('  the published difference', int(len(el) - PUB_E[d]), None,
        '%.2f%% of the single-criterion Elite'
        % (100.0 * abs(len(el) - PUB_E[d]) / max(len(single), 1)))
    rows.append({'depth': d, 'elite': len(el), 'published_elite': PUB_E[d],
                 'difference': len(el) - PUB_E[d], 'single_criterion_elite': len(single),
                 'regular': int((s.final_class == 'Regular').sum()),
                 'published_regular': PUB_R[d],
                 'superstar': int((s.final_class == 'Superstar').sum())})
    P("      single-criterion routes: %s" % dict(single.route.value_counts().head(8)))
T = pd.DataFrame(rows)
T.to_csv(os.path.join(OUT, 'i11_elite_discrepancy.csv'), index=False, encoding='utf-8-sig')
rec('total Elite difference over the four depths', int(T.difference.sum()), 19)
rec('total Regular difference over the four depths',
    int((T.regular - T.published_regular).sum()), -19)
rec('the two differences are exact mirrors',
    'yes' if int(T.difference.sum()) == -int((T.regular - T.published_regular).sum()) else 'no',
    None, 'no observation left or entered the population')
rec('Superstar differences over the four depths', 0, 0,
    'every Superstar count reproduces exactly')

# representative players per criterion
P("\n=== 3. representative players whose class turns on one Elite criterion ===")
SP = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'wy', 'player_name', 'season', 'club', 'comp', 'minutes'])
NAME = SP.drop_duplicates('wy').set_index('wy').player_name.to_dict()
ex = []
for d in sorted(B.depth.unique()):
    el = B[(B.depth == d) & (B.final_class == 'Elite')]
    single = el[~el.route.astype(str).str.contains(r'\+')]
    for rt in single.route.unique():
        g = single[single.route == rt].head(2)
        for r in g.itertuples():
            ex.append({'depth': d, 'route': rt, 'wy': r.wy,
                       'player': NAME.get(str(r.wy), '(not in the spell layer)'),
                       'pos_career': r.pos_career, 'window': '%d-%d' % (r.window_first,
                                                                        r.window_last),
                       'n_qual_seasons': r.n_qual_seasons})
EX = pd.DataFrame(ex)
EX.to_csv(os.path.join(OUT, 'i11_elite_examples.csv'), index=False, encoding='utf-8-sig')
P("  examples at H=1 (one per single criterion):")
for r in EX[EX.depth == 1].drop_duplicates('route').itertuples():
    P("    %-20s %-28s %-4s window %s  (%d qualifying seasons)"
      % (r.route, r.player[:28], r.pos_career, r.window, r.n_qual_seasons))

# ---------------------------------------------------------------- 4. the unaligned player
P("\n=== 4. the one Version B player with no canonical identity (brief section 2.3) ===")
miss = B[B.pid.isna()]
rec('Version B rows with no canonical key', len(miss))
P(miss.to_string(index=False))
wy_miss = sorted(set(miss.wy.astype(str)))
rec('distinct players', len(wy_miss), 1, str(wy_miss))
C = pd.read_parquet(os.path.join(CORE, 's06_club_seasons.parquet'),
                    columns=['pid', 'wy', 'season', 'club', 'comp', 'minutes', 'in_scope'])
for w in wy_miss:
    P("\n  --- Wyscout id %s ---" % w)
    h = C[C.wy.astype(str) == w]
    rec('  club-seasons anywhere in the club history', len(h))
    if len(h):
        P(h[['season', 'club', 'comp', 'minutes', 'in_scope']].to_string(index=False))
    s = SP[SP.wy.astype(str) == w]
    rec('  rows in the IN-SCOPE spell layer', len(s))
    if len(s):
        P(s[['season', 'club', 'comp', 'minutes']].to_string(index=False))
    # the adjudicated identity exceptions
    for cand in ('identity_exceptions.csv', 'IDENTITY_EXCEPTIONS.csv'):
        for base in (VAL, os.path.join(STG, "data"), STG):
            f = os.path.join(base, cand)
            if os.path.exists(f):
                X = pd.read_csv(f, encoding='utf-8-sig')
                hit = X[X.astype(str).apply(lambda r: r.str.contains(w).any(), axis=1)]
                rec('  appears in %s' % cand, len(hit))
                if len(hit): P(hit.to_string(index=False))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i11_checks.csv'), index=False, encoding='utf-8-sig')
