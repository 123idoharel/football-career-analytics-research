# -*- coding: utf-8 -*-
"""
G07 -- FIGURES FOR THE DEEP STAGE.

Only figures that carry an argument the tables cannot. Each one answers a question named in its
title. Palette: Okabe-Ito, a published colour-vision-deficiency-safe categorical set, used in a
fixed order and never cycled; every series is also distinguishable without colour (position on the
axis, direct labels, or marker shape).

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from _deep import EV, FIG, POS, VER, load  # noqa: E402

# Okabe-Ito, fixed order. The palette's yellow (#F0E442) is deliberately LAST and unused for
# points on a white surface -- its contrast against white fails, so it is kept only for fills that
# carry a label of their own.
CO = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#56B4E9', '#000000', '#F0E442']
GRID = dict(color='#DDDDDD', linewidth=0.7)
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#999999', 'axes.linewidth': 0.8,
                     'figure.dpi': 130, 'savefig.bbox': 'tight',
                     'axes.spines.top': False, 'axes.spines.right': False})


def save(fig, name):
    p = os.path.join(FIG, name)
    fig.savefig(p)
    plt.close(fig)
    print('written: %s' % name)


# ---------------------------------------------------------------- 1. the four levels
R = pd.read_csv(os.path.join(EV, 'g06_four_levels.csv'), encoding='utf-8-sig')
S = pd.read_csv(os.path.join(EV, 'g06_block_summary.csv'), encoding='utf-8-sig')
fig, ax = plt.subplots(figsize=(7.2, 5.0))
ax.axhline(0, color='#444444', lw=1.0)
ax.axvline(0.5, color='#444444', lw=1.0)
ax.grid(True, **GRID)
ax.set_axisbelow(True)
# label offsets chosen per point so nothing collides with the title, the axes or another label
OFF = {'AGE': (0, -26), 'ECON': (0, 14), 'CONTEXT': (0, 14), 'EXPOSURE': (0, 14),
       'PERFORMANCE': (0, 14), 'INJURY': (0, 14), 'PHYSICAL': (0, 14)}
for i, r in enumerate(S.itertuples()):
    ax.scatter(r.mean_marginal_auc, r.mean_cond_d_auc, s=170, color=CO[i % 7],
               edgecolor='white', linewidth=2, zorder=3)
    ax.annotate(r.block, (r.mean_marginal_auc, r.mean_cond_d_auc),
                textcoords='offset points', xytext=OFF.get(r.block, (0, 14)), ha='center',
                fontsize=8.5, color='#222222', weight='bold', zorder=4)
ax.set_xlabel('MARGINAL strength: out-of-fold AUC of the block alone')
ax.set_ylabel('CONDITIONAL gain: AUC added when entered last')
ax.set_ylim(-0.020, 0.052)
ax.set_xlim(0.42, 0.84)
ax.set_title('Marginal strength does not predict conditional contribution\n'
             'Career classification, single season, 8 cells pooled, development split',
             fontsize=10.5, loc='left')
ax.text(0.435, 0.047, 'adds information the others lack', fontsize=8, color='#777777',
        ha='left', style='italic')
ax.text(0.435, -0.016, 'already said by the other blocks', fontsize=8, color='#777777',
        ha='left', style='italic')
save(fig, 'g07_01_four_levels.png')

# ---------------------------------------------------------------- 2. contrast shapes
SH = pd.read_csv(os.path.join(EV, 'g03_shapes.csv'), encoding='utf-8-sig')
order = ['MONOTONE', 'ELITE-STEP', 'SUPERSTAR-ONLY', 'NON-MONOTONE', 'flat']
cells = ['%s/%s' % (v.replace('classification_', 'V'), p) for v in VER for p in POS]
fig, ax = plt.subplots(figsize=(7.6, 4.2))
bottom = np.zeros(len(cells))
for j, sh in enumerate(order):
    vals = []
    for v in VER:
        for p in POS:
            g = SH[(SH.version == v) & (SH.pos == p)]
            vals.append(int((g['shape'] == sh).sum()))
    vals = np.array(vals, float)
    ax.bar(range(len(cells)), vals, bottom=bottom, width=0.72,
           color=CO[j] if sh != 'flat' else '#BBBBBB', label=sh,
           edgecolor='white', linewidth=2)
    for i, (v0, b0) in enumerate(zip(vals, bottom)):
        if v0 >= 6:
            ax.text(i, b0 + v0 / 2, '%d' % v0, ha='center', va='center', fontsize=7.5,
                    color='white', weight='bold')
    bottom += vals
ax.set_xticks(range(len(cells)))
ax.set_xticklabels(cells)
ax.set_ylabel('metrics')
ax.grid(True, axis='y', **GRID)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8, ncol=5, loc='upper center', bbox_to_anchor=(0.5, -0.10))
ax.set_title('Most metrics separate the good from the rest, but cannot pick out the great\n'
             'Shape of each metric against the class ladder, after FDR and the power floor',
             fontsize=10.5, loc='left')
save(fig, 'g07_02_contrast_shapes.png')

# ---------------------------------------------------------------- 3. Elite vs Superstar forest
SC = pd.read_csv(os.path.join(EV, 'g03_contrast_scan.csv'), encoding='utf-8-sig')
es = SC[(SC.contrast == 'Eli|Sup') & (SC.established)].copy()
es = es.reindex(es.delta.abs().sort_values().index)
fig, ax = plt.subplots(figsize=(7.8, max(4.0, 0.26 * len(es))))
ax.axvline(0, color='#444444', lw=1.0)
ax.grid(True, axis='x', **GRID)
ax.set_axisbelow(True)
cmap = {'FWD': CO[1], 'DEF': CO[0], 'GK': CO[2], 'MID': CO[3]}
for i, r in enumerate(es.itertuples()):
    ax.plot([r.lo, r.hi], [i, i], color=cmap.get(r.pos, '#888888'), lw=2.2, solid_capstyle='round')
    ax.plot([r.delta], [i], 'o', color=cmap.get(r.pos, '#888888'), ms=6,
            markeredgecolor='white', markeredgewidth=1.4, zorder=3)
ax.set_yticks(range(len(es)))
ax.set_yticklabels(['%s  %s  %s' % (r.version.replace('classification_', 'V'), r.pos,
                                    r.metric[:34]) for r in es.itertuples()], fontsize=7.5)
ax.set_xlabel("Cliff's delta, Elite vs Superstar  (positive = Superstars higher)")
ax.set_title('What separates a Superstar from an Elite player\n'
             'All %d established results; bars are 95%% bootstrap intervals' % len(es),
             fontsize=10.5, loc='left')
for pos, c in cmap.items():
    if (es.pos == pos).any():
        ax.plot([], [], 'o-', color=c, label=pos, ms=5)
ax.legend(frameon=False, fontsize=8, loc='lower right')
save(fig, 'g07_03_elite_vs_superstar.png')

# ---------------------------------------------------------------- 4. age x environment
AD = pd.read_csv(os.path.join(EV, 'g05_age_environment.csv'), encoding='utf-8-sig')
pool = {}
for an in ('young', 'older'):
    for cn in ('strong', 'weak'):
        k = '%s_%s' % (an, cn)
        n = AD[k + '_n'].sum()
        pool[k] = ((AD[k] * AD[k + '_n']).sum() / n, n)
fig, ax = plt.subplots(figsize=(6.4, 4.2))
x = np.arange(2)
w = 0.34
for j, (cn, lab) in enumerate([('strong', 'club tier 1-2 (strong)'),
                               ('weak', 'club tier 3-4 (weak)')]):
    vals = [pool['young_' + cn][0], pool['older_' + cn][0]]
    ns = [pool['young_' + cn][1], pool['older_' + cn][1]]
    b = ax.bar(x + (j - 0.5) * w, vals, w, color=CO[j], label=lab, edgecolor='white', linewidth=2)
    for xi, v, n in zip(x + (j - 0.5) * w, vals, ns):
        ax.text(xi, v + 0.0015, '%.3f\nn=%d' % (v, n), ha='center', va='bottom', fontsize=7.5,
                color='#333333')
ax.set_xticks(x)
ax.set_xticklabels(['young  (age <= 21)', 'older  (age >= 26)'])
ax.set_ylabel('Superstar rate')
ax.set_ylim(0, max(pool[k][0] for k in pool) * 1.38)
ax.grid(True, axis='y', **GRID)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5, loc='upper left')
ax.set_title('Club strength is diagnostic for older players, far less so for young ones\n'
             'Pooled over 8 cells; odds ratio 7.19 at age >= 26 against 2.04 at age <= 21',
             fontsize=10.5, loc='left')
save(fig, 'g07_04_age_environment.png')

# ---------------------------------------------------------------- 5. role vs quality axes
RQ = pd.read_csv(os.path.join(EV, 'g02_role_vs_quality.csv'), encoding='utf-8-sig')
rq = RQ[RQ.eta2_subpos.notna()]
fig, ax = plt.subplots(figsize=(6.6, 4.4))
ax.grid(True, **GRID)
ax.set_axisbelow(True)
marks = {1: 'o', 2: 's', 3: '^'}
for pc in (1, 2, 3):
    g = rq[rq.pc == pc]
    ax.scatter(g.eta2_subpos, g.delta.abs(), s=95, marker=marks[pc], color=CO[pc - 1],
               edgecolor='white', linewidth=1.5, label='PC%d' % pc, zorder=3)
ax.axvline(0.25, color='#888888', ls='--', lw=1.0)
ax.set_xlabel('eta-squared of sub-position  (how much of the axis is ROLE)')
ax.set_ylabel("|Cliff's delta|, Regular vs Superstar  (how much is QUALITY)")
ax.set_title('The biggest axis of variation is role, not quality\n'
             'Principal axes of each outfield cell\'s professional vocabulary',
             fontsize=10.5, loc='left')
ax.legend(frameon=False, fontsize=8.5)
ax.text(0.60, 0.04, 'ROLE axes', fontsize=9, color='#666666')
ax.text(0.03, 0.72, 'QUALITY axes', fontsize=9, color='#666666')
save(fig, 'g07_05_role_vs_quality.png')

# ---------------------------------------------------------------- 6. discovery funnel
fig, ax = plt.subplots(figsize=(6.8, 3.6))
stages = ['tested', 'raw p<0.05', 'q<0.05 (FDR)', 'established\n(+CI, +power floor)']
vals = [len(SC), int((SC.p < 0.05).sum()), int((SC.q < 0.05).sum()), int(SC.established.sum())]
bars = ax.barh(range(len(stages))[::-1], vals, height=0.62,
               color=[CO[5], CO[4], CO[1], CO[2]], edgecolor='white', linewidth=2)
for i, v in zip(range(len(stages))[::-1], vals):
    ax.text(v + len(SC) * 0.012, i, '%s' % format(v, ',d'), va='center', fontsize=9,
            weight='bold', color='#222222')
ax.set_yticks(range(len(stages))[::-1])
ax.set_yticklabels(stages, fontsize=8.5)
ax.set_xlabel('metric x cell x contrast tests')
ax.set_xlim(0, len(SC) * 1.1)
ax.grid(True, axis='x', **GRID)
ax.set_axisbelow(True)
ax.set_title('The cost of searching widely: %d of %d raw hits do not survive the guards'
             % (vals[1] - vals[3], vals[1]), fontsize=10.5, loc='left')
save(fig, 'g07_06_discovery_funnel.png')

# ---------------------------------------------------------------- 7. position signature
AS = pd.read_csv(os.path.join(EV, 'g03_area_signature.csv'), encoding='utf-8-sig', index_col=0)
fig, ax = plt.subplots(figsize=(7.0, 4.6))
areas = list(AS.index)
cols = [c for c in POS if c in AS.columns]
im = ax.imshow(AS[cols].values.astype(float), cmap='Blues', aspect='auto', vmin=0, vmax=0.52)
ax.set_xticks(range(len(cols)))
ax.set_xticklabels(cols)
ax.set_yticks(range(len(areas)))
ax.set_yticklabels(areas, fontsize=8.5)
for i in range(len(areas)):
    for j in range(len(cols)):
        v = AS[cols].values[i, j]
        if not np.isnan(v):
            ax.text(j, i, '%.3f' % v, ha='center', va='center', fontsize=7.8,
                    color='white' if v > 0.30 else '#333333')
ax.set_title('Each position is a different problem in one shared vocabulary\n'
             "Mean |Cliff's delta|, Regular vs Superstar, by professional area",
             fontsize=10.5, loc='left')
fig.colorbar(im, ax=ax, shrink=0.75, label="mean |delta|")
ax.set_xticks(np.arange(-0.5, len(cols), 1), minor=True)
ax.set_yticks(np.arange(-0.5, len(areas), 1), minor=True)
ax.grid(which='minor', color='white', linewidth=2)
ax.tick_params(which='minor', length=0)
save(fig, 'g07_07_position_signature.png')

print('\n7 figures written to %s' % FIG)
