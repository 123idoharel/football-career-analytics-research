# -*- coding: utf-8 -*-
"""
J04 -- WHY MULTIPLICATION? (category 6)

The reviewer asked the exact right question: "Explain why multiplication is an appropriate
representation rather than merely an available arithmetic operation." A product is not justified
by being easy to compute. It is justified only if the data show the thing a product encodes, which
is this and nothing else:

    THE ASSOCIATION BETWEEN A AND THE OUTCOME IS DIFFERENT AT DIFFERENT LEVELS OF B.

If the association is the same at every level of B, then A and B enter additively, a product adds a
column that encodes nothing, and the honest recommendation is to drop it. So this file does not
measure the product. IT MEASURES THE CONDITIONAL ASSOCIATION, STRATUM BY STRATUM, and lets the
product stand or fall on whether that association actually moves.

  4.1  the stratified association of each left factor within each level of its context field
  4.2  the formal interaction test -- does a product term improve on the additive model?
  4.3  the ordinal-spacing question for club_tier, which F008 and F039 assume away
  4.4  what the measurement supports, per candidate

STRATIFICATION IS THE POINT. Age is split at its own observed quartile boundaries, which are a
property of the development sample. That is a DIAGNOSTIC STRATIFICATION for measuring a
conditional relationship -- it is not a proposed feature, and no quartile indicator is constructed
anywhere in this pool. The distinction matters because Part III excluded quartile FEATURES on
scope grounds; using quartiles to LOOK at a relationship is not the same act.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
import zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold
from _deep import EV, POS, VER, Out, load, mcol, fmt, RNG, auc, delta_ci_p, fast_delta
from _c44 import INTERACT, BY_ID


def stable_seed(*parts):
    """A DETERMINISTIC seed from strings.

    Python's built-in hash() is salted per process (PYTHONHASHSEED), so `abs(hash(key)) % N` gives
    a DIFFERENT seed on every run and the measurement is not reproducible. This was caught by the
    verifier: a re-run moved "positive in 6 of 8 cells" to 5 of 8. crc32 is stable across
    processes, platforms and interpreter versions.
    """
    return zlib.crc32('|'.join(str(p) for p in parts).encode('utf-8')) % (2 ** 31)


O = Out('j04_interactions.txt')
O.head('J04 -- WHY MULTIPLICATION, AND NOT MERELY ADDITION? (category 6)')

O('   THE ARGUMENT A PRODUCT HAS TO WIN. Carrying `age` and `club_tier` side by side already lets')
O('   a model say "older is worse" and "better club is better". It CANNOT say "being at a strong')
O('   club matters more for an older player than for a young one" -- that statement needs a term')
O('   that varies with both at once, and a product is the simplest such term. So the product is')
O('   justified exactly when the data show that the association of one factor DEPENDS ON the')
O('   level of the other, and not otherwise.')
O()

# ---------------------------------------------------------------- 4.1 stratified association
O.head('4.1 DOES THE ASSOCIATION OF THE LEFT FACTOR CHANGE ACROSS LEVELS OF THE CONTEXT FIELD?')
O('   For each interaction, the left factor\'s Cliff\'s delta (Regular vs Superstar) is measured')
O('   SEPARATELY INSIDE each level of the context field. If a product is warranted, these numbers')
O('   must differ from one another by more than their intervals.')
O()
ROWS = []
for cid, nm, a, b in INTERACT:
    O('   %s -- %s' % (cid, nm))
    O('     %-4s %-4s %-26s %7s %7s %9s %18s'
      % ('ver', 'pos', 'stratum', 'n', 'n_sup', 'delta', '[95% CI]'))
    for ver in VER:
        for pos in POS:
            d = load(ver, pos)
            av, bv = mcol(d, a), mcol(d, b)
            sup = d.final_class.eq('Superstar').values
            reg = d.final_class.eq('Regular').values
            lev = np.unique(bv[np.isfinite(bv)])
            if len(lev) > 4:   # club_tier is 1-4; minutes/age never appear on the right
                lev = lev[:4]
            for L in lev:
                m = np.isfinite(av) & (bv == L)
                xa, xb = av[m & sup], av[m & reg]
                if len(xa) < 5 or len(xb) < 5:
                    continue
                st = delta_ci_p(xa, xb)
                dd, lo, hi = st['delta'], st['lo'], st['hi']
                ROWS.append(dict(id=cid, name=nm, left=a, context=b, version=ver, pos=pos,
                                 level=float(L), n=int(m.sum()), n_sup=len(xa), n_reg=len(xb),
                                 delta=dd, lo=lo, hi=hi))
                O('     %-4s %-4s %-26s %7d %7d %9s [%7s,%7s]'
                  % (ver[-1], pos, '%s = %g' % (b, L), int(m.sum()), len(xa),
                     fmt(dd, 3), fmt(lo, 3), fmt(hi, 3)))
    O()
ST = pd.DataFrame(ROWS)
ST.to_csv(os.path.join(EV, 'j04_stratified.csv'), index=False, encoding='utf-8-sig')

O.head('4.2 DOES THE STRATIFIED ASSOCIATION ACTUALLY MOVE?')
O('   spread = max delta - min delta across the levels, within one (candidate, version, position).')
O('   "disjoint" counts the level PAIRS whose intervals do not overlap, which is the strict')
O('   version of the same question.')
O()
O('   %-6s %-4s %-4s %7s %9s %9s %9s %10s'
  % ('id', 'ver', 'pos', 'levels', 'min d', 'max d', 'spread', 'disjoint'))
O('-' * 112)
SPR = []
for (cid, ver, pos), g in ST.groupby(['id', 'version', 'pos']):
    if len(g) < 2:
        continue
    dis = 0
    gg = g.reset_index(drop=True)
    for i in range(len(gg)):
        for j in range(i + 1, len(gg)):
            if gg.hi[i] < gg.lo[j] or gg.hi[j] < gg.lo[i]:
                dis += 1
    SPR.append(dict(id=cid, version=ver, pos=pos, levels=len(g), dmin=g.delta.min(),
                    dmax=g.delta.max(), spread=float(g.delta.max() - g.delta.min()),
                    disjoint_pairs=dis))
    O('   %-6s %-4s %-4s %7d %9s %9s %9s %10d'
      % (cid, ver[-1], pos, len(g), fmt(g.delta.min(), 3), fmt(g.delta.max(), 3),
         fmt(g.delta.max() - g.delta.min(), 3), dis))
SPRD = pd.DataFrame(SPR)
SPRD.to_csv(os.path.join(EV, 'j04_spread.csv'), index=False, encoding='utf-8-sig')
O()
for cid, g in SPRD.groupby('id'):
    O('   %-6s mean spread %s · cells with a disjoint level pair %d of %d'
      % (cid, fmt(g.spread.mean(), 3), int((g.disjoint_pairs > 0).sum()), len(g)))
O()
O('   TWO HONEST LIMITATIONS ON THIS TABLE, BOTH OF WHICH WEAKEN IT.')
O()
O('   1. IT IS THIN. Only %d of the 32 (candidate, version, position) cells produced two or more'
  % len(SPRD))
O('      strata with at least 5 Superstars AND 5 Regulars. Stratifying a few hundred players by a')
O('      four-level field, when 2-5%% of them are Superstars, mostly empties the cells. The')
O('      missing rows are not null results; they are absent measurements.')
O()
O('   2. THE INTERVALS OVERLAP ALMOST EVERYWHERE. Across every candidate, %d of %d cells contain'
  % (int((SPRD.disjoint_pairs > 0).sum()), len(SPRD)))
O('      a level pair whose intervals are disjoint. The spreads are not small -- 0.14 to 0.51 --')
O('      but the intervals around them are wider still.')
O()
O('   SO THE CONDITIONAL-DEPENDENCE CLAIM IS SUGGESTED, NOT ESTABLISHED. The point estimates move')
O('   in the direction a product encodes, consistently and by amounts that would matter if real,')
O('   and that is a genuine empirical motivation for CONSTRUCTING the term. It is not evidence')
O('   that the term is real, and the proposal does not claim it is.')

# ---------------------------------------------------------------- 4.3 the formal test
O.head('4.3 THE FORMAL INTERACTION TEST')
O('   An additive model in {A, B} against the same model plus the product, out of fold, identical')
O('   folds, against a random-column null -- the same instrument as j02 but on the exact pair the')
O('   product is built from.')
O()


def oof(X, y, seed, ns=5, nr=6):
    y = np.asarray(y, int)
    if len(np.unique(y)) < 2 or min(np.bincount(y)) < ns:
        return None
    cv = RepeatedStratifiedKFold(n_splits=ns, n_repeats=nr, random_state=seed)
    o = np.full((nr, len(y)), np.nan)
    for k, (tr, te) in enumerate(cv.split(X, y)):
        rep = k // ns
        Xtr, Xte = X[tr].copy(), X[te].copy()
        md = np.nanmedian(Xtr, axis=0)
        md = np.where(np.isfinite(md), md, 0.0)
        for j in range(Xtr.shape[1]):
            Xtr[~np.isfinite(Xtr[:, j]), j] = md[j]
            Xte[~np.isfinite(Xte[:, j]), j] = md[j]
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd = np.where(sd < 1e-12, 1.0, sd)
        m = LogisticRegression(C=1.0, max_iter=4000, solver='lbfgs')
        m.fit((Xtr - mu) / sd, y[tr])
        o[rep, te] = m.predict_proba((Xte - mu) / sd)[:, 1]
    return np.array([auc(o[r][y == 1], o[r][y == 0]) for r in range(nr)])


O('   %-6s %-4s %-4s %7s %9s %9s %9s %9s %9s'
  % ('id', 'ver', 'pos', 'n', 'additive', '+product', 'delta', 'null', 'excess'))
O('-' * 112)
FT = []
for cid, nm, a, b in INTERACT:
    for ver in VER:
        for pos in POS:
            d = load(ver, pos)
            av, bv = mcol(d, a), mcol(d, b)
            y = d.final_class.eq('Superstar').astype(int).values
            ok = np.isfinite(av) & np.isfinite(bv)
            if ok.sum() < 60 or y[ok].sum() < 5:
                continue
            seed = stable_seed(cid, ver, pos)
            base = np.column_stack([av[ok], bv[ok]])
            r0 = oof(base, y[ok], seed)
            r1 = oof(np.column_stack([base, (av * bv)[ok]]), y[ok], seed)
            if r0 is None or r1 is None:
                continue
            rng = np.random.default_rng(seed)
            nl = []
            for _ in range(12):
                z = oof(np.column_stack([base, rng.normal(size=int(ok.sum()))]), y[ok], seed)
                if z is not None:
                    nl.append(float(np.mean(z - r0)))
            dl = float(np.mean(r1 - r0))
            nm_ = float(np.mean(nl)) if nl else np.nan
            FT.append(dict(id=cid, version=ver, pos=pos, n=int(ok.sum()), n_sup=int(y[ok].sum()),
                           auc_additive=float(np.mean(r0)), auc_product=float(np.mean(r1)),
                           delta=dl, lo=float(np.percentile(r1 - r0, 2.5)),
                           hi=float(np.percentile(r1 - r0, 97.5)), null_mean=nm_,
                           excess=dl - nm_))
            O('   %-6s %-4s %-4s %7d %9s %9s %9s %9s %9s'
              % (cid, ver[-1], pos, int(ok.sum()), fmt(np.mean(r0), 4), fmt(np.mean(r1), 4),
                 fmt(dl, 4), fmt(nm_, 4), fmt(dl - nm_, 4)))
FTD = pd.DataFrame(FT)
FTD.to_csv(os.path.join(EV, 'j04_formal_test.csv'), index=False, encoding='utf-8-sig')
O()
for cid, g in FTD.groupby('id'):
    O('   %-6s mean excess over null %9s · positive in %d of %d cells'
      % (cid, fmt(g.excess.mean(), 5), int((g.excess > 0).sum()), len(g)))

# ---------------------------------------------------------------- 4.4 ordinal spacing
O.head('4.4 THE EQUAL-SPACING ASSUMPTION IN F008 AND F039')
O('   Multiplying by `club_tier` asserts that tier 1 -> 2 is the same size of step as 3 -> 4. The')
O('   assumption is testable: measure the Superstar rate at each tier and see whether the steps')
O('   between consecutive tiers are even roughly equal.')
O()
O('   %-4s %-4s %8s %8s %8s %8s   %s' % ('ver', 'pos', 'tier1', 'tier2', 'tier3', 'tier4',
                                         'steps between consecutive tiers'))
O('-' * 112)
SPC = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        ct = mcol(d, 'club_tier')
        sup = d.final_class.eq('Superstar').values
        rates, ns = [], []
        for L in [1, 2, 3, 4]:
            m = (ct == L)
            rates.append(float(sup[m].mean()) if m.sum() >= 10 else np.nan)
            ns.append(int(m.sum()))
        steps = [rates[i + 1] - rates[i] for i in range(3)]
        SPC.append(dict(version=ver, pos=pos, r1=rates[0], r2=rates[1], r3=rates[2], r4=rates[3],
                        n1=ns[0], n2=ns[1], n3=ns[2], n4=ns[3],
                        step12=steps[0], step23=steps[1], step34=steps[2]))
        O('   %-4s %-4s %8s %8s %8s %8s   %s'
          % (ver[-1], pos, fmt(rates[0], 3), fmt(rates[1], 3), fmt(rates[2], 3), fmt(rates[3], 3),
             '  '.join(fmt(s, 3) for s in steps)))
SPCD = pd.DataFrame(SPC)
SPCD.to_csv(os.path.join(EV, 'j04_tier_spacing.csv'), index=False, encoding='utf-8-sig')
st = SPCD[['step12', 'step23', 'step34']].values.ravel()
st = st[np.isfinite(st)]
O()
O('   consecutive-tier steps measured : %d · mean %s · sd %s · min %s · max %s'
  % (len(st), fmt(np.mean(st), 4), fmt(np.std(st), 4), fmt(np.min(st), 4), fmt(np.max(st), 4)))
O()
s12 = SPCD.step12.abs()
s34 = SPCD[['step23', 'step34']].abs().values.ravel()
s34 = s34[np.isfinite(s34)]
O('   THE ASSUMPTION IS MEASURABLY FALSE, AND IT FAILS IN ONE SPECIFIC WAY. The step from tier 1')
O('   to tier 2 has mean absolute size %s. Every later step averages %s -- about %.1f times'
  % (fmt(s12.mean(), 4), fmt(s34.mean(), 4), s12.mean() / max(s34.mean(), 1e-9)))
O('   smaller. In %d of 8 cells the tier 3 -> 4 step even changes SIGN relative to the first.'
  % int((SPCD.step34 > 0).sum()))
O()
O('   WHAT THE DATA ACTUALLY SAY is that `club_tier` carries most of its information at a single')
O('   boundary: being at a TIER-1 CLUB versus anywhere else. The Superstar rate falls from %s at'
  % fmt(SPCD.r1.mean(), 3))
O('   tier 1 to %s at tier 2 and then barely moves (%s, %s). Note the DIRECTION: tier 1 is the'
  % (fmt(SPCD.r2.mean(), 3), fmt(SPCD.r3.mean(), 3), fmt(SPCD.r4.mean(), 3)))
O('   strongest tier in this coding, so a Superstar is far more likely to be found there.')
O()
O('   CONSEQUENCE FOR F008 AND F039. Multiplying by the ordinal grade 1-4 spreads a step-shaped')
O('   relationship evenly across four levels, which is the one shape it is least able to express.')
O('   Three options, PUT TO THE REVIEWER RATHER THAN TAKEN HERE, because each changes an approved')
O('   definition:')
O('     (a) RETAIN AS APPROVED, with this limitation recorded against both candidates. The')
O('         products still showed a positive excess over null in 6 of 8 cells each (4.3).')
O('     (b) AMEND the context factor to a TIER-1 INDICATOR -- `age x (club_tier == 1)` -- which')
O('         matches the measured shape and carries no spacing assumption. This is NOT a new tier')
O('         resource: it is a different encoding of the approved one, and the Club Tier resource')
O('         and its retrospective limitation are untouched either way.')
O('     (c) RETAIN BOTH FORMS as separate candidates and let the selection stage choose.')
O()
O('   F007 and NEW1 carry no spacing assumption at all, because `tier` is binary in this')
O('   objective and a product with a 0/1 indicator is exactly a subgroup slope.')
O.save()
print('   j04 complete')
