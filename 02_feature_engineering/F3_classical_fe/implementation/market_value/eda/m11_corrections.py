# -*- coding: utf-8 -*-
"""
m11 -- the four corrections the review asked for, plus the redefinition of A5.

  1  A2 coverage: every denominator in use, named, with A2 measured under each.
  2  mean reversion separated from the coupling the target definition introduces.
  3  the exact discordant-pair proportion under ties, against the (1 - tau_b)/2 expression.
  4  D10 tested directly against `Prevented goals per 90`.
  5  A5 re-specified against the player's own league, with a reference-period rule that cannot
     consult the future, and the fallback rates that rule produces.

Development rows only; no model is fitted for prediction and nothing is selected.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X

LOG = M.Log('_m11.log')
rows_cov, rows_rev, rows_tie, rows_gk, rows_a5, rows_a5m = [], [], [], [], [], []


sec = LOG.head


# =============================================================================================
sec('1  A2 COVERAGE -- WHICH DENOMINATOR')
# =============================================================================================
LOG("""
  The first round quoted A2's coverage as "0.44-0.64 of rows" in one place and 0.690-0.772 in the
  evidence table of the same document.  Both numbers are correct and they count different things.
  Four denominators are in use across this study; each row below names one and measures A2 under
  it, so the figures can never again be compared across denominators by accident.

    all          every development row of the cell
    target       development rows carrying the target at that horizon
    both_inputs  development rows where BOTH economic inputs are valid
    scored       the common rows the construction instrument actually used (target + components)
""")
for pos in M.POS:
    d = M.load(pos, 'single')
    end = M.valid(d, 'mv_season_end_eur')
    sta = M.valid(d, 'mv_season_start_eur')
    a2 = end & sta                       # A2 is defined exactly where both are valid
    for h in M.HORIZONS:
        t = M.target_mask(d, h)
        rows_cov.append(dict(
            pos=pos, horizon=h, rows_all=len(d), rows_target=int(t.sum()),
            a2_over_all=float(a2.mean()),
            a2_over_target=float((a2 & t).sum() / max(int(t.sum()), 1)),
            a2_and_target_over_all=float((a2 & t).mean()),
            both_inputs_over_all=float(a2.mean()),
            start_valid_over_all=float(sta.mean())))
C = pd.DataFrame(rows_cov)
M.out('m11_a2_coverage.csv', C)
LOG(C.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  A2 over the TARGET rows (the evidence table\'s denominator): %.4f - %.4f'
          % (C.a2_over_target.min(), C.a2_over_target.max()))
LOG('  A2 AND the target, over ALL development rows (the prose\'s denominator): %.4f - %.4f'
          % (C.a2_and_target_over_all.min(), C.a2_and_target_over_all.max()))
LOG('  A2 over ALL development rows, ignoring the target: %.4f - %.4f'
          % (C.a2_over_all.min(), C.a2_over_all.max()))

#  the source field explains where the missing rows come from
LOG('')
LOG('  Why the season-start valuation is missing (`mv_season_start_source`):')
for pos in M.POS:
    d = M.load(pos, 'single')
    vc = d['mv_season_start_source'].fillna('(absent)').value_counts()
    LOG('    %-4s %s' % (pos, '  '.join('%s %d (%.3f)' % (k, v, v / len(d))
                                              for k, v in vc.items())))

# =============================================================================================
sec('2  MEAN REVERSION AGAINST THE COUPLING IN THE TARGET DEFINITION')
# =============================================================================================
LOG("""
  y_H = log MV[Y+H] - log MV[Y], and log MV[Y] is also a candidate input.  The first round called
  rho(log MV[Y], y_H) < 0 "mean reversion".  That reading is not safe on its own, because the two
  quantities share a term.  What the sharing does and does not imply:

    * A pure random walk, log MV[Y+H] = log MV[Y] + e with e independent of the level, gives
      rho(level, y) = 0 exactly.  A negative correlation is therefore NOT created by the
      subtraction itself.
    * But if the observed valuation carries transient error, L = T + u and F = T + v, then
      cov(L, y) = -var(u) < 0 for any T.  Measurement noise in the CURRENT valuation produces a
      negative correlation with no economic reversion whatever.

  So the sign is informative about one of two things and a single cross-section cannot separate
  them.  Three descriptive quantities are reported instead, with what each model predicts:

      b = slope of log MV[Y+H] on log MV[Y]     random walk: 1      reversion: < 1
      sd(F) / sd(L)                             random walk: > 1    reversion: <= 1
      r(L, F)                                   random walk: high   noise: attenuated
""")
for pos in M.POS:
    d = M.load(pos, 'single')
    v = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    L = np.where(v.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy() & v.to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        F = L + y
        ok = np.isfinite(L) & np.isfinite(F) & t
        rows_rev.append(dict(
            pos=pos, horizon=h, n=int(ok.sum()),
            rho_level_target=M.spearman(L[ok], y[ok]),
            pearson_level_target=M.pearson(L[ok], y[ok]),
            slope_future_on_current=X.ols_slope(L[ok], F[ok]),
            sd_current=float(np.std(L[ok])), sd_future=float(np.std(F[ok])),
            sd_ratio=float(np.std(F[ok]) / np.std(L[ok])),
            pearson_current_future=M.pearson(L[ok], F[ok]),
            spearman_current_future=M.spearman(L[ok], F[ok]),
            distinct_values_current=int(pd.Series(d.loc[v, 'mv_season_end_eur']).nunique()),
            tie_mass_current=X.tie_mass(L[ok])))
RV = pd.DataFrame(rows_rev)
M.out('m11_reversion.csv', RV)
LOG(RV.drop(columns=['pearson_level_target']).to_string(
    index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  slope b of the future level on the current level: %.4f - %.4f  (1.0 = random walk)'
          % (RV.slope_future_on_current.min(), RV.slope_future_on_current.max()))
LOG('  sd(future)/sd(current): %.4f - %.4f'
          % (RV.sd_ratio.min(), RV.sd_ratio.max()))
LOG('  the current valuation takes only %d - %d DISTINCT values per cell, so %.1f-%.1f%% of'
          % (RV.distinct_values_current.min(), RV.distinct_values_current.max(),
             100 * RV.tie_mass_current.min(), 100 * RV.tie_mass_current.max()))
LOG('  all row pairs are TIED on it -- the grid is coarse and that is itself a noise source.')

# =============================================================================================
sec('3  THE DISCORDANT SHARE UNDER TIES')
# =============================================================================================
LOG("""
  The first round reported (1 - tau_b)/2 and called it "the share of player pairs the two order
  differently".  That identity holds only without ties.  Here it is recomputed exactly, from the
  pair budget n0 = C + D + n1 + n2 - n3, for every construction cell of the first round.
""")
K = pd.read_csv(os.path.join(M.EVID, 'm07_constructions.csv'))
import _cand as CD
for pos in M.POS:
    d = M.load(pos, 'single')
    byid = {c['id']: c for c in CD.CANDIDATES}
    for _, r in K[(K.pos == pos) & (K.horizon == 1)].iterrows():
        cid, comp = r['id'], r['most_similar_component']
        if cid not in byid or not isinstance(comp, str) or comp not in d.columns:
            continue
        a = CD.build(d, pos, byid[cid]).to_numpy(float)
        b = np.where(M.valid(d, comp).to_numpy(), d[comp].to_numpy(float), np.nan)
        dsh, comparable, tau = X.discordant_exact(a, b)
        rows_tie.append(dict(pos=pos, id=cid, component=comp,
                             reported_1_minus_tau_over_2=float((1 - tau) / 2) if np.isfinite(tau)
                             else np.nan,
                             exact_discordant_share=dsh, comparable_pair_share=comparable,
                             tie_mass_candidate=X.tie_mass(a), tie_mass_component=X.tie_mass(b)))
T = pd.DataFrame(rows_tie)
M.out('m11_ties.csv', T)
T['diff'] = T.reported_1_minus_tau_over_2 - T.exact_discordant_share
LOG(T.sort_values('diff', key=np.abs, ascending=False).head(14).to_string(
    index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the two differ by %.4f to %.4f (median %.4f); the expression OVERSTATES disagreement'
          % (T['diff'].min(), T['diff'].max(), T['diff'].median()))
LOG('  in %d of %d cells, because tied pairs are counted as half-disagreements by it and'
          % (int((T['diff'] > 0).sum()), len(T)))
LOG('  as no disagreement at all by the exact count.')
LOG('  comparable (untied) pairs are only %.3f - %.3f of all pairs.'
          % (T.comparable_pair_share.min(), T.comparable_pair_share.max()))

# =============================================================================================
sec('4  D10 AGAINST THE EXISTING PREVENTED-GOALS METRIC')
# =============================================================================================
LOG("""
  D10 = `xG against per 90` - `Conceded goals per 90`.  If the vendor computes `Prevented goals
  per 90` from exactly those two rates then D10 is an identity and must be dropped.  Tested
  directly rather than inferred from a correlation.
""")
d = M.load('GK', 'single')
xga = np.where(M.valid(d, 'xG against per 90').to_numpy(),
               d['xG against per 90'].to_numpy(float), np.nan)
cg = np.where(M.valid(d, 'Conceded goals per 90').to_numpy(),
              d['Conceded goals per 90'].to_numpy(float), np.nan)
pg = np.where(M.valid(d, 'Prevented goals per 90').to_numpy(),
              d['Prevented goals per 90'].to_numpy(float), np.nan)
diff = (xga - cg) - pg
ok = np.isfinite(diff)
for tol in [1e-6, 1e-3, 1e-2, 0.05, 0.1]:
    rows_gk.append(dict(tolerance=tol, n=int(ok.sum()),
                        share_equal=float((np.abs(diff[ok]) <= tol).mean())))
G = pd.DataFrame(rows_gk)
M.out('m11_d10_identity.csv', G)
LOG(G.to_string(index=False, float_format=lambda v: '%.6f' % v))
LOG('')
LOG('  max |(xGA - CG) - PG| = %.6f ; mean %.6f ; median %.6f'
          % (np.abs(diff[ok]).max(), np.abs(diff[ok]).mean(), np.median(np.abs(diff[ok]))))
LOG('  Pearson r = %.6f ; Spearman rho = %.6f'
          % (M.pearson((xga - cg)[ok], pg[ok]), M.spearman((xga - cg)[ok], pg[ok])))
dsh, cmp_, tau = X.discordant_exact(xga - cg, pg)
LOG('  exact discordant share = %.6f  (comparable pairs %.4f)' % (dsh, cmp_))
LOG('  correlation of the DIFFERENCE with each component: xGA %.4f  CG %.4f'
          % (M.pearson(diff[ok], xga[ok]), M.pearson(diff[ok], cg[ok])))

# =============================================================================================
sec('5  A5 RE-SPECIFIED AGAINST THE PLAYER\'S OWN LEAGUE')
# =============================================================================================
LOG("""
  The approved A5 is the valuation relative to the typical valuation of the player's own LEAGUE,
  not of other leagues sharing its League Tier.  The league is `mv_anchor_comp`, a supporting
  field of the market-value cell: it names the competition the valuation is anchored in, so it is
  the right stratum and it is not itself a candidate input.

  Reference-period rule, stated before measuring.  For a row in season Y the reference is the
  median log valuation of DEVELOPMENT rows of the same league in seasons within [Y-w+1, Y].
  Seasons after Y are never consulted, so the quantity is temporally valid.  Same-season rows of
  OTHER players are contemporaneous cross-sectional context, which is what a market reference is;
  no row ever contributes to a reference used by a season it does not belong to.

  Leagues too thin for a median fall back: league window -> league all prior -> tier x season ->
  tier.  Three windows are measured so the rule is chosen on evidence.
""")
for pos in M.POS:
    d = M.load(pos, 'single')
    g = d.groupby([X.LEAGUE, 'season'], observed=True).size()
    rows_a5.append(dict(pos=pos, leagues=int(d[X.LEAGUE].nunique()),
                        league_seasons=int(len(g)), median_rows=float(g.median()),
                        p25_rows=float(g.quantile(0.25)), min_rows=int(g.min()),
                        share_cells_under_30=float((g < 30).mean())))
A = pd.DataFrame(rows_a5)
M.out('m11_a5_strata.csv', A)
LOG('  stratum sizes of (league x season), which is why a window is needed:')
LOG(A.to_string(index=False, float_format=lambda v: '%.3f' % v))

LOG('')
for pos in M.POS:
    d = M.load(pos, 'single')
    v = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = pd.Series(np.where(v.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan),
                   index=d.index)
    for w in [1, 3, None]:
        ref, rule = X.league_reference(d, window=w, min_n=30)
        feat = lv - ref
        for h in M.HORIZONS:
            t = M.target_mask(d, h)
            y = d['y_%d' % h].to_numpy(float)
            ok = (t & feat.notna()).to_numpy()
            rows_a5m.append(dict(
                pos=pos, window=('all' if w is None else w), horizon=h, n=int(ok.sum()),
                coverage_over_target=float(ok.sum() / max(int(t.sum()), 1)),
                share_league_rule=float((rule[t.to_numpy()].isin(
                    ['league_window', 'league_all_prior'])).mean()),
                share_window_rule=float((rule[t.to_numpy()] == 'league_window').mean()),
                share_tier_fallback=float((rule[t.to_numpy()].isin(
                    ['tier_season', 'tier'])).mean()),
                rho=M.spearman(feat.to_numpy()[ok], y[ok]),
                rho_raw_level=M.spearman(lv.to_numpy()[ok], y[ok]),
                rho_vs_tier_version=np.nan))
A5 = pd.DataFrame(rows_a5m)
M.out('m11_a5_measured.csv', A5)
LOG('  the measured feature, by window (rho is against the target; the raw level is the')
LOG('  component it has to be read against):')
LOG(A5.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
for w in A5.window.unique():
    s = A5[A5.window == w]
    LOG('  window %-3s  league rule used on %.3f-%.3f of rows, tier fallback %.3f-%.3f'
              % (w, s.share_league_rule.min(), s.share_league_rule.max(),
                 s.share_tier_fallback.min(), s.share_tier_fallback.max()))

#  how hard the thinness floor is working, and whether the league version is a different
#  quantity from the tier-and-season version it replaces
sweep, versus = [], []
for pos in M.POS:
    d = M.load(pos, 'single')
    v = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = pd.Series(np.where(v.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan),
                   index=d.index)
    t1 = M.target_mask(d, 1)
    y1 = d['y_1'].to_numpy(float)
    for mn in [10, 20, 30, 50, 100]:
        ref, rule = X.league_reference(d, window=None, min_n=mn)
        f = (lv - ref).to_numpy()
        ok = (t1 & (lv - ref).notna()).to_numpy()
        sweep.append(dict(pos=pos, min_n=mn,
                          share_league=float(rule[t1.to_numpy()].isin(
                              ['league_window', 'league_all_prior']).mean()),
                          coverage=float(ok.sum() / max(int(t1.sum()), 1)),
                          rho_y1=M.spearman(f[ok], y1[ok])))
    #  against the approved tier-and-season version
    ref, _ = X.league_reference(d, window=None, min_n=30)
    league = (lv - ref)
    key = d['tier'].astype('Float64').astype(str) + '|' + d['season'].astype(str)
    tiers = lv - lv.groupby(key).transform('median')
    both = league.notna() & tiers.notna()
    dsh, cmp_, tau = X.discordant_exact(league[both], tiers[both])
    versus.append(dict(pos=pos, n=int(both.sum()),
                       pearson=M.pearson(league[both].to_numpy(), tiers[both].to_numpy()),
                       spearman=M.spearman(league[both].to_numpy(), tiers[both].to_numpy()),
                       exact_discordant_share=dsh, tau_b=tau))
SW = pd.DataFrame(sweep)
VS = pd.DataFrame(versus)
M.out('m11_a5_minn.csv', SW)
M.out('m11_a5_versus_tier.csv', VS)
LOG('')
LOG('  sensitivity to the thinness floor (window = all prior seasons):')
LOG(SW.pivot_table(index='pos', columns='min_n',
                   values='share_league').to_string(float_format=lambda v: '%.3f' % v))
LOG('  ... and the association it produces:')
LOG(SW.pivot_table(index='pos', columns='min_n',
                   values='rho_y1').to_string(float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('  league version against the tier-and-season version it replaces:')
LOG(VS.to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('m11 complete')
LOG.save()
