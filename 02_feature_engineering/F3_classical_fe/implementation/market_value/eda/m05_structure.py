# -*- coding: utf-8 -*-
"""
m05 -- relationships among the inputs: within each information category and across categories.

Four questions:
  1.  How redundant is the professional vocabulary, measured the way the selection stage will
      measure it?
  2.  What are its principal axes -- role, or quality?
  3.  How do the categories relate to one another, and is the career-classification finding that
      Club Tier is orthogonal to League Tier still true in THIS population?
  4.  How much of the current valuation do the inputs explain, and is that the same information
      that explains the change?

Development rows only.  The PCA is a description of the input correlation structure; no component
is kept, nothing is scored, and no component is proposed as a feature.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

L = M.Log('_m05.log')
L.head('m05  --  STRUCTURE OF THE INPUT SPACE')


def rank_matrix(d, names):
    """Rank-transformed matrix on the rows where every listed input is valid."""
    mask = pd.Series(True, index=d.index)
    for n in names:
        mask &= M.valid(d, n)
    X = d.loc[mask, names].apply(pd.to_numeric, errors='coerce')
    X = X.dropna()
    return X.rank().to_numpy(float), X.index, list(names)


# ---------------------------------------------------------------------------------------------
L.sec('1  REDUNDANCY WITHIN THE PROFESSIONAL VOCABULARY')
# ---------------------------------------------------------------------------------------------
L('  Pearson |r| on each pair\'s own common valid rows -- the same statistic and threshold the')
L('  approved selection methodology uses, reported here only as a description of the pool.')
L('')
red = []
for pos in M.POS:
    d = M.load(pos, 'single')
    names = M.metrics(pos, 'single')
    X = d[names].apply(pd.to_numeric, errors='coerce')
    for n in names:
        X.loc[~M.valid(d, n), n] = np.nan
    C = X.corr(method='pearson', min_periods=100).to_numpy()
    iu = np.triu_indices(len(names), 1)
    v = np.abs(C[iu])
    v = v[np.isfinite(v)]
    pairs90 = [(names[i], names[j], C[i, j]) for i, j in zip(*iu)
               if np.isfinite(C[i, j]) and abs(C[i, j]) >= 0.90]
    red.append(dict(pos=pos, n_metrics=len(names), n_pairs=len(v),
                    median_abs_r=float(np.median(v)), p95_abs_r=float(np.quantile(v, 0.95)),
                    pairs_ge_090=len(pairs90), pairs_ge_095=int((v >= 0.95).sum()),
                    pairs_ge_099=int((v >= 0.99).sum())))
    L('  %-4s %3d metrics · %5d pairs · median |r| %.3f · |r|>=0.90: %d · >=0.95: %d · >=0.99: %d'
      % (pos, len(names), len(v), np.median(v), len(pairs90), (v >= 0.95).sum(),
         (v >= 0.99).sum()))
    for a, b, r in sorted(pairs90, key=lambda t: -abs(t[2]))[:6]:
        L('        %.4f   %-34s  ~  %s' % (r, a[:34], b[:34]))
RED = pd.DataFrame(red)
M.out('m05_redundancy.csv', RED)

# ---------------------------------------------------------------------------------------------
L.sec('2  PRINCIPAL AXES OF THE PROFESSIONAL BLOCK')
# ---------------------------------------------------------------------------------------------
L('  On rank-transformed metrics, complete rows only. The question is what the dominant axis')
L('  measures: the role a player is given, or how well he plays it.')
L('')
pcs = []
for pos in M.POS:
    d = M.load(pos, 'single')
    names = M.metrics(pos, 'single')
    #  restrict to metrics with high coverage so the complete-row requirement stays usable
    keep = [n for n in names if M.valid(d, n).mean() > 0.97]
    R, idx, cols = rank_matrix(d, keep)
    if len(R) < 200:
        L('  %-4s too few complete rows (%d)' % (pos, len(R)))
        continue
    Z = (R - R.mean(0)) / R.std(0)
    C = np.cov(Z, rowvar=False)
    w, V = np.linalg.eigh(C)
    order = np.argsort(w)[::-1]
    w, V = w[order], V[:, order]
    ev = w / w.sum()
    scores = Z.dot(V[:, :3])
    sub = d.loc[idx]
    r = dict(pos=pos, n_rows=len(R), n_metrics=len(keep),
             pc1_share=float(ev[0]), pc2_share=float(ev[1]), pc3_share=float(ev[2]),
             cum3=float(ev[:3].sum()),
             n_for_90pct=int(np.searchsorted(np.cumsum(ev), 0.90) + 1))
    #  what does PC1 track?
    for lbl, col in [('age', 'age'), ('minutes', 'minutes'), ('tier', 'tier'),
                     ('club_tier', 'club_tier')]:
        v = pd.to_numeric(sub[col], errors='coerce').to_numpy(float)
        r['pc1_vs_' + lbl] = M.spearman(scores[:, 0], v)
    lv = np.log(sub.mv_season_end_eur.astype(float).clip(lower=1.0)).to_numpy()
    r['pc1_vs_log_mv'] = M.spearman(scores[:, 0], lv)
    if pos in M.OUTFIELD:
        #  eta^2 of PC1 across sub-positions: role, measured
        g = sub.pos_primary.astype(str).to_numpy()
        tot = ((scores[:, 0] - scores[:, 0].mean()) ** 2).sum()
        bet = sum(((scores[g == u, 0].mean() - scores[:, 0].mean()) ** 2) * (g == u).sum()
                  for u in np.unique(g))
        r['pc1_eta2_subposition'] = float(bet / tot) if tot > 0 else np.nan
    #  and against the target
    m = M.target_mask(sub, 1)
    r['pc1_vs_y1'] = M.spearman(scores[m.to_numpy(), 0],
                                sub.loc[m, 'y_1'].to_numpy(float))
    pcs.append(r)
PC = pd.DataFrame(pcs)
M.out('m05_pca.csv', PC)
L(PC.round(4).to_string(index=False))

# ---------------------------------------------------------------------------------------------
L.sec('3  ACROSS CATEGORIES')
# ---------------------------------------------------------------------------------------------
L('  Spearman between the non-professional inputs, on their common valid rows.')
L('')
KEY = ['age', 'minutes', 'matches', 'tier', 'club_tier', 'height',
       'mv_season_end_eur', 'mv_season_start_eur', 'inj_days_out']
cross = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for i, a in enumerate(KEY):
        for b in KEY[i + 1:]:
            m = M.valid(d, a) & M.valid(d, b)
            if m.sum() < 200:
                continue
            x = pd.to_numeric(d.loc[m, a], errors='coerce').to_numpy(float)
            y = pd.to_numeric(d.loc[m, b], errors='coerce').to_numpy(float)
            ok = np.isfinite(x) & np.isfinite(y)
            cross.append(dict(pos=pos, a=a, b=b, n=int(ok.sum()),
                              rho=M.spearman(x[ok], y[ok])))
CR = pd.DataFrame(cross)
M.out('m05_cross_category.csv', CR)
piv = CR[CR.pos == 'MID'].pivot_table(index='a', columns='b', values='rho')
L('  MID (the others are in m05_cross_category.csv):')
L(piv.round(3).to_string())

L('')
L('  The career-classification study found Club Tier orthogonal to League Tier (rho -0.078 to')
L('  +0.029) in ITS population. Re-measured here:')
for pos in M.POS:
    r = CR[(CR.pos == pos) & (CR.a == 'tier') & (CR.b == 'club_tier')]
    if len(r):
        L('    %-4s rho(tier, club_tier) = %+.4f   (n = %d)'
          % (pos, r.rho.iloc[0], r.n.iloc[0]))
L('  League Tier spans all eight tiers in this population (m03 §6), unlike the near-binary')
L('  League Tier of the classification objective, so the two context fields are not')
L('  interchangeable between the objectives.')

# ---------------------------------------------------------------------------------------------
L.sec('4  WHAT EXPLAINS THE CURRENT VALUATION, AND IS IT THE SAME INFORMATION?')
# ---------------------------------------------------------------------------------------------
L('  A rank-space variance share per block, computed as the squared multiple rank correlation')
L('  of the block with the quantity. Descriptive only: the fit is not evaluated, not')
L('  cross-validated and not kept, and it is reported for the input structure, not as a model.')
L('')


def block_r2(d, names, yv, rows):
    nm = [n for n in names if n in d.columns]
    mask = rows.copy()
    for n in nm:
        mask &= M.valid(d, n)
    if mask.sum() < 300:
        return np.nan, int(mask.sum())
    X = d.loc[mask, nm].apply(pd.to_numeric, errors='coerce').rank().to_numpy(float)
    X = np.column_stack([np.ones(len(X)), (X - X.mean(0)) / np.where(X.std(0) == 0, 1, X.std(0))])
    y = pd.Series(yv[mask.to_numpy()]).rank().to_numpy(float)
    y = y - y.mean()
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X.dot(beta)
    return float(1.0 - resid.dot(resid) / y.dot(y)), int(mask.sum())


blocks = {}
for pos in M.POS:
    d = M.load(pos, 'single')
    keep = [n for n in M.metrics(pos, 'single') if M.valid(d, n).mean() > 0.97]
    blocks[pos] = {
        'professional': keep,
        'age': ['age'],
        'exposure': M.EXPOSURE,
        'context': M.CONTEXT,
        'injury': M.INJURY,
        'economic (end only)': ['mv_season_end_eur'],
        'all except economic': keep + ['age'] + M.EXPOSURE + M.CONTEXT + M.INJURY,
    }
r2rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    lv = np.log(d.mv_season_end_eur.astype(float).clip(lower=1.0)).to_numpy()
    allrows = pd.Series(True, index=d.index)
    t1 = M.target_mask(d, 1)
    for bn, names in blocks[pos].items():
        r2_level, n1 = block_r2(d, [n for n in names if n != 'mv_season_end_eur'], lv, allrows)
        r2_y1, n2 = block_r2(d, names, d.y_1.to_numpy(float), t1)
        r2rows.append(dict(pos=pos, block=bn, n_block=len([n for n in names if n in d.columns]),
                           r2_current_level=r2_level, n_level=n1,
                           r2_y1=r2_y1, n_y1=n2))
R2 = pd.DataFrame(r2rows)
M.out('m05_block_variance.csv', R2)
L(R2.round(4).to_string(index=False))
L('')
L('  The contrast between the two columns is the central structural fact of this objective:')
L('  the same inputs describe the current valuation far better than they describe where it')
L('  goes next.')

L('')
L('=' * 104)
L('   m05 complete')
L('=' * 104)
L.save()
