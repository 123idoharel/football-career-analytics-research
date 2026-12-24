# -*- coding: utf-8 -*-
"""
H05 -- FIGURES FOR PART III.

Six figures, each answering one question a reader of the proposal will ask. Okabe-Ito throughout;
the palette's yellow is last and unused for marks on white because its contrast there fails. One
axis per panel, no dual scales, recessive grid.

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
from _deep import EV, POS, FIG

CO = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#56B4E9', '#000000', '#F0E442']
PC = {'GK': CO[0], 'DEF': CO[1], 'MID': CO[2], 'FWD': CO[3]}
plt.rcParams.update({'font.size': 8.5, 'axes.grid': True, 'grid.alpha': 0.18,
                     'grid.linewidth': 0.5, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.linewidth': 0.7,
                     'figure.dpi': 150, 'savefig.dpi': 150})


def save(fig, name, caption):
    p = os.path.join(FIG, name)
    fig.savefig(p, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('   %-26s %s' % (name, caption))


print('H05 -- FIGURES')
P = pd.read_csv(os.path.join(EV, 'h03_pool.csv'), encoding='utf-8-sig')
A = pd.read_csv(os.path.join(EV, 'h03_candidate_summary.csv'), encoding='utf-8-sig')
VE = pd.read_csv(os.path.join(EV, 'h02_volume_efficiency.csv'), encoding='utf-8-sig')
SH = pd.read_csv(os.path.join(EV, 'h02_shares.csv'), encoding='utf-8-sig')
MS = pd.read_csv(os.path.join(EV, 'h01_metric_shape.csv'), encoding='utf-8-sig')
IP = P[P.coverage >= 0.50]
FAMN = {'S': 'shares', 'V': 'successful\nvolume', 'R': 'ratios', 'D': 'obs - exp',
        'A': 'sums', 'E': 'exposure', 'M': 'economic', 'T': 'transforms'}

# ---------------------------------------------------------------- fig 1: candidate vs component
fig, ax = plt.subplots(figsize=(7.4, 3.3))
order = ['S', 'V', 'R', 'D', 'A', 'E', 'M']
rng = np.random.default_rng(7)
for i, f in enumerate(order):
    g = IP[(IP.family == f) & IP.gain_dRS.notna()]
    for pos in POS:
        gp = g[g.pos == pos]
        if not len(gp):
            continue
        ax.scatter(i + rng.uniform(-0.26, 0.26, len(gp)), gp.gain_dRS, s=9,
                   color=PC[pos], alpha=0.75, linewidths=0, zorder=3,
                   label=pos if i == 0 else None)
    if len(g):
        ax.plot([i - 0.33, i + 0.33], [g.gain_dRS.median()] * 2, color='#000000', lw=1.6, zorder=4)
ax.axhline(0, color='#000000', lw=0.8, zorder=2)
ax.set_xticks(range(len(order)))
ax.set_xticklabels([FAMN[f] for f in order])
ax.set_ylabel('|delta| of candidate  minus  |delta| of its best component')
ax.set_title('Does the constructed quantity associate with the outcome more strongly than its\n'
             'own ingredients? Regular|Superstar. Bar = family median. Above zero = yes.',
             loc='left', fontsize=9)
h, l = ax.get_legend_handles_labels()
ax.legend(h, l, frameon=False, ncol=4, loc='lower left', fontsize=8)
save(fig, 'h05_01_gain_by_family.png', 'candidate vs its own components, by family')

# ---------------------------------------------------------------- fig 2: volume-efficiency
fig, ax = plt.subplots(figsize=(7.4, 3.1))
for i, pos in enumerate(POS):
    g = VE[VE.pos == pos]
    if not len(g):
        continue
    ax.scatter([i] * len(g) + rng.uniform(-0.22, 0.22, len(g)), g.rho, s=14,
               color=PC[pos], alpha=0.8, linewidths=0, zorder=3)
ax.axhline(0, color='#000000', lw=0.8)
ax.axhline(0.5, color=CO[1], lw=0.9, ls='--')
ax.text(3.42, 0.52, 'aligned above here', color=CO[1], fontsize=7.5, va='bottom', ha='right')
ax.set_xticks(range(len(POS)))
ax.set_xticklabels(POS)
ax.set_ylabel('Spearman rho (volume, efficiency)')
ax.set_ylim(-0.6, 0.95)
ax.set_title('Volume and efficiency of the same action family are mostly NOT aligned:\n'
             '54 of 62 pairs sit below 0.5, so neither number alone describes the player.',
             loc='left', fontsize=9)
save(fig, 'h05_02_volume_efficiency.png', 'the motivation for successful-volume products')

# ---------------------------------------------------------------- fig 3: shares strip volume
fig, ax = plt.subplots(figsize=(7.4, 3.1))
S2 = SH.dropna(subset=['rho_child_parent', 'rho_share_parent'])
for pos in POS:
    g = S2[S2.pos == pos]
    if not len(g):
        continue
    ax.scatter(g.rho_child_parent.abs(), g.rho_share_parent.abs(), s=20, color=PC[pos],
               alpha=0.85, linewidths=0.4, edgecolors='white', zorder=3, label=pos)
lim = [0, 1.0]
ax.plot(lim, lim, color='#000000', lw=0.8, ls='--', zorder=2)
ax.text(0.62, 0.70, 'no volume removed', fontsize=7.5, rotation=36, color='#444444')
ax.set_xlim(0, 1.0)
ax.set_ylim(0, 1.0)
ax.set_xlabel('|rho| of the RAW subtype with its parent total')
ax.set_ylabel('|rho| of the SHARE with the parent total')
ax.set_title('Every point below the diagonal is volume removed. A raw per-90 subtype largely\n'
             'measures how much the player does; the share measures what he chooses to do.',
             loc='left', fontsize=9)
ax.legend(frameon=False, loc='upper left', fontsize=8)
save(fig, 'h05_03_shares.png', 'shares strip the role component out of a subtype')

# ---------------------------------------------------------------- fig 4: the eta2 bias
fig, ax = plt.subplots(figsize=(7.4, 3.1))
for pos in POS:
    g = MS[(MS.pos == pos) & MS.eta2.notna()]
    if not len(g):
        continue
    ax.scatter(g.eta2_null, g.eta2, s=11, color=PC[pos], alpha=0.7, linewidths=0, zorder=3,
               label=pos)
mx = float(np.nanmax(MS.eta2_null)) * 1.15
ax.plot([0, mx], [0, mx], color='#000000', lw=1.0, ls='--', zorder=4)
ax.text(mx * 0.52, mx * 0.52, 'pure noise expectation', fontsize=7.5, rotation=30,
        color='#444444', va='bottom')
ax.set_xlabel('null eta2 expected from the bin count alone,  (k-1)/(n-1)')
ax.set_ylabel('observed eta2 of the class on bins of the metric')
ax.set_title('Why the non-linearity scan had to be bias-corrected: goalkeeper cells sit near the\n'
             'noise line because n = 110 with 10 bins explains 0.083 of the variance by itself.',
             loc='left', fontsize=9)
ax.legend(frameon=False, loc='upper left', fontsize=8)
save(fig, 'h05_04_eta2_bias.png', 'the bin-count artefact and its correction')

# ---------------------------------------------------------------- fig 5: forest of leaders
# Family T is excluded here for the same reason as in figure 6, and for one more: its gain is
# EXACTLY 0.0000 by construction, which ranks it above every negative gain and would put two logs
# among "the candidates that beat their ingredients" without their having beaten anything.
top = A[A.family != 'T'].sort_values('mean_gain', ascending=False).head(9).candidate.tolist()
fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.6), sharey=True)
for k, (tag, nm) in enumerate([('RE', 'Regular | Elite'), ('ES', 'Elite | Superstar'),
                               ('RS', 'Regular | Superstar')]):
    ax = axes[k]
    yy = 0
    ticks, labs = [], []
    for c in top[::-1]:
        g = IP[IP.candidate == c]
        y0 = yy
        for pos in POS:
            gp = g[g.pos == pos]
            if not len(gp):
                continue
            d = float(gp['d_' + tag].mean())
            lo = float(gp['lo_' + tag].mean())
            hi = float(gp['hi_' + tag].mean())
            ax.plot([lo, hi], [yy, yy], color=PC[pos], lw=1.4, solid_capstyle='butt', zorder=3)
            ax.plot([d], [yy], 'o', ms=3.4, color=PC[pos], zorder=4,
                    markeredgecolor='white', markeredgewidth=0.4)
            yy += 1
        # centre the label on the rows actually drawn for this candidate, not on a fixed offset:
        # a candidate defined for 3 positions and one defined for 4 need different centres.
        ticks.append((y0 + yy - 1) / 2.0)
        labs.append(c[:34])
        yy += 1.2
    ax.axvline(0, color='#000000', lw=0.8, zorder=2)
    ax.set_xlim(-1, 1)
    ax.set_title(nm, fontsize=9)
    ax.set_xlabel("Cliff's delta")
    if k == 0:
        ax.set_yticks(ticks)
        ax.set_yticklabels(labs, fontsize=7.6)
fig.suptitle('The nine candidates (excluding the logs) that most clearly beat their own ingredients, on all '
             'contrasts.\nOne line per position (GK blue, DEF orange, MID green, FWD pink); '
             'bars are 95% bootstrap intervals.', fontsize=9, x=0.012, ha='left', y=1.03)
save(fig, 'h05_05_leader_forest.png', 'the leading candidates on all three contrasts')

# ---------------------------------------------------------------- fig 6: the construction map
# Family T is EXCLUDED from this map, not merely unlabelled: a log is perfectly rank-correlated
# with its own field, so its novelty is 0.000 and its delta is identical to the raw field's. It
# would plot as a duplicate of a point already there and would say nothing. Seven families remain,
# which is also the number of Okabe-Ito hues that pass contrast on a white surface.
fig, ax = plt.subplots(figsize=(7.8, 4.6))
M6 = A[A.family != 'T']
for i, f in enumerate(order):
    g = M6[M6.family == f]
    if not len(g):
        continue
    ax.scatter(g.novelty, g.mean_absdRS, s=30, alpha=0.9, linewidths=0.5,
               edgecolors='white', color=CO[i], label=FAMN[f].replace('\n', ' '), zorder=3)
# label the extremes of each axis, with offsets chosen per point so nothing collides
OFF = {0: (7, 2), 1: (7, 10), 2: (7, -11), 3: (-7, 6), 4: (-7, -12)}
for i, r in enumerate(M6.sort_values('mean_absdRS', ascending=False).head(5).itertuples()):
    dx, dy = OFF.get(i, (7, 2))
    ax.annotate(r.candidate, (r.novelty, r.mean_absdRS), fontsize=7.2,
                xytext=(dx, dy), textcoords='offset points',
                ha='right' if dx < 0 else 'left', color='#333333')
# The novelty leaders all sit on the right-hand side, so their labels go RIGHTWARD into the empty
# margin -- placing them leftward runs them back across the points they belong to. Vertical
# offsets are staggered because the top three are within 0.11 of each other on the novelty axis.
for i, r in enumerate(M6.sort_values('novelty', ascending=False).head(3).itertuples()):
    ax.annotate(r.candidate, (r.novelty, r.mean_absdRS), fontsize=7.2,
                xytext=(7, [2, 11, -12][i]), textcoords='offset points',
                ha='left', color='#333333')
ax.set_xlabel('NOVELTY:  1 - max |rho(candidate, its own components)|')
ax.set_ylabel('mean |Cliff\'s delta|, Regular | Superstar')
ax.set_title('The construction map (family T excluded -- a log has novelty 0 by construction).\n'
             'Up = associated with the outcome. Right = expresses something its ingredients do\n'
             'not. A candidate low on one axis can still earn its place on the other, which is\n'
             'why nothing is removed on a single statistic.',
             loc='left', fontsize=9)
ax.legend(frameon=False, ncol=4, loc='upper center', fontsize=7.8,
          bbox_to_anchor=(0.5, -0.17))
ax.set_xlim(-0.03, 0.88)
ax.set_ylim(-0.03, 0.88)
save(fig, 'h05_06_construction_map.png', 'association against novelty, the two construction axes')

print('   6 figures written to %s' % FIG)
