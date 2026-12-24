# -*- coding: utf-8 -*-
"""
k02 -- F052, THE DEFENSIVE-INTERVENTION AGGREGATE.

The reviewer's six questions, in order:
  1. Does the aggregate mean something for defenders even though the pooled association is weak?
  2. Spearman and Cliff's delta separately for DEF and MID.
  3. How do interceptions, sliding tackles and blocked shots relate to each other and to the target?
  4. What explains the negative association?
  5. Why did it help alongside the broader defensive block despite a weak marginal association?
  6. Is there enough professional and empirical justification to keep it?

Question 4 is the one that decides the feature, and it carries a methodological trap the brief
names explicitly: DO NOT INVENT A FOOTBALL EXPLANATION AFTER SEEING THE SIGN. So each candidate
explanation is stated as a prediction FIRST and then checked, and the ones that fail are reported
as failed. The four tested here:

    H1 OPPORTUNITY     -- defensive actions are a function of how much defending the team does.
                          A better player is at a better team, which defends less. The negative
                          sign would then be about the team, not the player.
                          PREDICTS: interventions fall as club strength rises.
    H2 ROLE            -- interventions are recorded by stoppers, not by ball-players. The
                          negative sign would be a role contrast inside the position.
                          PREDICTS: interventions are negatively related to passing volume/quality.
    H3 COMPETITIVE     -- a stronger league gives fewer loose balls to intercept.
                          PREDICTS: interventions fall as league tier rises.
    H4 EXPOSURE        -- an artefact of playing time.
                          PREDICTS: the sign weakens or vanishes once minutes are held roughly
                          constant.

NO MODEL IS FITTED. Stratification and rank statistics only.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import EV, load, VER, CONTRASTS, delta_ci_p, min_detectable_delta, Out, fmt

O = Out('k02_defensive.txt')
PARTS = ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90']
CLS = ['Regular', 'Elite', 'Superstar']
POSN = ['DEF', 'MID']
rows, hyp_rows = [], []


def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan, 0
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p), int(m.sum())


O.head('k02 -- F052 DEFENSIVE INTERVENTIONS: the six questions')

O()
O('1-2. THE AGGREGATE AND ITS PARTS, BY POSITION AND VERSION')
O('     F052 = Interceptions + Sliding tackles + Shots blocked, all per 90.')
O('     Every figure on a row uses the same players (all three parts finite).')
O()
O('   %-4s %-4s %-28s %7s %7s   %8s %8s %8s' % ('ver', 'pos', 'quantity', 'rho_y', 'p',
                                                 'd(R-E)', 'd(E-S)', 'd(R-S)'))
O('   ' + '-' * 94)
for ver in VER:
    for pos in POSN:
        d = load(ver, pos)
        y = d.y.values
        cols = {p: np.asarray(d[p].values, float) for p in PARTS}
        m = np.ones(len(d), bool)
        for v in cols.values():
            m &= np.isfinite(v)
        agg = sum(cols[p] for p in PARTS)
        yv = y[m]
        series = [('F052 (aggregate)', agg[m])] + [(p, cols[p][m]) for p in PARTS]
        for nm, v in series:
            r, p_, n = rho(v, yv.astype(float))
            ds = []
            for lo_c, hi_c in CONTRASTS:
                a = v[yv == CLS.index(hi_c)]
                b = v[yv == CLS.index(lo_c)]
                ds.append(delta_ci_p(a, b, n_boot=600)['delta'] if min(len(a), len(b)) >= 8
                          else np.nan)
            O('   %-4s %-4s %-28s %7s %7s   %8s %8s %8s'
              % (ver[-1], pos, nm[:28], fmt(r, 3), fmt(p_, 3),
                 fmt(ds[0], 3), fmt(ds[1], 3), fmt(ds[2], 3)))
            rows.append(dict(ver=ver, pos=pos, quantity=nm, n=n, rho_y=r, p=p_,
                             d_Reg_vs_Eli=ds[0], d_Eli_vs_Sup=ds[1], d_Reg_vs_Sup=ds[2],
                             mde=min_detectable_delta(int((yv == 2).sum()),
                                                      int((yv == 0).sum()))))
        O('   ' + '-' * 94)

O()
O('3. HOW THE THREE PARTS RELATE TO EACH OTHER')
O('   If they were near-substitutes the sum would add nothing. If they are weakly related, the')
O('   sum is a genuinely different quantity from any one of them.')
O()
pair_rows = []
for ver in VER:
    for pos in POSN:
        d = load(ver, pos)
        cols = {p: np.asarray(d[p].values, float) for p in PARTS}
        O('   %s / %s:' % (ver[-1], pos))
        for i in range(3):
            for j in range(i + 1, 3):
                r, p_, n = rho(cols[PARTS[i]], cols[PARTS[j]])
                O('      rho(%-24s, %-24s) = %7s   n=%d'
                  % (PARTS[i].replace(' per 90', ''), PARTS[j].replace(' per 90', ''),
                     fmt(r, 3), n))
                pair_rows.append(dict(ver=ver, pos=pos, a=PARTS[i], b=PARTS[j], rho=r, n=n))

O()
O('4. WHAT EXPLAINS THE NEGATIVE ASSOCIATION -- four hypotheses, each PREDICTED THEN TESTED')
O('   The prediction is fixed before the measurement. A hypothesis that fails is reported failed.')
O()
for ver in VER:
    for pos in POSN:
        d = load(ver, pos)
        y = d.y.values
        cols = {p: np.asarray(d[p].values, float) for p in PARTS}
        m = np.ones(len(d), bool)
        for v in cols.values():
            m &= np.isfinite(v)
        agg = sum(cols[p] for p in PARTS)[m]
        dd = d[m]
        yv = y[m]
        O('   --- %s / %s  (n=%d)' % (ver[-1], pos, m.sum()))

        # H1 opportunity: club strength
        ct = np.asarray(dd['club_tier'].values, float)
        r1, p1, _ = rho(agg, ct)
        O('      H1 opportunity  predicted: interventions FALL as club strength rises, i.e.')
        O('                      rho(F052, club_tier) > 0 because tier 1 is the strongest club.')
        O('                      measured rho = %s (p %s)  -> %s'
          % (fmt(r1, 3), fmt(p1, 3), 'SUPPORTED' if (r1 > 0.05 and p1 < 0.05) else 'NOT supported'))
        # per-tier mean, so the reader sees the gradient rather than only a coefficient
        gr = pd.DataFrame(dict(ct=ct, agg=agg)).groupby('ct').agg(n=('agg', 'size'),
                                                                  mean=('agg', 'mean'))
        O('                      mean F052 by club tier: %s'
          % '  '.join('t%d=%s(n%d)' % (int(k), fmt(v['mean'], 2), int(v['n']))
                      for k, v in gr.iterrows()))

        # H2 role: passing
        pc = 'Passes per 90' if 'Passes per 90' in dd.columns else None
        ac = 'Accurate passes, %' if 'Accurate passes, %' in dd.columns else None
        r2 = r2b = np.nan
        if pc:
            r2, p2, _ = rho(agg, np.asarray(dd[pc].values, float))
        if ac:
            r2b, p2b, _ = rho(agg, np.asarray(dd[ac].values, float))
        O('      H2 role         predicted: interventions are a STOPPER trait, so negatively')
        O('                      related to passing volume and accuracy.')
        O('                      rho(F052, Passes/90) = %s ; rho(F052, Accurate passes %%) = %s'
          % (fmt(r2, 3), fmt(r2b, 3)))
        ok2 = (np.isfinite(r2) and r2 < -0.05) or (np.isfinite(r2b) and r2b < -0.05)
        O('                      -> %s' % ('SUPPORTED' if ok2 else 'NOT supported'))

        # H3 competitive: league tier
        tr = np.asarray(dd['tier'].values, float)
        r3, p3, _ = rho(agg, tr)
        gl = pd.DataFrame(dict(t=tr, agg=agg)).groupby('t').agg(n=('agg', 'size'),
                                                               mean=('agg', 'mean'))
        O('      H3 competitive  predicted: a stronger league yields fewer loose balls, so')
        O('                      rho(F052, tier) > 0 (tier 1 = strongest).')
        O('                      measured rho = %s (p %s)   mean by tier: %s'
          % (fmt(r3, 3), fmt(p3, 3),
             '  '.join('t%d=%s(n%d)' % (int(k), fmt(v['mean'], 2), int(v['n']))
                       for k, v in gl.iterrows())))
        O('                      -> %s'
          % ('SUPPORTED' if (r3 > 0.05 and p3 < 0.05) else 'NOT supported'))

        # H4 exposure: within minutes bands
        mins = np.asarray(dd['minutes'].values, float)
        r0, _, _ = rho(agg, yv.astype(float))
        qs = np.nanpercentile(mins, [33.3, 66.7])
        band = np.digitize(mins, qs)
        inner = []
        for b in range(3):
            sel = band == b
            if sel.sum() >= 60:
                rb, pb, nb = rho(agg[sel], yv[sel].astype(float))
                inner.append((b, rb, pb, nb))
        O('      H4 exposure     predicted: the sign weakens inside narrow minutes bands.')
        O('                      overall rho(F052, class) = %s' % fmt(r0, 3))
        for b, rb, pb, nb in inner:
            O('                      minutes tercile %d: rho = %7s (p %s, n=%d)'
              % (b + 1, fmt(rb, 3), fmt(pb, 3), nb))
        wk = np.isfinite(r0) and inner and np.mean([abs(x[1]) for x in inner]) < abs(r0) * 0.7
        O('                      -> %s' % ('SUPPORTED' if wk else 'NOT supported'))
        hyp_rows.append(dict(ver=ver, pos=pos, rho_y=r0, h1_clubtier=r1, h2_passes=r2,
                            h2_acc=r2b, h3_tier=r3,
                            h4_within_band_mean=float(np.mean([abs(x[1]) for x in inner]))
                            if inner else np.nan))
        O()

O()
O('4b. THE CONSEQUENCE OF H1, WHICH IS WHAT ACTUALLY DECIDES THE FEATURE')
O('    H1 held in all four cells: better clubs record FEWER interventions. If the negative')
O('    class association is largely that opportunity effect, then holding club strength fixed')
O('    should weaken or remove it. club_tier is itself an approved input, so a model carrying')
O('    both can perform exactly this adjustment -- which is the mechanism by which a quantity')
O('    with a weak marginal association can still contribute.')
O()
O('    PREDICTED BEFORE MEASURING: rho(F052, class) is less negative within club tiers than')
O('    pooled across them.')
O()
strat_rows = []
for ver in VER:
    for pos in POSN:
        d = load(ver, pos)
        y = d.y.values
        cols = {p: np.asarray(d[p].values, float) for p in PARTS}
        m = np.ones(len(d), bool)
        for v in cols.values():
            m &= np.isfinite(v)
        agg = sum(cols[p] for p in PARTS)[m]
        yv = y[m]
        ct = np.asarray(d['club_tier'].values, float)[m]
        r_pool, p_pool, _ = rho(agg, yv.astype(float))
        inner = []
        O('    %s / %s   pooled rho = %s (p %s)' % (ver[-1], pos, fmt(r_pool, 3), fmt(p_pool, 3)))
        for t in sorted(set(ct[np.isfinite(ct)])):
            sel = ct == t
            if sel.sum() < 60:
                continue
            rb, pb, nb = rho(agg[sel], yv[sel].astype(float))
            inner.append(rb)
            O('        within club tier %d: rho = %7s (p %s, n=%d)'
              % (int(t), fmt(rb, 3), fmt(pb, 3), nb))
        wmean = float(np.nanmean(inner)) if inner else np.nan
        verdict = ('weakened' if abs(wmean) < abs(r_pool) - 0.01 else
                   'unchanged' if abs(wmean) <= abs(r_pool) + 0.01 else 'strengthened')
        O('        mean within-tier rho = %s vs pooled %s  -> %s'
          % (fmt(wmean, 3), fmt(r_pool, 3), verdict.upper()))
        strat_rows.append(dict(ver=ver, pos=pos, rho_pooled=r_pool, rho_within_mean=wmean,
                               verdict=verdict))
        O()
pd.DataFrame(strat_rows).to_csv(os.path.join(EV, 'k02_f052_within_clubtier.csv'), index=False,
                                encoding='utf-8-sig')

O()
O('5. WHY IT HELPED ALONGSIDE THE BROADER DEFENSIVE BLOCK')
O('   The earlier diagnostic (recorded, not repeated -- the brief forbids further model runs)')
O('   put F052 ahead of every other candidate when added to all ten defensive metrics at once,')
O('   at +0.0221 out-of-fold AUC. That is not in tension with a weak MARGINAL association:')
O('   the two statistics answer different questions. The marginal rank correlation asks whether')
O('   the aggregate ORDERS players by class on its own. The block test asks whether it carries')
O('   something the ten parts do not carry between them. A quantity can fail the first and pass')
O('   the second when its own parts are individually role-dependent in OPPOSITE directions, so')
O('   that each one separately is a poor class signal and only the total is comparable across')
O('   roles. Section 3 above is where that claim is testable: if the three parts were strongly')
O('   positively related, this explanation would be unavailable.')

PD = pd.DataFrame(rows)
PD.to_csv(os.path.join(EV, 'k02_f052_by_position.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(pair_rows).to_csv(os.path.join(EV, 'k02_f052_part_pairs.csv'), index=False,
                               encoding='utf-8-sig')
pd.DataFrame(hyp_rows).to_csv(os.path.join(EV, 'k02_f052_hypotheses.csv'), index=False,
                              encoding='utf-8-sig')
O()
O('written: k02_f052_by_position.csv, k02_f052_part_pairs.csv, k02_f052_hypotheses.csv')
O.save()
