# -*- coding: utf-8 -*-
"""
J06 -- FIGURES FOR THE CONSOLIDATED PROPOSAL

Six figures, each answering one question a reader of the proposal will actually ask. Okabe-Ito
colourblind-safe hues throughout; its yellow is never used on white. No dual axes anywhere.

  1  the shapes behind category 10 -- the evidence for every quadratic, before any model
  2  club_tier is a STEP, not a ladder -- the measurement that undermines equal spacing
  3  are the constituents independent? the motivation for every share and product
  4  incremental contribution over components, against the random-column null
  5  effect size by contrast -- where the vocabulary stops working
  6  coverage and the three reasons a row is missing

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from _deep import EV, FIG, POS, VER, load, mcol, fmt
from _c44 import SQUARES, BY_ID, CAT_NAME, definable

# Okabe-Ito, colourblind-safe. Index 4 (#F0E442, yellow) is excluded: it fails contrast on white.
CO = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#56B4E9', '#E69F00', '#000000']
GRID = dict(color='#DDDDDD', lw=0.6, zorder=0)
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#999999', 'axes.linewidth': 0.8,
                     'figure.dpi': 140, 'savefig.bbox': 'tight'})


def _ax(a, title=None, xl=None, yl=None):
    a.set_axisbelow(True)
    a.yaxis.grid(True, **GRID)
    for s in ('top', 'right'):
        a.spines[s].set_visible(False)
    if title:
        a.set_title(title, fontsize=9, loc='left')
    if xl:
        a.set_xlabel(xl, fontsize=8)
    if yl:
        a.set_ylabel(yl, fontsize=8)


SH = pd.read_csv(os.path.join(EV, 'j05_shape.csv'), encoding='utf-8-sig')
QD = pd.read_csv(os.path.join(EV, 'j05_quadratic.csv'), encoding='utf-8-sig')
SPC = pd.read_csv(os.path.join(EV, 'j04_tier_spacing.csv'), encoding='utf-8-sig')
CCD = pd.read_csv(os.path.join(EV, 'j03_constituents.csv'), encoding='utf-8-sig')
ESD = pd.read_csv(os.path.join(EV, 'j03_effect_sizes.csv'), encoding='utf-8-sig')
ZU = pd.read_csv(os.path.join(EV, 'j01_zero_undefined.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- fig 1 quadratic shapes
cells = SH[SH.version == 'classification_B'].copy()
n = len(cells)
fig, axes = plt.subplots(2, int(np.ceil(n / 2)), figsize=(2.3 * np.ceil(n / 2), 4.6), sharey=False)
axes = np.atleast_1d(axes).ravel()
for i, r in enumerate(cells.itertuples()):
    a = axes[i]
    rates = [float(x) if x not in ('nan', '') else np.nan for x in str(r.rates).split('|')]
    mids = [float(x) if x not in ('nan', '') else np.nan for x in str(r.mids).split('|')]
    q = QD[(QD.id == r.id) & (QD.version == r.version) & (QD.pos == r.pos)]
    shp = q.curve_shape.iloc[0] if len(q) else ''
    col = CO[0] if 'increas' in shp else (CO[1] if 'turning' in shp else CO[2])
    a.plot(mids, rates, 'o-', color=col, ms=4, lw=1.6, zorder=3)
    if len(q) and np.isfinite(q.vertex.iloc[0]) and q.vertex_inside.iloc[0]:
        a.axvline(q.vertex.iloc[0], color='#888888', ls='--', lw=0.9, zorder=2)
    _ax(a, '%s %s' % (r.id, r.pos))
    a.set_xlabel(r.col[:18], fontsize=7)
    if i % int(np.ceil(n / 2)) == 0:
        a.set_ylabel('Superstar share of bin', fontsize=7.5)
    a.tick_params(labelsize=7)
    # placed bottom-right on a white patch: top-left collides with every falling curve
    a.text(0.97, 0.03, shp.replace('turning point ', 'turn '), transform=a.transAxes,
           fontsize=6.5, va='bottom', ha='right', color='#444444',
           bbox=dict(facecolor='white', edgecolor='none', pad=1.4, alpha=0.9))
for j in range(i + 1, len(axes)):
    axes[j].axis('off')
fig.suptitle('1  The shape behind every quadratic candidate (Version B), before any model is fitted',
             fontsize=10, x=0.01, ha='left')
fig.text(0.01, -0.02, 'Equal-count bins of the raw variable; dashed line marks the fitted vertex '
                      'where it falls inside the data. A rising curve motivates curvature, not an '
                      'optimum.', fontsize=7, color='#555555')
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(os.path.join(FIG, 'j06_1_quadratic_shapes.png'))
plt.close(fig)

# ---------------------------------------------------------------- fig 2 club tier is a step
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.5))
for i, pos in enumerate(POS):
    g = SPC[(SPC.pos == pos) & (SPC.version == 'classification_B')]
    if not len(g):
        continue
    a1.plot([1, 2, 3, 4], [g.r1.iloc[0], g.r2.iloc[0], g.r3.iloc[0], g.r4.iloc[0]],
            'o-', color=CO[i], ms=5, lw=1.8, label=pos, zorder=3)
_ax(a1, 'Superstar rate by club tier (Version B)', 'club_tier  (1 = strongest)',
    'share of players who are Superstar')
a1.legend(frameon=False, fontsize=8)
a1.set_xticks([1, 2, 3, 4])
steps = SPC[['step12', 'step23', 'step34']].abs()
pos_x = np.arange(3)
for i, (lab, col) in enumerate([('|tier 1 -> 2|', CO[1]), ('|tier 2 -> 3|', CO[0]),
                                ('|tier 3 -> 4|', CO[2])]):
    vals = steps.iloc[:, i].dropna().values
    a2.bar(i, vals.mean(), 0.6, color=col, zorder=3)
    a2.scatter(np.full(len(vals), i) + np.random.default_rng(7).normal(0, 0.06, len(vals)),
               vals, s=12, color='#333333', zorder=4, alpha=0.75)
_ax(a2, 'Size of each consecutive-tier step', None, 'absolute change in Superstar rate')
a2.set_xticks(pos_x)
a2.set_xticklabels(['tier 1 to 2', 'tier 2 to 3', 'tier 3 to 4'], fontsize=8)
a2.text(0.98, 0.95, 'bars = mean over the 8 cells\ndots = the cells themselves',
        transform=a2.transAxes, fontsize=7, ha='right', va='top', color='#555555')
fig.suptitle('2  club_tier carries its information at ONE boundary, which is why equal spacing '
             'fails (F008, F039)', fontsize=10, x=0.01, ha='left')
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(os.path.join(FIG, 'j06_2_club_tier_step.png'))
plt.close(fig)

# ---------------------------------------------------------------- fig 3 constituent independence
g = CCD.groupby(['id', 'name']).rho.mean().reset_index().sort_values('rho')
fig, a = plt.subplots(figsize=(7.4, 5.4))
cols = [CO[1] if abs(v) > 0.7 else (CO[0] if abs(v) < 0.3 else CO[5]) for v in g.rho]
a.barh(np.arange(len(g)), g.rho, color=cols, zorder=3, height=0.72)
a.set_yticks(np.arange(len(g)))
a.set_yticklabels(['%s  %s' % (r['id'], r['name'][:30]) for _, r in g.iterrows()], fontsize=7.5)
a.axvline(0, color='#333333', lw=0.9)
for x, lab in [(0.7, 'near-substitutes'), (-0.7, None), (0.3, None), (-0.3, None)]:
    a.axvline(x, color='#AAAAAA', ls=':', lw=0.8)
_ax(a, None, 'Spearman rho between the two constituents', None)
a.xaxis.grid(True, **GRID)
a.yaxis.grid(False)
a.set_xlim(-0.25, 1.0)
a.text(0.72, len(g) - 1.5, 'above 0.7:\nthe parts are\nnear-substitutes', fontsize=7,
       color=CO[1], va='top')
fig.suptitle('3  A combination is motivated when its parts are not saying the same thing',
             fontsize=10, x=0.01, ha='left')
fig.text(0.01, -0.03, 'Blue: parts are independent, so the combination carries information '
                      'neither has. Orange: parts are near-substitutes, so the combination is '
                      'closer to a restatement.', fontsize=7, color='#555555')
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(os.path.join(FIG, 'j06_3_constituents.png'))
plt.close(fig)

# ---------------------------------------------------------------- fig 4 incremental vs null
inc_path = os.path.join(EV, 'j02_by_candidate.csv')
if os.path.exists(inc_path):
    AG = pd.read_csv(inc_path, encoding='utf-8-sig').sort_values('excess')
    # COLOUR CARRIES THE QUESTION, NOT THE CATEGORY. There are 9 categories and only 8 safe hues,
    # and cycling them would give categories 9 and 10 the colours of 1 and 2 -- two different
    # things wearing one colour. The category is printed in the label instead, and colour encodes
    # the three answers the figure actually offers.
    def _band(r):
        if r['beats95'] > 0:
            return 0
        return 1 if r['excess'] > 0 else 2
    bands = [_band(r) for _, r in AG.iterrows()]
    BC = [CO[2], CO[0], CO[1]]
    BL = ['clears the null 95th percentile in at least one cell',
          'above the null on average, but never clears its 95th percentile',
          'below the null -- buys less than a random column']
    fig, a = plt.subplots(figsize=(7.8, 6.6))
    a.barh(np.arange(len(AG)), AG.excess, color=[BC[b] for b in bands], zorder=3, height=0.74)
    a.set_yticks(np.arange(len(AG)))
    a.set_yticklabels(['%s  %s  (cat %d)' % (r['id'], str(r['name'])[:26], r['cat'])
                       for _, r in AG.iterrows()], fontsize=6.6)
    a.axvline(0, color='#333333', lw=1.0)
    _ax(a, None, 'mean out-of-fold delta AUC over the components, MINUS the random-column null',
        None)
    a.xaxis.grid(True, **GRID)
    a.yaxis.grid(False)
    hs = [plt.Line2D([], [], color=BC[i], lw=6) for i in range(3)]
    a.legend(hs, BL, frameon=False, fontsize=6.8, loc='lower right')
    fig.suptitle('4  Does the representation add anything once its own components are present?',
                 fontsize=10, x=0.01, ha='left')
    fig.text(0.01, -0.02, 'Zero means the candidate buys exactly what a random column buys. Only '
                          '%d of 42 reach the first band. No candidate is excluded on this '
                          'figure; it answers one of four evidence questions, not the decision.'
             % int(sum(1 for b in bands if b == 0)), fontsize=7, color='#555555')
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(FIG, 'j06_4_incremental.png'))
    plt.close(fig)

# ---------------------------------------------------------------- fig 5 effect by contrast
fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.6), sharey=True)
for i, c in enumerate(['Reg|Eli', 'Reg|Sup', 'Eli|Sup']):
    gg = ESD[ESD.contrast == c]
    a = axes[i]
    for j, pos in enumerate(POS):
        v = gg[gg.pos == pos].delta.abs().dropna()
        if not len(v):
            continue
        a.scatter(np.full(len(v), j) + np.random.default_rng(3).normal(0, 0.09, len(v)), v,
                  s=9, color=CO[j], alpha=0.55, zorder=3, edgecolors='none')
        a.plot([j - 0.3, j + 0.3], [v.median()] * 2, color='#111111', lw=2, zorder=5)
    md = gg.mde.median()
    a.axhline(md, color=CO[1], ls='--', lw=1.1, zorder=4)
    _ax(a, c, None, '|Cliff\'s delta|' if i == 0 else None)
    a.set_xticks(range(len(POS)))
    a.set_xticklabels(POS, fontsize=8)
    a.text(0.98, 0.96, 'median detectable\n|delta| = %s' % fmt(md, 2), transform=a.transAxes,
           fontsize=6.8, ha='right', va='top', color=CO[1])
fig.suptitle('5  Effect sizes by contrast: the Elite-to-Superstar step is mostly below what the '
             'samples can detect', fontsize=10, x=0.01, ha='left')
fig.text(0.01, -0.03, 'Each dot is one candidate in one cell; black bar is the median. Dashed '
                      'line is the minimum detectable effect, so points below it are '
                      'underpowered nulls rather than measured absences.', fontsize=7,
         color='#555555')
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(os.path.join(FIG, 'j06_5_contrasts.png'))
plt.close(fig)

# ---------------------------------------------------------------- fig 6 coverage
z = ZU.groupby('id').agg(cvg=('coverage', 'mean'), zden=('zero_denominator', 'sum'),
                         miss=('missing_source', 'sum'), rows=('rows', 'sum')).reset_index()
z = z.sort_values('cvg')
fig, a = plt.subplots(figsize=(7.2, 4.4))
w = 0.42
idx = np.arange(len(z))
a.barh(idx + w / 2, z.zden / z.rows, w, color=CO[0], label='undefined: zero denominator '
                                                           '(genuine zero exposure)', zorder=3)
a.barh(idx - w / 2, z.miss / z.rows, w, color=CO[1], label='undefined: missing source value',
       zorder=3)
a.set_yticks(idx)
a.set_yticklabels(['%s  (coverage %s)' % (r['id'], fmt(r['cvg'], 3)) for _, r in z.iterrows()],
                  fontsize=7.5)
_ax(a, None, 'share of player-seasons', None)
a.xaxis.grid(True, **GRID)
a.yaxis.grid(False)
a.legend(frameon=False, fontsize=7.5, loc='lower right')
fig.suptitle('6  Why a ratio is undefined: two different reasons that must not be merged',
             fontsize=10, x=0.01, ha='left')
fig.text(0.01, -0.04, 'A zero denominator is fully observed -- the player took no penalties, '
                      'attempted no through balls. A missing source value is unknown. The '
                      'imputation decision is not taken at this stage.', fontsize=7,
         color='#555555')
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(os.path.join(FIG, 'j06_6_coverage.png'))
plt.close(fig)

print('   j06 complete: figures written to %s' % FIG)
