# -*- coding: utf-8 -*-
"""
F06 -- FIGURES.

Each figure answers one question from F01-F05. Colour follows the job, not taste:
  - the three career classes are an ORDERED category, so they take a single-hue ORDINAL ramp
    (Regular -> Elite -> Superstar, light -> dark), validated to pass lightness monotonicity,
    adjacent lightness gaps, light-end contrast and single-hue spread;
  - positions are an IDENTITY category and take fixed categorical slots in a fixed order;
  - scatter figures are FACETED so that no more than three categorical hues are ever compared
    all-pairs.
No dual-axis chart appears anywhere. Grid and axis chrome are recessive.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import _common as C

# ---- tokens (validated reference palette)
SURF = '#ffffff'
INK = '#191919'
INK2 = '#666666'
GRID = '#e7e7e7'
BASE = '#c2c2c2'
CLS = {'Regular': '#84b9f3', 'Elite': '#257de0', 'Superstar': '#0f4a96'}   # ordinal ramp
CAT = ['#257de0', '#f47230', '#00b894', '#f2a600']                        # identity slots
POSC = dict(zip(C.POS, CAT))

plt.rcParams.update({
    'figure.facecolor': SURF, 'axes.facecolor': SURF, 'savefig.facecolor': SURF,
    'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
    'axes.edgecolor': BASE, 'grid.color': GRID, 'grid.linewidth': 0.8,
    'font.size': 9, 'axes.titlesize': 10.5, 'axes.titleweight': 'bold',
    'axes.spines.top': False, 'axes.spines.right': False,
    'lines.linewidth': 2.0, 'lines.markersize': 7,
    'figure.dpi': 150, 'savefig.bbox': 'tight',
})


def chrome(ax, xgrid=False, ygrid=True):
    ax.set_axisbelow(True)
    ax.grid(axis='y' if ygrid else 'x', visible=ygrid or xgrid, alpha=1.0)
    if xgrid:
        ax.grid(axis='x', visible=True)
        ax.grid(axis='y', visible=False)
    ax.tick_params(length=0)


def rbar(ax, y, w, h, color, r=0.06):
    """Horizontal bar with rounded data-end, anchored at the baseline."""
    ax.add_patch(FancyBboxPatch((0, y - h / 2), max(w, 1e-9), h,
                                boxstyle='round,pad=0,rounding_size=%g' % (h * r * 6),
                                linewidth=0, facecolor=color, mutation_aspect=1))


def save(fig, name, title, sub):
    # header sits ABOVE the axes box; tight bbox then grows the canvas to include it,
    # so the title can never collide with an axes title.
    import textwrap
    h = fig.get_size_inches()[1]
    fig.text(0.0, 1.0 + 0.40 / h, title, ha='left', va='bottom', fontsize=12.5,
             fontweight='bold', color=INK, transform=fig.transFigure)
    fig.text(0.0, 1.0 + 0.10 / h, chr(10).join(textwrap.wrap(sub, 118)), ha='left',
             va='bottom', fontsize=8.6, color=INK2, transform=fig.transFigure,
             linespacing=1.45)
    p = os.path.join(C.FIG, name)
    fig.savefig(p)
    plt.close(fig)
    print('  wrote %s' % name)


print('building figures ->', C.FIG)

# ============================================================ FIG 1 : the constraint
pop = pd.read_csv(C.EV + '/f01_population.csv', encoding='utf-8-sig')
pop['cell'] = pop.version + ' / ' + pop.position
pop = pop.sort_values('inputs_per_superstar')
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 3.6), gridspec_kw={'wspace': 0.42})
for i, r in enumerate(pop.itertuples()):
    rbar(a1, i, r.inputs_per_superstar, 0.62, CAT[0])
    a1.text(r.inputs_per_superstar + 0.08, i, '%.1f' % r.inputs_per_superstar,
            va='center', fontsize=8, color=INK2)
a1.set_yticks(range(len(pop)))
a1.set_yticklabels(pop.cell)
a1.set_xlim(0, pop.inputs_per_superstar.max() * 1.18)
a1.set_xlabel('candidate inputs per Superstar observation')
a1.set_title('Inputs per minority event')
chrome(a1, xgrid=True, ygrid=False)
w = 0.26
x = np.arange(len(C.POS))
for j, cl in enumerate(C.CLASSES):
    for k, v in enumerate(['A', 'B']):
        vals = [int(pop[(pop.version == v) & (pop.position == p)][cl].iloc[0]) for p in C.POS]
        a2.bar(x + (k - 0.5) * 0.42 + 0, vals, 0.40, bottom=None if j == 0 else
               [sum(int(pop[(pop.version == v) & (pop.position == p)][c].iloc[0])
                    for c in C.CLASSES[:j]) for p in C.POS],
               color=CLS[cl], edgecolor=SURF, linewidth=1.4,
               label=cl if k == 0 else None)
a2.set_xticks(x)
a2.set_xticklabels(['%s\nA   B' % p for p in C.POS])
a2.set_ylabel('development observations')
a2.set_title('Class composition (A left, B right)')
a2.legend(frameon=False, fontsize=8, loc='upper left')
chrome(a2)
save(fig, 'f06_01_constraint.png', 'The binding constraint is the Superstar count',
     'Every cell affords fewer than six candidate inputs per Superstar; Version B is tighter still.')

# ============================================================ FIG 2 : separation profile
S = pd.read_csv(C.EV + '/f03_class_separation.csv', encoding='utf-8-sig')
S = S[S['kind'] == 'metric']
fig, axes = plt.subplots(1, 4, figsize=(11, 3.4), sharey=True,
                         gridspec_kw={'wspace': 0.12})
rng = np.random.default_rng(7)
for ax, p in zip(axes, C.POS):
    for k, v in enumerate(['A', 'B']):
        s = S[(S.version == v) & (S.position == p)].d_SS_vs_Reg.dropna().abs()
        ax.scatter(np.full(len(s), k) + rng.uniform(-0.17, 0.17, len(s)), s,
                   s=16, color=CAT[k], alpha=0.55, linewidths=0, zorder=3,
                   label='Version %s' % v if p == 'GK' else None)
        ax.plot([k - 0.28, k + 0.28], [s.median()] * 2, color=INK, lw=2.2, zorder=4)
    ax.axhline(0.33, color=BASE, lw=1, ls=(0, (4, 3)), zorder=2)
    ax.axhline(0.47, color=BASE, lw=1, ls=(0, (4, 3)), zorder=2)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(['A', 'B'])
    ax.set_title(p)
    ax.set_xlim(-0.5, 1.5)
    chrome(ax)
axes[0].set_ylabel("|Cliff's delta|, Superstar vs Regular")
axes[0].legend(frameon=False, fontsize=8, loc='upper left')
axes[3].text(1.42, 0.335, 'medium 0.33', fontsize=7, color=INK2, ha='right', va='bottom')
axes[3].text(1.42, 0.475, 'large 0.47', fontsize=7, color=INK2, ha='right', va='bottom')
save(fig, 'f06_02_separation.png', 'How strongly each metric separates the classes',
     'Black bars are medians. Version B separates more strongly than A at every position '
     '(see F04.7 for why).')

# ============================================================ FIG 3 : the confound
CF = pd.read_csv(C.EV + '/f03_context_confound.csv', encoding='utf-8-sig')
fig, axes = plt.subplots(1, 4, figsize=(11, 3.2), sharex=True, sharey=True,
                         gridspec_kw={'wspace': 0.12})
for ax, p in zip(axes, C.POS):
    s = CF[CF.position == p]
    lim = 1.0
    ax.plot([-lim, lim], [-lim, lim], color=BASE, lw=1.2, zorder=2)
    ax.axhline(0, color=GRID, lw=1, zorder=1)
    ax.scatter(s.pooled, s.within_tier, s=26, color=POSC[p], alpha=0.75, linewidths=0,
               zorder=3)
    ax.set_title(p)
    ax.set_xlim(-0.95, 0.95)
    ax.set_ylim(-0.95, 0.95)
    chrome(ax)
    ax.grid(axis='x', visible=True)
axes[0].set_ylabel("delta WITHIN tier strata")
for ax in axes:
    ax.set_xlabel('pooled delta')
save(fig, 'f06_03_confound.png', 'Does the signal survive when competition tier is held fixed?',
     'Points on the diagonal are robust; points pulled toward zero were carrying tier. '
     'Midfield drops the most.')

# ============================================================ FIG 4 : age-band interaction
BANDS = ['age <= 21', 'age 22-25', 'age >= 26']
SER = [('DEF', 'Passes per 90'), ('MID', 'Received passes per 90'),
       ('FWD', 'Shots per 90'), ('FWD', 'Touches in box per 90')]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for i, (p, met) in enumerate(SER):
    d = C.load('classification_B', p)
    ys = []
    for lo, hi in [(0, 21), (22, 25), (26, 99)]:
        dd = d[(d.age >= lo) & (d.age <= hi)]
        a = dd.loc[dd.y == 2, met].astype(float)
        b = dd.loc[dd.y == 0, met].astype(float)
        ys.append(C.cliffs_delta(a, b) if len(a) >= 3 and len(b) >= 10 else np.nan)
    ax.plot(range(3), ys, marker='o', color=CAT[i], label='%s %s' % (p, met))
    j = int(np.nanargmax(np.where(np.isnan(ys), -9, ys)))
    ax.annotate('%s  %s' % (p, met.replace(' per 90', '')), (2, ys[-1]),
                xytext=(6, 0), textcoords='offset points', fontsize=8, color=CAT[i],
                va='center', fontweight='bold')
ax.set_xticks(range(3))
ax.set_xticklabels(BANDS)
ax.set_ylabel("Cliff's delta, Superstar vs Regular")
ax.set_xlim(-0.15, 2.95)
# every series is direct-labeled at its right end; the legend is kept for the
# colour-alone rule but moved below the plot so it cannot overlap the marks.
ax.legend(frameon=False, fontsize=8, loc='upper center', bbox_to_anchor=(0.42, -0.14),
          ncol=2, handlelength=1.6, columnspacing=1.4)
chrome(ax)
save(fig, 'f06_04_age_bands.png', 'The same metric discriminates more strongly at older ages',
     'Version B. Among young players everyone is still developing; among settled players the '
     'level itself reveals quality.')

# ============================================================ FIG 5 : market value by class
fig, axes = plt.subplots(1, 4, figsize=(11, 3.4), sharey=True, gridspec_kw={'wspace': 0.12})
for ax, p in zip(axes, C.POS):
    d = C.load('classification_B', p)
    m = C.valid(d, 'mv_end_eur')
    data = [d.loc[m & (d.final_class == c), 'mv_end_eur'].values / 1e6 for c in C.CLASSES]
    bp = ax.boxplot(data, widths=0.5, patch_artist=True, showfliers=False,
                    medianprops=dict(color=SURF, lw=2),
                    whiskerprops=dict(color=BASE, lw=1.2),
                    capprops=dict(color=BASE, lw=1.2))
    for patch, c in zip(bp['boxes'], C.CLASSES):
        patch.set(facecolor=CLS[c], linewidth=0)
    for i, c in enumerate(C.CLASSES):
        v = data[i]
        ax.scatter(np.full(len(v), i + 1) + np.random.default_rng(3).uniform(-.12, .12, len(v)),
                   v, s=5, color=INK, alpha=0.18, linewidths=0, zorder=4)
    ax.set_yscale('log')
    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(['Reg', 'Eli', 'SS'])
    ax.set_title(p)
    chrome(ax)
axes[0].set_ylabel('market value at season end (EUR m, log)')
save(fig, 'f06_05_market_value.png',
     'Market value is the strongest single separator in every cell',
     'Version B. An external expert assessment of the same latent quantity the label encodes - '
     'which is why features are judged incrementally over it.')

# ============================================================ FIG 6 : effective dimensionality
fig, ax = plt.subplots(figsize=(6.2, 3.8))
for i, p in enumerate(C.POS):
    d = C.load('classification_A', p)
    mets = C.metrics('classification_A', p)
    X = pd.DataFrame({c: d[c].where(C.valid(d, c)) for c in mets}).astype(float).dropna()
    Z = (X - X.mean()) / X.std(ddof=0)
    Z = Z.loc[:, Z.std().fillna(0) > 0]
    ev = np.linalg.eigvalsh(np.corrcoef(Z.values, rowvar=False))[::-1]
    ev = ev[ev > 0]
    cum = np.cumsum(ev) / ev.sum()
    ax.plot(np.arange(1, len(cum) + 1), cum, color=CAT[i], label='%s (%d metrics)'
            % (p, len(mets)))
ax.axhline(0.80, color=BASE, lw=1, ls=(0, (4, 3)))
ax.text(0.6, 0.805, '80% of variance', fontsize=7.5, color=INK2, va='bottom')
ax.set_xlabel('number of components')
ax.set_ylabel('cumulative share of variance')
ax.set_xlim(0.5, 30)
ax.set_ylim(0, 1.02)
ax.legend(frameon=False, fontsize=8, loc='lower right')
chrome(ax)
save(fig, 'f06_06_dimensionality.png', 'The metric block is low-dimensional but not one-dimensional',
     'Four components reach half the variance; 14-17 are needed for 80%. Version A, complete cases.')

# ============================================================ FIG 7 : GK exposure inversion
fig, ax = plt.subplots(figsize=(6.0, 3.6))
xx = np.arange(3)
for k, v in enumerate(C.VER):
    d = C.load(v, 'GK')
    med = [d.loc[d.final_class == c, 'minutes'].median() for c in C.CLASSES]
    ax.plot(xx, med, marker='o', color=CAT[k], label='Version %s' % v[-1])
    for i, m in enumerate(med):
        ax.annotate('%.0f' % m, (i, m), xytext=(0, 9 if k == 0 else -15),
                    textcoords='offset points', ha='center', fontsize=8, color=CAT[k])
ax.set_xticks(xx)
ax.set_xticklabels(C.CLASSES)
ax.set_ylabel('median minutes in the observed season')
ax.set_ylim(0, 3600)
ax.legend(frameon=False, fontsize=8, loc='lower left')
chrome(ax)
save(fig, 'f06_07_gk_exposure.png', 'Goalkeepers invert: Elite play most, Superstars play least',
     'The signature of a young understudy observed in a partial first season - exposure cannot '
     'enter a GK feature as "more is better".')

# ============================================================ FIG 8 : incremental test
R = pd.read_csv(C.EV + '/f05_candidate_quantities.csv', encoding='utf-8-sig')
bm = R[R.family.str.startswith('BENCHMARK')].set_index(['version', 'position'])
pa = R[R.quantity == 'perf_per_age'].set_index(['version', 'position'])
cells = [(v, p) for v in ['A', 'B'] for p in C.POS]
fig, ax = plt.subplots(figsize=(7.2, 3.9))
for i, (v, p) in enumerate(cells):
    b = abs(float(bm.loc[(v, p), 'd_within_mv']))
    a = abs(float(pa.loc[(v, p), 'd_within_mv']))
    ax.plot([b, a], [i, i], color=GRID, lw=3, solid_capstyle='round', zorder=2)
    ax.scatter([b], [i], s=52, color=CAT[1], zorder=3,
               label='best raw metric' if i == 0 else None)
    ax.scatter([a], [i], s=52, color=CAT[0], zorder=3,
               label='performance / age' if i == 0 else None)
ax.set_yticks(range(len(cells)))
ax.set_yticklabels(['%s / %s' % c for c in cells])
ax.invert_yaxis()
ax.set_xlabel("|Cliff's delta| measured WITHIN market-value terciles")
ax.legend(frameon=False, fontsize=8, loc='lower right')
chrome(ax, xgrid=True, ygrid=False)
save(fig, 'f06_08_incremental.png',
     'Performance-per-age matches or beats the best raw metric in every cell',
     'Measured within market-value terciles, so the comparison is incremental over the market\'s '
     'own assessment.')

print('\nfigures complete')
