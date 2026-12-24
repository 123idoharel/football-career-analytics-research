# -*- coding: utf-8 -*-
"""
m21 -- the measurements behind the statistical feature-selection methodology.

The question is not "which measures does the classification framework use" but "which measures are
appropriate when the target is a continuous change rather than three ordered classes".  Every claim
in `SELECTION_METHODOLOGY.md` that is not a citation comes from this script.

Seven sections:

  1  the candidate measures, compared on the approved candidate pool
  2  what the target's point mass at zero does to Pearson
  3  how evidence across the three horizons agrees, and what a max over horizons costs
  4  differing target availability: the floor moves with n, a fixed threshold does not
  5  permutation structure, single-season against multi-season
  6  redundancy: which correlation should remove a near-duplicate
  7  threshold sensitivity on this data

NOT implemented here, deliberately: the proposed engineered features.  The review has not approved
their construction, so the study runs on the APPROVED RAW CANDIDATE INPUTS, which are the larger
part of the eventual pool and the part whose values exist today.  The thresholds a methodology sets
are properties of the measures and the target, not of any one feature, so nothing in the design
depends on the engineered columns being present.

Development rows only.  No model is fitted, no feature is selected, no dataset is modified.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
from _x import rank, partial_rho

LOG = M.Log('_m21.log')
RNG = np.random.default_rng(20261226)
PERM = 400
FLOOR_N = 200

MEASURES = ['abs_rho', 'abs_pearson', 'abs_partial', 'dcor', 'abs_tau_b']


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), pd.to_numeric(d[c], errors='coerce').to_numpy(float),
                    np.nan)


def pearson(x, y):
    if x.size < 3:
        return np.nan
    sx, sy = np.std(x), np.std(y)
    if not np.isfinite(sx) or not np.isfinite(sy) or sx == 0 or sy == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def winsor(v, lo=0.01, hi=0.99):
    a, b = np.quantile(v, lo), np.quantile(v, hi)
    return np.clip(v, a, b)


# =================================================================================================
LOG.head('1  THE CANDIDATE MEASURES, COMPARED ON THE APPROVED POOL')
# =================================================================================================
LOG("""
  Five measures, every approved numeric candidate input, four positions, three horizons.

    |Spearman rho|   monotone rank association -- the classification framework's ordinal criterion,
                     and the only one of the five with a published benchmark on its own scale
    |Pearson r|      linear association on the raw values
    |partial rho|    Spearman after rank-residualising BOTH the feature and the target on age and
                     log current valuation -- the control this objective's structure demands
    dCor            distance correlation: zero if and only if independent, so it sees relationships
                     the two correlations cannot
    |Kendall tau-b|  the pair-concordance coefficient, carried because the duplication screen uses
                     its exact form and a reader will ask whether it should also screen relevance
""")
DC = pd.read_csv(os.path.join(M.EVID, 'm04_association.csv'))
dc_map = {(r['pos'], r['column'], int(r.horizon)): r['dcor'] for _, r in DC.iterrows()}

rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    names = [c for c in M.inputs(pos, 'single')
             if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
    age = col(d, 'age')
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        for c in names:
            x = col(d, c)
            ok = t & np.isfinite(x) & np.isfinite(y)
            if ok.sum() < FLOOR_N:
                continue
            xr, yr = x[ok], y[ok]
            tau = X.discordant_exact(xr, yr)[2]
            rows.append(dict(
                pos=pos, column=c, category=M.category_of(c), horizon=h, n=int(ok.sum()),
                coverage=float(ok.sum() / max(int(t.sum()), 1)),
                abs_rho=abs(M.spearman(xr, yr)),
                abs_pearson=abs(pearson(xr, yr)),
                abs_pearson_winsor=abs(pearson(winsor(xr), winsor(yr))),
                abs_partial=abs(partial_rho(xr, yr, [age[ok], lv[ok]])),
                dcor=dc_map.get((pos, c, h), np.nan),
                abs_tau_b=abs(tau) if np.isfinite(tau) else np.nan,
                tie_mass_x=X.tie_mass(xr), tie_mass_y=X.tie_mass(yr)))
    LOG('  %-4s %d inputs' % (pos, len(names)))

A = pd.DataFrame(rows)
M.out('m21_measures.csv', A)
LOG('')
LOG('  %d cells (position x input x horizon)' % len(A))

LOG('')
LOG('  rank agreement between the measures, over all cells:')
hdr = '    %-14s' % '' + ''.join('%14s' % m for m in MEASURES)
LOG(hdr)
agree = []
for a in MEASURES:
    line = '    %-14s' % a
    for b in MEASURES:
        s = A[[a, b]].dropna()
        r = M.spearman(s[a].to_numpy(), s[b].to_numpy()) if len(s) > 10 else np.nan
        line += '%14.4f' % r
        if a < b:
            agree.append(dict(measure_a=a, measure_b=b, rank_agreement=r, n=len(s)))
    LOG(line)
M.out('m21_rank_agreement.csv', pd.DataFrame(agree))

LOG('')
LOG("""  The decisive question is not whether two measures RANK alike but whether they would
  SELECT alike.  Each measure is given the threshold that reproduces the Spearman pass rate at
  |rho| >= 0.085 (the classification's adopted value), so the comparison is rate-matched and the
  disagreement that remains is real disagreement and not a difference of scale.""")
base = (A.abs_rho >= 0.085)
rate = float(base.mean())
LOG('')
LOG('  Spearman at 0.085 passes %d of %d cells (%.4f).  Rate-matched thresholds:' %
    (int(base.sum()), len(A), rate))
sub = []
for m in MEASURES:
    s = A[m].dropna()
    thr = float(np.quantile(s, 1.0 - rate))
    v = A[m] >= thr
    both = A[m].notna()
    moved = int((v[both] != base[both]).sum())
    sub.append(dict(measure=m, matched_threshold=thr, n_scored=int(both.sum()),
                    decisions_moved=moved,
                    share_moved=moved / max(int(both.sum()), 1),
                    passes_that_spearman_fails=int((v & ~base & both).sum()),
                    fails_that_spearman_passes=int((~v & base & both).sum())))
    LOG('    %-14s threshold %.4f   moves %5d of %5d decisions (%.4f)'
        % (m, thr, moved, int(both.sum()), moved / max(int(both.sum()), 1)))
M.out('m21_rate_matched.csv', pd.DataFrame(sub))

LOG('')
LOG('  what the partial measure selects that Spearman does not -- by input category and family:')
gain = A[(A.abs_partial >= float(np.quantile(A.abs_partial.dropna(), 1.0 - rate)))
         & (A.abs_rho < 0.085)]
LOG('    %d cells.  by category:' % len(gain))
for k, v in gain.category.value_counts().items():
    LOG('      %-26s %4d' % (k, v))
LOG('    the 12 largest:')
for _, r in gain.nlargest(12, 'abs_partial').iterrows():
    LOG('      %-4s h%d %-44s marginal %.4f -> partial %.4f'
        % (r['pos'], r.horizon, r['column'][:44], r.abs_rho, r.abs_partial))
M.out('m21_partial_only.csv', gain)

# =================================================================================================
LOG.head('2  WHAT THE TARGET DOES TO PEARSON')
# =================================================================================================
LOG("""
  The target carries a point mass of 20-28% at exactly zero and heavy tails in both directions.
  A threshold is only usable if the statistic it is applied to is stable: if trimming one percent
  of each tail moves the value materially, the number being compared to the threshold is being set
  by a handful of rows.
""")
A['pearson_shift'] = (A.abs_pearson_winsor - A.abs_pearson).abs()
A['rho_is_larger'] = A.abs_rho > A.abs_pearson
st = []
for pos in M.POS:
    s = A[A['pos'] == pos]
    st.append(dict(pos=pos, n=len(s),
                   median_abs_rho=s.abs_rho.median(), median_abs_pearson=s.abs_pearson.median(),
                   rho_larger_share=float(s.rho_is_larger.mean()),
                   median_pearson_shift=s.pearson_shift.median(),
                   p95_pearson_shift=s.pearson_shift.quantile(0.95),
                   max_pearson_shift=s.pearson_shift.max(),
                   median_target_tie_mass=s.tie_mass_y.median()))
S2 = pd.DataFrame(st)
M.out('m21_pearson_stability.csv', S2)
LOG(S2.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  a 1%% trim of each tail moves |Pearson| by more than 0.02 in %d of %d cells (%.4f),'
    % (int((A.pearson_shift > 0.02).sum()), len(A), float((A.pearson_shift > 0.02).mean())))
LOG('  and by more than 0.05 in %d (%.4f).  The same trim cannot move a rank statistic by more'
    % (int((A.pearson_shift > 0.05).sum()), float((A.pearson_shift > 0.05).mean())))
LOG('  than the ranks it moves, which is 2%% of them.')
LOG('')
LOG('  the ten cells where the trim moves |Pearson| most:')
for _, r in A.nlargest(10, 'pearson_shift').iterrows():
    LOG('    %-4s h%d %-40s |r| %.4f -> %.4f   (|rho| %.4f)'
        % (r['pos'], r.horizon, r['column'][:40], r.abs_pearson, r.abs_pearson_winsor, r.abs_rho))

# =================================================================================================
LOG.head('3  COMBINING EVIDENCE ACROSS THE THREE HORIZONS')
# =================================================================================================
LOG("""
  The final feature vector is shared across +1y, +2y and +3y, so one verdict per feature must come
  out of three measurements.  Four combination rules are available and they are not equivalent:
  ANY (pass at some horizon), MAJORITY (pass at two), ALL (pass at three), and PRIMARY (decide at
  +1y, which carries the most rows).  Measured here: how much the horizons agree to begin with,
  and what each rule costs under the permutation null.
""")
hz = []
for pos in M.POS:
    p = A[A['pos'] == pos]
    for h1, h2 in [(1, 2), (1, 3), (2, 3)]:
        a = p[p.horizon == h1].set_index('column').abs_rho
        b = p[p.horizon == h2].set_index('column').abs_rho
        j = pd.concat([a, b], axis=1, join='inner').dropna()
        if len(j) < 10:
            continue
        hz.append(dict(pos=pos, h1=h1, h2=h2, n_inputs=len(j),
                       rank_agreement=M.spearman(j.iloc[:, 0].to_numpy(), j.iloc[:, 1].to_numpy()),
                       both_pass=int(((j.iloc[:, 0] >= 0.085) & (j.iloc[:, 1] >= 0.085)).sum()),
                       only_h1=int(((j.iloc[:, 0] >= 0.085) & (j.iloc[:, 1] < 0.085)).sum()),
                       only_h2=int(((j.iloc[:, 0] < 0.085) & (j.iloc[:, 1] >= 0.085)).sum())))
HZ = pd.DataFrame(hz)
M.out('m21_horizon_agreement.csv', HZ)
LOG(HZ.to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
rules = []
for pos in M.POS:
    p = A[A['pos'] == pos]
    w = p.pivot_table(index='column', columns='horizon', values='abs_rho')
    w = w.dropna(how='all')
    passes = (w >= 0.085).sum(axis=1)
    n_h = w.notna().sum(axis=1)
    rules.append(dict(pos=pos, n_inputs=len(w),
                      ANY=int((passes >= 1).sum()),
                      MAJORITY=int((passes >= 2).sum()),
                      ALL=int((passes == n_h).sum()),
                      PRIMARY=int((w[1] >= 0.085).sum()) if 1 in w.columns else 0))
RU = pd.DataFrame(rules)
M.out('m21_horizon_rules.csv', RU)
LOG('  retention under each combination rule, |rho| >= 0.085:')
LOG(RU.to_string(index=False))

# =================================================================================================
LOG.head('4  TARGET AVAILABILITY AND THE MOVING FLOOR')
# =================================================================================================
LOG("""
  Rows carrying a target fall with the horizon, so a fixed threshold is a DIFFERENT stringency at
  +3y than at +1y.  The permutation p95 is the level a genuinely uninformative feature reaches by
  chance, and it is the quantity a threshold should be compared with.
""")
fl = []
for pos in M.POS:
    d = M.load(pos, 'single')
    names = [c for c in M.metrics(pos, 'single') if c in d.columns]
    pick = names[:24]
    age = col(d, 'age')
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        rh, rp, rr = [], [], []
        for c in pick:
            x = col(d, c)
            ok = t & np.isfinite(x) & np.isfinite(y)
            if ok.sum() < FLOOR_N:
                continue
            xr, yr = x[ok], y[ok]
            ar, al = age[ok], lv[ok]
            for _ in range(PERM // len(pick) + 2):
                q = RNG.permutation(yr.size)
                rh.append(abs(M.spearman(xr, yr[q])))
                rp.append(abs(pearson(xr, yr[q])))
                rr.append(abs(partial_rho(xr, yr[q], [ar, al])))
        if not rh:
            continue
        n_t = int(t.sum())
        fl.append(dict(pos=pos, horizon=h, n_target_rows=n_t,
                       draws=len(rh),
                       rho_p95=float(np.percentile(rh, 95)),
                       pearson_p95=float(np.percentile(rp, 95)),
                       partial_p95=float(np.percentile(rr, 95)),
                       rho_p99=float(np.percentile(rh, 99)),
                       sqrt_n_scaled=1.96 / np.sqrt(max(n_t - 3, 1))))
FL = pd.DataFrame(fl)
M.out('m21_floors.csv', FL)
LOG(FL.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  ratio of the measured p95 to 1.96/sqrt(n-3), the large-sample normal approximation:')
FL['ratio'] = FL.rho_p95 / FL.sqrt_n_scaled
LOG('    median %.4f, range %.4f to %.4f over the %d cells'
    % (FL.ratio.median(), FL.ratio.min(), FL.ratio.max(), len(FL)))
LOG('')
LOG('  a FIXED |rho| = 0.085 expressed as a multiple of each cell\'s own floor:')
FL['fixed_over_floor'] = 0.085 / FL.rho_p95
for _, r in FL.iterrows():
    LOG('    %-4s h%d  n %6d  floor %.4f  0.085 is %.2fx the floor'
        % (r['pos'], r.horizon, r.n_target_rows, r.rho_p95, r.fixed_over_floor))

# =================================================================================================
LOG.head('5  PERMUTATION STRUCTURE: SINGLE-SEASON AGAINST MULTI-SEASON')
# =================================================================================================
LOG("""
  In the single-season setting rows equal distinct players exactly, so a plain row permutation is
  the correct null and the restricted one would be identical.  The multi-season setting repeats
  players.  Only the row structure and the target are read here; no historical feature is built and
  the single-season representation is untouched.
""")
cl = []
for pos in M.POS:
    try:
        dm = M.load(pos, 'multi')
    except (OSError, ValueError, KeyError):
        LOG('  %-4s multi-season cell unavailable' % pos)
        continue
    pid = next((c for c in ('player_id', 'pid', 'tm_player_id', 'player') if c in dm.columns), None)
    ds = M.load(pos, 'single')
    if pid is None:
        LOG('  %-4s no player key found in the multi frame' % pos)
        continue
    sizes = dm.groupby(pid).size()
    cl.append(dict(pos=pos, single_rows=len(ds), multi_rows=len(dm),
                   multi_players=int(sizes.size),
                   rows_per_player=float(len(dm) / sizes.size),
                   max_rows_per_player=int(sizes.max()),
                   share_players_repeated=float((sizes > 1).mean())))
CL = pd.DataFrame(cl)
if not CL.empty:
    M.out('m21_clustering.csv', CL)
    LOG(CL.to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('  naive row permutation against the restricted player-block permutation, multi-season:')
nulls = []
for pos in M.POS:
    try:
        dm = M.load(pos, 'multi')
    except (OSError, ValueError, KeyError):
        continue
    pid = next((c for c in ('player_id', 'pid', 'tm_player_id', 'player') if c in dm.columns), None)
    if pid is None:
        continue
    h = 1
    if 'y_%d' % h not in dm.columns:
        continue
    t = M.target_mask(dm, h).to_numpy()
    y = dm['y_%d' % h].to_numpy(float)
    keys = dm[pid].to_numpy()
    names = [c for c in M.metrics(pos, 'multi') if c in dm.columns][:12]
    naive, block = [], []
    for c in names:
        x = col(dm, c)
        ok = t & np.isfinite(x) & np.isfinite(y)
        if ok.sum() < FLOOR_N:
            continue
        xr, yr, kr = x[ok], y[ok], keys[ok]
        order = np.argsort(kr, kind='stable')
        ks = kr[order]
        bounds = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1], True])
        blocks = [order[bounds[i]:bounds[i + 1]] for i in range(len(bounds) - 1)]
        by_size = {}
        for b in blocks:
            by_size.setdefault(len(b), []).append(b)
        for _ in range(max(PERM // max(len(names), 1), 4)):
            naive.append(abs(M.spearman(xr, yr[RNG.permutation(yr.size)])))
            yp = np.empty_like(yr)
            for size, grp in by_size.items():
                idx = RNG.permutation(len(grp))
                for j, b in enumerate(grp):
                    yp[b] = yr[grp[idx[j]]]
            block.append(abs(M.spearman(xr, yp)))
    if naive:
        nulls.append(dict(pos=pos, features=len(names), draws=len(naive),
                          naive_p95=float(np.percentile(naive, 95)),
                          block_p95=float(np.percentile(block, 95)),
                          ratio=float(np.percentile(block, 95) / max(np.percentile(naive, 95),
                                                                     1e-9))))
NU = pd.DataFrame(nulls)
if not NU.empty:
    M.out('m21_perm_structure.csv', NU)
    LOG(NU.to_string(index=False, float_format=lambda v: '%.4f' % v))

# =================================================================================================
LOG.head('6  REDUNDANCY: WHICH CORRELATION REMOVES A NEAR-DUPLICATE')
# =================================================================================================
LOG("""
  The classification framework prunes at |Pearson r| >= 0.90.  With heavy-tailed professional
  metrics a Pearson correlation can be carried by a few extreme rows, and a monotone but non-linear
  duplicate can sit below 0.90 on Pearson while being the same ordering.  Both are measured.
""")
rd = []
for pos in M.POS:
    d = M.load(pos, 'single')
    names = [c for c in M.inputs(pos, 'single')
             if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
    V = {c: col(d, c) for c in names}
    pe, sp, both, only_p, only_s = 0, 0, 0, 0, 0
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = V[names[i]], V[names[j]]
            ok = np.isfinite(a) & np.isfinite(b)
            if ok.sum() < FLOOR_N:
                continue
            rp = abs(pearson(a[ok], b[ok]))
            rs = abs(M.spearman(a[ok], b[ok]))
            if not (np.isfinite(rp) and np.isfinite(rs)):
                continue
            P, S = rp >= 0.90, rs >= 0.90
            pe += P
            sp += S
            both += P and S
            only_p += P and not S
            only_s += S and not P
            if P != S:
                pairs.append(dict(pos=pos, a=names[i], b=names[j], pearson=rp, spearman=rs,
                                  caught_by='pearson only' if P else 'spearman only'))
    rd.append(dict(pos=pos, n_inputs=len(names),
                   pairs_pearson_ge_090=pe, pairs_spearman_ge_090=sp,
                   caught_by_both=both, pearson_only=only_p, spearman_only=only_s))
    if pairs:
        M.out('m21_redundancy_disagree_%s.csv' % pos, pd.DataFrame(pairs))
RD = pd.DataFrame(rd)
M.out('m21_redundancy.csv', RD)
LOG(RD.to_string(index=False))

# =================================================================================================
LOG.head('7  THRESHOLD SENSITIVITY ON THIS DATA')
# =================================================================================================
LOG("""
  For each candidate threshold: how many cells are retained, what the permutation null retains at
  the same threshold, and the ratio.  The ratio is the quantity the classification framework used
  to choose its operating point, and it is reported here on the same definition so the two rounds
  of the study are comparable.
""")
NUL = {}
for pos in M.POS:
    d = M.load(pos, 'single')
    names = [c for c in M.metrics(pos, 'single') if c in d.columns][:30]
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        draws = []
        for c in names:
            x = col(d, c)
            ok = t & np.isfinite(x) & np.isfinite(y)
            if ok.sum() < FLOOR_N:
                continue
            xr, yr = x[ok], y[ok]
            for _ in range(12):
                draws.append(abs(M.spearman(xr, yr[RNG.permutation(yr.size)])))
        NUL[(pos, h)] = np.array(draws) if draws else np.array([np.nan])

sens = []
for thr in [0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.085, 0.10, 0.12, 0.15, 0.20]:
    obs = float((A.abs_rho >= thr).mean())
    nul = float(np.mean([float((v >= thr).mean()) for v in NUL.values() if np.isfinite(v).any()]))
    sens.append(dict(threshold=thr, retained_share=obs, retained_cells=int((A.abs_rho >= thr).sum()),
                     null_pass_rate=nul, ratio=obs / max(nul, 1e-9)))
SE = pd.DataFrame(sens)
M.out('m21_sensitivity.csv', SE)
LOG(SE.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
best = SE.loc[SE.ratio.idxmax()]
LOG('  best observed-to-null ratio at |rho| = %.3f (%.2fx)' % (best.threshold, best.ratio))

LOG('')
LOG('m21 complete')
LOG.save()
