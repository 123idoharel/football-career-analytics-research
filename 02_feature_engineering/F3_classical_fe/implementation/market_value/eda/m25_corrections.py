# -*- coding: utf-8 -*-
"""
m25 -- the three documentation corrections the round-four review asked for, measured.

  1.  A5 LEAGUE-ONLY.  The standing instruction is that A5 uses the player's ACTUAL league as its
      reference, "rather than substituting the league tier".  The round-two implementation kept a
      League-Tier fallback for rows whose own league could not support a median, which means the
      documented rule and the measured quantity were not the same thing on 2.0-11.8% of rows.
      The fallback is removed: where there is no league reference there is no A5 value.  Both
      versions are measured so the cost of the correction is a number, not a claim.

  2.  C2 TEMPORAL REFERENCE VALIDITY.  A5 was given a `seasons <= Y` reference rule in round two;
      C2's Club-Tier median was left as a median over EVERY development row, so a 2016 row was
      positioned against prices that had not happened yet.  Here C2 is recomputed on the same
      trailing rule as A5 and the size of the leak is measured directly.

  3.  D2, D3, D7 re-measured with the round-two/three instrument.  They were approved in round one
      on an instrument that reported `(1 - tau_b)/2` as a discordant share, carried no partial
      association and no whole-vocabulary nearest-input screen.  The inventory is supposed to
      carry the same seven documentation items for every feature; these three could not, because
      the measurements did not exist.  Now they do.

Development rows only.  No model is fitted, nothing is selected, nothing is implemented.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
from _x import partial_rho

LOG = M.Log('_m25.log')
RNG = np.random.default_rng(20261223)
DRAWS = 300
MIN_N = 10          # the round-two reference floor, unchanged


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), d[c].to_numpy(float), np.nan)


def nearest_input(d, x, pos, exclude=()):
    """The approved input of this cell whose rank ordering is closest to `x`.

    The D10 screen: every candidate is compared against the WHOLE approved numeric vocabulary of
    its cell, not only against its own declared components.
    """
    vocab = [c for c in M.inputs(pos, 'single')
             if c in d.columns and c not in exclude and pd.api.types.is_numeric_dtype(d[c])]
    ok = np.isfinite(x)
    best, brho = None, 0.0
    for c in vocab:
        r = M.spearman(x[ok], col(d, c)[ok])
        if np.isfinite(r) and abs(r) > abs(brho):
            best, brho = c, r
    if best is None:
        return None, np.nan, np.nan, 0
    disc = X.discordant_exact(x[ok], col(d, best)[ok])[0]
    return best, brho, disc, int(ok.sum())


def measure(d, pos, cid, x, comp_values, comp_names):
    """The full round-two instrument for one construction in one cell, over three horizons."""
    age = col(d, 'age')
    base = col(d, 'mv_season_end_eur')
    out = []
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        ok = t & np.isfinite(x)
        n = int(ok.sum())
        if n < 200:
            out.append(dict(pos=pos, id=cid, horizon=h, n_common=n, coverage=np.nan))
            continue
        xr, yr = x[ok], y[ok]
        rho = M.spearman(xr, yr)
        #  the strongest component, chosen on this cell and this horizon
        cr = [(nm, M.spearman(cv[ok], yr)) for nm, cv in zip(comp_names, comp_values)]
        cr = [(nm, r) for nm, r in cr if np.isfinite(r)]
        bn, br = max(cr, key=lambda kv: abs(kv[1])) if cr else (None, np.nan)
        bv = comp_values[comp_names.index(bn)][ok] if bn else np.full(n, np.nan)
        vals = []
        for _ in range(DRAWS):
            i = RNG.integers(0, n, n)
            a, b = M.spearman(xr[i], yr[i]), M.spearman(bv[i], yr[i])
            if np.isfinite(a) and np.isfinite(b):
                vals.append(abs(a) - abs(b))
        lo, hi = ((float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5)))
                  if len(vals) > DRAWS // 2 else (np.nan, np.nan))
        dsh, cshare, tau = X.discordant_exact(xr, bv)
        out.append(dict(
            pos=pos, id=cid, horizon=h, n_common=n,
            coverage=float(n / max(int(t.sum()), 1)),
            coverage_of_cell=float(n / len(d)),
            rho=rho, best_component=bn, rho_best_component=br,
            gain=abs(rho) - abs(br), gain_lo=lo, gain_hi=hi,
            gain_excludes_zero_above=bool(np.isfinite(lo) and lo > 0),
            gain_below_zero=bool(np.isfinite(hi) and hi < 0),
            partial_age_value=partial_rho(xr, yr, [age[ok], np.log(base[ok])]),
            exact_discordant_share=dsh, comparable_pair_share=cshare, tau_b=tau,
            tie_mass=X.tie_mass(xr)))
    return out


# =============================================================================================
#  1.  A5 -- the league-only reference rule
# =============================================================================================
LOG.head('1.  A5 -- LEAGUE-ONLY REFERENCE (the tier substitution removed)')
LOG("""
  Standing instruction: "A5 must use the actual league as its reference, rather than substituting
  the league tier."  The round-two build honoured that for the rows it could and fell back to
  tier x season for the rest.  Under the corrected rule those rows carry NO A5 value.  Absence is
  structural -- the player's league is too thin, before season Y, to say what normal costs there
  -- and it is recorded as absence rather than filled with a different quantity.
""")

a5_rows, a5_delta, a5_cov = [], [], []
A5_STORE = {}
for pos in M.POS:
    d = M.load(pos, 'single')
    lv = pd.Series(col(d, 'mv_season_end_eur'), index=d.index)
    lv = np.log(lv.where(lv > 0))

    ref_old, rule_old = X.league_reference(d, window=None, min_n=MIN_N, log=True)
    ref_new, rule_new = X.league_reference(d, window=None, min_n=MIN_N, log=True,
                                           levels=X.LEAGUE_ONLY)
    old = (lv - ref_old).to_numpy(float)
    new = (lv - ref_new).to_numpy(float)
    A5_STORE[pos] = new

    defined_old = np.isfinite(old)
    defined_new = np.isfinite(new)
    lost = defined_old & ~defined_new
    both = defined_old & defined_new
    a5_cov.append(dict(
        pos=pos, n=len(d),
        coverage_with_fallback=float(defined_old.mean()),
        coverage_league_only=float(defined_new.mean()),
        rows_lost=int(lost.sum()), share_lost=float(lost.mean()),
        identical_on_shared_rows=bool(np.allclose(old[both], new[both], equal_nan=False)),
        rule_league_window=float((rule_new == 'league_window').mean()),
        rule_league_all_prior=float((rule_new == 'league_all_prior').mean())))

    #  what the dropped rows look like, so the absence is characterised rather than assumed
    for nm, msk in (('lost', lost), ('kept', defined_new)):
        if msk.sum() >= 30:
            a5_delta.append(dict(
                pos=pos, group=nm, n=int(msk.sum()),
                median_log_mv=float(np.nanmedian(np.log(col(d, 'mv_season_end_eur')[msk]))),
                median_age=float(np.nanmedian(col(d, 'age')[msk])),
                median_tier=float(np.nanmedian(col(d, 'tier')[msk])),
                median_y1=float(np.nanmedian(
                    d['y_1'].to_numpy(float)[msk & M.target_mask(d, 1).to_numpy()]))
                if (msk & M.target_mask(d, 1).to_numpy()).sum() >= 10 else np.nan))

    comp = [np.log(col(d, 'mv_season_end_eur'))]
    a5_rows += measure(d, pos, 'A5', new, comp, ['mv_season_end_eur'])
    bn, br, bd, bnn = nearest_input(d, new, pos)
    for r in a5_rows[-len(M.HORIZONS):]:
        r.update(nearest_input=bn, rho_nearest=br, discordant_vs_nearest=bd, n_nearest=bnn)
    LOG('  %-4s coverage %.4f -> %.4f   (%d rows lose their reference)'
        % (pos, defined_old.mean(), defined_new.mean(), int(lost.sum())))

A5 = pd.DataFrame(a5_rows)
A5COV = pd.DataFrame(a5_cov)
M.out('m25_a5_league_only.csv', A5)
M.out('m25_a5_coverage.csv', A5COV)
M.out('m25_a5_lost_rows.csv', pd.DataFrame(a5_delta))

LOG('')
LOG('  coverage under the two rules:')
LOG(A5COV.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the corrected construction:')
LOG(A5[['pos', 'horizon', 'n_common', 'coverage', 'rho', 'rho_best_component', 'gain',
        'gain_lo', 'gain_hi', 'partial_age_value', 'exact_discordant_share']].to_string(
    index=False, float_format=lambda v: '%+.4f' % v))

OLD = pd.read_csv(os.path.join(M.EVID, 'm16_a5_league.csv'))
cmp_rows = []
for _, r in A5.dropna(subset=['rho']).iterrows():
    o = OLD[(OLD.pos == r['pos']) & (OLD.horizon == r['horizon'])]
    if o.empty:
        continue
    cmp_rows.append(dict(pos=r['pos'], horizon=int(r['horizon']),
                         rho_with_fallback=float(o.iloc[0]['rho']), rho_league_only=r['rho'],
                         d_rho=r['rho'] - float(o.iloc[0]['rho']),
                         partial_with_fallback=float(o.iloc[0]['partial_age_value']),
                         partial_league_only=r['partial_age_value'],
                         n_with_fallback=int(o.iloc[0]['n']), n_league_only=int(r['n_common'])))
CMP = pd.DataFrame(cmp_rows)
M.out('m25_a5_delta.csv', CMP)
LOG('')
LOG('  against the round-two (tier-fallback) measurement:')
LOG(CMP.to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('  largest move in rho: %+.4f; median |move| %.4f'
    % (CMP.d_rho.iloc[CMP.d_rho.abs().values.argmax()], CMP.d_rho.abs().median()))

# =============================================================================================
#  2.  C2 -- the temporally valid Club-Tier reference
# =============================================================================================
LOG.head('2.  C2 -- TEMPORAL REFERENCE VALIDITY')
LOG("""
  C2 = log(mv_season_end_eur) - median log(mv_season_end_eur) within club_tier.  Round one took
  that median over every development row of the cell.  A row in season Y was therefore positioned
  against seasons after Y, which the row could not have known and which the build's own temporal
  rule forbids everywhere else.  The reference here is restricted to seasons <= Y, exactly as A5's
  is, with the same min_n floor.  The two versions are measured side by side.
""")

c2_rows, c2_leak = [], []
C2_STORE = {}
for pos in M.POS:
    d = M.load(pos, 'single')
    lv = pd.Series(col(d, 'mv_season_end_eur'), index=d.index)
    lv = np.log(lv.where(lv > 0))
    ref_all, _ = X.group_reference(d, 'club_tier', min_n=MIN_N, trailing=False)
    ref_tr, cnt = X.group_reference(d, 'club_tier', min_n=MIN_N, trailing=True)
    old = (lv - ref_all).to_numpy(float)
    new = (lv - ref_tr).to_numpy(float)
    C2_STORE[pos] = new

    both = np.isfinite(old) & np.isfinite(new)
    dref = (ref_all - ref_tr).to_numpy(float)[both]
    c2_leak.append(dict(
        pos=pos, n=len(d),
        coverage_atemporal=float(np.isfinite(old).mean()),
        coverage_trailing=float(np.isfinite(new).mean()),
        rows_lost=int((np.isfinite(old) & ~np.isfinite(new)).sum()),
        median_abs_reference_shift=float(np.nanmedian(np.abs(dref))),
        p95_abs_reference_shift=float(np.nanpercentile(np.abs(dref), 95)),
        max_abs_reference_shift=float(np.nanmax(np.abs(dref))),
        share_moving_over_0p05=float((np.abs(dref) > 0.05).mean()),
        rho_old_vs_new=M.spearman(old[both], new[both]),
        exact_discordant_old_vs_new=X.discordant_exact(old[both], new[both])[0]))

    comp = [np.log(col(d, 'mv_season_end_eur')), col(d, 'club_tier')]
    c2_rows += measure(d, pos, 'C2', new, comp, ['mv_season_end_eur', 'club_tier'])
    bn, br, bd, bnn = nearest_input(d, new, pos)
    for r in c2_rows[-len(M.HORIZONS):]:
        r.update(nearest_input=bn, rho_nearest=br, discordant_vs_nearest=bd, n_nearest=bnn)
    LOG('  %-4s reference shift: median %.4f, p95 %.4f, reorders %.4f of pairs'
        % (pos, c2_leak[-1]['median_abs_reference_shift'],
           c2_leak[-1]['p95_abs_reference_shift'],
           c2_leak[-1]['exact_discordant_old_vs_new']))

C2 = pd.DataFrame(c2_rows)
LEAK = pd.DataFrame(c2_leak)
M.out('m25_c2_temporal.csv', C2)
M.out('m25_c2_leak.csv', LEAK)
LOG('')
LOG('  the size of the temporal leak:')
LOG(LEAK.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the corrected construction:')
LOG(C2[['pos', 'horizon', 'n_common', 'coverage', 'rho', 'rho_best_component', 'gain',
        'gain_lo', 'gain_hi', 'partial_age_value', 'exact_discordant_share',
        'nearest_input', 'rho_nearest', 'discordant_vs_nearest']].to_string(
    index=False, float_format=lambda v: '%+.4f' % v))

OLDC = pd.read_csv(os.path.join(M.EVID, 'm07_constructions.csv'))
OLDC = OLDC[OLDC.id == 'C2']
cmp2 = []
for _, r in C2.dropna(subset=['rho']).iterrows():
    o = OLDC[(OLDC.pos == r['pos']) & (OLDC.horizon == r['horizon'])]
    if o.empty:
        continue
    cmp2.append(dict(pos=r['pos'], horizon=int(r['horizon']),
                     rho_atemporal=float(o.iloc[0]['rho']), rho_trailing=r['rho'],
                     d_rho=r['rho'] - float(o.iloc[0]['rho']),
                     gain_atemporal=float(o.iloc[0]['gain']), gain_trailing=r['gain']))
CMP2 = pd.DataFrame(cmp2)
M.out('m25_c2_delta.csv', CMP2)
LOG('')
LOG('  against the round-one (atemporal) measurement:')
LOG(CMP2.to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('  largest move in rho: %+.4f; median |move| %.4f'
    % (CMP2.d_rho.iloc[CMP2.d_rho.abs().values.argmax()], CMP2.d_rho.abs().median()))
LOG('  gain interval still above zero in %d of %d cells'
    % (int(C2.gain_excludes_zero_above.sum()), int(C2.rho.notna().sum())))

# =============================================================================================
#  3.  D2, D3, D7 -- the round-one outfield constructions, on the current instrument
# =============================================================================================
LOG.head('3.  D2, D3, D7 -- RE-MEASURED ON THE ROUND-TWO INSTRUMENT')
LOG("""
  These three were approved in round one and have never been measured with a partial association,
  an exact discordant share or a whole-vocabulary nearest-input screen.  The inventory promises
  seven documentation items per feature and could deliver four for them.  Nothing here reopens the
  approval; it supplies the evidence the entry is supposed to carry.
""")

D_DEF = {
    'D2': (lambda d: col(d, 'Goals per 90') + col(d, 'Assists per 90'),
           ['Goals per 90', 'Assists per 90']),
    'D3': (lambda d: col(d, 'Goals per 90') - col(d, 'xG per 90'),
           ['Goals per 90', 'xG per 90']),
    'D7': (lambda d: col(d, 'Duels per 90') * col(d, 'Duels won, %') / 100.0,
           ['Duels per 90', 'Duels won, %']),
}

d_rows, d_near = [], []
for pos in M.OUTFIELD:
    d = M.load(pos, 'single')
    for cid, (fn, comps) in D_DEF.items():
        x = fn(d)
        cv = [col(d, c) for c in comps]
        d_rows += measure(d, pos, cid, x, cv, comps)
        bn, br, bd, bnn = nearest_input(d, x, pos)
        d_near.append(dict(pos=pos, id=cid, nearest_input=bn, rho_nearest=br,
                           discordant_vs_nearest=bd, n=bnn,
                           is_own_component=bool(bn in comps)))
        for r in d_rows[-len(M.HORIZONS):]:
            r.update(nearest_input=bn, rho_nearest=br, discordant_vs_nearest=bd)
    LOG('  %-4s done' % pos)

D = pd.DataFrame(d_rows)
DN = pd.DataFrame(d_near)
M.out('m25_round1_outfield.csv', D)
M.out('m25_round1_nearest.csv', DN)
LOG('')
LOG(D[['pos', 'id', 'horizon', 'n_common', 'coverage', 'rho', 'best_component',
       'rho_best_component', 'gain', 'gain_lo', 'gain_hi', 'partial_age_value',
       'exact_discordant_share']].to_string(index=False,
                                            float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('  nearest approved input over the WHOLE vocabulary:')
LOG(DN.to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('  the round-one discordant column, restated: round one reported (1 - tau_b)/2 for these')
LOG('  pairs.  The exact share and the round-one figure, side by side:')
R1 = pd.read_csv(os.path.join(M.EVID, 'm07_constructions.csv'))
side = []
for _, r in D[D.horizon == 1].iterrows():
    o = R1[(R1.pos == r['pos']) & (R1.id == r['id']) & (R1.horizon == 1)]
    if not o.empty:
        side.append(dict(pos=r['pos'], id=r['id'],
                         reported_1_minus_tau_over_2=float(o.iloc[0]['discordant_share']),
                         exact_discordant_share=r['exact_discordant_share']))
SIDE = pd.DataFrame(side)
M.out('m25_round1_discordant.csv', SIDE)
LOG(SIDE.to_string(index=False, float_format=lambda v: '%.4f' % v))

# =============================================================================================
#  4.  Applicability of the transfer family, so the inventory's scope can be checked against it
# =============================================================================================
LOG.head('4.  APPLICABILITY OF THE TRANSFER CANDIDATES')
LOG("""
  The inventory intersects a review DECISION about scope with MEASURED applicability, and refuses
  to print a scope the data does not support.  T1 was approved at review three and had no
  applicability row, because m20 measured the transfer family without writing one.  Applicability
  is the same question it always is: does this cell's approved vocabulary contain every component?
""")
import _cand3 as C3

ap = []
for cand in C3.CANDIDATES:
    r = dict(id=cand['id'], name=cand['name'], family=cand['family'],
             classification_id=cand['classification_id'])
    for p in M.POS:
        in_scope = p in cand['scope']
        has = all(c in set(M.inputs(p, 'single')) for c in cand['comp'])
        r[p] = bool(in_scope and has)
        r['vocabulary_has_components_%s' % p] = bool(has)
    ap.append(r)
AP = pd.DataFrame(ap)
M.out('m25_applicability.csv', AP)
LOG(AP[['id', 'name', 'classification_id'] + list(M.POS)].to_string(index=False))
LOG('')
LOG('  T1 is inapplicable to goalkeepers because `xG per 90` and `xA per 90` are not in the')
LOG('  goalkeeper vocabulary at all -- a property of the approved input specification, not a')
LOG('  decision taken here.')

LOG('')
LOG('m25 complete')
LOG.save()
