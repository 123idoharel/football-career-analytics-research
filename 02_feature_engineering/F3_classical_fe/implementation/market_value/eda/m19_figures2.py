# -*- coding: utf-8 -*-
"""
m19 -- round-two figures.

Same conventions as m08: Okabe-Ito, fixed hue assignment never cycled, one axis per panel, marker
as a second channel so identity never rests on colour, every number read from an evidence CSV.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
import pandas as pd

import _mv as M

if not os.path.isdir(M.FIGS):
    os.makedirs(M.FIGS)

POSC = {'GK': '#0072B2', 'DEF': '#D55E00', 'MID': '#009E73', 'FWD': '#CC79A7'}
MARK = {'GK': 'o', 'DEF': 's', 'MID': '^', 'FWD': 'D'}
FAMC = {'progression': '#0072B2', 'creation': '#D55E00', 'finishing': '#009E73',
        'passing': '#CC79A7', 'defending': '#E69F00', 'duels': '#56B4E9',
        'goalkeeping': '#999999', 'cross-category': '#F0E442',
        'passing profile': '#CC79A7'}

plt.rcParams.update({
    'figure.dpi': 130, 'savefig.dpi': 130, 'font.size': 9,
    'axes.grid': True, 'grid.alpha': 0.25, 'grid.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.titlesize': 10, 'axes.titleweight': 'bold', 'legend.frameon': False,
    'axes.axisbelow': True, 'lines.linewidth': 2.0, 'lines.markersize': 5,
})


def save(fig, name, caption):
    fig.text(0.005, -0.03, caption, fontsize=6.5, color='#555555', va='top')
    fig.savefig(os.path.join(M.FIGS, name), bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('  wrote %s' % name)


E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

print('m19 -- round-two figures')

# =============================================================================================
#  9  marginal against partial: age and price SUPPRESS the professional vocabulary
# =============================================================================================
V = E('m12_metric_association.csv')
v = V[V.horizon == 1].dropna(subset=['rho', 'rho_partial_age_value'])
N = E('m04_null.csv')
thr = {r['pos']: r.null_p95 for _, r in N[N.horizon == 1].iterrows()}

fig, ax = plt.subplots(figsize=(7.6, 5.8))
lim = 0.125
#  The sign reversals all sit in one quadrant (negative marginal, positive partial), so the
#  quadrant is shaded and named once instead of annotating fifteen colliding points.
ax.axhspan(0, lim, xmin=0, xmax=0.5, color='#0072B2', alpha=0.055, zorder=0)
ax.plot([-lim, lim], [-lim, lim], color='#bbbbbb', lw=1.2, zorder=1)
ax.axhline(0, color='#888888', lw=0.8, zorder=1)
ax.axvline(0, color='#888888', lw=0.8, zorder=1)
for pos in M.POS:
    s = v[v.pos == pos]
    ax.scatter(s['rho'], s.rho_partial_age_value, s=26, c=POSC[pos], marker=MARK[pos],
               alpha=0.78, edgecolors='white', linewidths=0.5, zorder=3, label=pos)
flips = v[(np.sign(v['rho']) != np.sign(v.rho_partial_age_value))
          & (v.rho_partial_age_value.abs() > 0.049)]
flips = flips.sort_values('rho_partial_age_value', ascending=False)
ax.set_xlim(-lim, lim)
ax.set_ylim(-lim, lim)
#  the equality line, labelled along itself rather than in free space
ax.annotate('equal association', xy=(-0.105, -0.105), fontsize=7, color='#888888',
            rotation=45, rotation_mode='anchor', ha='left', va='bottom')
ax.annotate('SIGN REVERSAL\nnegative on its own,\npositive once age and\nprice are held fixed',
            xy=(-0.118, 0.118), fontsize=7.4, color='#13507e', ha='left', va='top',
            fontweight='bold', linespacing=1.45)
#  the reversing metrics, listed once in the empty lower-right rather than beside their points
txt = ('the reversals, marginal -> partial\n'
       + '\n'.join('%-32s %-4s %+.3f -> %+.3f'
                   % (r['column'][:32], r['pos'], r['rho'], r.rho_partial_age_value)
                   for _, r in flips.head(8).iterrows()))
ax.text(0.145, 0.01, txt, transform=ax.transData, fontsize=5.9, family='monospace',
        color='#333333', va='top', ha='left')
ax.set_xlabel('marginal Spearman with the +1y target')
ax.set_ylabel('partial Spearman, holding age and log market value fixed')
nbig = int((v.rho_partial_age_value.abs() > v['rho'].abs()).sum())
ax.set_title('Age and price hide the professional signal: the partial association is larger\n'
             'for %d of %d metrics, and the forward-passing family changes sign'
             % (nbig, len(v)))
ax.legend(title='position', loc='lower right', ncol=2)
save(fig, 'm19_09_marginal_vs_partial.png',
     'Source: evidence/m12_metric_association.csv (+1y, development rows). The diagonal is '
     'equality; the shaded quadrant holds every metric whose sign reverses. The list names those '
     'with an absolute partial value above 0.049.')

# =============================================================================================
#  10  the D5 diagnosis -- what the progressive share actually measures
# =============================================================================================
D5 = E('m13_d5_diagnosis.csv')
keys = [('vs_long_share', 'long share of passing'),
        ('vs_avg_pass_length', 'average pass length'),
        ('vs_age', 'age'),
        ('vs_minutes', 'minutes'),
        ('vs_value', 'log market value'),
        ('vs_tier', 'league tier (higher = weaker)'),
        ('vs_accurate_passes', 'passing accuracy'),
        ('rho_target', 'the +1y target')]
fig, ax = plt.subplots(figsize=(7.4, 4.6))
y = np.arange(len(keys))
w = 0.26
for i, pos in enumerate(M.OUTFIELD):
    r = D5[D5.pos == pos].iloc[0]
    vals = [r[k] for k, _ in keys]
    ax.barh(y + (i - 1) * w, vals, height=w * 0.92, color=POSC[pos], label=pos,
            edgecolor='white', linewidth=1.0)
ax.axvline(0, color='#555555', lw=1.0)
ax.set_yticks(y)
ax.set_yticklabels([lab for _, lab in keys])
ax.invert_yaxis()
ax.set_xlabel('Spearman with the progressive share of passing (D5)')
ax.set_title('D5 is a long-ball indicator, not a progression indicator\n'
             'and it is flat against price and competitive level')
ax.legend(title='position', loc='lower right')
save(fig, 'm19_10_d5_diagnosis.png',
     'Source: evidence/m13_d5_diagnosis.csv (development rows). The bottom bar is the '
     'association the review questioned; the bars above it are what produces it.')

# =============================================================================================
#  11  the volume x rate pre-screen
# =============================================================================================
PR = E('m13_rate_screen.csv')
piv = PR.pivot_table(index='volume', columns='pos', values='discordant_vs_volume')
piv = piv.reindex(piv.max(axis=1).sort_values().index)
fig, ax = plt.subplots(figsize=(7.4, 5.4))
y = np.arange(len(piv))
for pos in M.POS:
    if pos not in piv.columns:
        continue
    ax.scatter(piv[pos], y, s=42, c=POSC[pos], marker=MARK[pos], label=pos,
               edgecolors='white', linewidths=0.6, zorder=3)
ax.axvline(0.08, color='#555555', lw=1.2, ls='--', zorder=2)
#  y = 0 is the BOTTOM of this axis and the rows are sorted ascending, so the accepted pairs are
#  at the top and the duplicates at the bottom; the two labels belong that way round.
ax.annotate(' accepted ->', xy=(0.082, len(piv) - 1.4), fontsize=7.5, color='#444444')
ax.annotate('<- the product IS\n    the volume ', xy=(0.078, 1.4), fontsize=7.5,
            color='#444444', ha='right')
ax.set_yticks(y)
ax.set_yticklabels([s.replace(' per 90', '') for s in piv.index], fontsize=8)
ax.set_xlabel('share of player pairs the accuracy-weighted volume reorders against its own volume')
ax.set_title('Which volumes are worth weighting by their success rate\n'
             'screened before proposal, not after')
ax.legend(title='position', loc='lower right')
save(fig, 'm19_11_rate_screen.png',
     'Source: evidence/m13_rate_screen.csv (development rows). Exact discordant-pair '
     'proportions. The 0.08 line is the band D6 failed and D7 passed in round one.')

# =============================================================================================
#  12  conditional structure: monotone gradients against chance
# =============================================================================================
CD = E('m13_conditional.csv')
import math
o = CD[CD.trend.notna()].copy()
o['floor'] = o.pos.map(thr) * 2
w2 = o[o.spread > o.floor]
rows = []
for cnd, sub in w2.groupby('conditioner'):
    exp = float(sum(n * 2 / math.factorial(int(k))
                    for k, n in sub.levels.value_counts().items()))
    rows.append((cnd, int((sub.trend.abs() >= 0.999).sum()), exp))
rows.sort(key=lambda r: -(r[1] / r[2]))
fig, ax = plt.subplots(figsize=(6.6, 3.9))
x = np.arange(len(rows))
ax.bar(x - 0.19, [r[1] for r in rows], width=0.36, color='#0072B2',
       label='observed monotone', edgecolor='white', linewidth=1.0)
ax.bar(x + 0.19, [r[2] for r in rows], width=0.36, color='#999999',
       label='expected if the strata were ordered at random', edgecolor='white', linewidth=1.0)
for i, r in enumerate(rows):
    ax.annotate('%.2fx' % (r[1] / r[2]), (i, max(r[1], r[2])), textcoords='offset points',
                xytext=(0, 4), ha='center', fontsize=8.5, fontweight='bold', color='#333333')
ax.set_xticks(x)
ax.set_xticklabels(['%s\n(%d bands)' % (r[0], sorted(w2[w2.conditioner == r[0]].levels.unique())[0])
                    for r in rows])
ax.set_ylabel('scans with a monotone gradient')
#  headroom so the ratio labels clear the legend, which sits over the short middle pair
ax.set_ylim(0, max(max(r[1], r[2]) for r in rows) * 1.45)
ax.set_title('Age modulates what performance is worth; competitive level does not\n'
             'monotone gradients against their own chance rate of 2/k!')
ax.legend(loc='upper center')
save(fig, 'm19_12_conditional_vs_chance.png',
     'Source: evidence/m13_conditional.csv (+1y, spread above twice the position noise floor). '
     'A three-band conditioner is monotone one time in three by chance, a four-band one in twelve.')

print('m19 complete')
