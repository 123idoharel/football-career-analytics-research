# -*- coding: utf-8 -*-
"""INVESTIGATION M02 (brief sections 4 and 5) - is the single/multi separation still justified, and
could the two settings be unified later if we decided to?

Section 4 is an assessment of the constructed populations. Section 5 is a feasibility question about a
merge that is NOT performed. No model is trained, no feature is generated and no dataset is altered.

Produces, per objective family x position x setting:
  observations, unique players, development and held-out test sizes
  observations with valid targets, per horizon (market value) and per target (destination)
  the effective population under repeated observations of one player
  target distributions and diversity
  raw input dimensionality against the development population
  the sparse cells
and, for section 5:
  schema compatibility between the single and multi datasets
  whether single observations fit the multi schema without loss
  what a merge would require, and what the split assignment would do

Writes investigation/out/m02_*.csv
READ-ONLY on every source.
"""
import os, sys, glob, json
import pandas as pd, numpy as np
import pyarrow.parquet as pq

STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(STG, 'data'); MAN = os.path.join(STG, 'manifests')
REF  = os.path.join(STG, 'reference'); OUT = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

SPEC = json.load(open(os.path.join(STG, 'STAGE_01_INPUT_SPECIFICATION.json'), encoding='utf-8'))
SPL = pd.read_csv(os.path.join(REF, 'split_assignment.csv'), encoding='utf-8-sig')
SPLIT = {(g, p): s for g, p, s in zip(SPL.group, SPL.pid, SPL.split)}
P("=== 0. the split assignment ===")
rec('(group, player) rows carrying a split assignment', len(SPL))
rec('  distinct split groups', int(SPL.group.nunique()), ' '.join(sorted(SPL.group.unique())))
for g, s in SPL.groupby('group'):
    rec('  %-24s players' % g, s.pid.nunique(),
        'development %s / test %s'
        % (F(int((s.split == 'development').sum())), F(int((s.split == 'test').sum()))))

ROWS = []
for fam in ('market_value', 'destination_performance', 'classification_A', 'classification_B'):
    for f in sorted(glob.glob(os.path.join(DATA, fam, '*.parquet'))):
        b = os.path.basename(f)[:-8]; pos, setting = b.split('_')
        have = list(pq.ParquetFile(f).schema.names)
        key = '%s|%s|%s' % (fam, pos, setting)
        # the specification now carries named blocks per cell; n_inputs here means the approved
        # raw predictive block, which is what the sufficiency ratios were always computed on
        _spec = SPEC.get(key, {})
        inputs = [c for c in _spec.get('predictive_inputs', []) if c in have]
        tcols = [c for c in have if c.startswith('y_') or c in ('final_class',)]
        need = sorted(set(['pid', 'split'] + tcols
                          + [c for c in ('n_obs_seasons', 'season_s', 'season',
                                         'ctx_tier_change', 'depth') if c in have]))
        d = pd.read_parquet(f, columns=need)
        sp = d.split
        dev = sp.astype(str).str.lower().str.startswith('dev')
        ROWS.append({'family': fam, 'pos': pos, 'setting': setting,
                     'observations': len(d), 'players': d.pid.nunique(),
                     'dev_obs': int(dev.sum()), 'dev_players': d[dev].pid.nunique(),
                     'test_obs': int((~dev).sum()), 'test_players': d[~dev].pid.nunique(),
                     'obs_per_player': round(len(d) / max(d.pid.nunique(), 1), 2),
                     'n_inputs': len(inputs), 'n_targets': len(tcols),
                     'dev_obs_per_input': round(int(dev.sum()) / max(len(inputs), 1), 2),
                     'dev_players_per_input': round(d[dev].pid.nunique() / max(len(inputs), 1), 2),
                     'file': os.path.relpath(f, STG)})
T = pd.DataFrame(ROWS)
T.to_csv(os.path.join(OUT, 'm02_cell_sizes.csv'), index=False, encoding='utf-8-sig')

P("\n=== 1. every cell: observations, players, development and test ===")
P(T[['family', 'pos', 'setting', 'observations', 'players', 'dev_obs', 'dev_players',
     'test_obs', 'test_players', 'obs_per_player', 'n_inputs', 'dev_obs_per_input',
     'dev_players_per_input']].to_string(index=False))

P("\n=== 2. market value: each position, setting and horizon ===")
MV = []
for f in sorted(glob.glob(os.path.join(DATA, 'market_value', '*.parquet'))):
    b = os.path.basename(f)[:-8]; pos, setting = b.split('_')
    have = list(pq.ParquetFile(f).schema.names)
    ys = [c for c in have if c.startswith('y_')]
    d = pd.read_parquet(f, columns=['pid', 'split'] + ys)
    sp = d.split
    dev = sp.astype(str).str.lower().str.startswith('dev')
    for y in ys:
        ok = d[y].notna()
        MV.append({'pos': pos, 'setting': setting, 'horizon': y,
                   'observations': len(d), 'with_target': int(ok.sum()),
                   'coverage_pct': round(100.0 * ok.mean(), 2),
                   'players_with_target': d[ok].pid.nunique(),
                   'dev_with_target': int((ok & dev).sum()),
                   'dev_players_with_target': d[ok & dev].pid.nunique(),
                   'test_with_target': int((ok & ~dev).sum()),
                   'target_sd': round(float(d.loc[ok, y].std()), 4),
                   'target_p05': round(float(d.loc[ok, y].quantile(.05)), 4),
                   'target_p50': round(float(d.loc[ok, y].quantile(.50)), 4),
                   'target_p95': round(float(d.loc[ok, y].quantile(.95)), 4)})
MV = pd.DataFrame(MV)
P(MV.to_string(index=False))
MV.to_csv(os.path.join(OUT, 'm02_mv_horizons.csv'), index=False, encoding='utf-8-sig')
rec('market-value position x setting x horizon cells', len(MV))
rec('  with fewer than 500 observations carrying the target',
    int((MV.with_target < 500).sum()))
rec('  with fewer than 500 DEVELOPMENT observations carrying the target',
    int((MV.dev_with_target < 500).sum()))
rec('  with fewer than 1,000 development observations', int((MV.dev_with_target < 1000).sum()))
rec('  whose development observations are fewer than the input columns',
    int((MV.dev_with_target < MV.pos.map(
        dict(zip(T[T.family == 'market_value'].pos, T[T.family == 'market_value'].n_inputs)))).sum()))

P("\n=== 3. destination performance: each position, setting and individual target ===")
DP = []
for f in sorted(glob.glob(os.path.join(DATA, 'destination_performance', '*.parquet'))):
    b = os.path.basename(f)[:-8]; pos, setting = b.split('_')
    have = list(pq.ParquetFile(f).schema.names)
    ys = [c for c in have if c.startswith('y_')]
    need = ['pid', 'split'] + ys + [c for c in ('ctx_tier_change',) if c in have]
    d = pd.read_parquet(f, columns=need)
    sp = d.split
    dev = sp.astype(str).str.lower().str.startswith('dev')
    tc = pd.to_numeric(d.ctx_tier_change, errors='coerce') if 'ctx_tier_change' in d else None
    for y in ys:
        ok = d[y].notna()
        r = {'pos': pos, 'setting': setting, 'target': y[2:],
             'observations': len(d), 'with_target': int(ok.sum()),
             'coverage_pct': round(100.0 * ok.mean(), 2),
             'players_with_target': d[ok].pid.nunique(),
             'dev_with_target': int((ok & dev).sum()),
             'dev_players_with_target': d[ok & dev].pid.nunique(),
             'test_with_target': int((ok & ~dev).sum()),
             'target_sd': round(float(d.loc[ok, y].std()), 4),
             'distinct_values': int(d.loc[ok, y].nunique())}
        if tc is not None:
            r['dev_upward'] = int((ok & dev & (tc < 0)).sum())
            r['dev_same_tier'] = int((ok & dev & (tc == 0)).sum())
            r['dev_downward'] = int((ok & dev & (tc > 0)).sum())
        DP.append(r)
DP = pd.DataFrame(DP)
DP.to_csv(os.path.join(OUT, 'm02_dp_targets.csv'), index=False, encoding='utf-8-sig')
P(DP.groupby(['pos', 'setting']).agg(
    targets=('target', 'size'), obs=('observations', 'first'),
    min_with_target=('with_target', 'min'), max_with_target=('with_target', 'max'),
    min_dev=('dev_with_target', 'min'), min_dev_players=('dev_players_with_target', 'min'),
    min_test=('test_with_target', 'min')).to_string())
rec('destination position x setting x target cells', len(DP))
rec('  with fewer than 500 observations carrying the target', int((DP.with_target < 500).sum()))
rec('  with fewer than 500 DEVELOPMENT observations', int((DP.dev_with_target < 500).sum()))
rec('  with fewer than 1,000 development observations', int((DP.dev_with_target < 1000).sum()))
rec('  with fewer than 2,000 development observations', int((DP.dev_with_target < 2000).sum()))
if 'dev_upward' in DP.columns:
    rec('  whose development UPWARD transitions number fewer than 500',
        int((DP.dev_upward < 500).sum()))
    rec('  whose development upward transitions number fewer than 200',
        int((DP.dev_upward < 200).sum()))
    P("\n  the directional development population per cell, taking the sparsest target:")
    P(DP.groupby(['pos', 'setting']).agg(dev_upward=('dev_upward', 'min'),
                                         dev_same=('dev_same_tier', 'min'),
                                         dev_downward=('dev_downward', 'min')).to_string())

P("\n=== 4. the single setting against the multi setting, side by side ===")
for fam in ('market_value', 'destination_performance'):
    S = T[T.family == fam].pivot_table(index='pos', columns='setting',
                                       values=['observations', 'dev_obs', 'dev_players',
                                               'test_obs', 'n_inputs'], aggfunc='first')
    P("\n  %s:" % fam); P(S.to_string())
    tot = T[T.family == fam]
    sg = tot[tot.setting == 'single']; mt = tot[tot.setting == 'multi']
    rec('%s single-setting observations' % fam, int(sg.observations.sum()),
        '%.1f%% of the family' % (100.0 * sg.observations.sum() / tot.observations.sum()))
    rec('%s multi-setting observations' % fam, int(mt.observations.sum()))
    rec('  unified, the family would hold', int(tot.observations.sum()),
        'in 4 datasets instead of 8')

P("\n=== 5. the effective population under repeated observations ===")
EFF = []
for f in sorted(glob.glob(os.path.join(DATA, '*', '*.parquet'))):
    fam = os.path.basename(os.path.dirname(f))
    if fam == '_core': continue
    b = os.path.basename(f)[:-8]; pos, setting = b.split('_')
    d = pd.read_parquet(f, columns=['pid'])
    n = d.pid.value_counts()
    EFF.append({'family': fam, 'pos': pos, 'setting': setting, 'observations': len(d),
                'players': len(n), 'max_obs_one_player': int(n.max()),
                'median_obs_per_player': float(n.median()),
                'effective_n_kish': round(float(n.sum() ** 2 / (n ** 2).sum()), 1),
                'effective_pct_of_obs': round(100.0 * (n.sum() ** 2 / (n ** 2).sum()) / len(d), 1)})
EFF = pd.DataFrame(EFF)
P(EFF.to_string(index=False))
EFF.to_csv(os.path.join(OUT, 'm02_effective_n.csv'), index=False, encoding='utf-8-sig')
P("\n  the Kish effective n treats repeated observations of one player as partially redundant;")
P("  it is a structural measure of the population, not a statement about any model.")

# ---------------------------------------------------------------- section 5: merge feasibility
P("\n=== 6. section 5 - could the two settings be unified later? ===")
COMP = []
for fam in ('market_value', 'destination_performance', 'classification_A', 'classification_B'):
    for pos in ('DEF', 'FWD', 'GK', 'MID'):
        fs = os.path.join(DATA, fam, '%s_single.parquet' % pos)
        fm = os.path.join(DATA, fam, '%s_multi.parquet' % pos)
        if not (os.path.exists(fs) and os.path.exists(fm)): continue
        ss = pq.ParquetFile(fs).schema_arrow; sm = pq.ParquetFile(fm).schema_arrow
        cs, cm = set(ss.names), set(sm.names)
        shared = cs & cm
        tmis = [n for n in sorted(shared) if str(ss.field(n).type) != str(sm.field(n).type)]
        only_s = sorted(cs - cm)
        only_m = sorted(cm - cs)
        slotlike = [c for c in only_m if c.endswith(('_s2', '_s3', '_s4', '_s5'))
                    or c.startswith(('slot_s', 'g1', 'g2', 'g3', 'g4'))
                    or c in ('span_years', 'n_gap_years')]
        COMP.append({'family': fam, 'pos': pos, 'single_cols': len(cs), 'multi_cols': len(cm),
                     'shared': len(shared), 'only_single': len(only_s), 'only_multi': len(only_m),
                     'only_multi_that_is_slot_or_gap_structure': len(slotlike),
                     'only_multi_other': len(only_m) - len(slotlike),
                     'type_mismatches_on_shared_columns': len(tmis),
                     'only_single_list': '|'.join(only_s)[:300],
                     'only_multi_other_list': '|'.join([c for c in only_m
                                                        if c not in slotlike])[:300],
                     'type_mismatch_list': '|'.join(tmis)[:300]})
COMP = pd.DataFrame(COMP)
P(COMP[['family', 'pos', 'single_cols', 'multi_cols', 'shared', 'only_single', 'only_multi',
        'only_multi_that_is_slot_or_gap_structure', 'only_multi_other',
        'type_mismatches_on_shared_columns']].to_string(index=False))
COMP.to_csv(os.path.join(OUT, 'm02_schema_compatibility.csv'), index=False, encoding='utf-8-sig')
rec('family x position pairs compared', len(COMP))
rec('  where a column exists ONLY in the single dataset', int((COMP.only_single > 0).sum()))
rec('  where the extra multi columns are not slot or gap structure',
    int((COMP.only_multi_other > 0).sum()))
rec('  with a type mismatch on a shared column',
    int((COMP.type_mismatches_on_shared_columns > 0).sum()))
for r in COMP.itertuples():
    if r.only_single_list or r.only_multi_other_list or r.type_mismatch_list:
        P("    %-24s %-4s only_single=[%s] only_multi_other=[%s] type_mismatch=[%s]"
          % (r.family, r.pos, r.only_single_list, r.only_multi_other_list, r.type_mismatch_list))

P("\n  would the split assignment survive a merge?")
# the split is assigned per (split group, player), so a conflict is only meaningful inside one group
GRP = {'classification_A': 'classification', 'classification_B': 'classification',
       'market_value': 'market_value', 'destination_performance': 'destination_performance'}
pl = {}
for f in sorted(glob.glob(os.path.join(DATA, '*', '*.parquet'))):
    fam = os.path.basename(os.path.dirname(f))
    if fam == '_core': continue
    d = pd.read_parquet(f, columns=['pid', 'split'])
    for p, s in zip(d.pid, d.split):
        k = (GRP.get(fam, fam), p)
        if k in pl and pl[k] != s: pl[k] = 'CONFLICT'
        else: pl.setdefault(k, s)
rec('distinct (split group, player) pairs across all 32 datasets', len(pl))
rec('  pairs assigned to two different splits', int(sum(1 for v in pl.values()
                                                        if v == 'CONFLICT')),
    'must be 0 - the split is a pure function of the group and the player key, so merging the two '
    'settings of one objective cannot move a single player across the boundary')

P("\n  do the single and multi datasets of one cell ever share a player?")
for fam in ('market_value', 'destination_performance'):
    ov = 0; obs = 0
    for pos in ('DEF', 'FWD', 'GK', 'MID'):
        a = set(pd.read_parquet(os.path.join(DATA, fam, '%s_single.parquet' % pos),
                                columns=['pid']).pid)
        b = set(pd.read_parquet(os.path.join(DATA, fam, '%s_multi.parquet' % pos),
                                columns=['pid']).pid)
        ov += len(a & b)
    rec('%s players appearing in both settings' % fam, ov,
        'one player can hold a depth-1 season and a depth-2+ season')

P("\n  observation-id overlap, which would decide whether a merge double-counts anything:")
for fam in ('market_value', 'destination_performance'):
    ids = set(); dup = 0; tot = 0
    for f in sorted(glob.glob(os.path.join(DATA, fam, '*.parquet'))):
        if 'obs_id' not in pq.ParquetFile(f).schema.names: continue
        v = pd.read_parquet(f, columns=['obs_id']).obs_id
        tot += len(v); dup += len(ids & set(v)); ids |= set(v)
    rec('%s observation ids across its 8 datasets' % fam, tot,
        '%s distinct, %s appearing in more than one dataset' % (F(len(ids)), F(dup)))

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'm02_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote m02_checks.csv and the supporting tables")
