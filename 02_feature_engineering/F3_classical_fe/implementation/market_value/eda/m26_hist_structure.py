# -*- coding: utf-8 -*-
"""
m26 -- the multi-season window, established before any historical construction is defined.

Nothing in the historical round may read a slot until this script has run, because the career-
classification study has already paid for the alternative: it published a specification asserting
two opposing slot conventions, withdrew it, and had to invert the sign of every directional
result in it.  This script does not assume the convention; it derives it.

  1.  THE SLOT CONVENTION, from matched records.  Every multi-season row carries, per slot, the
      calendar season that slot holds (`slot_s{k}`).  The single-season frame carries one row per
      player with its own `season`.  Wherever a player's single-season row matches one of his
      multi-season slots, the stored values must agree -- for every column family.  That is a
      direct test on tens of thousands of observations, not an inference from column names.

  2.  WHAT THE WINDOW CONTAINS.  Depths, gap seasons, calendar span, slot occupancy per family,
      and target availability by depth.

  3.  THE PANEL'S OWN CONSISTENCY.  A player's `_s2` market value should be the `_s1` value of his
      own earlier window, where both exist.  The check runs on the multi frame alone.

  4.  WHICH METRICS HAVE DEVELOPMENT TO MEASURE.  The review's instruction is to avoid excessive
      expansion of the professional block.  A metric whose seasons barely differ has no
      development to express, and a historical operator on it returns the cutoff level under a
      different name.  Two quantities decide it here, both measured: season-to-season rank
      stability, and the partial association of the cutoff level with the target.

Development rows only.  No model is fitted, nothing is selected, nothing is built.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
import _hist as H
from _x import partial_rho

LOG = M.Log('_m26.log')
FAIL = []


def check(name, ok, detail=''):
    LOG('  [%s] %s%s' % ('PASS' if ok else 'FAIL', name, ('  -- ' + detail) if detail else ''))
    if not ok:
        FAIL.append(name)
    return ok


# =============================================================================================
#  1.  The slot convention, derived from matched records
# =============================================================================================
LOG.head('1.  THE SLOT CONVENTION -- DERIVED, NOT ASSUMED')
LOG("""
  Claim under test: `_s1` holds the CUTOFF season and `_s{depth}` the oldest, for every column
  family.  Test: for each multi-season row and each occupied slot k, if `slot_s{k}` equals the
  season of that player's single-season row, then every family's `_s{k}` value must equal the
  single-season value.  The alternative convention (`_s1` oldest) is tested at the same time by
  counting how often the REVERSED reading agrees.
""")

FAMS = ['mv_season_end_eur', 'mv_season_start_eur', 'minutes', 'matches', 'tier', 'club_tier',
        'inj_count', 'inj_days_out', 'xG per 90', 'Passes per 90', 'Duels per 90']
conv_rows = []
for pos in M.POS:
    s = M.load(pos, 'single')
    m = M.load(pos, 'multi')
    fams = [f for f in FAMS if H.present(m, f) and f in s.columns]
    key = s.set_index('pid')
    for k in H.SLOTS:
        sc = 'slot_s%d' % k
        if sc not in m.columns:
            continue
        sl = pd.to_numeric(m[sc], errors='coerce')
        mm = m['pid'].isin(key.index) & sl.notna()
        if not mm.any():
            continue
        sel = m.loc[mm]
        ssn = key.loc[sel['pid'], 'season'].to_numpy()
        hit = (pd.to_numeric(sel[sc], errors='coerce').to_numpy() == ssn)
        if hit.sum() < 50:
            continue
        sub = sel.loc[hit]
        for f in fams:
            a = pd.to_numeric(sub['%s_s%d' % (f, k)], errors='coerce').to_numpy(float)
            b = pd.to_numeric(key.loc[sub['pid'], f], errors='coerce').to_numpy(float)
            both = np.isfinite(a) & np.isfinite(b)
            if both.sum() < 50:
                continue
            conv_rows.append(dict(pos=pos, slot=k, family=f, n=int(both.sum()),
                                  agree=float(np.isclose(a[both], b[both], rtol=1e-6,
                                                         atol=1e-6).mean())))
    M.unload(pos)
CONV = pd.DataFrame(conv_rows)
M.out('m26_slot_convention.csv', CONV)
LOG('  %d (position x slot x family) comparisons, %d matched observations'
    % (len(CONV), int(CONV.n.sum())))
LOG('')
LOG(CONV.groupby('family').agg(n=('n', 'sum'), min_agree=('agree', 'min'),
                               mean_agree=('agree', 'mean')).to_string(
    float_format=lambda v: '%.6f' % v))
LOG('')
check('every family agrees on every matched slot at 1.000', bool((CONV.agree >= 0.9999).all()),
      'worst %.6f (%s)' % (CONV.agree.min(), CONV.loc[CONV.agree.idxmin(), 'family']))

#  the convention itself: slot_s1 is the cutoff season of the row
cut_rows = []
for pos in M.POS:
    m = M.load(pos, 'multi')
    s1 = pd.to_numeric(m['slot_s1'], errors='coerce').to_numpy(float)
    ssn = pd.to_numeric(m['season'], errors='coerce').to_numpy(float)
    dep = H.depth(m).astype(int)
    last = np.array([pd.to_numeric(m['slot_s%d' % min(dd, H.MAX_SLOTS)], errors='coerce')
                     .to_numpy(float)[i] for i, dd in enumerate(dep)])
    cut_rows.append(dict(pos=pos, n=len(m),
                         s1_is_cutoff=float(np.nanmean(s1 == ssn)),
                         s1_is_oldest=float(np.nanmean(s1 == last)),
                         sdepth_is_oldest=float(np.nanmean(last <= s1)),
                         strictly_newest_first=float(np.nanmean(last < s1))))
    M.unload(pos, 'multi')
CUT = pd.DataFrame(cut_rows)
M.out('m26_cutoff_slot.csv', CUT)
LOG('')
LOG(CUT.to_string(index=False, float_format=lambda v: '%.6f' % v))
check('slot_s1 is the cutoff season in every row', bool((CUT.s1_is_cutoff >= 0.99999).all()))
check('slot_s{depth} is at or before slot_s1 in every row',
      bool((CUT.sdepth_is_oldest >= 0.99999).all()))

# =============================================================================================
#  2.  What the window contains
# =============================================================================================
LOG.head('2.  THE WINDOW')
win = []
for pos in M.POS:
    m = M.load(pos, 'multi')
    s = M.load(pos, 'single')
    dep = H.depth(m)
    r = dict(pos=pos, rows=len(m), players=int(m.pid.nunique()),
             rows_per_player=float(len(m) / m.pid.nunique()),
             single_rows=len(s),
             median_depth=float(np.nanmedian(dep)),
             mean_depth=float(np.nanmean(dep)),
             share_gap=float((pd.to_numeric(m['n_gap_years'], errors='coerce') > 0).mean()),
             median_span=float(np.nanmedian(pd.to_numeric(m['span_years'], errors='coerce'))))
    M.unload(pos, 'single')
    for dd in (2, 3, 4, 5):
        r['depth_%d' % dd] = float((dep == dd).mean())
    for h in M.HORIZONS:
        r['target_h%d' % h] = float(M.target_mask(m, h).mean())
    win.append(r)
    M.unload(pos, 'multi')
W = pd.DataFrame(win)
M.out('m26_window.csv', W)
LOG(W.to_string(index=False, float_format=lambda v: '%.4f' % v))

#  target availability BY DEPTH -- a deeper window is an older player, who may be priced for fewer
#  future seasons
byd = []
for pos in M.POS:
    m = M.load(pos, 'multi')
    dep = H.depth(m)
    for dd in (2, 3, 4, 5):
        sel = dep == dd
        if sel.sum() < 50:
            continue
        r = dict(pos=pos, depth=dd, rows=int(sel.sum()),
                 median_age=float(np.nanmedian(
                     pd.to_numeric(m.loc[sel, 'age'], errors='coerce'))))
        for h in M.HORIZONS:
            r['target_h%d' % h] = float(M.target_mask(m, h).to_numpy()[sel].mean())
        byd.append(r)
    M.unload(pos, 'multi')
BYD = pd.DataFrame(byd)
M.out('m26_depth_targets.csv', BYD)
LOG('')
LOG('  target availability and age by depth:')
LOG(BYD.to_string(index=False, float_format=lambda v: '%.4f' % v))

#  slot occupancy per family
occ = []
for pos in M.POS:
    m = M.load(pos, 'multi')
    for f in FAMS + ['tm_prior_max_fee_eur', 'tm_prior_paid_transfer_count']:
        if not H.present(m, f):
            continue
        V = H.raw(m, f)
        r = dict(pos=pos, family=f)
        for k in H.SLOTS:
            r['s%d' % k] = float(np.isfinite(V[:, k - 1]).mean())
        r['observed_mean'] = float(np.isfinite(V).sum(axis=1).mean())
        occ.append(r)
    M.unload(pos, 'multi')
OCC = pd.DataFrame(occ)
M.out('m26_slot_occupancy.csv', OCC)
LOG('')
LOG('  slot occupancy (share of rows where the slot carries a usable value):')
LOG(OCC[OCC.pos == 'MID'].to_string(index=False, float_format=lambda v: '%.4f' % v))

# =============================================================================================
#  3.  The panel's own consistency
# =============================================================================================
LOG.head('3.  INTERNAL CONSISTENCY OF THE WINDOW')
LOG("""
  A player's windows overlap: the row cut at season Y and the row cut at Y-1 describe the same
  seasons.  Where both exist, the earlier row's cutoff value must be the later row's `_s2` value.
  Any disagreement would mean the slots are not what they claim to be.
""")
cons = []
for pos in M.POS:
    m = M.load(pos, 'multi')
    cur = m[['pid', 'season', 'mv_season_end_eur_s1', 'minutes_s1', 'tier_s1']].copy()
    cur.columns = ['pid', 'season', 'mv_cut', 'min_cut', 'tier_cut']
    nxt = m[['pid', 'slot_s2', 'mv_season_end_eur_s2', 'minutes_s2', 'tier_s2']].copy()
    nxt.columns = ['pid', 'season', 'mv_s2', 'min_s2', 'tier_s2']
    nxt = nxt.dropna(subset=['season'])
    nxt['season'] = pd.to_numeric(nxt['season'], errors='coerce').astype('Int64')
    cur['season'] = pd.to_numeric(cur['season'], errors='coerce').astype('Int64')
    j = cur.merge(nxt, on=['pid', 'season'], how='inner')
    r = dict(pos=pos, matched=len(j))
    for a, b, nm in (('mv_cut', 'mv_s2', 'market_value'), ('min_cut', 'min_s2', 'minutes'),
                     ('tier_cut', 'tier_s2', 'tier')):
        u = pd.to_numeric(j[a], errors='coerce').to_numpy(float)
        v = pd.to_numeric(j[b], errors='coerce').to_numpy(float)
        ok = np.isfinite(u) & np.isfinite(v)
        r['agree_%s' % nm] = float(np.isclose(u[ok], v[ok], rtol=1e-6, atol=1e-6).mean()) \
            if ok.sum() else np.nan
        r['n_%s' % nm] = int(ok.sum())
    cons.append(r)
    M.unload(pos, 'multi')
CONS = pd.DataFrame(cons)
M.out('m26_overlap_consistency.csv', CONS)
LOG(CONS.to_string(index=False, float_format=lambda v: '%.6f' % v))
check('overlapping windows agree on the shared season',
      bool((CONS[[c for c in CONS.columns if c.startswith('agree_')]] >= 0.9999).all().all()))

# =============================================================================================
#  4.  Which metrics have development to measure
# =============================================================================================
LOG.head('4.  WHICH PROFESSIONAL METRICS HAVE DEVELOPMENT TO MEASURE')
LOG("""
  The instruction is to avoid excessive expansion of the professional block.  Two measured
  quantities decide which metrics earn a historical representation, and they pull in opposite
  directions, which is what makes the pair informative:

    STABILITY -- Spearman rho between the cutoff season and the previous observed season.  A
    metric at 0.9 barely moves, so "his change since last season" is mostly noise and "his best
    season" is mostly his level.  A metric at 0.3 moves so much that a one-season change is
    noise of a different kind.

    RELEVANCE -- the partial association of the CUTOFF LEVEL with the target, holding age and
    the current valuation fixed.  This is the single-season evidence, restated on the
    multi-season population so that the two are comparable.

  Neither is a selection decision.  They are the evidence the historical metric set is chosen
  from, and the choice itself is argued professionally in the proposal.
""")
met = []
for pos in M.POS:
    m = M.load(pos, 'multi')
    age = np.where(M.valid(m, 'age'), pd.to_numeric(m['age'], errors='coerce'), np.nan)
    mv = H.logm(H.raw(m, 'mv_season_end_eur')[:, [0]]).ravel()
    for f in M.metrics(pos, 'single'):
        if not H.present(m, f):
            continue
        V = H.chrono(m, f)
        c, p = H.cur(V), H.prev(V)
        ok = np.isfinite(c) & np.isfinite(p)
        if ok.sum() < 200:
            continue
        stab = M.spearman(c[ok], p[ok])
        r = dict(pos=pos, metric=f, family=X.OF_FAMILY.get(f, 'other'),
                 n_pairs=int(ok.sum()), stability=stab,
                 within_player_sd=float(np.nanmedian(np.nanstd(V, axis=1))),
                 across_player_sd=float(np.nanstd(c)),
                 coverage_cutoff=float(np.isfinite(c).mean()))
        r['sd_ratio'] = r['within_player_sd'] / r['across_player_sd'] \
            if r['across_player_sd'] > 0 else np.nan
        for h in M.HORIZONS:
            t = M.target_mask(m, h).to_numpy()
            y = m['y_%d' % h].to_numpy(float)
            sel = t & np.isfinite(c)
            r['rho_h%d' % h] = M.spearman(c[sel], y[sel])
            r['partial_h%d' % h] = partial_rho(c[sel], y[sel], [age[sel], mv[sel]])
        r['abs_partial_max'] = float(np.nanmax([abs(r['partial_h%d' % h])
                                                for h in M.HORIZONS]))
        met.append(r)
    LOG('  %-4s %d metrics measured' % (pos, sum(1 for x in met if x['pos'] == pos)))
    M.unload(pos, 'multi')
MET = pd.DataFrame(met)
M.out('m26_metric_profile.csv', MET)

LOG('')
LOG('  stability by family (median rho between the cutoff and the previous season):')
LOG(MET.groupby('family').agg(n=('metric', 'size'), median_stability=('stability', 'median'),
                              min_stability=('stability', 'min'),
                              max_stability=('stability', 'max')).to_string(
    float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the twelve metrics with the largest partial association on the multi-season population,')
LOG('  per position, with their stability:')
for pos in M.POS:
    sub = MET[MET.pos == pos].nlargest(12, 'abs_partial_max')
    LOG('')
    LOG('  %s' % pos)
    LOG(sub[['metric', 'family', 'stability', 'rho_h1', 'partial_h1', 'partial_h3',
             'abs_partial_max']].to_string(index=False,
                                           float_format=lambda v: '%+.4f' % v))

LOG('')
LOG('  stability extremes (all positions pooled):')
piv = MET.groupby('metric').stability.median().sort_values()
LOG('   least stable:  ' + ', '.join('%s %.3f' % (k, v) for k, v in piv.head(8).items()))
LOG('   most stable:   ' + ', '.join('%s %.3f' % (k, v) for k, v in piv.tail(8).items()))

# =============================================================================================
LOG.head('SUMMARY')
LOG('  %d checks, %d failed' % (4 + 1, len(FAIL)))
for f in FAIL:
    LOG('   FAILED: %s' % f)
LOG('')
LOG('m26 complete')
LOG.save()
if FAIL:
    raise SystemExit(1)
