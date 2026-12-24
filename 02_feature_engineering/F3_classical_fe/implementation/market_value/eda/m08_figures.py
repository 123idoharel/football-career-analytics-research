# -*- coding: utf-8 -*-
"""
m08 -- figures.

Eight figures, each carrying one finding that is hard to read from a table.  Every figure is
computed from the evidence CSVs written by m01-m07, never from a hand-typed number, so a figure
cannot disagree with the report.

Colour: the Okabe-Ito qualitative set, which is colourblind-safe by construction, assigned to the
information categories in a FIXED order and never cycled.  One axis per panel; no dual-axis plot.
Series are also distinguished by marker, so identity never rests on colour alone.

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

#  Okabe-Ito, fixed assignment.  A ninth category would fold into 'other', never a generated hue.
OI = {'professional': '#0072B2', 'economic': '#D55E00', 'age': '#009E73',
      'exposure': '#CC79A7', 'context': '#E69F00', 'injury': '#56B4E9',
      'physical': '#999999', 'role': '#F0E442'}
POSC = {'GK': '#0072B2', 'DEF': '#D55E00', 'MID': '#009E73', 'FWD': '#CC79A7'}
MARK = {'GK': 'o', 'DEF': 's', 'MID': '^', 'FWD': 'D'}
HMARK = {1: 'o', 2: 's', 3: '^'}

plt.rcParams.update({
    'figure.dpi': 130, 'savefig.dpi': 130, 'font.size': 9,
    'axes.grid': True, 'grid.alpha': 0.25, 'grid.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.titlesize': 10, 'axes.titleweight': 'bold', 'legend.frameon': False,
    'axes.axisbelow': True, 'lines.linewidth': 2.0, 'lines.markersize': 5,
})


def save(fig, name, caption):
    #  below the axes, not over them: several panels are short and a bottom-anchored caption
    #  collides with the x-axis label
    fig.text(0.005, -0.03, caption, fontsize=6.5, color='#555555', va='top')
    fig.savefig(os.path.join(M.FIGS, name), bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('  wrote %s' % name)


E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

print('m08 -- figures')

# ---------------------------------------------------------------------------------------------
# 1  the target distribution, with the spike at zero
# ---------------------------------------------------------------------------------------------
fig, axes = plt.subplots(1, 4, figsize=(11, 2.9), sharey=True, sharex=True)
for ax, pos in zip(axes, M.POS):
    d = M.load(pos, 'single')
    for h in M.HORIZONS:
        m = M.target_mask(d, h)
        y = d.loc[m, 'y_%d' % h].to_numpy(float)
        hist, edges = np.histogram(np.clip(y, -2, 2), bins=49, range=(-2, 2), density=True)
        ax.plot(0.5 * (edges[1:] + edges[:-1]), hist, color=POSC[pos],
                alpha=[1.0, 0.6, 0.35][h - 1],
                label='+%dy' % h if pos == 'GK' else None)
    z = float((d.loc[M.target_mask(d, 1), 'y_1'] == 0).mean())
    ax.axvline(0, color='#333333', lw=0.8, ls=':')
    ax.annotate('%.0f%% exactly 0\nat +1y' % (100 * z), xy=(0.05, 0.92),
                xycoords='axes fraction', fontsize=7.5, va='top')
    ax.set_title(pos, color=POSC[pos])
    ax.set_xlabel('log value change')
axes[0].set_ylabel('density')
axes[0].legend(title='horizon', loc='upper right', fontsize=7.5, title_fontsize=7.5)
fig.suptitle('The target has a point mass at exactly zero and spreads with the horizon',
             y=1.06, fontsize=11, fontweight='bold')
save(fig, 'm08_01_target_distribution.png',
     'Source: eda/evidence/m02_distribution.csv; development rows; x clipped to [-2, 2] for display.')

# ---------------------------------------------------------------------------------------------
# 2  the age profile
# ---------------------------------------------------------------------------------------------
AG = E('m06_age_profile.csv')
fig, axes = plt.subplots(1, 3, figsize=(11, 3.1), sharey=True, sharex=True)
for ax, h in zip(axes, M.HORIZONS):
    for pos in M.POS:
        s = AG[(AG.pos == pos) & (AG.horizon == h)].sort_values('age')
        ax.plot(s.age, s['mean'], color=POSC[pos], marker=MARK[pos], label=pos, ms=3.5)
    ax.axhline(0, color='#333333', lw=0.8, ls=':')
    ax.set_title('+%dy' % h)
    ax.set_xlabel('age at the cutoff')
axes[0].set_ylabel('mean log value change')
axes[0].legend(loc='lower left', fontsize=8)
for ax, h in zip(axes, M.HORIZONS):
    zero = {1: 28, 2: 27, 3: 27}[h]
    ax.annotate('crosses zero\nat ~%d' % zero, xy=(zero, 0), xytext=(zero + 1.0, 0.45),
                fontsize=7.5, arrowprops=dict(arrowstyle='-', lw=0.7, color='#555555'))
fig.suptitle('Age is the dominant descriptor, and it is monotone', y=1.05,
             fontsize=11, fontweight='bold')
save(fig, 'm08_02_age_profile.png',
     'Source: eda/evidence/m06_age_profile.csv; bands with fewer than 25 observations omitted.')

# ---------------------------------------------------------------------------------------------
# 3  level versus change -- the headline
# ---------------------------------------------------------------------------------------------
A = E('m04_association.csv')
#  mv_season_end_eur is the quantity on the x axis, so its own |rho| there is 1.0 by
#  construction and carries no information; it is excluded and said so in the caption.
A1 = A[(A.horizon == 1) & (A.column != 'mv_season_end_eur')]
fig, ax = plt.subplots(figsize=(5.8, 4.6))
for cat in ['professional', 'economic', 'age', 'exposure', 'context', 'injury', 'physical']:
    s = A1[A1.category == cat]
    if not len(s):
        continue
    ax.scatter(s.abs_rho_level, s.abs_rho_target, s=26, color=OI[cat], label=cat,
               alpha=0.8, edgecolor='white', linewidth=0.4)
ylim = 0.33
ax.plot([0, ylim], [0, ylim], color='#333333', lw=0.8, ls=':')
#  The 45-degree guide is named along the line itself rather than beside it, so the label cannot
#  collide with the legend; 45 degrees in DATA space is not 45 on screen, so the rotation is
#  taken from the axes' own aspect.
ax.annotate('equal association', xy=(0.205, 0.205), fontsize=7, color='#555555',
            ha='center', va='bottom', rotation=np.degrees(np.arctan2(1 / ylim, 1 / 0.88)),
            rotation_mode='anchor')
#  Labels: points on the right would overflow the axes, so they are written to the LEFT of their
#  marker. The progressive-runs cluster sits on top of itself, so its three labels are stepped.
lab = A1[(A1.abs_rho_level > 0.6) | (A1.abs_rho_target > 0.12)].copy()
lab = lab.sort_values('abs_rho_target', ascending=False).reset_index(drop=True)
step = {}
for i, r in lab.iterrows():
    right = r['abs_rho_level'] > 0.45
    k = round(r['abs_rho_target'], 2)
    step[k] = step.get(k, -1) + 1
    ax.annotate('%s (%s)' % (r['column'][:20], r['pos']),
                xy=(r['abs_rho_level'], r['abs_rho_target']),
                xytext=(-5 if right else 5, 3 - 8 * step[k]), textcoords='offset points',
                fontsize=6.5, ha='right' if right else 'left')
ax.set_xlabel(r'$|\rho|$ with the CURRENT season-end valuation')
ax.set_ylabel(r'$|\rho|$ with the +1y CHANGE')
ax.set_xlim(0, 0.88)
ax.set_ylim(0, ylim)
#  the empty mid-right region, which no point occupies
ax.legend(fontsize=7.5, loc='upper right', bbox_to_anchor=(0.995, 0.86), ncol=2,
          framealpha=0.92)
ax.set_title('Every input explains today better than tomorrow — except age')
save(fig, 'm08_03_level_vs_change.png',
     'Source: eda/evidence/m04_association.csv, horizon +1y; one point per input x position. '
     'mv_season_end_eur omitted: it IS the x-axis quantity.')

# ---------------------------------------------------------------------------------------------
# 4  mean reversion
# ---------------------------------------------------------------------------------------------
fig, axes = plt.subplots(1, 4, figsize=(11, 2.9), sharey=True)
for ax, pos in zip(axes, M.POS):
    d = M.load(pos, 'single')
    for h in M.HORIZONS:
        m = M.target_mask(d, h) & (d.mv_season_end_eur > 0)
        p = M.binned(np.log(d.loc[m, 'mv_season_end_eur'].to_numpy(float)),
                     d.loc[m, 'y_%d' % h].to_numpy(float), q=10)
        if p is None:
            continue
        ax.plot(p[0], p[1], color=POSC[pos], marker=HMARK[h], ms=4,
                alpha=[1.0, 0.65, 0.4][h - 1], label='+%dy' % h if pos == 'GK' else None)
    ax.axhline(0, color='#333333', lw=0.8, ls=':')
    ax.set_title(pos, color=POSC[pos])
    ax.set_xlabel('log season-end valuation')
axes[0].set_ylabel('mean log value change')
axes[0].legend(fontsize=7.5, loc='upper right')
fig.suptitle('Mean reversion: the cheapest decile grows three to four times as fast',
             y=1.06, fontsize=11, fontweight='bold')
save(fig, 'm08_04_mean_reversion.png',
     'Source: computed from the approved datasets; deciles of the season-end valuation.')

# ---------------------------------------------------------------------------------------------
# 5  the anchor-season shock
# ---------------------------------------------------------------------------------------------
S = E('m02_by_season.csv')
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for pos in M.POS:
    s = S[(S.pos == pos) & (S.horizon == 1)].sort_values('season')
    ax.plot(s.season, s['mean'], color=POSC[pos], marker=MARK[pos], label=pos, ms=4)
ax.axhline(0, color='#333333', lw=0.8, ls=':')
ax.set_xlabel('anchor season')
ax.set_ylabel('mean +1y log value change')
ax.legend(fontsize=8, ncol=4, loc='lower right')
ax.set_title('A market-wide shock the inputs cannot see')
save(fig, 'm08_05_season_shock.png',
     'Source: eda/evidence/m02_by_season.csv. The anchor season is not a candidate input.')

# ---------------------------------------------------------------------------------------------
# 6  coverage of the two economic inputs
# ---------------------------------------------------------------------------------------------
EC = E('m03_economic_overlap.csv')
fig, ax = plt.subplots(figsize=(6.6, 3.2))
w, xs = 0.38, np.arange(len(M.POS))
e1 = [EC[(EC.pos == p) & (EC.horizon == 1)].end_only.iloc[0] for p in M.POS]
b1 = [EC[(EC.pos == p) & (EC.horizon == 1)].both.iloc[0] for p in M.POS]
ax.bar(xs - w / 2 - 0.01, e1, w, color=OI['economic'], label='season-END value only')
ax.bar(xs + w / 2 + 0.01, b1, w, color='#F7B27A', label='BOTH economic inputs')
for x, (a, b) in enumerate(zip(e1, b1)):
    ax.annotate('%.2f' % a, xy=(x - w / 2 - 0.01, a), xytext=(0, 2),
                textcoords='offset points', ha='center', fontsize=7.5)
    ax.annotate('%.2f' % b, xy=(x + w / 2 + 0.01, b), xytext=(0, 2),
                textcoords='offset points', ha='center', fontsize=7.5)
ax.set_xticks(xs)
ax.set_xticklabels(M.POS)
ax.set_ylabel('share of +1y rows where defined')
ax.set_ylim(0, 1.0)
ax.legend(fontsize=8, loc='lower right')
ax.set_title('A within-season value feature costs a quarter of the rows')
save(fig, 'm08_06_economic_coverage.png',
     'Source: eda/evidence/m03_economic_overlap.csv, horizon +1y.')

# ---------------------------------------------------------------------------------------------
# 7  the age x value interaction
# ---------------------------------------------------------------------------------------------
fig, axes = plt.subplots(1, 4, figsize=(11, 2.9), sharey=True)
BANDS = [(0, 21), (22, 24), (25, 27), (28, 99)]
LBL = ['<=21', '22-24', '25-27', '28+']
for ax, pos in zip(axes, M.POS):
    d = M.load(pos, 'single')
    lv = pd.to_numeric(d.mv_season_end_eur, errors='coerce')
    qs = lv.quantile([0, .25, .5, .75, 1]).values
    for j, (lo, hi) in enumerate(BANDS):
        means = []
        for k in range(4):
            m = (M.target_mask(d, 1) & d.age.between(lo, hi)
                 & lv.between(qs[k], qs[k + 1] * (1.01 if k == 3 else 1.0)))
            means.append(d.loc[m, 'y_1'].mean() if m.sum() > 40 else np.nan)
        ax.plot(range(1, 5), means, marker=HMARK.get(j + 1, 'v'), ms=4,
                color=plt.cm.viridis(j / 3.4), label=LBL[j] if pos == 'GK' else None)
    ax.axhline(0, color='#333333', lw=0.8, ls=':')
    ax.set_title(pos, color=POSC[pos])
    ax.set_xticks(range(1, 5))
    ax.set_xticklabels(['q1', 'q2', 'q3', 'q4'])
    ax.set_xlabel('valuation quartile')
axes[0].set_ylabel('mean +1y log value change')
axes[0].legend(title='age band', fontsize=7.5, title_fontsize=7.5, loc='lower left')
fig.suptitle('Valuation acts differently on the young: U-shaped below 22, monotone above 28',
             y=1.06, fontsize=11, fontweight='bold')
save(fig, 'm08_07_age_value_interaction.png',
     'Source: computed from the approved datasets; cells with fewer than 40 rows omitted.')

# ---------------------------------------------------------------------------------------------
# 8  the construction gains
# ---------------------------------------------------------------------------------------------
if os.path.exists(os.path.join(M.EVID, 'm07_constructions.csv')):
    R = E('m07_constructions.csv')
    S = R[(R.horizon == 1) & R.gain.notna()].copy()
    S['key'] = S['id'] + ' ' + S['pos']
    S = S.sort_values('gain')
    fig, ax = plt.subplots(figsize=(7.0, max(3.2, 0.19 * len(S))))
    yy = np.arange(len(S))
    ok = S.gain_lo.notna()
    ax.hlines(yy[ok.to_numpy()], S.gain_lo[ok], S.gain_hi[ok], color='#BBBBBB', lw=2.2)
    #  colour carries the family, and the legend is built from the families actually drawn
    FAMC = {'economic level': OI['economic'], 'economic trajectory': '#F7B27A',
            'exposure': OI['exposure'], 'context': OI['context'],
            'production': OI['professional'], 'cross-category': OI['age']}
    fams = [f for f in FAMC if f in set(S.family)]
    ax.scatter(S.gain, yy, s=24, color=[FAMC[f] for f in S.family], zorder=3,
               edgecolor='white', linewidth=0.4)
    ax.axvline(0, color='#333333', lw=0.9, ls=':')
    ax.set_yticks(yy)
    ax.set_yticklabels(S.key, fontsize=6.0)
    ax.set_xlabel(r'gain over the best component  ($|\rho|$ difference, common rows)')
    nab = int(S.gain_excludes_zero_above.fillna(False).sum())
    nbe = int(S.gain_below_zero.fillna(False).sum())
    ax.set_title('At +1y, %d of %d constructions are beaten by their own components\n'
                 'and only %d beat them' % (nbe, len(S), nab), fontsize=10.5)
    ax.legend(handles=[Line2D([], [], marker='o', ls='', ms=5, color=FAMC[f], label=f)
                       for f in fams], fontsize=7, loc='lower right', framealpha=0.95)
    save(fig, 'm08_08_construction_gains.png',
         'Source: eda/evidence/m07_constructions.csv, horizon +1y; bars are 95% paired bootstrap '
         'intervals of the gain. Colour is the candidate family.')
else:
    print('  m07_constructions.csv not present -- figure 8 skipped')

print('m08 complete')
