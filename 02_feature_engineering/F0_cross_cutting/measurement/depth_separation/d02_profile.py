# -*- coding: utf-8 -*-
"""Is the depth-1 stratum large enough and representative enough to carry its own
representation? Composition, left-censoring, target behaviour, residual raggedness
inside the 2-5 stratum, and test-side sizes under the approved 80/20 player split."""
import os, sys, io, pickle, json
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
ROOT = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
def P(*a): print(*a); sys.stdout.flush()
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 300)
f = lambda n: format(int(n), ',')

S = pd.read_parquet(os.path.join(SCR, 'p01_scoreable.parquet')).sort_values(['pid', 'season'])
S['rank'] = S.groupby('pid').cumcount() + 1
S['depth'] = S['rank'].clip(upper=5)
S['n_total'] = S.groupby('pid')['pid'].transform('size')
S['first_season'] = S.groupby('pid').season.transform('min')
DEPTH = S.set_index(['pid', 'season'])[['depth', 'rank', 'pos', 'n_total', 'first_season']]
SCOPE = pickle.load(open(os.path.join(SCR, 'x02_mv.pkl'), 'rb'))['scope']
T = pd.read_csv(os.path.join(ROOT, 'tiers', 'league_tiers.csv'), encoding='utf-8-sig')
TMAP = dict(zip(T.competition, T.tier))

def tv(a, b):
    a = a.value_counts(normalize=True); b = b.value_counts(normalize=True)
    a, b = a.align(b, fill_value=0)
    return float(np.abs(a - b).sum() / 2)

def raggedness(d):
    """Share of observations for which a feature needing k populated slots is undefined."""
    n = len(d); out = {}
    for k in (2, 3, 4, 5):
        out[k] = float((d.depth < k).mean())
    cells = float(d.depth.sum() / (5.0 * n))
    return out, cells

RES = {}

def profile(label, d, season_col, tier_col, pos_col, ycol=None, extra=None):
    P("\n" + "=" * 110)
    P("%s — %s observations / %s players" % (label, f(len(d)), f(d.pid.nunique())))
    P("=" * 110)
    a = d[d.depth == 1]; b = d[d.depth >= 2]
    r_all, c_all = raggedness(d)
    r_b, c_b = raggedness(b)
    P("  STRUCTURAL MISSINGNESS in a unified five-slot vector")
    P("    populated metric cells, whole population      : %.1f%%  (%.1f%% of the matrix empty)"
      % (100 * c_all, 100 * (1 - c_all)))
    P("    populated metric cells, depth 2-5 stratum only: %.1f%%  (%.1f%% empty)"
      % (100 * c_b, 100 * (1 - c_b)))
    P("    a feature needing >= k populated slots is undefined for:")
    for k in (2, 3, 4, 5):
        P("        k=%d : %6.2f%% of all observations | %6.2f%% of the depth 2-5 stratum"
          % (k, 100 * r_all[k], 100 * r_b[k]))
    P("\n  COMPOSITION of the depth-1 stratum against depth 2-5")
    P("    %-34s %14s %14s" % ('', 'depth 1', 'depth 2-5'))
    P("    %-34s %14s %14s" % ('observations', f(len(a)), f(len(b))))
    P("    %-34s %14s %14s" % ('players', f(a.pid.nunique()), f(b.pid.nunique())))
    if 'age' in d:
        for q, nm in ((0.25, 'age p25'), (0.5, 'age median'), (0.75, 'age p75')):
            P("    %-34s %14.1f %14.1f" % (nm, a.age.quantile(q), b.age.quantile(q)))
        P("    %-34s %13.1f%% %13.1f%%" % ('age <= 21', 100 * a.age.le(21).mean(),
                                           100 * b.age.le(21).mean()))
        P("    %-34s %13.1f%% %13.1f%%" % ('age >= 28', 100 * a.age.ge(28).mean(),
                                           100 * b.age.ge(28).mean()))
    P("    %-34s %14.2f %14.2f" % ('mean tier', a[tier_col].mean(), b[tier_col].mean()))
    P("    %-34s %13.1f%% %13.1f%%" % ('tier <= 2', 100 * a[tier_col].le(2).mean(),
                                       100 * b[tier_col].le(2).mean()))
    P("    %-34s %13.1f%% %13.1f%%" % ('tier >= 6', 100 * a[tier_col].ge(6).mean(),
                                       100 * b[tier_col].ge(6).mean()))
    P("    %-34s %14.4f %14s" % ('tier total-variation distance',
                                 tv(a[tier_col], b[tier_col]), '—'))
    P("    %-34s %14.4f %14s" % ('season total-variation distance',
                                 tv(a[season_col], b[season_col]), '—'))
    P("    %-34s %14.4f %14s" % ('position total-variation distance',
                                 tv(a[pos_col], b[pos_col]), '—'))
    if ycol:
        P("    %-34s %14.4f %14.4f" % ('target mean', a[ycol].mean(), b[ycol].mean()))
        P("    %-34s %14.4f %14.4f" % ('target sd', a[ycol].std(), b[ycol].std()))
    P("\n  LEFT CENSORING — is a depth-1 observation really a player without history?")
    P("    depth-1 observations in season 2015 (window opens): %s (%.1f%% of the stratum)"
      % (f((a[season_col] == 2015).sum()), 100 * (a[season_col] == 2015).mean()))
    P("    depth-1 observations whose player's panel career starts in 2015: %s (%.1f%%)"
      % (f((a.first_season == 2015).sum()), 100 * (a.first_season == 2015).mean()))
    if 'age' in d:
        cen = a[a[season_col] == 2015]
        P("    of those 2015 rows: median age %.1f | share aged >= 24: %.1f%%"
          % (cen.age.median() if len(cen) else np.nan,
             100 * cen.age.ge(24).mean() if len(cen) else np.nan))
        P("    depth-1 rows aged >= 24 anywhere in the stratum: %s (%.1f%%) — these have"
          " a professional history the panel cannot see"
          % (f(a.age.ge(24).sum()), 100 * a.age.ge(24).mean()))
    P("\n  IS THE DEPTH-1 STRATUM TERMINAL OR TRANSITIONAL?")
    P("    depth-1 observations whose player never reaches a second eligible season: %s (%.1f%%)"
      % (f((a.n_total == 1).sum()), 100 * (a.n_total == 1).mean()))
    P("    depth-1 observations whose player does acquire history later       : %s (%.1f%%)"
      % (f((a.n_total > 1).sum()), 100 * (a.n_total > 1).mean()))
    RES[label] = dict(obs=len(d), players=int(d.pid.nunique()),
                      obs_d1=len(a), players_d1=int(a.pid.nunique()),
                      cells_all=c_all, cells_multi=c_b, ragged_all=r_all, ragged_multi=r_b)
    return a, b

# ================================================================ market value
MV = pickle.load(open(os.path.join(SCR, 'y01_mv.pkl'), 'rb'))
MVD = {}
for H in (1, 2, 3):
    k = MV[H].copy(); k['pid'] = k.pid.astype(str)
    k = k.join(DEPTH, on=['pid', 'year'])
    k = k[k.depth.notna()].copy(); k['depth'] = k.depth.astype(int)
    k['tier'] = k.raw_league.map(TMAP)
    MVD[H] = k
    profile('Market value +%dy' % H, k, 'year', 'tier', 'pos', ycol='y')

# ================================================================ destination
D = pd.read_parquet(os.path.join(SCR, 'w05_dest_final.parquet'))
D['pid'] = D.pid.astype(str)
D = D[D.src_comp.isin(SCOPE) & D.dest_comp.isin(SCOPE)].copy()
D = D.rename(columns={'depth': 'depth_asbuilt', 'pos': 'pos_dest'})
D = D.join(DEPTH, on=['pid', 'src_season'])
D = D[D.depth.notna()].copy(); D['depth'] = D.depth.astype(int)
profile('Destination performance', D, 'src_season', 'dest_tier', 'pos_dest')
P("\n  destination-specific composition:")
a, b = D[D.depth == 1], D[D.depth >= 2]
for col in ('kind', 'is_return', 'exact_pair'):
    P("    %-14s depth1 %s" % (col, a[col].value_counts(normalize=True).round(3).to_dict()))
    P("    %-14s depth2+ %s" % ('', b[col].value_counts(normalize=True).round(3).to_dict()))
P("    destination minutes: depth1 median %.0f | depth2-5 median %.0f"
  % (a.dest_min.median(), b.dest_min.median()))

# ================================================================ cell sizes
P("\n" + "=" * 110)
P("CELL SIZES UNDER THE PROPOSED SEPARATION — development and test sides of the 80/20 player split")
P("=" * 110)
P("%-26s %-5s %10s %10s | %10s %10s | %10s %10s"
  % ('cell', 'pos', 'obs d1', 'players d1', 'dev obs', 'test obs', 'dev plyr', 'test plyr'))
rows = []
def cells(label, d, poscol, positions):
    for p in positions:
        q = d[(d[poscol] == p) & (d.depth == 1)]
        if not len(q): continue
        npl = q.pid.nunique()
        # the split is by player at 80/20; expected sizes scale with the player share
        te_pl = int(round(0.2 * npl))
        te_obs = int(round(0.2 * len(q)))
        rows.append(dict(cell=label, pos=p, obs=len(q), players=npl,
                         dev_obs=len(q) - te_obs, test_obs=te_obs,
                         dev_pl=npl - te_pl, test_pl=te_pl))
        P("%-26s %-5s %10s %10s | %10s %10s | %10s %10s"
          % (label, p, f(len(q)), f(npl), f(len(q) - te_obs), f(te_obs),
             f(npl - te_pl), f(te_pl)))
for H in (1, 2, 3):
    cells('Market value +%dy' % H, MVD[H], 'pos', ['GK', 'DEF', 'MID', 'FWD'])
cells('Destination', D, 'pos_dest', ['GK', 'DEF', 'MID', 'ATT'])
pd.DataFrame(rows).to_csv(os.path.join(SCR, 'd02_cells.csv'), index=False, encoding='utf-8')
json.dump(RES, io.open(os.path.join(SCR, 'd02_profile.json'), 'w', encoding='utf-8'),
          indent=1, default=float)
P("\nwrote d02_cells.csv, d02_profile.json")
