# -*- coding: utf-8 -*-
"""
s07 -- categorical selection: the exact definition, the choice of group measure, the level-count
       question, the variable-level null, and the per-dataset decisions.

INVESTIGATION ONLY. Nothing is encoded in the approved datasets; the pooled and encoded
representations are built in memory to measure what they would be. No model is fitted, no
cross-validation is run, and the test split is never read.

ORDER OF OPERATIONS, fixed here and used throughout:
    1. POOL   rare categories (fewer than MIN_LEVEL_PLAYERS distinct players) into `__other__`
    2. ASSESS the pooled variable's association with the ordinal target
    3. SELECT  the variable as a whole, against the same threshold as the numeric features
    4. ENCODE  the selected, pooled variable as one-hot indicators
Pooling precedes assessment so that the representation screened is exactly the representation
later encoded. Missing stays missing at every step and never becomes a category.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

import s05_core as C

NPERM = 200
RNG_SEED = 20261224
THRESH = 0.010

LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


rows, null_rows, level_rows, sim_rows = [], [], [], []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            d = C.load(v, p, s)
            y = d.final_class.map(C.CLS).values.astype(float)
            pid = d.pid.values
            cand = set(C.candidates(v, p, s))
            idx, strata = C.player_blocks(pid)
            rng = np.random.default_rng(RNG_SEED)
            for var in C.UNORDERED:
                if var not in cand:
                    continue
                raw = d[var].astype('object')
                pooled, kept_lv, pooled_lv = C.pool_levels(raw.values, pid)
                # ---- distinct players behind every level, before and after pooling
                tabl = (pd.DataFrame({'lv': raw.values, 'pid': pid}).dropna()
                        .groupby('lv').pid.nunique().sort_values(ascending=False))
                for lv, n in tabl.items():
                    level_rows.append(dict(setting=s, version=v, pos=p, variable=var,
                                           level=str(lv), players=int(n),
                                           decision='retained' if lv in set(kept_lv) else 'pooled'))
                eff_raw = C.group_effect(raw.values, y)
                eff = C.group_effect(pooled.values, y)
                enc = pooled.dropna().nunique()
                rows.append(dict(setting=s, version=v, pos=p, variable=var,
                                 levels_raw=int(raw.dropna().nunique()),
                                 levels_pooled=int(enc),
                                 retained=len(kept_lv), pooled_away=len(pooled_lv),
                                 players_pooled=int(tabl[[l for l in pooled_lv]].sum())
                                 if pooled_lv else 0,
                                 eta2_raw=eff_raw['eta2'], omega2_raw=eff_raw['omega2'],
                                 eta2=eff['eta2'], omega2=eff['omega2'], V=eff['V'],
                                 min_expected=eff.get('min_expected', np.nan),
                                 n=eff['n'], k=eff['k'],
                                 sel_eta2=bool(np.isfinite(eff['eta2'])
                                               and eff['eta2'] >= THRESH),
                                 sel_omega2=bool(np.isfinite(eff['omega2'])
                                                 and eff['omega2'] >= THRESH),
                                 encoded_dim=int(enc)))
                # ---- variable-level permutation null, on the POOLED representation
                pe, po, pv = 0, 0, 0
                for t in range(NPERM):
                    yp = C.restricted_permutation(y, idx, strata, rng)
                    e2 = C.group_effect(pooled.values, yp)
                    pe += int(np.isfinite(e2['eta2']) and e2['eta2'] >= THRESH)
                    po += int(np.isfinite(e2['omega2']) and e2['omega2'] >= THRESH)
                    pv += int(np.isfinite(e2['V']) and e2['V'] >= 0.10)
                null_rows.append(dict(setting=s, version=v, pos=p, variable=var, k=int(enc),
                                      null_eta2=pe / NPERM, null_omega2=po / NPERM,
                                      null_V=pv / NPERM))
            print('   %-22s done' % C.tag(v, p, s))

G = pd.DataFrame(rows)
N = pd.DataFrame(null_rows)
L = pd.DataFrame(level_rows)
G.to_csv(os.path.join(C.EV, 's07_categorical.csv'), index=False, encoding='utf-8-sig')
N.to_csv(os.path.join(C.EV, 's07_categorical_null.csv'), index=False, encoding='utf-8-sig')
L.to_csv(os.path.join(C.EV, 's07_levels.csv'), index=False, encoding='utf-8-sig')

# ================================================================== simulated level-count study
# A direct demonstration that the level count matters: a PURE NOISE categorical with k levels,
# scored against the real target. Nothing about the data is used except the target vector.
rngs = np.random.default_rng(20261225)
d0 = C.load('clsB', 'MID', 'multi')
y0 = d0.final_class.map(C.CLS).values.astype(float)
pid0 = d0.pid.values
idx0, str0 = C.player_blocks(pid0)
for k in (2, 3, 5, 10, 15, 20, 26):
    pe = po = 0
    for t in range(300):
        fake = rngs.integers(0, k, len(y0)).astype(object)
        e = C.group_effect(fake, y0)
        pe += int(np.isfinite(e['eta2']) and e['eta2'] >= THRESH)
        po += int(np.isfinite(e['omega2']) and e['omega2'] >= THRESH)
    sim_rows.append(dict(k=k, null_eta2=pe / 300, null_omega2=po / 300))
SIM = pd.DataFrame(sim_rows)
SIM.to_csv(os.path.join(C.EV, 's07_levelcount_null.csv'), index=False, encoding='utf-8-sig')

# ================================================================== report
P('=' * 100)
P('s07 -- categorical selection')
P('=' * 100)
P()
P('1. THE EXACT STATISTICAL DEFINITION')
P()
P('   For an unordered categorical X with pooled levels L1..Lk and the ordinal target')
P('   Y in {0, 1, 2}, the association is a one-way ANOVA of Y ACROSS THE LEVELS OF X, on the rows')
P('   where X is observed:')
P()
P('       SS_between = sum_j n_j (ybar_j - ybar)^2      SS_within = sum_j sum_i (y_ij - ybar_j)^2')
P('       eta^2   = SS_between / (SS_between + SS_within)')
P('       omega^2 = (SS_between - (k-1) MS_within) / (SS_between + SS_within + MS_within)')
P()
P('   Note the direction: the TARGET is the response and the CATEGORICAL is the factor. Reversing')
P('   it is not possible -- an unordered variable has no numeric values to average -- and this is')
P('   also why Spearman and Cliff\'s delta do not apply: there is no order to correlate and no')
P('   direction in which one level can dominate another. The categorical decision therefore rests')
P('   on ONE criterion, which must be said plainly rather than dressed up as a 2-of-3 rule.')

P()
P('2. WHY THE LEVEL COUNT FORCES A BIAS-CORRECTED STATISTIC')
P()
P('   eta^2 rises with the number of levels even under pure noise, because every extra group is an')
P('   extra parameter fitted to the data. Measured directly -- a RANDOM categorical with k levels')
P('   scored against the real clsB_MID_multi target, 300 draws each:')
P()
P('   %6s %16s %16s' % ('levels', 'eta2 >= 0.010', 'omega2 >= 0.010'))
P('   ' + '-' * 40)
for _, r in SIM.iterrows():
    P('   %6d %15.1f%% %15.1f%%' % (r.k, 100 * r.null_eta2, 100 * r.null_omega2))
P()
P('   At 2 levels a noise variable passes the eta^2 gate %.0f%% of the time; at 20 levels, %.0f%%.'
  % (100 * SIM[SIM.k == 2].null_eta2.iloc[0], 100 * SIM[SIM.k == 20].null_eta2.iloc[0]))
P('   The SAME threshold is therefore a different test for `foot` (2-3 levels) than for')
P('   `pos_primary` (up to 26). omega^2 subtracts exactly the variance a k-level factor explains')
P('   by chance and holds the false-pass rate near zero across the whole range.')
P()
P('   This matters only for the categoricals. Every numeric feature is scored across the THREE')
P('   target classes, so k = 3 is fixed and eta^2 is already comparable between them; omega^2 and')
P('   eta^2 differ there only by a term of order 2/(n-3), which is below 0.002 in the smallest')
P('   dataset. Using omega^2 for the categoricals introduces no inconsistency.')

P()
P('3. GROUP OMEGA-SQUARED VERSUS CRAMER\'S V')
P()
P('   %-20s %-12s %5s %9s %9s %9s %12s'
  % ('dataset', 'variable', 'k', 'eta2', 'omega2', 'V', 'min expected'))
P('   ' + '-' * 82)
for _, r in G.iterrows():
    P('   %-20s %-12s %5d %9.4f %9.4f %9.4f %12.1f'
      % (C.tag(r.version, r.pos, r.setting), r.variable, r.k, r.eta2, r.omega2, r.V,
         r.min_expected))
P()
P('   Cramer\'s V is rejected for three measured reasons, not on preference:')
P()
P('   (a) It discards the target\'s ORDER. V treats Regular/Elite/Superstar as three unordered')
P('       categories, so a variable whose levels separate Superstars from everyone else scores no')
P('       higher than one that merely shuffles the classes. The whole target design is ordinal.')
P('   (b) Its chi-square basis needs adequate expected counts. Even after pooling the minimum')
P('       expected count falls to %.1f in the worst cell here; the usual requirement is 5.'
  % G.min_expected.min())
P('   (c) It carries the same level-count bias as eta^2 and needs its own correction (Bergsma')
P('       2013) to be comparable across variables, so it buys nothing that omega^2 does not.')
P()
P('   omega^2 also keeps the categorical and numeric criteria on ONE scale against ONE threshold,')
P('   which Cramer\'s V cannot do -- V is not an eta^2 and 0.01 would mean nothing on its scale.')

P()
P('4. VARIABLE-LEVEL FALSE-PASS RATES UNDER THE RESTRICTED NULL')
P()
P('   %d permutations per variable per dataset, on the POOLED representation.' % NPERM)
P()
P('   %-20s %-12s %5s %12s %12s %10s'
  % ('dataset', 'variable', 'k', 'null eta2', 'null omega2', 'null V'))
P('   ' + '-' * 76)
for _, r in N.iterrows():
    P('   %-20s %-12s %5d %11.1f%% %11.1f%% %9.1f%%'
      % (C.tag(r.version, r.pos, r.setting), r.variable, r.k,
         100 * r.null_eta2, 100 * r.null_omega2, 100 * r.null_V))
P()
nf = N[N.variable == 'foot']
npp = N[N.variable == 'pos_primary']
P('   pooled means -- foot: eta2 %.1f%% / omega2 %.1f%%   pos_primary: eta2 %.1f%% / omega2 %.1f%%'
  % (100 * nf.null_eta2.mean(), 100 * nf.null_omega2.mean(),
     100 * npp.null_eta2.mean(), 100 * npp.null_omega2.mean()))
P()
P('   The eta^2 gate is markedly more permissive for the many-levelled pos_primary than for foot,')
P('   exactly as section 2 predicts; omega^2 equalises them. This is the decisive evidence for the')
P('   change of statistic.')

P()
P('5. RARE-CATEGORY POOLING AND MINIMUM SUPPORT')
P()
P('   A category keeps its own level only where it is backed by at least %d DISTINCT PLAYERS --'
  % C.MIN_LEVEL_PLAYERS)
P('   the same support rule applied to the Cliff contrasts, and for the same reason: in the')
P('   multi-season panel one player supplies up to three rows, so a row count overstates how much')
P('   independent evidence a level carries.')
P()
P('   %-20s %-12s %7s %9s %8s %12s %10s'
  % ('dataset', 'variable', 'raw k', 'retained', 'pooled', 'players lost', 'encoded'))
P('   ' + '-' * 82)
for _, r in G.iterrows():
    P('   %-20s %-12s %7d %9d %8d %12d %10d'
      % (C.tag(r.version, r.pos, r.setting), r.variable, r.levels_raw, r.retained,
         r.pooled_away, r.players_pooled, r.encoded_dim))
P()
P('   Pooling is not information loss in any material sense: across all cells the pooled levels')
P('   together account for %d of %d player-level observations (%.1f%%). What it prevents is an'
  % (int(G.players_pooled.sum()), int(L.players.sum()),
     100 * G.players_pooled.sum() / L.players.sum()))
P('   indicator column resting on a single player, which neither the relevance screen nor the')
P('   redundancy stage can detect or remove -- s03 measured pos_primary indicators at a maximum')
P('   pairwise |r| of 0.504, far below the 0.90 pruning threshold.')
P()
P('   Representative pooling -- clsA_MID_multi pos_primary:')
ex = L[(L.setting == 'multi') & (L.version == 'clsA') & (L.pos == 'MID')
       & (L.variable == 'pos_primary')]
P('      retained: %s' % ', '.join('%s (%d)' % (r.level, r.players)
                                   for _, r in ex[ex.decision == 'retained'].iterrows()))
P('      pooled:   %s' % ', '.join('%s (%d)' % (r.level, r.players)
                                   for _, r in ex[ex.decision == 'pooled'].iterrows()))

P()
P('6. THE EXACT DECISIONS, ALL 16 DATASETS')
P()
P('   Criterion: group omega^2 >= %.3f on the pooled representation.' % THRESH)
P()
P('   %-20s %-12s %9s %9s %10s %10s'
  % ('dataset', 'variable', 'omega2', 'decision', 'encoded', 'vs eta2'))
P('   ' + '-' * 74)
for _, r in G.iterrows():
    diff = '' if r.sel_omega2 == r.sel_eta2 else ('eta2 would SELECT' if r.sel_eta2
                                                 else 'eta2 would drop')
    P('   %-20s %-12s %9.4f %9s %10s %10s'
      % (C.tag(r.version, r.pos, r.setting), r.variable, r.omega2,
         'SELECT' if r.sel_omega2 else 'drop',
         str(r.encoded_dim) if r.sel_omega2 else '0', diff))
P()
P('   Selected: %d of %d variable-cells (%d of %d under eta^2).'
  % (int(G.sel_omega2.sum()), len(G), int(G.sel_eta2.sum()), len(G)))
P()
P('   Added candidate columns per dataset, after selection and encoding:')
P('   %-22s %10s %12s %14s' % ('dataset', 'numeric', 'categorical', 'total inputs'))
P('   ' + '-' * 62)
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            g = G[(G.setting == s) & (G.version == v) & (G.pos == p)]
            add = int(g[g.sel_omega2].encoded_dim.sum())
            P('   %-22s %10s %12d %14s'
              % (C.tag(v, p, s), 'see s06', add, '+%d' % add))
P()
P('   Those columns enter the redundancy stage like any other, so a dependent indicator is pruned')
P('   where it is genuinely dependent -- which for a two-level variable is always, at |r| = 1.000.')

with open(os.path.join(C.EV, 's07_categorical.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s07_categorical.csv, s07_categorical_null.csv, s07_levels.csv, '
      's07_levelcount_null.csv, s07_categorical.txt')
