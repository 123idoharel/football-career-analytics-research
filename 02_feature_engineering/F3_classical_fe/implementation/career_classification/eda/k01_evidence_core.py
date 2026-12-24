# -*- coding: utf-8 -*-
"""
k01 -- THE CONSOLIDATED EVIDENCE TABLE.

One pass that produces, for every candidate in every (version, position) cell where it is definable,
every statistic section 1 of the brief asks for -- on IDENTICAL VALID OBSERVATIONS:

    * Spearman between the original components (every pair)
    * Spearman between the constructed feature and EACH component separately
    * Spearman with the ordinal target for the feature AND for each component
    * Cliff's delta on all three class contrasts, for the feature AND for each component
    * n, coverage, and bootstrap uncertainty on every estimate

THE COMMON-ROW RULE, which is the whole point of doing this in one pass.
A ratio is undefined where its denominator is zero; its components are not. Scoring the feature on
its own valid rows and the component on all of them compares two different populations of players
and the difference can exceed the effect being measured. Every number in a given row of the output
is therefore computed on the SAME row mask: finite feature AND all components finite.

NO MODEL IS FITTED HERE. The brief forbids further model training, cross-validation and predictive
experiments; this file contains no estimator, no fold and no AUC. It is description only.

RANK-INVARIANT CANDIDATES. Squaring a non-negative variable preserves rank, so Spearman and Cliff's
delta for x^2 equal those for x EXACTLY. For such candidates the equality is asserted rather than
reported as a finding, and the rank columns carry a flag so the proposal cannot cite them as
evidence. k07 does the work that can actually bear on a quadratic.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import (EV, load, POS, VER, CONTRASTS, delta_ci_p, boot_spearman,
                   min_detectable_delta, Out, fmt)
from _cfin import SPECS, BY_ID, definable

OUT = EV
O = Out('k01_evidence_core.txt')
CLS = ['Regular', 'Elite', 'Superstar']


N_BOOT = 300          # enough for a reported interval; 800 made the scan cost hours
_RNG = np.random.default_rng(20261220)


def spear(x, y):
    """Spearman with a bootstrap interval, on rows where both are finite.

    The interval is computed by ranking ONCE and resampling the ranks, which is algebraically the
    same Spearman as re-ranking every draw up to tie handling, and avoids calling SciPy 300 times
    per series. The scan is ~900 series; the naive form took hours.
    """
    m = np.isfinite(x) & np.isfinite(y)
    n = int(m.sum())
    if n < 30:
        return dict(rho=np.nan, lo=np.nan, hi=np.nan, p=np.nan, n=n)
    xi, yi = x[m], y[m]
    r, p = stats.spearmanr(xi, yi)
    rx = stats.rankdata(xi)
    ry = stats.rankdata(yi)
    idx = _RNG.integers(0, n, (N_BOOT, n))
    a, b = rx[idx], ry[idx]
    a = a - a.mean(axis=1, keepdims=True)
    b = b - b.mean(axis=1, keepdims=True)
    den = np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
    with np.errstate(invalid='ignore', divide='ignore'):
        rs = (a * b).sum(axis=1) / den
    rs = rs[np.isfinite(rs)]
    lo, hi = (float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5)))         if len(rs) > 50 else (np.nan, np.nan)
    return dict(rho=float(r), lo=lo, hi=hi, p=float(p), n=n)


def deltas(v, y):
    """Cliff's delta on all three contrasts, with intervals and a power floor."""
    out = {}
    for lo_c, hi_c in CONTRASTS:
        a = v[y == CLS.index(hi_c)]
        b = v[y == CLS.index(lo_c)]
        a, b = a[np.isfinite(a)], b[np.isfinite(b)]
        key = '%s_vs_%s' % (lo_c[:3], hi_c[:3])
        if len(a) < 8 or len(b) < 8:
            out[key] = dict(delta=np.nan, lo=np.nan, hi=np.nan, p=np.nan,
                            n_hi=len(a), n_lo=len(b), mde=np.nan)
            continue
        r = delta_ci_p(a, b, n_boot=N_BOOT)
        out[key] = dict(delta=float(r['delta']), lo=float(r['lo']), hi=float(r['hi']),
                        p=float(r['p']), n_hi=len(a), n_lo=len(b),
                        mde=float(min_detectable_delta(len(a), len(b))))
    return out


def main():
    rows_f, rows_c, rows_p, rows_d = [], [], [], []

    for ver in VER:
        for pos in POS:
            d = load(ver, pos)
            y = d.y.values
            for s in SPECS:
                if s['status'] == 'EXCLUDED' or not definable(s, ver, pos):
                    continue
                cid = s['id']
                feat = np.asarray(s['fn'](d), float)
                comp = {c: np.asarray(d[c].values, float) for c in s['comps']}

                # ---- THE COMMON ROW MASK: everything below uses exactly these players
                m = np.isfinite(feat)
                for v in comp.values():
                    m &= np.isfinite(v)
                n = int(m.sum())
                cov = n / float(len(d))
                if n < 40:
                    continue
                fv, yv = feat[m], y[m]
                cv = {k: v[m] for k, v in comp.items()}

                # ---- feature vs target
                sf = spear(fv, yv.astype(float))
                df_ = deltas(fv, yv)
                rows_f.append(dict(
                    ver=ver, pos=pos, id=cid, cat=s['cat'], name=s['name'], kind=s['kind'],
                    status=s['status'], n=n, coverage=cov, n_total=len(d),
                    rank_invariant=s['rank_invariant'],
                    rho_y=sf['rho'], rho_y_lo=sf['lo'], rho_y_hi=sf['hi'], rho_y_p=sf['p'],
                    **{'d_' + k: v['delta'] for k, v in df_.items()},
                    **{'dlo_' + k: v['lo'] for k, v in df_.items()},
                    **{'dhi_' + k: v['hi'] for k, v in df_.items()},
                    **{'dp_' + k: v['p'] for k, v in df_.items()},
                    **{'mde_' + k: v['mde'] for k, v in df_.items()}))

                # ---- each component, on the SAME rows
                for cname, vals in cv.items():
                    sc = spear(vals, yv.astype(float))
                    dc = deltas(vals, yv)
                    sfc = spear(fv, vals)
                    rows_c.append(dict(
                        ver=ver, pos=pos, id=cid, component=cname, n=n,
                        rho_y=sc['rho'], rho_y_lo=sc['lo'], rho_y_hi=sc['hi'], rho_y_p=sc['p'],
                        rho_feat_comp=sfc['rho'], rho_feat_comp_lo=sfc['lo'],
                        rho_feat_comp_hi=sfc['hi'],
                        **{'d_' + k: v['delta'] for k, v in dc.items()},
                        **{'dlo_' + k: v['lo'] for k, v in dc.items()},
                        **{'dhi_' + k: v['hi'] for k, v in dc.items()}))

                # ---- component-component correlation, every pair
                names = list(cv)
                for i in range(len(names)):
                    for j in range(i + 1, len(names)):
                        sp = spear(cv[names[i]], cv[names[j]])
                        rows_p.append(dict(ver=ver, pos=pos, id=cid, a=names[i], b=names[j],
                                           n=n, rho=sp['rho'], lo=sp['lo'], hi=sp['hi'],
                                           p=sp['p']))

                # ---- class-level descriptives, for the distribution questions
                for k, cl in enumerate(CLS):
                    sel = yv == k
                    if sel.sum() == 0:
                        continue
                    z = fv[sel]
                    rows_d.append(dict(ver=ver, pos=pos, id=cid, cls=cl, n=int(sel.sum()),
                                       mean=float(np.mean(z)), median=float(np.median(z)),
                                       q25=float(np.percentile(z, 25)),
                                       q75=float(np.percentile(z, 75)),
                                       sd=float(np.std(z, ddof=1)) if sel.sum() > 1 else np.nan))

    F = pd.DataFrame(rows_f)
    C = pd.DataFrame(rows_c)
    P = pd.DataFrame(rows_p)
    D = pd.DataFrame(rows_d)
    for nm, fr in [('k01_feature_target.csv', F), ('k01_components.csv', C),
                   ('k01_component_pairs.csv', P), ('k01_class_summary.csv', D)]:
        fr.to_csv(os.path.join(OUT, nm), index=False, encoding='utf-8-sig')

    # ---- assert the rank invariance rather than reporting it as a discovery
    bad = []
    for _, r in F[F.rank_invariant].iterrows():
        s = BY_ID[r['id']]
        base = s['comps'][0]
        g = C[(C.ver == r.ver) & (C.pos == r.pos) & (C.id == r['id']) & (C.component == base)]
        if len(g) and abs(float(g.rho_y.iloc[0]) - float(r.rho_y)) > 1e-9:
            bad.append((r['id'], r.ver, r.pos))

    O.head('k01 -- CONSOLIDATED EVIDENCE, on identical valid observations')
    O('candidate-cells described      : %d' % len(F))
    O('component readings (same rows) : %d' % len(C))
    O('component-pair correlations    : %d' % len(P))
    O('class descriptives             : %d' % len(D))
    O('')
    O('RANK INVARIANCE of the squared candidates, asserted not reported:')
    O('  cells where rho(x^2, y) != rho(x, y): %d  -- squaring preserves rank, so these MUST agree'
      % len(bad))
    O('  consequence: no rank statistic can support a quadratic. See k07.')
    O('')
    O('COVERAGE -- the candidates that are not defined for everyone:')
    low = F.groupby('id').coverage.min().sort_values()
    for cid, c in low[low < 0.999].items():
        O('  %-6s min coverage %s  (undefined where the denominator is a genuine zero)'
          % (cid, fmt(c, 4)))
    if (low >= 0.999).all():
        O('  every candidate is defined for >= 99.9% of its cells')
    O('')
    O('DIRECTION of the feature-target association, by candidate (count of cells):')
    O('  %-7s %-34s %4s %4s %4s  %s' % ('id', 'name', 'pos', 'neg', 'ns', 'median rho'))
    for cid, g in F.groupby('id'):
        sig = g.rho_y_p < 0.05
        pos_n = int((sig & (g.rho_y > 0)).sum())
        neg_n = int((sig & (g.rho_y < 0)).sum())
        O('  %-7s %-34s %4d %4d %4d  %s'
          % (cid, BY_ID[cid]['name'][:34], pos_n, neg_n, int((~sig).sum()),
             fmt(g.rho_y.median(), 3)))
    O('')
    O('written: k01_feature_target.csv, k01_components.csv, k01_component_pairs.csv,')
    O('         k01_class_summary.csv')
    O.save()


if __name__ == '__main__':
    main()
