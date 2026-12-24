# -*- coding: utf-8 -*-
"""
h07 -- revision pass: which source metrics earn historical treatment, the missing economic
constructions, and the corrected competitive-level block.

Three jobs.

  1. METRIC SCREEN.  h02-h04 applied the historical mean only to each position's own TARGET
     metrics.  The revision asks which other professional metrics deserve historical treatment,
     so the mean is measured here for EVERY approved candidate metric against the full target
     vector, with the partial controlling that metric's own cutoff-season value.

  2. THE ECONOMIC CONSTRUCTIONS NOT YET MEASURED.  The career-classification block A carries
     `A2_mv_log_change_recent` (the valuation against the previous season) and
     `A8_years_since_max_fee`, neither of which was in the first proposal.  Both are measured here
     so the revised block A can follow the established definitions rather than a subset of them.

  3. THE CORRECTED COMPETITIVE-LEVEL BLOCK.  The first proposal documented HC1 as
     `min( tier_cut - min(tier over window), 0 )`.  Since a SMALLER tier number is a stronger
     division, `min(tier over window)` is the player's BEST level, `tier_cut - best >= 0` always,
     and the clamp therefore returns zero on every row.  The formula as published is degenerate.
     What the measurement actually computed was the generic `vs_peak` operator, which uses
     `nanmax` -- that is `tier_cut - WEAKEST level`, a different and non-degenerate quantity whose
     professional reading is not the one the document gave.  Both are replaced here by the three
     league-development constructions the market-value objective approved, defined on steps
     between consecutive observed seasons.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

import _dp as D

MAXD = 5
L = D.Log('h07')
L('h07 -- metric screen, missing economic constructions, corrected competitive-level block')
L('=' * 120)
L('')


def slots(name):
    return ['%s_s%d' % (name, i) for i in range(1, MAXD + 1)]


def load_multi(pos, extra):
    path = os.path.join(D.ENR, 'data', 'destination_performance', '%s_multi.parquet' % pos)
    have = set(pq.ParquetFile(path).schema.names)
    want = ['split', 'depth', 'age_s1'] + list(D.targets(pos, 'multi'))
    for nm in extra:
        want += [c for c in slots(nm) if c in have]
    want = [c for c in dict.fromkeys(want) if c in have]
    d = pq.read_table(path, columns=want).to_pandas()
    return d[d['split'] == 'development'].reset_index(drop=True), have


def matrix(d, name):
    out = np.full((len(d), MAXD), np.nan)
    for i, c in enumerate(slots(name)):
        if c in d.columns:
            out[:, i] = D.num(d[c])
    return out


def rmean(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        return np.where(n > 0, np.nanmean(np.where(np.isfinite(A), A, np.nan), axis=1), np.nan)


def profile(v, d, pos, ctl):
    """Signed direct and partial Spearman against the whole target vector, plus the summary."""
    out = []
    for t in D.targets(pos, 'multi'):
        y = D.num(d[t])
        r, n = D.spearman(v, y)
        pr, pn = (D.partial_rho(v, y, [ctl]) if ctl is not None else (np.nan, n))
        out.append((t[2:], r, pr))
    pos_ = sorted([(p, t) for t, r, p in out if np.isfinite(p) and p > 0], reverse=True)
    seen, top = set(), []
    for p, t in pos_:
        if t not in seen:
            top.append((t, p))
            seen.add(t)
        if len(top) == 2:
            break
    allp = [p for _, _, p in out if np.isfinite(p)]
    return out, dict(
        peak2=float(np.mean([p for _, p in top])) if top else np.nan,
        median=float(np.median(np.abs(allp))) if allp else np.nan,
        n_pos=len(pos_), n_t=len(out),
        t1=top[0][0] if top else '', v1=top[0][1] if top else np.nan,
        t2=top[1][0] if len(top) > 1 else '', v2=top[1][1] if len(top) > 1 else np.nan,
        coverage=float(np.isfinite(v).mean()))


#  ---------------------------------------------------------------- 1. metric screen
screen = []
for pos in D.POS:
    mets = [m for m in D.metrics(pos)]
    d, have = load_multi(pos, mets)
    tset = {t[2:] for t in D.targets(pos, 'multi')}
    usable = [m for m in mets if ('%s_s1' % m) in d.columns]
    L('%-4s %6d rows, %3d approved metrics, %3d carry history slots, %d of them are targets'
      % (pos, len(d), len(mets), len(usable), len(tset & set(usable))))
    for m in usable:
        V = matrix(d, m)
        if not np.isfinite(V).any():
            continue
        _, s = profile(rmean(V), d, pos, D.num(d['%s_s1' % m]))
        s.update(pos=pos, metric=m, is_target=(m in tset))
        screen.append(s)
    del d
L('')

SC = pd.DataFrame(screen)
SC['balanced'] = (SC.peak2 + SC['median']) / 2.0
SC.to_csv(D.out('h07_metric_screen.csv'), index=False, encoding='utf-8')

L('1. METRIC SCREEN -- historical mean, by whether the metric is a target of that position')
L('')
L('   %-5s %-10s %6s %9s %9s %9s' % ('pos', 'group', 'n', 'peak2', 'median', 'balanced'))
for pos in D.POS:
    for flag, nm in [(True, 'target'), (False, 'non-target')]:
        s = SC[(SC['pos'] == pos) & (SC.is_target == flag)]
        if not len(s):
            continue
        L('   %-5s %-10s %6d %9.4f %9.4f %9.4f'
          % (pos, nm, len(s), s.peak2.median(), s['median'].median(), s.balanced.median()))
L('')
L('2. THE STRONGEST NON-TARGET METRICS -- candidates for historical treatment')
L('')
L('   %-5s %-34s %9s %9s %9s %7s' % ('pos', 'metric', 'peak2', 'median', 'balanced', 'n_pos'))
for pos in D.POS:
    s = SC[(SC['pos'] == pos) & (~SC.is_target)].nlargest(10, 'balanced')
    for _, r in s.iterrows():
        L('   %-5s %-34s %9.4f %9.4f %9.4f %4d/%-2d'
          % (pos, r.metric[:34], r.peak2, r['median'], r.balanced, r.n_pos, r.n_t))
    L('')

L('3. HOW THE MARKET-VALUE OUTFIELD VOCABULARY SCORES HERE')
L('')
MVV = ['xG per 90', 'xA per 90', 'Goals per 90', 'Assists per 90', 'Progressive passes per 90',
       'Progressive runs per 90', 'Accurate passes, %', 'Duels won, %', 'Aerial duels won, %',
       'Key passes per 90', 'Touches in box per 90']
L('   %-32s %9s %9s %9s %9s  %s'
  % ('metric', 'DEF', 'MID', 'FWD', 'median', 'target of'))
for m in MVV:
    vals, tg = [], []
    for pos in D.OUTFIELD:
        r = SC[(SC['pos'] == pos) & (SC.metric == m)]
        vals.append(float(r.iloc[0].balanced) if len(r) else np.nan)
        if len(r) and bool(r.iloc[0].is_target):
            tg.append(pos)
    L('   %-32s %9s %9s %9s %9.4f  %s'
      % (m[:32], *(('%.4f' % v) if np.isfinite(v) else '-' for v in vals),
         np.nanmedian(vals), ','.join(tg) if tg else 'none'))
L('')
L('   GK vocabulary:')
for m in ['Prevented goals per 90', 'Save rate, %']:
    r = SC[(SC['pos'] == 'GK') & (SC.metric == m)]
    L('   %-32s %s' % (m, ('balanced %.4f (peak2 %.4f, median %.4f), target: %s'
                           % (r.iloc[0].balanced, r.iloc[0].peak2, r.iloc[0]['median'],
                              r.iloc[0].is_target)) if len(r) else 'NOT AVAILABLE'))
L('')

#  ------------------------------------------- 2+3. economic and competitive-level constructions
rows = []
for pos in D.POS:
    d, have = load_multi(pos, ['mv_end_eur', 'tier', 'tm_prior_max_fee_eur',
                               'tm_prior_max_fee_date'])
    MV = np.log1p(np.where(matrix(d, 'mv_end_eur') > 0, matrix(d, 'mv_end_eur'), np.nan))
    mvc = MV[:, 0]
    age = D.num(d['age_s1'])

    #  --- the two economic constructions the first proposal missed ---------------------------
    feats = {'HA2 valuation vs the previous season': (mvc - MV[:, 1], [age, mvc]),
             'HA8 seasons since the largest prior fee': (None, [age, mvc])}
    fd = matrix(d, 'tm_prior_max_fee_date')
    if np.isfinite(fd).any():
        #  the date column is a year-like value at the cutoff slot
        feats['HA8 seasons since the largest prior fee'] = (
            D.num(d['slot_s1']) - fd[:, 0] if 'slot_s1' in d.columns else None, [age, mvc])

    #  --- the corrected competitive-level block, following market value ------------------------
    TV = matrix(d, 'tier')
    tc = TV[:, 0]
    #  steps between CONSECUTIVE observed seasons, chronologically.  A smaller tier number is a
    #  stronger division, so a step from s_{j+1} to s_j is UPWARD when tier decreases.
    up = np.zeros(len(TV))
    dn = np.zeros(len(TV))
    last_dir = np.full(len(TV), np.nan)
    best = np.full(len(TV), np.nan)
    for i in range(len(TV)):
        obs = TV[i][np.isfinite(TV[i])]
        if obs.size:
            best[i] = np.min(obs)              # strongest division in the window
        if obs.size < 2:
            continue
        chron = obs[::-1]                      # oldest -> newest
        steps = np.diff(chron)                 # negative = moved to a stronger division
        up[i] = float((steps < 0).sum())
        dn[i] = float((steps > 0).sum())
        last_dir[i] = float(np.sign(-steps[-1]))   # +1 = the most recent step was UP
    feats['HC1 at the best level of the window'] = (
        (tc <= best).astype(float), [tc])
    feats['HC2 direction of the most recent level step'] = (last_dir, [tc])
    feats['HC3 net level progression across the window'] = (up - dn, [tc])
    #  and, for the record, the two degenerate / mis-documented forms
    feats['(published HC1, as written)'] = (np.minimum(tc - best, 0.0), [tc])
    feats['(what h01 actually measured as tier vs_peak)'] = (
        np.minimum(tc - np.where(np.isfinite(TV).any(axis=1),
                                 np.nanmax(np.where(np.isfinite(TV), TV, -np.inf), axis=1),
                                 np.nan), 0.0), [tc])

    for nm, (v, ctl) in feats.items():
        if v is None:
            continue
        per, s = profile(v, d, pos, None)
        #  recompute the partial with the block's own control set
        prs = []
        for t in D.targets(pos, 'multi'):
            y = D.num(d[t])
            pr, _ = D.partial_rho(v, y, [c for c in ctl if c is not None])
            prs.append((t[2:], pr))
        pp = sorted([(p, t) for t, p in prs if np.isfinite(p) and p > 0], reverse=True)
        seen, top = set(), []
        for p, t in pp:
            if t not in seen:
                top.append((t, p))
                seen.add(t)
            if len(top) == 2:
                break
        allp = [p for _, p in prs if np.isfinite(p)]
        for (t, r, _), (_, pr) in zip(per, prs):
            rows.append(dict(pos=pos, feature=nm, target=t, rho=r, partial_rho=pr))
        s.update(pos=pos, feature=nm,
                 peak2=float(np.mean([p for _, p in top])) if top else np.nan,
                 median=float(np.median(np.abs(allp))) if allp else np.nan,
                 n_pos=len(pp),
                 t1=top[0][0] if top else '', v1=top[0][1] if top else np.nan,
                 t2=top[1][0] if len(top) > 1 else '', v2=top[1][1] if len(top) > 1 else np.nan,
                 n_unique=int(len(np.unique(v[np.isfinite(v)]))))
        screen.append(None)
        rows[-1]['_'] = None
        if not hasattr(profile, 'acc'):
            profile.acc = []
        profile.acc.append(s)
    del d

AC = pd.DataFrame(profile.acc)
AC['balanced'] = (AC.peak2 + AC['median']) / 2.0
AC.to_csv(D.out('h07_blocks.csv'), index=False, encoding='utf-8')
pd.DataFrame(rows).drop(columns=['_']).to_csv(D.out('h07_block_targets.csv'), index=False,
                                              encoding='utf-8')

L('4. THE CORRECTED COMPETITIVE-LEVEL BLOCK AND THE MISSING ECONOMIC CONSTRUCTIONS')
L('')
L('   %-46s %-5s %9s %9s %9s %8s %7s'
  % ('construction', 'pos', 'peak2', 'median', 'balanced', 'cover', 'values'))
for nm in AC.feature.unique():
    for pos in D.POS:
        r = AC[(AC.feature == nm) & (AC['pos'] == pos)]
        if not len(r):
            continue
        r = r.iloc[0]
        L('   %-46s %-5s %9.4f %9.4f %9.4f %8.4f %7d'
          % (nm[:46], pos, r.peak2, r['median'], r.balanced, r.coverage, r.n_unique))
    L('')

L('   THE DEGENERACY CHECK: distinct values taken by the published HC1 formula')
for pos in D.POS:
    r = AC[(AC.feature == '(published HC1, as written)') & (AC['pos'] == pos)].iloc[0]
    L('      %-5s %d distinct value(s)%s' % (pos, r.n_unique,
                                             '  <-- CONSTANT, the formula is degenerate'
                                             if r.n_unique <= 1 else ''))
L('')

L('=' * 120)
L('h07 complete.')
L.save()
print('')
print('wrote out/h07_metric_screen.csv, out/h07_blocks.csv, out/h07_block_targets.csv, _h07.log')
