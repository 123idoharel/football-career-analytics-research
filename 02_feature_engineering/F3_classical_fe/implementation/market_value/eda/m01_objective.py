# -*- coding: utf-8 -*-
"""
m01 -- the objective, established by measurement rather than by assertion.

What the prediction question is, what the targets are and how they relate to the current
season-end valuation, who is in the population, how the three horizons differ in coverage, and
what raw information is available.  Development rows only.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

L = M.Log('_m01.log')
L.head('m01  --  THE MARKET-VALUE OBJECTIVE')

# ---------------------------------------------------------------------------------------------
L.sec('1  THE EIGHT CELLS')
# ---------------------------------------------------------------------------------------------
rows = []
for setting in ['single', 'multi']:
    for pos in M.POS:
        c = M.cell(pos, setting)
        d = M.load(pos, setting)
        full = pd.read_parquet(os.path.join(M.ENR, 'data', 'market_value',
                                            '%s_%s.parquet' % (pos, setting)))
        rows.append(dict(
            setting=setting, pos=pos, rows_total=len(full),
            rows_development=len(d), rows_test=int((full.split == 'test').sum()),
            players_total=full.pid.nunique(), players_development=d.pid.nunique(),
            candidate_inputs=len(M.inputs(pos, setting)),
            metrics=len(M.metrics(pos, setting)),
            schema_columns=c['schema_columns']))
CELLS = pd.DataFrame(rows)
M.out('m01_cells.csv', CELLS)
L(CELLS.to_string(index=False))
L('')
L('  totals: %d rows, %d development, %d test' % (
    CELLS.rows_total.sum(), CELLS.rows_development.sum(), CELLS.rows_test.sum()))
L('  single-season only: %d rows, %d development, %d players' % (
    CELLS[CELLS.setting == 'single'].rows_total.sum(),
    CELLS[CELLS.setting == 'single'].rows_development.sum(),
    CELLS[CELLS.setting == 'single'].players_total.sum()))

# ---------------------------------------------------------------------------------------------
L.sec('2  THE SPLIT -- player-grouped, verified disjoint')
# ---------------------------------------------------------------------------------------------
for pos in M.POS:
    full = pd.read_parquet(os.path.join(M.ENR, 'data', 'market_value', '%s_single.parquet' % pos))
    dev = set(full.loc[full.split == 'development', 'pid'])
    tst = set(full.loc[full.split == 'test', 'pid'])
    L('  %-4s development %5d players · test %5d players · overlap %d · test share %.4f'
      % (pos, len(dev), len(tst), len(dev & tst), (full.split == 'test').mean()))

# ---------------------------------------------------------------------------------------------
L.sec('3  THE TARGET DEFINITION, RE-DERIVED')
# ---------------------------------------------------------------------------------------------
L('  y_H = log(MV at anchor season + H) - log(MV at anchor season).')
L('  The baseline is the ANCHOR season-end valuation, which is also the candidate input')
L('  `mv_season_end_eur`.  Both identities are checked below on development rows.')
L('')
tgt = []
for pos in M.POS:
    d = M.load(pos, 'single')
    same = np.isclose(d.mv_season_end_eur.astype(float), d.mv_anchor_eur.astype(float),
                      rtol=0, atol=0.5, equal_nan=True)
    L('  %-4s mv_season_end_eur == mv_anchor_eur on %.6f of rows' % (pos, same.mean()))
    for h in M.HORIZONS:
        m = M.target_mask(d, h)
        lhs = d.loc[m, 'y_%d' % h].to_numpy(float)
        rhs = (np.log(d.loc[m, 'mv_t%d_eur' % h].to_numpy(float))
               - np.log(d.loc[m, 'mv_anchor_eur'].to_numpy(float)))
        err = float(np.nanmax(np.abs(lhs - rhs))) if len(lhs) else np.nan
        tgt.append(dict(pos=pos, horizon=h, n=int(m.sum()), max_abs_error=err))
T = pd.DataFrame(tgt)
M.out('m01_target_identity.csv', T)
L('')
L('  y_H reproduced from the absolute valuations, maximum absolute error:')
L('    ' + '  '.join('+%dy %.2e' % (h, T[T.horizon == h].max_abs_error.max()) for h in M.HORIZONS))

# ---------------------------------------------------------------------------------------------
L.sec('4  COVERAGE BY HORIZON -- the population shrinks with the horizon')
# ---------------------------------------------------------------------------------------------
cov = []
for setting in ['single', 'multi']:
    for pos in M.POS:
        d = M.load(pos, setting)
        r = dict(setting=setting, pos=pos, development_rows=len(d))
        for h in M.HORIZONS:
            m = M.target_mask(d, h)
            r['n_t%d' % h] = int(m.sum())
            r['share_t%d' % h] = round(float(m.mean()), 4)
            r['players_t%d' % h] = int(d.loc[m, 'pid'].nunique())
        r['n_all_three'] = int((M.target_mask(d, 1) & M.target_mask(d, 2)
                                & M.target_mask(d, 3)).sum())
        r['n_none'] = int((~(M.target_mask(d, 1) | M.target_mask(d, 2)
                             | M.target_mask(d, 3))).sum())
        cov.append(r)
COV = pd.DataFrame(cov)
M.out('m01_coverage.csv', COV)
L(COV.to_string(index=False))

L('')
L('  Nesting: is a later horizon always a subset of an earlier one?')
for pos in M.POS:
    d = M.load(pos, 'single')
    m1, m2, m3 = (M.target_mask(d, h) for h in M.HORIZONS)
    L('    %-4s t2 without t1 %4d · t3 without t2 %4d · t3 without t1 %4d'
      % (pos, int((m2 & ~m1).sum()), int((m3 & ~m2).sum()), int((m3 & ~m1).sum())))

# ---------------------------------------------------------------------------------------------
L.sec('5  THE POPULATION')
# ---------------------------------------------------------------------------------------------
pop = []
for pos in M.POS:
    d = M.load(pos, 'single')
    s = d.groupby('season').size()
    pop.append(dict(pos=pos, seasons='%d-%d' % (d.season.min(), d.season.max()),
                    n_seasons=d.season.nunique(),
                    rows_per_season_min=int(s.min()), rows_per_season_max=int(s.max()),
                    obs_per_player=round(float(len(d) / d.pid.nunique()), 2),
                    age_p01=float(np.nanquantile(d.age, 0.01)),
                    age_median=float(np.nanmedian(d.age)),
                    age_p99=float(np.nanquantile(d.age, 0.99)),
                    tier_1_share=round(float((d.tier == 1).mean()), 4),
                    n_tiers=int(d.tier.nunique())))
POP = pd.DataFrame(pop)
M.out('m01_population.csv', POP)
L(POP.to_string(index=False))

L('')
L('  Anchor-season distribution of the single-season development rows (all positions):')
allrows = pd.concat([M.load(p, 'single')[['season']] for p in M.POS])
sc = allrows.season.value_counts().sort_index()
for s, n in sc.items():
    L('    %d  %6d  %s' % (s, n, '#' * int(60.0 * n / sc.max())))

# ---------------------------------------------------------------------------------------------
L.sec('6  THE CANDIDATE RAW INFORMATION, BY CATEGORY')
# ---------------------------------------------------------------------------------------------
inv = []
for pos in M.POS:
    names = M.inputs(pos, 'single')
    cat = pd.Series([M.category_of(n) for n in names]).value_counts()
    r = dict(pos=pos, total=len(names))
    for k in ['professional', 'economic', 'exposure', 'context', 'age', 'physical', 'injury',
              'role']:
        r[k] = int(cat.get(k, 0))
    inv.append(r)
INV = pd.DataFrame(inv)
M.out('m01_inventory.csv', INV)
L(INV.to_string(index=False))
L('')
L('  The twelve non-metric inputs are identical across positions except `pos_primary`,')
L('  which is a candidate input on outfield positions and supporting information on GK.')

# ---------------------------------------------------------------------------------------------
L.sec('7  WHAT IS PROHIBITED, AND IS IT REACHABLE?')
# ---------------------------------------------------------------------------------------------
for pos in M.POS:
    c = M.cell(pos, 'single')
    bad = sorted(set(c['prohibited']) & set(c['predictive_inputs']))
    L('  %-4s prohibited %-2d  %s' % (pos, len(c['prohibited']), ', '.join(c['prohibited'])))
    L('       reachable from predictive_inputs: %s' % (bad if bad else 'none'))

# ---------------------------------------------------------------------------------------------
L.sec('8  COMPLETENESS OF THE TWO ECONOMIC INPUTS')
# ---------------------------------------------------------------------------------------------
econ = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for n in M.ECONOMIC:
        v = pd.to_numeric(d[n], errors='coerce')
        econ.append(dict(pos=pos, field=n, coverage=round(float(v.notna().mean()), 4),
                         zero_or_negative=int((v <= 0).sum()),
                         median_eur=float(np.nanmedian(v)),
                         p99_eur=float(np.nanquantile(v, 0.99))))
E = pd.DataFrame(econ)
M.out('m01_economic.csv', E)
L(E.to_string(index=False))
if 'mv_season_start_source' in M.load('MID', 'single').columns:
    L('')
    for pos in M.POS:
        d = M.load(pos, 'single')
        src = d.mv_season_start_source.astype(str).value_counts(normalize=True)
        L('  %-4s season-start value sourced: %s' % (
            pos, ' · '.join('%s %.3f' % (k, v) for k, v in src.items())))

L('')
L('=' * 104)
L('   m01 complete')
L('=' * 104)
L.save()
