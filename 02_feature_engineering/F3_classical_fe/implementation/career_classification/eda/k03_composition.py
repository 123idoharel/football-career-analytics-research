# -*- coding: utf-8 -*-
"""
k03 -- CATEGORY 2, COMPOSITION AND PLAYING STYLE.

k01 turned up something the brief anticipated: SIX of the nine composition shares are NEGATIVELY
associated with the class, while the denominators they are built on are positively associated.
The reviewer's instruction governs what to do about it:

    "Where an unexpected negative relationship is observed, investigate whether it reflects
     positional roles, opportunities to perform the action, the denominator, or competitive
     context. Do not invent a football explanation after observing a statistical relationship."

So the four candidate explanations are stated as predictions and then tested, in that order:

    H-DENOM   a share is numerator/denominator, and the denominator is itself a quality signal
              (better players pass and duel MORE). For any fixed numerator a bigger denominator
              makes the share SMALLER, so the share can inherit a negative sign purely from its
              own denominator.
              PREDICTS: rho(share, denominator) < 0 AND rho(denominator, class) > 0, and the
              share's negative sign weakens when the denominator is held roughly constant.
    H-ROLE    the share is a style marker, and the styles it marks are more common in the roles
              that produce fewer Superstars.
              PREDICTS: the sign differs across positions.
    H-OPP     the share measures opportunity rather than skill.
              PREDICTS: it tracks team/competitive context more than it tracks the class.
    H-CONTEXT a stronger league changes the mix of actions available.
              PREDICTS: the share moves with league tier.

Then the three specific questions:
  * F024 forward pass share -- is its justification goalkeeper-specific?
  * F023 defensive duel share -- the defender case, direction, version agreement, and WHICH
    component drives it
  * F021 aerial duel share -- the midfielder result, style characteristic or bare association?
  * F048 / F049 / F089 -- include only if the positional evidence is sufficient; otherwise leave out

NO MODEL IS FITTED.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import EV, load, POS, VER, CONTRASTS, delta_ci_p, Out, fmt
from _cfin import BY_ID, definable

O = Out('k03_composition.txt')
SHARE_IDS = ['F005', 'F021', 'F023', 'F024', 'F048', 'F049', 'F086', 'F087', 'F089']
CLS = ['Regular', 'Elite', 'Superstar']


def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan, int(m.sum())
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p), int(m.sum())


O.head('k03 -- CATEGORY 2: composition shares, and the negative associations')

# ---------------------------------------------------------------- 1
O()
O('1. THE FULL PICTURE: the share, its numerator and its denominator, on identical rows')
O()
O('   %-4s %-4s %-6s %8s %8s %8s   %9s %9s' % ('ver', 'pos', 'id', 'rho_sh', 'rho_num', 'rho_den',
                                               'rho(sh,num)', 'rho(sh,den)'))
O('   ' + '-' * 86)
rows = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values.astype(float)
        for cid in SHARE_IDS:
            s = BY_ID[cid]
            if not definable(s, ver, pos):
                continue
            num = np.asarray(d[s['num']].values, float)
            den = np.asarray(d[s['den']].values, float)
            sh = np.asarray(s['fn'](d), float)
            m = np.isfinite(sh) & np.isfinite(num) & np.isfinite(den)
            if m.sum() < 60:
                continue
            r_sh, p_sh, n = rho(sh[m], y[m])
            r_num, _, _ = rho(num[m], y[m])
            r_den, _, _ = rho(den[m], y[m])
            r_sn, _, _ = rho(sh[m], num[m])
            r_sd, _, _ = rho(sh[m], den[m])
            O('   %-4s %-4s %-6s %8s %8s %8s   %9s %9s'
              % (ver[-1], pos, cid, fmt(r_sh, 3), fmt(r_num, 3), fmt(r_den, 3),
                 fmt(r_sn, 3), fmt(r_sd, 3)))
            rows.append(dict(ver=ver, pos=pos, id=cid, n=n, num=s['num'], den=s['den'],
                             rho_share=r_sh, p_share=p_sh, rho_num=r_num, rho_den=r_den,
                             rho_share_num=r_sn, rho_share_den=r_sd))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(EV, 'k03_shares.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 2
O()
O('2. H-DENOM, THE LEADING EXPLANATION -- predicted, then tested')
O()
O('   PREDICTED: for a share with a negative class association, rho(share, denominator) < 0 and')
O('   rho(denominator, class) > 0. The share then inherits its sign from the denominator rather')
O('   than from any property of the player\'s style.')
O()
neg = R[R.rho_share < 0]
agree = neg[(neg.rho_share_den < 0) & (neg.rho_den > 0)]
O('   negatively-associated share-cells            : %d' % len(neg))
O('   of those, rho(share,den)<0 AND rho(den,class)>0: %d  (%s)'
  % (len(agree), fmt(len(agree) / max(1, len(neg)), 3)))
O('   -> %s' % ('SUPPORTED as the dominant mechanism' if len(agree) > 0.7 * len(neg)
               else 'NOT the dominant mechanism'))
O()
O('   The same test for the POSITIVE share-cells, as a control:')
pos_c = R[R.rho_share > 0]
O('   positively-associated share-cells             : %d' % len(pos_c))
O('   of those, rho(share,den)<0 AND rho(den,class)>0: %d'
  % len(pos_c[(pos_c.rho_share_den < 0) & (pos_c.rho_den > 0)]))
O()
O('   Now the decisive form: holding the denominator roughly constant (its terciles), does the')
O('   share\'s negative association weaken?')
O()
strat = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values.astype(float)
        for cid in SHARE_IDS:
            s = BY_ID[cid]
            if not definable(s, ver, pos):
                continue
            den = np.asarray(d[s['den']].values, float)
            sh = np.asarray(s['fn'](d), float)
            m = np.isfinite(sh) & np.isfinite(den)
            if m.sum() < 180:
                continue
            shv, yv, dv = sh[m], y[m], den[m]
            r_pool, _, _ = rho(shv, yv)
            qs = np.percentile(dv, [33.3, 66.7])
            band = np.digitize(dv, qs)
            inner = [rho(shv[band == b], yv[band == b])[0] for b in range(3)
                     if (band == b).sum() >= 50]
            inner = [x for x in inner if np.isfinite(x)]
            if not inner:
                continue
            strat.append(dict(ver=ver, pos=pos, id=cid, rho_pooled=r_pool,
                              rho_within_den=float(np.mean(inner)),
                              weakened=abs(np.mean(inner)) < abs(r_pool) - 0.01))
ST = pd.DataFrame(strat)
ST.to_csv(os.path.join(EV, 'k03_within_denominator.csv'), index=False, encoding='utf-8-sig')
negst = ST[ST.rho_pooled < 0]
O('   among negatively-associated cells: the association weakened inside denominator terciles')
O('   in %d of %d cells; mean |rho| went from %s pooled to %s within.'
  % (int(negst.weakened.sum()), len(negst), fmt(negst.rho_pooled.abs().mean(), 3),
     fmt(negst.rho_within_den.abs().mean(), 3)))

# ---------------------------------------------------------------- 3
O()
O('3. H-ROLE, H-OPP, H-CONTEXT')
O()
O('   H-ROLE  predicted: the sign DIFFERS across positions.')
sgn = R.groupby('id').apply(lambda g: pd.Series(
    dict(n_pos=int((g.rho_share > 0).sum()), n_neg=int((g.rho_share < 0).sum()))),
    include_groups=False)
flip = sgn[(sgn.n_pos > 0) & (sgn.n_neg > 0)]
O('           shares whose sign flips across cells: %d of %d  (%s)'
  % (len(flip), len(sgn), ', '.join(flip.index) if len(flip) else 'none'))
O('           -> %s' % ('SUPPORTED for those shares' if len(flip) else 'NOT supported'))
O()
ctx = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values.astype(float)
        for cid in SHARE_IDS:
            s = BY_ID[cid]
            if not definable(s, ver, pos):
                continue
            sh = np.asarray(s['fn'](d), float)
            m = np.isfinite(sh)
            if m.sum() < 60:
                continue
            r_y, _, _ = rho(sh[m], y[m])
            r_ct, _, _ = rho(sh[m], np.asarray(d['club_tier'].values, float)[m])
            r_tr, _, _ = rho(sh[m], np.asarray(d['tier'].values, float)[m])
            ctx.append(dict(ver=ver, pos=pos, id=cid, rho_y=r_y, rho_club_tier=r_ct,
                            rho_tier=r_tr))
CX = pd.DataFrame(ctx)
CX.to_csv(os.path.join(EV, 'k03_context.csv'), index=False, encoding='utf-8-sig')
O('   H-OPP / H-CONTEXT  predicted: the share tracks team or league context more than class.')
O()
O('   %-6s %10s %13s %10s  %s' % ('id', '|rho_y|', '|rho_clubtier|', '|rho_tier|', 'reading'))
O('   ' + '-' * 76)
for cid, g in CX.groupby('id'):
    ay, ac, at = (g.rho_y.abs().mean(), g.rho_club_tier.abs().mean(), g.rho_tier.abs().mean())
    read = 'context dominates' if max(ac, at) > ay * 1.5 else 'class association is the larger'
    O('   %-6s %10s %13s %10s  %s' % (cid, fmt(ay, 3), fmt(ac, 3), fmt(at, 3), read))

# ---------------------------------------------------------------- 4
O()
O('4. F024 -- IS THE FORWARD PASS SHARE GOALKEEPER-SPECIFIC?')
O()
O('   %-4s %-4s %8s %8s %8s  %9s %9s %9s' % ('ver', 'pos', 'rho_sh', 'rho_num', 'rho_den',
                                             'd(R-E)', 'd(E-S)', 'd(R-S)'))
O('   ' + '-' * 80)
f24 = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        s = BY_ID['F024']
        if not definable(s, ver, pos):
            continue
        sh = np.asarray(s['fn'](d), float)
        num = np.asarray(d[s['num']].values, float)
        den = np.asarray(d[s['den']].values, float)
        m = np.isfinite(sh) & np.isfinite(num) & np.isfinite(den)
        if m.sum() < 60:
            continue
        ds = []
        for lo_c, hi_c in CONTRASTS:
            a = sh[m][y[m] == CLS.index(hi_c)]
            b = sh[m][y[m] == CLS.index(lo_c)]
            ds.append(delta_ci_p(a, b, n_boot=400)['delta'] if min(len(a), len(b)) >= 8 else np.nan)
        rsh, psh, _ = rho(sh[m], y[m].astype(float))
        rnum, _, _ = rho(num[m], y[m].astype(float))
        rden, _, _ = rho(den[m], y[m].astype(float))
        O('   %-4s %-4s %8s %8s %8s  %9s %9s %9s'
          % (ver[-1], pos, fmt(rsh, 3), fmt(rnum, 3), fmt(rden, 3),
             fmt(ds[0], 3), fmt(ds[1], 3), fmt(ds[2], 3)))
        f24.append(dict(ver=ver, pos=pos, rho_share=rsh, p=psh, rho_num=rnum, rho_den=rden,
                        d_RE=ds[0], d_ES=ds[1], d_RS=ds[2],
                        beats_components=abs(rsh) > max(abs(rnum), abs(rden))))
F24 = pd.DataFrame(f24)
F24.to_csv(os.path.join(EV, 'k03_f024.csv'), index=False, encoding='utf-8-sig')
O()
for pos, g in F24.groupby('pos'):
    O('   %-4s: |rho_share| exceeds both components in %d of %d versions; mean rho_share %s'
      % (pos, int(g.beats_components.sum()), len(g), fmt(g.rho_share.mean(), 3)))

# ---------------------------------------------------------------- 5
O()
O('5. F023 -- THE DEFENDER CASE')
O()
for ver in VER:
    d = load(ver, 'DEF')
    y = d.y.values.astype(float)
    s = BY_ID['F023']
    if not definable(s, ver, 'DEF'):
        continue
    sh = np.asarray(s['fn'](d), float)
    num = np.asarray(d[s['num']].values, float)
    den = np.asarray(d[s['den']].values, float)
    m = np.isfinite(sh) & np.isfinite(num) & np.isfinite(den)
    rsh, psh, _ = rho(sh[m], y[m])
    rnum, pnum, _ = rho(num[m], y[m])
    rden, pden, _ = rho(den[m], y[m])
    O('   %s / DEF  n=%d' % (ver[-1], m.sum()))
    O('      share   rho = %7s (p %s)   DIRECTION: %s'
      % (fmt(rsh, 3), fmt(psh, 3), 'positive' if rsh > 0 else 'negative'))
    O('      numerator (Defensive duels/90) rho = %7s (p %s)' % (fmt(rnum, 3), fmt(pnum, 3)))
    O('      denominator (Duels/90)         rho = %7s (p %s)' % (fmt(rden, 3), fmt(pden, 3)))
    O('      WHICH COMPONENT DRIVES IT: |rho_num| %s |rho_den| -> %s'
      % ('>' if abs(rnum) > abs(rden) else '<',
         'the defensive-duel volume' if abs(rnum) > abs(rden) else 'the total duel volume'))

# ---------------------------------------------------------------- 6
O()
O('6. F021 -- THE MIDFIELDER RESULT')
O()
for ver in VER:
    d = load(ver, 'MID')
    s = BY_ID['F021']
    if not definable(s, ver, 'MID'):
        continue
    y = d.y.values
    sh = np.asarray(s['fn'](d), float)
    m = np.isfinite(sh)
    rsh, psh, _ = rho(sh[m], y[m].astype(float))
    grp = pd.DataFrame(dict(y=y[m], sh=sh[m])).groupby('y').agg(
        n=('sh', 'size'), mean=('sh', 'mean'), median=('sh', 'median'))
    O('   %s / MID  rho = %s (p %s)  n=%d' % (ver[-1], fmt(rsh, 3), fmt(psh, 3), m.sum()))
    for k, r in grp.iterrows():
        O('      %-10s n=%-5d mean share %s  median %s'
          % (CLS[int(k)], int(r['n']), fmt(r['mean'], 4), fmt(r['median'], 4)))

# ---------------------------------------------------------------- 7
O()
O('7. F048 / F049 / F089 -- INCLUDE ONLY IF THE POSITIONAL EVIDENCE IS SUFFICIENT')
O()
O('   %-6s %-30s %6s %6s %6s %10s  %s' % ('id', 'name', 'pos+', 'pos-', 'ns', 'median rho',
                                          'verdict'))
O('   ' + '-' * 100)
for cid in ['F048', 'F049', 'F089', 'F086', 'F087', 'F005']:
    g = R[R.id == cid]
    if not len(g):
        continue
    sig = g.p_share < 0.05
    npos = int((sig & (g.rho_share > 0)).sum())
    nneg = int((sig & (g.rho_share < 0)).sum())
    nns = int((~sig).sum())
    med = float(g.rho_share.median())
    if npos and not nneg:
        v = 'consistent positive association'
    elif nneg and not npos:
        v = 'consistent NEGATIVE association -- see section 2'
    elif npos and nneg:
        v = 'SIGN FLIPS across cells'
    else:
        v = 'no significant association anywhere'
    O('   %-6s %-30s %6d %6d %6d %10s  %s'
      % (cid, BY_ID[cid]['name'][:30], npos, nneg, nns, fmt(med, 3), v))

O()
O('written: k03_shares.csv, k03_within_denominator.csv, k03_context.csv, k03_f024.csv')
O.save()
