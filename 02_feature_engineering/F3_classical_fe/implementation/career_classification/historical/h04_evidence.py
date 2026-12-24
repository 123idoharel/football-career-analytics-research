# -*- coding: utf-8 -*-
"""
h04_evidence -- descriptive evidence for every approved historical construction.

DEVELOPMENT POPULATION ONLY. The test split is never read.

Descriptive statistics only -- coverage, Spearman against the ordinal class, Cliff's delta on the
three class contrasts, correlation with the current-season level the construction is built from,
and correlation among the operators applied to the same metric. Nothing is fitted and nothing is
selected.

These are associations in the development data. They are NOT evidence of predictive improvement
and must not be reported as such.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

import h01_spec as S

RNG = np.random.default_rng(20261220)
NB = 300
CLS = {'Regular': 0, 'Elite': 1, 'Superstar': 2}
CONTRASTS = [('Regular', 'Elite'), ('Elite', 'Superstar'), ('Regular', 'Superstar')]


def dev_rows(d):
    """The development population. The split column is used only to EXCLUDE the test rows."""
    if 'split' not in d.columns:
        return d
    s = d['split'].astype(str).str.lower()
    test = s.str.startswith('test') | s.eq('holdout')
    return d[~test]


def spearman(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan, int(m.sum())
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p), int(m.sum())


def cliffs_delta(a, b):
    """delta = P(a > b) - P(a < b), computed by ranking rather than pairwise comparison."""
    a = a[np.isfinite(a)]
    b = b[np.isfinite(b)]
    na, nb = len(a), len(b)
    if na < 8 or nb < 8:
        return np.nan, np.nan, np.nan
    allv = np.concatenate([a, b])
    r = stats.rankdata(allv)
    ra = r[:na].sum()
    u = ra - na * (na + 1) / 2.0
    delta = 2.0 * u / (na * nb) - 1.0
    boot = np.empty(NB)
    for i in range(NB):
        sa = a[RNG.integers(0, na, na)]
        sb = b[RNG.integers(0, nb, nb)]
        rr = stats.rankdata(np.concatenate([sa, sb]))
        uu = rr[:na].sum() - na * (na + 1) / 2.0
        boot[i] = 2.0 * uu / (na * nb) - 1.0
    return float(delta), float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))


def main():
    rows, level_rows, op_rows = [], [], []
    for version in S.VERSIONS:
        for pos in S.POSITIONS:
            out = dev_rows(pd.read_parquet(S.ds_path(version, pos, 'multi')))
            R = pd.read_csv(S.reg_path(version, pos, 'multi'))
            hist = R[(R.role == 'candidate') & (R.block.str.startswith('historical'))]
            y = out.final_class.map(CLS).values.astype(float)

            for _, fr in hist.iterrows():
                c = fr.column
                v = pd.to_numeric(out[c], errors='coerce').values
                r, p, n = spearman(v, y)
                rec = dict(version=version, pos=pos, feature=c, block=fr.block,
                           group=fr.group if isinstance(fr.group, str) else '',
                           metric=fr.metric if isinstance(fr.metric, str) else '',
                           n=n, coverage=float(np.isfinite(v).mean()), rho=r, p=p)
                for lo, hi in CONTRASTS:
                    d_, l_, h_ = cliffs_delta(v[y == CLS[hi]], v[y == CLS[lo]])
                    rec['d_%s_%s' % (lo[:3], hi[:3])] = d_
                    rec['d_%s_%s_lo' % (lo[:3], hi[:3])] = l_
                    rec['d_%s_%s_hi' % (lo[:3], hi[:3])] = h_
                rows.append(rec)

                # relationship with the current-season level it is built from
                base = fr.metric if isinstance(fr.metric, str) else ''
                if base and base in out.columns:
                    lv = pd.to_numeric(out[base], errors='coerce').values
                    rr, _, nn = spearman(v, lv)
                    level_rows.append(dict(version=version, pos=pos, feature=c, level=base,
                                           rho=rr, n=nn))

            # relationships among operators on the same metric
            for metric, g in hist[hist.metric.astype(str) != ''].groupby('metric'):
                cols = g.column.tolist()
                for i in range(len(cols)):
                    for j in range(i + 1, len(cols)):
                        a = pd.to_numeric(out[cols[i]], errors='coerce').values
                        b = pd.to_numeric(out[cols[j]], errors='coerce').values
                        rr, _, nn = spearman(a, b)
                        op_rows.append(dict(version=version, pos=pos, metric=metric,
                                            a=cols[i], b=cols[j], rho=rr, n=nn))

    os.makedirs(S.EV, exist_ok=True)
    A = pd.DataFrame(rows)
    A.to_csv(os.path.join(S.EV, 'h04_association.csv'), index=False, encoding='utf-8-sig')
    L = pd.DataFrame(level_rows)
    L.to_csv(os.path.join(S.EV, 'h04_vs_level.csv'), index=False, encoding='utf-8-sig')
    O = pd.DataFrame(op_rows)
    O.to_csv(os.path.join(S.EV, 'h04_operator_overlap.csv'), index=False, encoding='utf-8-sig')

    lines = []

    def P(s=''):
        lines.append(s)
        print(s)

    P('=' * 96)
    P('h04 -- descriptive evidence, DEVELOPMENT POPULATION ONLY')
    P('=' * 96)
    P()
    P('These are descriptive associations in development data. They are not evidence of')
    P('predictive improvement and no selection decision is taken from them.')
    P()
    P('rows scored per position (development only):')
    for (v, p), g in A.groupby(['version', 'pos']):
        P('   %-16s %-4s  %s observations, %d historical features'
          % (v, p, format(int(g.n.max()), ',d'), g.feature.nunique()))
    P()
    P('COVERAGE -- the weakest-covered constructions')
    cov = A.groupby('feature').coverage.min().sort_values()
    for f, c in cov.head(8).items():
        P('   %-34s %.4f' % (f, c))
    P('   constructions with full coverage everywhere: %d of %d'
      % (int((A.groupby('feature').coverage.min() > 0.999).sum()), A.feature.nunique()))
    P()
    P('STRONGEST CONSTRUCTIONS BY |median Spearman| (all positions pooled)')
    P('   %-34s %8s %9s %9s %9s %7s' % ('feature', 'rho', 'd R-E', 'd E-S', 'd R-S', 'sig'))
    P('   ' + '-' * 84)
    agg = A.groupby('feature').agg(rho=('rho', 'median'), de=('d_Reg_Eli', 'median'),
                                   es=('d_Eli_Sup', 'median'), rs=('d_Reg_Sup', 'median'),
                                   sig=('p', lambda s: int((s < 0.05).sum())),
                                   n=('p', 'size'))
    for f, r in agg.reindex(agg.rho.abs().sort_values(ascending=False).index).head(20).iterrows():
        P('   %-34s %8.3f %9.3f %9.3f %9.3f %4d/%d'
          % (f, r.rho, r.de, r.es, r.rs, int(r.sig), int(r.n)))
    P()
    P('BY BLOCK -- median |rho| and how many cells reach p < 0.05')
    for b, g in A.groupby('block'):
        P('   %-16s features %3d   median |rho| %.3f   significant cells %d of %d'
          % (b, g.feature.nunique(), g.rho.abs().median(), int((g.p < 0.05).sum()), len(g)))
    P()
    P('THE NEWLY APPROVED PREVIOUS-SEASON COMPARISONS (Group B operators `vs_prev`)')
    vp = A[A.feature.str.endswith('_vs_prev')]
    P('   %d constructions, median |rho| %.3f, %d of %d cells significant'
      % (vp.feature.nunique(), vp.rho.abs().median(), int((vp.p < 0.05).sum()), len(vp)))
    for f, g in vp.groupby('feature'):
        if (g.p < 0.05).sum() >= 4:
            P('      %-34s rho %6.3f   %d/%d' % (f, g.rho.median(),
                                                 int((g.p < 0.05).sum()), len(g)))
    P()
    P('THE REVISED COMPETITIVE-LEVEL FEATURES (League Tier only)')
    for f in ['C1_league_at_best', 'C2_league_step_vs_prev', 'C3_league_net_progression']:
        g = A[A.feature == f]
        if len(g):
            P('   %-30s rho %6.3f   d R-S %6.3f   %d/%d significant'
              % (f, g.rho.median(), g.d_Reg_Sup.median(), int((g.p < 0.05).sum()), len(g)))
    P()
    P('THE COMBINED PEAK MEASURES (Group D)')
    for f in ['BD_F001_vs_peak', 'BD_F009_vs_peak']:
        g = A[A.feature == f]
        if len(g):
            P('   %-30s rho %6.3f   coverage %.3f   %d/%d significant'
              % (f, g.rho.median(), g.coverage.min(), int((g.p < 0.05).sum()), len(g)))
    P()
    P('RELATIONSHIP TO THE CURRENT-SEASON LEVEL (does the construction carry development?)')
    lv = L.groupby('feature').rho.median()
    P('   constructions tracking their own level at |rho| > 0.7 : %d of %d'
      % (int((lv.abs() > 0.7).sum()), len(lv)))
    P('   median |rho| across all constructions                 : %.3f' % lv.abs().median())
    for f, r in lv.abs().sort_values(ascending=False).head(5).items():
        P('      highest: %-32s %.3f' % (f, r))
    P()
    P('OVERLAP AMONG OPERATORS ON THE SAME METRIC (all depths pooled)')
    O['pair'] = (O.a.str.rsplit('_', n=2).str[-2] + '_' + O.a.str.rsplit('_', n=1).str[-1]
                 + '  vs  ' + O.b.str.rsplit('_', n=2).str[-2] + '_'
                 + O.b.str.rsplit('_', n=1).str[-1])
    for pr, g in O.groupby('pair'):
        P('   %-44s median |rho| %.3f  (%d metric-cells)' % (pr, g.rho.abs().median(), len(g)))

    with open(os.path.join(S.EV, 'h04_evidence.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('\nwritten: h04_association.csv, h04_vs_level.csv, h04_operator_overlap.csv, '
          'h04_evidence.txt')


if __name__ == '__main__':
    main()
