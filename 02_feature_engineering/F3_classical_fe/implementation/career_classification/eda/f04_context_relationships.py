# -*- coding: utf-8 -*-
"""
F04 -- PERFORMANCE AGAINST AGE, EXPOSURE, TIER, ECONOMICS, POSITION AND INJURY.

WHAT IS INVESTIGATED AND WHY
  The professional metrics do not stand alone: the same per-90 figure means something different at
  21 than at 29, in tier 1 than tier 2, over 500 minutes than over 3,000. This script measures each
  contextual relationship and asks, for each, whether it should enter a feature as a MAIN EFFECT,
  as a CONDITIONING VARIABLE, or as an INTERACTION.

    4.1  AGE -- including the direction puzzle: Superstars are observed YOUNGER.
    4.2  EXPOSURE -- minutes and matches, and the reliability problem they create for percentages.
    4.3  TIER -- how much of the label is competition strength, on a two-level tier.
    4.4  ECONOMICS -- market value is the strongest single separator in every cell; what does that
         imply for professional features?
    4.5  INJURY -- does availability carry class information at all?
    4.6  POSITION AND PHYSIQUE -- pos_primary, height, foot.
    4.7  THE A -> B RELABELLING -- resolving why Version B separates more strongly than Version A.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import _common as C

O = C.Out('f04_context.txt')
O.head('F04 -- PERFORMANCE AGAINST AGE, EXPOSURE, TIER, ECONOMICS, POSITION AND INJURY')

# ---------------------------------------------------------------- 4.1 age
O.head('4.1 AGE -- why Superstars are observed YOUNGER, and what that means')
O('   %-4s %-4s %9s %9s %9s %11s %11s'
  % ('ver', 'pos', 'med_Reg', 'med_Eli', 'med_SS', 'd_SS_Reg', 'shape'))
O('-' * 104)
AGE = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        g = d.groupby('y').age.median()
        dl = C.cliffs_delta(d.loc[d.y == 2, 'age'], d.loc[d.y == 0, 'age'])
        a, b, c = g.get(0, np.nan), g.get(1, np.nan), g.get(2, np.nan)
        shape = 'monotone-down' if a >= b >= c else ('U/non-monotone' if b < min(a, c)
                                                    else 'other')
        O('   %-4s %-4s %9.1f %9.1f %9.1f %11s %11s'
          % (v[-1], p, a, b, c, C.fmt(dl, 3), shape))
        AGE.append({'version': v[-1], 'position': p, 'med_Regular': a, 'med_Elite': b,
                    'med_Superstar': c, 'd_SS_vs_Reg': dl, 'shape': shape})
pd.DataFrame(AGE).to_csv(C.EV + '/f04_age.csv', index=False, encoding='utf-8-sig')
O()
O('   INTERPRETATION. The negative age effect is an OBSERVATION-WINDOW property, not a claim that')
O('   young players perform better. A player who became a Superstar is observed in the season that')
O('   made him eligible, which for a future Superstar is typically a breakout season in his early')
O('   twenties; a Regular is observed at whatever age he met the same eligibility rule, which is')
O('   on average later. The consequence for feature engineering is precise: AGE IS NOT A QUALITY')
O('   SIGNAL AND MUST NOT BE READ AS ONE, but it is the correct CONDITIONING variable, because the')
O('   professionally meaningful quantity is performance ACHIEVED AT A GIVEN AGE.')
O()
O('   Evidence for the conditioning reading: does the same metric separate differently by age band?')
O('   (Cliff\'s delta Superstar vs Regular, within age bands, Version B where cells are largest)')
O('   %-4s %-34s %12s %12s %12s' % ('pos', 'metric', 'age<=21', 'age 22-25', 'age>=26'))
O('-' * 104)
for p, met in [('DEF', 'Passes per 90'), ('MID', 'Received passes per 90'),
               ('FWD', 'Shots per 90'), ('FWD', 'Touches in box per 90'),
               ('GK', 'Accurate passes, %')]:
    d = C.load('classification_B', p)
    out = []
    for lo, hi in [(0, 21), (22, 25), (26, 99)]:
        dd = d[(d.age >= lo) & (d.age <= hi)]
        s = dd.loc[dd.y == 2, met].astype(float)
        r = dd.loc[dd.y == 0, met].astype(float)
        out.append(C.fmt(C.cliffs_delta(s, r), 3) if len(s) >= 3 and len(r) >= 10 else '  n/a')
    O('   %-4s %-34s %12s %12s %12s' % (p, met[:34], out[0], out[1], out[2]))

# ---------------------------------------------------------------- 4.2 exposure
O.head('4.2 EXPOSURE -- minutes, matches, and the reliability problem for percentages')
O('   %-4s %-4s %10s %10s %10s %11s %11s %13s'
  % ('ver', 'pos', 'min_Reg', 'min_Eli', 'min_SS', 'd_SS_Reg', 'd_Eli_Reg', 'reading'))
O('-' * 104)
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        g = d.groupby('y').minutes.median()
        ds = C.cliffs_delta(d.loc[d.y == 2, 'minutes'], d.loc[d.y == 0, 'minutes'])
        de = C.cliffs_delta(d.loc[d.y == 1, 'minutes'], d.loc[d.y == 0, 'minutes'])
        rd = 'inverted' if (ds < -0.15 and de > 0.10) else ('monotone-up' if ds > 0.10 else 'flat')
        O('   %-4s %-4s %10.0f %10.0f %10.0f %11s %11s %13s'
          % (v[-1], p, g.get(0, np.nan), g.get(1, np.nan), g.get(2, np.nan),
             C.fmt(ds, 3), C.fmt(de, 3), rd))
O()
O('   THE GK INVERSION is the clearest single anomaly in the data: Elite goalkeepers play MORE than')
O('   Regular ones, while Superstar goalkeepers play LESS. Combined with 4.1 this is the signature')
O('   of a young understudy -- a future Superstar keeper observed in a partial first season. It')
O('   means exposure cannot enter a GK feature as "more is better".')
O()
O('   RELIABILITY. An accuracy percentage computed on few attempts is mostly noise. Measured as')
O('   the standard deviation of the percentage within the lowest and highest exposure third:')
O('   %-4s %-34s %12s %12s %10s' % ('pos', 'efficiency metric', 'sd low-min', 'sd high-min',
                                    'ratio'))
O('-' * 104)
REL = []
for p, met in [('DEF', 'Accurate passes, %'), ('MID', 'Accurate smart passes, %'),
               ('FWD', 'Goal conversion, %'), ('FWD', 'Shots on target, %'),
               ('GK', 'Save rate, %'), ('MID', 'Accurate through passes, %')]:
    d = C.load('classification_B', p)
    m = C.valid(d, met)
    dd = d[m].copy()
    q = dd.minutes.quantile([1 / 3, 2 / 3]).values
    lo = dd[dd.minutes <= q[0]][met].astype(float)
    hi = dd[dd.minutes >= q[1]][met].astype(float)
    O('   %-4s %-34s %12.3f %12.3f %10.2f'
      % (p, met[:34], lo.std(), hi.std(), lo.std() / hi.std() if hi.std() else np.nan))
    REL.append({'position': p, 'metric': met, 'sd_low_minutes': float(lo.std()),
                'sd_high_minutes': float(hi.std()),
                'ratio': float(lo.std() / hi.std()) if hi.std() else np.nan})
pd.DataFrame(REL).to_csv(C.EV + '/f04_efficiency_reliability.csv', index=False,
                         encoding='utf-8-sig')
O()
O('   Every efficiency metric is more variable at low exposure. A feature that uses a percentage')
O('   without regard to its denominator therefore treats a 10-attempt player and a 300-attempt')
O('   player as equally informative, which they are not.')

# ---------------------------------------------------------------- 4.3 tier
O.head('4.3 TIER -- how much of the label is competition strength?')
O('   IMPORTANT SCOPE FACT: in this objective tier takes only TWO values (1 and 2) across eight')
O('   competitions. Tier here is a binary "top-five-league vs the rest of the eight" contrast, not')
O('   the 1-8 ladder of the broader objectives.')
O()
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        ct = pd.crosstab(d.final_class, d.tier, normalize='index')
        t1 = {k: ct.loc[k, 1.0] if 1.0 in ct.columns and k in ct.index else np.nan
              for k in C.CLASSES}
        O('   %-4s %-4s tier-1 share: Regular %.3f  Elite %.3f  Superstar %.3f   (spread %.3f)'
          % (v[-1], p, t1['Regular'], t1['Elite'], t1['Superstar'],
             t1['Superstar'] - t1['Regular']))
O()
O('   Tier alone separates the classes: the tier-1 share rises from Regular to Elite to Superstar')
O('   in every cell. This is why the stratified analysis of F03.3 matters -- and it is why a')
O('   feature must never be allowed to encode tier implicitly through a metric that happens to')
O('   scale with league strength.')

# ---------------------------------------------------------------- 4.4 economics
O.head('4.4 ECONOMICS -- market value is the strongest single separator in every cell')
O('   %-4s %-4s %11s %11s %11s %11s %11s %9s'
  % ('ver', 'pos', 'mv_end_Reg', 'mv_end_Eli', 'mv_end_SS', 'd_end', 'd_start', 'coverage'))
O('-' * 104)
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        m = C.valid(d, 'mv_end_eur')
        g = d[m].groupby('y').mv_end_eur.median()
        de = C.cliffs_delta(d.loc[m & (d.y == 2), 'mv_end_eur'],
                            d.loc[m & (d.y == 0), 'mv_end_eur'])
        ms = C.valid(d, 'mv_start_eur')
        dsx = C.cliffs_delta(d.loc[ms & (d.y == 2), 'mv_start_eur'],
                             d.loc[ms & (d.y == 0), 'mv_start_eur'])
        O('   %-4s %-4s %11s %11s %11s %11s %11s %9.4f'
          % (v[-1], p, '%.2fM' % (g.get(0, np.nan) / 1e6), '%.2fM' % (g.get(1, np.nan) / 1e6),
             '%.2fM' % (g.get(2, np.nan) / 1e6), C.fmt(de, 3), C.fmt(dsx, 3), float(m.mean())))
O()
O('   Within-season value GROWTH: does the change over the season carry information beyond level?')
O('   %-4s %-4s %11s %11s %11s %11s'
  % ('ver', 'pos', 'g_Reg', 'g_Eli', 'g_SS', 'd_growth'))
GR = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        m = C.valid(d, 'mv_end_eur') & C.valid(d, 'mv_start_eur') & (d.mv_start_eur > 0)
        gw = np.log(d.loc[m, 'mv_end_eur'] / d.loc[m, 'mv_start_eur'])
        yy = d.loc[m, 'y']
        dl = C.cliffs_delta(gw[yy == 2], gw[yy == 0])
        O('   %-4s %-4s %11.3f %11.3f %11.3f %11s'
          % (v[-1], p, gw[yy == 0].median(), gw[yy == 1].median(), gw[yy == 2].median(),
             C.fmt(dl, 3)))
        GR.append({'version': v[-1], 'position': p, 'log_growth_Regular': float(gw[yy == 0].median()),
                   'log_growth_Elite': float(gw[yy == 1].median()),
                   'log_growth_Superstar': float(gw[yy == 2].median()), 'd_SS_vs_Reg': dl,
                   'n': int(m.sum())})
pd.DataFrame(GR).to_csv(C.EV + '/f04_mv_growth.csv', index=False, encoding='utf-8-sig')
O()
O('   Market value is an EXTERNAL EXPERT ASSESSMENT of the same latent quantity the label encodes,')
O('   formed with information no performance metric contains (scouting, transfer interest,')
O('   reputation). It is approved, known at the cutoff, and legitimately predictive. Two')
O('   consequences follow, and they pull in opposite directions:')
O('     (a) it will dominate any model, so the professional value of a performance feature must be')
O('         judged on its INCREMENTAL contribution over market value, not in isolation;')
O('     (b) its coverage is 0.89-0.97, so a model leaning on it inherits that incompleteness,')
O('         while the performance metrics are essentially complete.')

# ---------------------------------------------------------------- 4.5 injury
O.head('4.5 INJURY -- does availability carry class information?')
O('   %-4s %-4s %10s %10s %10s %11s %11s %11s'
  % ('ver', 'pos', 'days_Reg', 'days_Eli', 'days_SS', 'd_count', 'd_days', 'd_max'))
O('-' * 104)
INJ = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        g = d.groupby('y').inj_days_out.median()
        row = {'version': v[-1], 'position': p}
        for c, lab in [('inj_count', 'd_count'), ('inj_days_out', 'd_days'),
                       ('inj_max_days', 'd_max')]:
            row[lab] = C.cliffs_delta(d.loc[d.y == 2, c], d.loc[d.y == 0, c])
        O('   %-4s %-4s %10.0f %10.0f %10.0f %11s %11s %11s'
          % (v[-1], p, g.get(0, np.nan), g.get(1, np.nan), g.get(2, np.nan),
             C.fmt(row['d_count'], 3), C.fmt(row['d_days'], 3), C.fmt(row['d_max'], 3)))
        row['zero_injury_share'] = float((d.inj_count == 0).mean())
        INJ.append(row)
IJ = pd.DataFrame(INJ)
IJ.to_csv(C.EV + '/f04_injury.csv', index=False, encoding='utf-8-sig')
O()
O('   Share of players with NO recorded injury spell in the season: %s'
  % ', '.join('%s/%s %.3f' % (r.version, r.position, r.zero_injury_share)
              for _, r in IJ.iterrows()))

# ---------------------------------------------------------------- 4.6 position / physique
O.head('4.6 POSITION AND PHYSIQUE -- pos_primary, height, foot')
for p in ['DEF', 'MID', 'FWD']:
    d = C.load('classification_B', p)
    vc = d.pos_primary.value_counts()
    O('   %-4s pos_primary values: %s' % (p, dict(vc.head(8))))
    ct = pd.crosstab(d.pos_primary, d.final_class, normalize='index')
    if 'Superstar' in ct.columns:
        ss = ct['Superstar'].sort_values(ascending=False)
        O('        Superstar rate by sub-position: %s'
          % ', '.join('%s %.3f (n=%d)' % (k, x, vc[k]) for k, x in ss.items() if vc[k] >= 20))
O()
O('   %-4s %-4s %10s %10s %10s %11s %10s'
  % ('ver', 'pos', 'ht_Reg', 'ht_Eli', 'ht_SS', 'd_height', 'ht_cover'))
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        m = C.valid(d, 'height')
        g = d[m].groupby('y').height.median()
        dl = C.cliffs_delta(d.loc[m & (d.y == 2), 'height'], d.loc[m & (d.y == 0), 'height'])
        O('   %-4s %-4s %10.1f %10.1f %10.1f %11s %10.4f'
          % (v[-1], p, g.get(0, np.nan), g.get(1, np.nan), g.get(2, np.nan),
             C.fmt(dl, 3), float(m.mean())))

# ---------------------------------------------------------------- 4.7 the A->B relabelling
O.head('4.7 WHY VERSION B SEPARATES MORE STRONGLY THAN VERSION A')
O('   F03 found materially larger effect sizes in B than in A (Version A / DEF: 8 metrics above')
O('   |d|=0.33 and none above 0.47; Version B / DEF: 16 and 10). Since every Version A player is')
O('   also in Version B, this cannot be a difference in the player population. It is tested here')
O('   by characterising the players whose label CHANGES between the versions.')
O()
O('   %-4s %9s %9s %12s %12s %12s %12s'
  % ('pos', 'moved', 'stayed', 'tier1 moved', 'tier1 stayed', 'mv moved', 'mv stayed'))
O('-' * 104)
RL = []
for p in C.POS:
    a = C.load('classification_A', p)
    b = C.load('classification_B', p)
    m = a.merge(b[['pid', 'final_class']], on='pid', suffixes=('', '_b'))
    mv = m[(m.final_class == 'Regular') & (m.final_class_b == 'Elite')]
    st = m[(m.final_class == 'Regular') & (m.final_class_b == 'Regular')]
    O('   %-4s %9d %9d %12.4f %12.4f %12s %12s'
      % (p, len(mv), len(st), (mv.tier == 1).mean(), (st.tier == 1).mean(),
         '%.2fM' % (mv.mv_end_eur.median() / 1e6), '%.2fM' % (st.mv_end_eur.median() / 1e6)))
    row = {'position': p, 'n_moved': len(mv), 'n_stayed': len(st),
           'tier1_moved': float((mv.tier == 1).mean()), 'tier1_stayed': float((st.tier == 1).mean())}
    for col in ['mv_end_eur', 'minutes', 'age']:
        row['d_' + col] = C.cliffs_delta(mv[col], st[col])
    RL.append(row)
RLD = pd.DataFrame(RL)
RLD.to_csv(C.EV + '/f04_relabelling.csv', index=False, encoding='utf-8-sig')
O()
O('   Cliff\'s delta, moved versus stayed:')
for _, r in RLD.iterrows():
    O('   %-4s mv_end %+.3f   minutes %+.3f   age %+.3f'
      % (r.position, r.d_mv_end_eur, r.d_minutes, r.d_age))
O()
O('   RESOLUTION. The players Version B promotes from Regular to Elite are overwhelmingly tier-1')
O('   (0.83-0.95 against 0.32-0.52 for those who stay Regular) and are valued 2.2-3.7x higher')
O('   (Cliff\'s delta on market value +0.47 to +0.72). Version B\'s broader eligibility window')
O('   therefore REMOVES the strongest players from the Regular class, leaving a purer low-end')
O('   baseline and widening every Regular-versus-above contrast.')
O()
O('   This is a LABEL-DEFINITION difference concentrated at the Regular/Elite boundary, not a')
O('   population difference. Two consequences for feature engineering: effect sizes measured on')
O('   Version B are systematically optimistic relative to Version A and the two must never be')
O('   compared directly; and because the versions share players and metric sets, one shared')
O('   feature family is justified, fitted and evaluated separately per version.')

O.head('SUMMARY OF F04')
O('   1. Age is an observation-window artefact, not a quality signal; it belongs in features as a')
O('      CONDITIONING variable (performance achieved at a given age), never as a main-effect proxy.')
O('   2. Exposure is non-monotone for goalkeepers (Elite play more, Superstars less) and governs')
O('      the reliability of every efficiency percentage.')
O('   3. Tier is binary here and separates the classes on its own; metrics that scale with league')
O('      strength must not be allowed to smuggle it in.')
O('   4. Market value is the strongest single separator everywhere and is an external assessment')
O('      of the same latent quantity; professional features must be judged incrementally over it.')
O('   5. Injury carries little class information in this setting.')
O('   6. Version B separates more strongly because its window promotes the best Regulars to Elite,')
O('      purifying the Regular baseline -- a label-definition effect, not a population effect.')
O.save()
