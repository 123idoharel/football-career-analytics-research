# -*- coding: utf-8 -*-
"""INVESTIGATION 10 (brief section 2) - Version B: class counts, positions, and the missing player.

Three things are asked for:
  2.1 why the Elite/Regular counts differ from the previously published ones, whether the mechanism is
      genuinely Version A's with only the windows changed, and representative players whose class turns
      on a specific Elite criterion.
  2.2 the positional distribution: section C.3 reports GK 255 / DEF 1,455 / MID 1,161 / FWD 884 while the
      saved datasets hold GK 255 / DEF 1,431 / MID 1,156 / FWD 912.
  2.3 the single Version B player that could not be aligned.
Plus the actual saved populations and class counts at every depth.

Writes investigation/out/i10_*.csv
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
DATA = os.path.join(STG, 'data')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    tag = '' if pub is None else '[published %s%s]' % (
        F(pub), '' if pub == got else '  DIFF %+d' % (got - pub))
    P("  %-56s %10s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, tag, note))

ALL = pd.read_parquet(os.path.join(CORE, 's08_classB_labels.parquet'))
P("columns: %s" % list(ALL.columns))
# the table carries the Version A control rows too (version 'A', no depth); Version B is the rest
CTRL = ALL[ALL.version == 'A']
B = ALL[ALL.version == 'B'].copy()
B['depth'] = B.depth.astype(int)
DEPTHS = sorted(B.depth.unique())
rec('Version A control rows in the table', len(CTRL), 2101)
rec('Version B rows in the table', len(B))

# ---------------------------------------------------------------- 1. the saved populations
P("\n=== 1. the ACTUAL saved Version B populations and class counts, per depth ===")
PUB = {1: (26, 128, 1947), 2: (26, 128, 1947), 3: (26, 128, 1947), 5: (26, 128, 1947)}
rows = []
for d in DEPTHS:
    s = B[B.depth == d]
    c = s.final_class.value_counts()
    rec('depth H=%d: observations' % d, len(s))
    rec('  Superstar', int(c.get('Superstar', 0)))
    rec('  Elite', int(c.get('Elite', 0)))
    rec('  Regular', int(c.get('Regular', 0)))
    rows.append({'depth': d, 'observations': len(s), 'players': s.wy.nunique(),
                 'Superstar': int(c.get('Superstar', 0)), 'Elite': int(c.get('Elite', 0)),
                 'Regular': int(c.get('Regular', 0))})
T = pd.DataFrame(rows)
T.to_csv(os.path.join(OUT, 'i10_version_b_by_depth.csv'), index=False, encoding='utf-8-sig')

# the same, as the datasets actually hold it
P("\n  as saved in the 8 classification_B datasets:")
tot = collections.Counter(); perpos = {}
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    f = os.path.join(DATA, 'classification_B', '%s_single.parquet' % pos)
    if not os.path.exists(f):
        f = os.path.join(DATA, 'classification_B_%s_single.parquet' % pos)
    if not os.path.exists(f):
        import glob as _g
        c = _g.glob(os.path.join(DATA, '**', '*classification_B*%s*single*' % pos), recursive=True)
        f = c[0] if c else None
    if f and os.path.exists(f):
        d = pd.read_parquet(f)
        perpos[pos] = d
        rec('    %s_single rows' % pos, len(d))
        tot[pos] = len(d)
if perpos:
    rec('    total', sum(tot.values()), 3755 if sum(tot.values()) == 3755 else None)

# ---------------------------------------------------------------- 2. the positional reconciliation
P("\n=== 2. the positional distribution (brief section 2.2) ===")
P("  [section C.3 reports GK 255 / DEF 1,455 / MID 1,161 / FWD 884 = 3,755]")
if 'pos_career' in B.columns:
    c = B[B.depth == DEPTHS[0]].pos_career.value_counts()
    P("  career position (section C.3's measure, posof over the whole window):")
    P("    GK %s  DEF %s  MID %s  FWD %s  total %s"
      % (F(c.get('GK', 0)), F(c.get('DEF', 0)), F(c.get('MID', 0)), F(c.get('FWD', 0)),
         F(int(c.sum()))))
for col in [c for c in B.columns if c.startswith('pos')]:
    P("    column %-16s distinct values %s" % (col, B[col].nunique()))
# the per-depth position is not stored on the label table: the assembly recomputes it, so it is read
# back out of the saved datasets, which is where it actually lands
P("\n  per-depth position as the datasets actually assign it:")
ASG = []
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    d = pd.read_parquet(os.path.join(DATA, 'classification_B', '%s_single.parquet' % pos),
                        columns=['pid', 'depth'] if 'depth' else None)
    d = d.assign(pos_assigned=pos)
    ASG.append(d[['pid', 'depth', 'pos_assigned']] if 'depth' in d.columns
               else d[['pid', 'pos_assigned']])
ASG = pd.concat(ASG, ignore_index=True)
rec('rows across the four single-history Version B datasets', len(ASG))
if 'depth' in ASG.columns:
    for d in sorted(ASG.depth.dropna().unique()):
        c2 = ASG[ASG.depth == d].pos_assigned.value_counts()
        P("    H=%s  GK %5s  DEF %6s  MID %6s  FWD %6s  total %6s"
          % (d, F(c2.get('GK', 0)), F(c2.get('DEF', 0)), F(c2.get('MID', 0)),
             F(c2.get('FWD', 0)), F(int(c2.sum()))))
    J = ASG.merge(B[['pid', 'depth', 'pos_career', 'final_class']],
                  left_on=['pid', 'depth'], right_on=['pid', 'depth'], how='left')
else:
    c2 = ASG.pos_assigned.value_counts()
    P("    all depths pooled  GK %5s  DEF %6s  MID %6s  FWD %6s  total %6s"
      % (F(c2.get('GK', 0)), F(c2.get('DEF', 0)), F(c2.get('MID', 0)), F(c2.get('FWD', 0)),
         F(int(c2.sum()))))
    J = ASG.merge(B[B.depth == DEPTHS[0]][['pid', 'pos_career', 'final_class']],
                  on='pid', how='left')
rec('assigned rows that matched a label row', int(J.pos_career.notna().sum()), None,
    'of %s' % F(len(J)))
X = pd.crosstab(J.pos_career, J.pos_assigned)
P("\n  career position (rows) against the position the datasets assign (columns):")
P(X.to_string())
X.to_csv(os.path.join(OUT, 'i10_position_crosstab.csv'), encoding='utf-8-sig')
rec('players whose career and assigned position differ',
    int((J.pos_career != J.pos_assigned).sum()), None,
    'the approved per-horizon rule, not the career aggregate')
J[J.pos_career != J.pos_assigned].to_csv(os.path.join(OUT, 'i10_position_moves.csv'),
                                         index=False, encoding='utf-8-sig')
missing = set(B[B.depth == DEPTHS[0]].pid) - set(ASG.pid)
rec('Version B players present in the labels but in NO dataset', len(missing),
    None, str(sorted(missing)[:4]))
if missing:
    P("\n  the unplaced player(s):")
    P(B[B.pid.isin(missing)].to_string(index=False))

# ---------------------------------------------------------------- 3. the unalignable player
P("\n=== 3. the Version B player that could not be aligned (brief section 2.3) ===")
POOL = os.path.join(ROOT, 'research', 'academic_research', '02_execution_checkpoint_E08_E12')
cands = []
for root, _, files in os.walk(os.path.join(ROOT, 'research', 'academic_research')):
    for fn in files:
        if 'class' in fn.lower() and fn.endswith('.csv') and 'b' in fn.lower():
            cands.append(os.path.join(root, fn))
rec('candidate published Version B files found', len(cands))
for c in cands[:6]:
    P("    %s" % os.path.relpath(c, ROOT))
SP = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'), columns=['pid', 'wy', 'player_name'])
WY = SP.drop_duplicates('wy')
rec('distinct Wyscout ids in the in-scope spell layer', WY.wy.nunique())
rec('distinct Wyscout ids in the Version B label table', B.wy.nunique())
miss = set(B.wy) - set(WY.wy)
rec('Version B players absent from the spell layer', len(miss), None, str(sorted(miss)[:5]))

# ---------------------------------------------------------------- 4. the Elite route evidence
P("\n=== 4. which Elite criterion decides each case (brief section 2.1) ===")
if 'route' in B.columns:
    for d in DEPTHS:
        s = B[(B.depth == d) & (B.final_class == 'Elite')]
        c = s.route.value_counts()
        P("  H=%d, %s Elite:" % (d, F(len(s))))
        for k, v in c.head(10).items():
            P("      %-44s %6s" % (k, F(v)))
    P("\n  players whose Elite status rests on a SINGLE criterion:")
    s = B[(B.depth == DEPTHS[0]) & (B.final_class == 'Elite')]
    single = s[~s.route.astype(str).str.contains(r'\+')]
    rec('    single-criterion Elite at H=%d' % DEPTHS[0], len(single))
    for k, v in single.route.value_counts().items():
        ex = single[single.route == k].head(2)
        P("      %-28s %5s   e.g. %s" % (k, F(v), ', '.join(ex.wy.astype(str))))
    single.to_csv(os.path.join(OUT, 'i10_single_criterion_elite.csv'), index=False,
                  encoding='utf-8-sig')
    P("\n  class stability across depths:")
    piv = B.pivot_table(index='wy', columns='depth', values='final_class', aggfunc='first')
    nun = piv.nunique(axis=1)
    rec('    players with the same class at every depth', int((nun == 1).sum()))
    rec('    players whose class changes with depth', int((nun > 1).sum()),
        None, 'the outcome window moves with H, so this is expected')
    piv.to_csv(os.path.join(OUT, 'i10_class_by_depth.csv'), encoding='utf-8-sig')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i10_checks.csv'), index=False, encoding='utf-8-sig')
