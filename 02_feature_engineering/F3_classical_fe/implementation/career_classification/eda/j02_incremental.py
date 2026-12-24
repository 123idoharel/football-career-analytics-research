# -*- coding: utf-8 -*-
"""
J02 -- DOES THE REPRESENTATION ADD ANYTHING ONCE ITS OWN COMPONENTS ARE ALREADY PRESENT?

THIS REPLACES THE PART III `gain` STATISTIC, WHICH ASKED THE WRONG QUESTION.
  Part III asked whether the candidate separates the classes better than its STRONGEST single
  component. The reviewer's section 3 corrects this: that is not the question. A ratio is not
  built to beat its numerator; it is built to express something the numerator and denominator do
  not express when both are simply present. So the comparison here is NESTED:

        base   =  the candidate's own components, by themselves
        plus   =  the same components WITH the candidate added

  and the quantity of interest is the out-of-fold difference. Where informative the same test is
  repeated against the BROADER RAW BLOCK the components belong to, which is a much harder test:
  there the candidate must add something that neither its own components nor the other 20-70
  approved metrics of its own area already carry.

THREE THINGS THAT MAKE THE NUMBER READABLE, AND WITHOUT WHICH IT IS NOT
  1. PAIRED FOLDS. Base and base+candidate are scored on identical folds in identical repeats, so
     the per-repeat difference is a paired contrast and its spread is the spread of the DIFFERENCE,
     not the much larger spread of either AUC.
  2. A RANDOM-COLUMN NULL. Adding ANY column to a penalised logistic regression perturbs its
     out-of-fold AUC. Some of that is real information and some is just an extra degree of
     freedom. The null is the same nested test with a random normal column in the candidate's
     place, over several draws, which prices the degree of freedom. The candidate has to beat
     THAT, not zero.
  3. EQUIVALENT VALID ROWS. Every comparison runs on the intersection of the rows where the
     candidate and all of its components are defined, so base and plus describe the same players.

WHAT THIS IS NOT
  It is a DIAGNOSTIC, development-only, at a fixed C = 1.0 that is never tuned, and it is reported
  as ONE of four kinds of evidence. Per the reviewer's standing instruction, NO CANDIDATE IS
  EXCLUDED ON THIS NUMBER ALONE. Its honest use is the reverse: a candidate that is empirically
  motivated, professionally meaningful and valid, but adds nothing here, is flagged as
  "representation redundant with its own components" for the selection stage to settle.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
import zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold
from _deep import EV, POS, VER, Out, load, mcol, metrics, fmt, RNG, auc
from _c44 import SPECS, BY_ID, definable, build_cell, CAT_NAME


def stable_seed(*parts):
    """A DETERMINISTIC seed from strings.

    Python's built-in hash() is salted per process (PYTHONHASHSEED), so `abs(hash(key)) % N` gives
    a DIFFERENT seed on every run and the measurement is not reproducible. This was caught by the
    verifier: a re-run moved "positive in 6 of 8 cells" to 5 of 8. crc32 is stable across
    processes, platforms and interpreter versions.
    """
    return zlib.crc32('|'.join(str(p) for p in parts).encode('utf-8')) % (2 ** 31)


O = Out('j02_incremental.txt')
O.head('J02 -- INCREMENTAL CONTRIBUTION OVER THE CANDIDATE\'S OWN COMPONENTS')

N_SPLITS, N_REPEATS, N_NULL, C_FIXED = 5, 6, 12, 1.0


def oof_auc(X, y, seed):
    """Out-of-fold AUC per repeat. Imputation and standardisation happen inside the fold."""
    y = np.asarray(y, int)
    if X.shape[1] == 0 or len(np.unique(y)) < 2 or min(np.bincount(y)) < N_SPLITS:
        return None
    cv = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=seed)
    oof = np.full((N_REPEATS, len(y)), np.nan)
    for k, (tr, te) in enumerate(cv.split(X, y)):
        rep = k // N_SPLITS
        Xtr, Xte = X[tr].copy(), X[te].copy()
        med = np.nanmedian(Xtr, axis=0)
        med = np.where(np.isfinite(med), med, 0.0)
        for j in range(Xtr.shape[1]):
            Xtr[~np.isfinite(Xtr[:, j]), j] = med[j]
            Xte[~np.isfinite(Xte[:, j]), j] = med[j]
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd = np.where(sd < 1e-12, 1.0, sd)
        m = LogisticRegression(C=C_FIXED, max_iter=4000, solver='lbfgs')
        m.fit((Xtr - mu) / sd, y[tr])
        oof[rep, te] = m.predict_proba((Xte - mu) / sd)[:, 1]
    return np.array([auc(oof[r][y == 1], oof[r][y == 0]) for r in range(N_REPEATS)])


def nested(base, cand, y, seed):
    """Paired per-repeat AUC of base vs base+cand, plus the random-column null."""
    a = oof_auc(base, y, seed)
    if a is None:
        return None
    b = oof_auc(np.column_stack([base, cand]), y, seed)
    if b is None:
        return None
    rng = np.random.default_rng(seed)
    nulls = []
    for _ in range(N_NULL):
        z = oof_auc(np.column_stack([base, rng.normal(size=len(y))]), y, seed)
        if z is not None:
            nulls.append(float(np.mean(z - a)))
    d = b - a
    return dict(auc_base=float(np.mean(a)), auc_plus=float(np.mean(b)),
                delta=float(np.mean(d)), delta_lo=float(np.percentile(d, 2.5)),
                delta_hi=float(np.percentile(d, 97.5)),
                null_mean=float(np.mean(nulls)) if nulls else np.nan,
                null_p95=float(np.percentile(nulls, 95)) if nulls else np.nan,
                excess=float(np.mean(d) - np.mean(nulls)) if nulls else np.nan)


# The broader raw block each candidate's components belong to. A candidate is tested against this
# only where it is informative -- the metric areas, not the single-column context fields.
def broad_block(ver, pos, spec):
    ms = metrics(ver, pos)
    if spec['cat'] in (1, 2, 3, 4, 5, 10) and all(c in ms for c in spec['comps']):
        keys = {'duel': ['duel'], 'pass': ['pass'], 'shot': ['shot', 'xg', 'goal'],
                'dribb': ['dribbl', 'accelerat', 'progressive run']}
        low = [c.lower() for c in spec['comps']]
        sel = []
        for _, pats in keys.items():
            if any(any(p in c for p in pats) for c in low):
                sel += [m for m in ms if any(p in m.lower() for p in pats)]
        return sorted(set(sel))
    return []


# The measurement takes ~20 minutes. `--reprint` re-renders the narrative from the cached CSV so
# that wording can be corrected without re-running the cross-validation.
CACHE = os.path.join(EV, 'j02_incremental.csv')
REPRINT = '--reprint' in sys.argv and os.path.exists(CACHE)

ROWS = []
for ver in (VER if not REPRINT else []):
    for pos in POS:
        d = load(ver, pos)
        y = d.final_class.eq('Superstar').astype(int).values
        B = build_cell(d, ver, pos)
        for s in SPECS:
            if s['id'] not in B:
                continue
            v = B[s['id']]
            comps = [mcol(d, c) for c in s['comps']]
            ok = np.isfinite(v)
            for cv in comps:
                ok &= np.isfinite(cv)
            if ok.sum() < 60 or len(np.unique(y[ok])) < 2 or y[ok].sum() < N_SPLITS:
                continue
            seed = stable_seed(ver, pos, s['id'])
            base = np.column_stack([cv[ok] for cv in comps])
            r = nested(base, v[ok], y[ok], seed)
            if r is None:
                continue
            r.update(version=ver, pos=pos, id=s['id'], cat=s['cat'], name=s['name'],
                     n=int(ok.sum()), n_sup=int(y[ok].sum()),
                     coverage=float(np.mean(np.isfinite(v))),
                     common_share=float(ok.mean()), n_components=len(s['comps']),
                     scope='components')
            ROWS.append(dict(r))
            bb = broad_block(ver, pos, s)
            if len(bb) >= 4:
                okb = ok.copy()
                cols = [mcol(d, c) for c in bb]
                bmat = np.column_stack([c[okb] for c in cols])
                rb = nested(bmat, v[okb], y[okb], seed)
                if rb is not None:
                    rb.update(version=ver, pos=pos, id=s['id'], cat=s['cat'], name=s['name'],
                              n=int(okb.sum()), n_sup=int(y[okb].sum()),
                              coverage=float(np.mean(np.isfinite(v))),
                              common_share=float(okb.mean()), n_components=len(bb),
                              scope='broad_block')
                    ROWS.append(dict(rb))
if REPRINT:
    INC = pd.read_csv(CACHE, encoding='utf-8-sig')
else:
    INC = pd.DataFrame(ROWS)
    INC['beats_null'] = INC.delta > INC.null_mean
    INC['beats_null_p95'] = INC.delta > INC.null_p95
    INC['delta_above_0'] = INC.delta_lo > 0
    INC.to_csv(CACHE, index=False, encoding='utf-8-sig')

CMP = INC[INC.scope == 'components']
CO = CMP
BR = INC[INC.scope == 'broad_block']

O.head('2.1 WHAT ADDING ANY COLUMN COSTS -- THE NULL, READ FIRST')
O('   Before a single candidate is judged, here is what a MEANINGLESS column does to this')
O('   instrument when added to the same base. If the candidates cluster around this, they are')
O('   buying nothing but a degree of freedom.')
O()
O('   random-column delta AUC over %d cells x %d draws:' % (len(CO), N_NULL))
O('     mean            %s' % fmt(CO.null_mean.mean(), 5))
O('     95th percentile %s' % fmt(CO.null_p95.mean(), 5))
O('     cells where the null is NEGATIVE (a random column HURTS) : %d of %d'
  % (int((CO.null_mean < 0).sum()), len(CO)))
O()
O('   The null is %s on average, so an extra column is very slightly %s in this instrument.'
  % (fmt(CO.null_mean.mean(), 5), 'harmful' if CO.null_mean.mean() < 0 else 'helpful'))
O('   THAT IS THE BAR. "delta AUC > 0" is not the bar.')

O.head('2.2 INCREMENTAL CONTRIBUTION OVER THE CANDIDATE\'S OWN COMPONENTS')
O('   base = the components alone · plus = components + candidate · identical folds · %d x %d CV'
  % (N_SPLITS, N_REPEATS))
O('   excess = delta minus the random-column null for that same cell.')
O()
O('   %-6s %-30s %-4s %-4s %6s %8s %8s %9s %9s %9s'
  % ('id', 'candidate', 'ver', 'pos', 'n', 'base', 'plus', 'delta', 'null', 'excess'))
O('-' * 112)
for r in CO.sort_values('excess', ascending=False).head(30).itertuples():
    O('   %-6s %-30s %-4s %-4s %6d %8s %8s %9s %9s %9s%s'
      % (r.id, r.name[:30], r.version[-1], r.pos, r.n, fmt(r.auc_base, 4), fmt(r.auc_plus, 4),
         fmt(r.delta, 4), fmt(r.null_mean, 4), fmt(r.excess, 4),
         '  *' if r.beats_null_p95 else ''))
O()
O('   * the gain exceeds the 95th percentile of what a random column buys in that same cell')
O()
O('   cells measured                                  : %d' % len(CO))
O('   delta AUC positive                              : %d' % int((CO.delta > 0).sum()))
O('   EXCEEDING THE RANDOM-COLUMN NULL                : %d' % int(CO.beats_null.sum()))
O('   exceeding its 95th percentile                   : %d' % int(CO.beats_null_p95.sum()))
O('   per-repeat interval excluding zero from above   : %d' % int(CO.delta_above_0.sum()))
O('   median excess over null                         : %s' % fmt(CO.excess.median(), 5))
O()
O('   READ THOSE FIVE LINES TOGETHER, BECAUSE SEPARATELY THEY MISLEAD. Only %d of %d cells raise'
  % (int((CO.delta > 0).sum()), len(CO)))
O('   the out-of-fold AUC at all: THE MEDIAN CANDIDATE MAKES IT SLIGHTLY WORSE than its own')
O('   components alone. What %d of %d cells do achieve is being LESS HARMFUL THAN A RANDOM COLUMN,'
  % (int(CO.beats_null.sum()), len(CO)))
O('   which is a real but weak statement -- it says the column is not noise, not that it helps.')
O('   The demanding line is the third one: only %d cells clear the null\'s 95th percentile.'
  % int(CO.beats_null_p95.sum()))
O()
O('   WHY THE NULL IS NEGATIVE AT ALL. At C = 1.0 on 2-3 standardised columns, an extra')
O('   uninformative column costs a little shrinkage on the useful ones, so out-of-fold AUC drifts')
O('   down. That is a property of the instrument, not of football, and it is exactly why the null')
O('   is subtracted rather than compared against zero.')
O()
O('   TWO CANDIDATES ARE NOT TESTABLE HERE AND ARE ABSENT RATHER THAN NULL. F002 and F003 are')
O('   built from `pos_list`, a text column. There is no numeric "component" to form a base from,')
O('   so a nested comparison cannot be posed: a versatility count is not a re-expression of')
O('   anything already in the vector. Their evidence is the effect sizes in j03, and the absence')
O('   of an incremental number for them must not be read as a null result.')

O.head('2.3 BY CANDIDATE -- THE NUMBER THE PROPOSAL QUOTES')
AG = CO.groupby(['id', 'name', 'cat']).agg(
    cells=('id', 'size'), n=('n', 'mean'), auc_base=('auc_base', 'mean'),
    delta=('delta', 'mean'), null=('null_mean', 'mean'), excess=('excess', 'mean'),
    beats=('beats_null', 'sum'), beats95=('beats_null_p95', 'sum'),
    ci_above=('delta_above_0', 'sum')).reset_index().sort_values('excess', ascending=False)
AG.to_csv(os.path.join(EV, 'j02_by_candidate.csv'), index=False, encoding='utf-8-sig')
O('   %-6s %-32s %-4s %6s %9s %9s %9s %7s %7s'
  % ('id', 'candidate', 'cat', 'cells', 'base AUC', 'delta', 'excess', 'beats', '>p95'))
O('-' * 112)
for r in AG.itertuples():
    O('   %-6s %-32s %-4d %6d %9s %9s %9s %4d/%-3d %4d'
      % (r.id, r.name[:32], r.cat, r.cells, fmt(r.auc_base, 4), fmt(r.delta, 4),
         fmt(r.excess, 4), r.beats, r.cells, r.beats95))

O.head('2.4 THE HARDER TEST -- AGAINST THE BROADER RAW BLOCK')
O('   Here the base is every approved metric of the candidate\'s own professional area, not just')
O('   its two or three ingredients. A candidate that still adds something here is carrying')
O('   information the whole area misses.')
O()
if len(BR):
    AGB = BR.groupby(['id', 'name']).agg(
        cells=('id', 'size'), block=('n_components', 'mean'), auc_base=('auc_base', 'mean'),
        delta=('delta', 'mean'), excess=('excess', 'mean'),
        beats=('beats_null', 'sum'), beats95=('beats_null_p95', 'sum')).reset_index()
    AGB = AGB.sort_values('excess', ascending=False)
    AGB.to_csv(os.path.join(EV, 'j02_broad_block.csv'), index=False, encoding='utf-8-sig')
    O('   %-6s %-32s %6s %7s %9s %9s %9s %7s'
      % ('id', 'candidate', 'cells', 'block', 'base AUC', 'delta', 'excess', 'beats'))
    O('-' * 112)
    for r in AGB.itertuples():
        O('   %-6s %-32s %6d %7d %9s %9s %9s %4d/%-3d'
          % (r.id, r.name[:32], r.cells, int(r.block), fmt(r.auc_base, 4), fmt(r.delta, 4),
             fmt(r.excess, 4), r.beats, r.cells))
    O()
    O('   cells measured against a broad block : %d' % len(BR))
    O('   exceeding the random-column null     : %d of %d' % (int(BR.beats_null.sum()), len(BR)))
    O('   exceeding its 95th percentile        : %d' % int(BR.beats_null_p95.sum()))
    O()
    O('   READ THE BASE AUC COLUMN. It is far higher here than in 2.2, because 20-70 metrics')
    O('   separate the classes better than two do. A small delta against a strong base is not the')
    O('   same finding as a small delta against a weak one, and neither is evidence of')
    O('   worthlessness -- it is evidence about REDUNDANCY WITH AN ALREADY-RICH BLOCK.')
else:
    O('   No candidate had a broad block of at least 4 approved metrics.')

O.head('2.5 HOW THIS NUMBER MAY AND MAY NOT BE USED')
O('   MAY: as one of the four kinds of evidence the reviewer asked for, and specifically as the')
O('   answer to "is this representation useful when the components are already present?".')
O()
O('   MAY NOT: as a reason to exclude a candidate on its own. The reviewer\'s instruction is')
O('   explicit and this file obeys it -- no exclusion in the final proposal rests on this table.')
O()
O('   AND THE LIMITATION THAT MATTERS MOST. A penalised linear model can only see a candidate as')
O('   a LINEAR term beside its components. Several of these candidates exist precisely because')
O('   the relationship is NOT linear -- that is the whole point of the quadratics and of the')
O('   interactions. For those, a null result here is close to uninformative, and the evidence in')
O('   j04 and j05 is the evidence that counts. The instrument is weakest exactly where the')
O('   professional argument is strongest, and that asymmetry is not resolvable at this stage.')
O.save()
print('   j02 complete: %d rows (%d component, %d broad)' % (len(INC), len(CO), len(BR)))
