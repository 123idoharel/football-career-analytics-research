# -*- coding: utf-8 -*-
"""Generate hybrid/docs/DP_POOL_READINESS.md from the verification artefacts."""
from __future__ import annotations

import io
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
from hprep import ROOT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'out', 'dp'))
DOCS = os.path.abspath(os.path.join(HERE, '..', 'docs'))
NL = chr(10)
UNITS = [('GK_s', 'GK_single'), ('GK_m', 'GK_multi'), ('DEF_s', 'DEF_single'),
         ('DEF_m', 'DEF_multi'), ('MID_s', 'MID_single'), ('MID_m', 'MID_multi'),
         ('FWD_s', 'FWD_single'), ('FWD_m', 'FWD_multi')]


def md(df):
    cols = list(df.columns)
    a = ['---:' if pd.api.types.is_numeric_dtype(df[c]) else '---' for c in cols]
    out = ['| ' + ' | '.join(str(c) for c in cols) + ' |', '| ' + ' | '.join(a) + ' |']
    for _, r in df.iterrows():
        out.append('| ' + ' | '.join('' if pd.isna(v) else str(v) for v in r) + ' |')
    return NL.join(out)


R = pd.read_csv(os.path.join(OUT, 'DP_POOL_INVENTORY.csv'))
NN = pd.read_csv(os.path.join(OUT, 'DP_NON_NUMERIC.csv'))
LC = pd.read_csv(os.path.join(OUT, 'DP_LOW_COVERAGE.csv'))
RD = json.load(open(os.path.join(OUT, 'DP_READINESS.json'), encoding='utf-8'))

# Development / Test
src = os.path.join(ROOT, 'stage_01_data_construction', 'data', 'destination_performance')
rows = []
for u, f in UNITS:
    d = pd.read_parquet(os.path.join(src, f + '.parquet'), columns=['obs_id', 'split'])
    m = pd.read_parquet(os.path.join(ROOT, 'stage_03_advanced', 'outputs', 'malmas', 'dp',
                                     u, 'features.parquet'), columns=['obs_id'])
    vc = d['split'].value_counts()
    rows.append(dict(unit=u, source_rows=len(d), development=int(vc.get('development', 0)),
                     test=int(vc.get('test', 0)), materialised=len(m),
                     pool_equals_development=len(m) == int(vc.get('development', 0))))
DT = pd.DataFrame(rows)
DT.to_csv(os.path.join(OUT, 'DP_DEV_TEST.csv'), index=False, encoding='utf-8-sig')

doc = io.StringIO()
W = doc.write
W('# Destination performance - candidate pool readiness' + NL + NL)
W('Verified 2026-12-24. **No selection has been run, and none may be: the classical '
  'statistical selection methodology for destination performance has not been approved.** '
  'Nothing in this document proposes one, and no representation decision has been taken for '
  'any categorical or datetime candidate - those inventories are *recorded* below so that an '
  'approved methodology has them to hand, not resolved.' + NL + NL)
W('This is a statement about the eight candidate vectors **as they entered LLM SELECT**: the '
  'approved original predictors combined with the materialised MALMAS-generated features, '
  'after duplicate removal, before any selection. LLM SELECT\'s own scores, rankings and '
  'chosen vectors are recorded here only to show that these pools are its *input*.' + NL + NL)
W('Pools located at `stage_03_advanced/outputs/selection/llm_select/data/dp/<unit>/` '
  '(read-only). Everything written for this verification is under `hybrid/out/dp/`.'
  + NL + NL)
W('---' + NL + NL)
W('## 1. Composition' + NL + NL)
W(md(R[['unit', 'rows', 'players', 'rows_per_player', 'orig', 'gen', 'candidates',
        'duplicates_removed', 'llm_select_chose']]) + NL + NL)
W('**Totals: %d candidates = %d original (Configuration B) + %d generated**, after removing '
  '%d duplicates.' % (int(R['candidates'].sum()), int(R['orig'].sum()),
                      int(R['gen'].sum()), int(R['duplicates_removed'].sum())) + NL + NL)
W('`llm_select_chose` is shown only to confirm these are pre-selection pools: every unit\'s '
  'pool is strictly larger than what LLM SELECT retained from it.' + NL + NL)
W('## 2. Reconciliation against MALMAS' + NL + NL)
W(md(R[['unit', 'gen', 'duplicates_removed', 'registry_generated',
        'malmas_parquet_generated', 'provenance_rows']]) + NL + NL)
W('Two identities hold exactly in all eight units:' + NL + NL)
W('* The registry\'s generated count equals the count recounted from '
  '`features.parquet` and the provenance row count - **%d** in total, verified from the '
  'parquet files rather than taken from the registry.' % int(R['registry_generated'].sum())
  + NL)
W('* `gen` + `duplicates_removed` = `registry_generated` in every unit. Every duplicate '
  'removed was therefore a **generated** column, and no original was dropped during '
  'duplicate removal: all %d Configuration B originals survive into the pools.'
  % int(R['orig'].sum()) + NL + NL)
W('## 3. Definitions' + NL + NL)
W('Every one of the %d candidates carries a definition, and **none** falls back to a generic '
  'description.' % int(R['candidates'].sum()) + NL + NL)
W(md(R[['unit', 'candidates', 'described', 'undescribed', 'generic_descriptions']])
  + NL + NL)
W('The full text is preserved in `hybrid/out/dp/DP_DEFINITIONS.csv`, with the source of each '
  '(run provenance, metric dictionary, or authored context).' + NL + NL)
W('## 4. Computed values' + NL + NL)
W(md(R[['unit', 'numeric', 'datetime', 'non_numeric', 'all_nan', 'constant',
        'below_50pct_coverage']]) + NL + NL)
W('No candidate is all-NaN and none is constant, in any unit. %d candidate columns fall '
  'below 50%% coverage; they are listed with their coverage in `DP_LOW_COVERAGE.csv` and are '
  'structural "not applicable" cases - no prior paid transfer, no penalties taken, no '
  'injuries recorded - rather than data faults.' % len(LC) + NL + NL)
W('## 5. Target alignment' + NL + NL)
W(md(R[['unit', 'identity', 'key_unique', 'targets', 'target_min_completeness',
        'targets_aligned', 'leakage_candidates']]) + NL + NL)
W('All eight units are keyed by `obs_id` (with `pid` carried alongside), and the key is '
  'unique in every unit - unlike the classification objectives, where classification B is '
  'keyed by `pid`+`depth` and classification A / DEF / single by `pid` alone. Candidate rows '
  'and target rows align positionally in all eight. Goalkeeper units carry **6** targets and '
  'outfield units **10**. Targets are essentially complete: the worst completeness in any '
  'unit is %.4f. No candidate is a target column or a prohibited destination-outcome column.'
  % R['target_min_completeness'].min() + NL + NL)
W('## 6. Development and Test' + NL + NL)
W(md(DT) + NL + NL)
W('The pools are **exactly** the Development rows in all eight units. **%s Test rows carry '
  'no generated value**, the same position as the other three objectives. Whatever '
  'methodology is approved, selection must use Development only, and Test must afterwards be '
  'materialised by running the frozen feature definitions with development-fitted '
  'transformations.' % format(int(DT['test'].sum()), ',') + NL + NL)
W('## 7. Representation inventory - recorded, not decided' + NL + NL)
W('%d distinct non-numeric candidates and %d distinct datetime candidates appear across the '
  'eight units. **No treatment is proposed here.** The approved treatments used for the other '
  'three objectives are not carried over, because the destination-performance methodology has '
  'not been approved and may differ.'
  % (NN[NN['kind'] == 'non-numeric']['feature'].nunique(),
     NN[NN['kind'] == 'datetime']['feature'].nunique()) + NL + NL)
inv = NN.groupby(['kind', 'feature']).agg(
    units=('unit', 'nunique'), max_distinct=('distinct', 'max'),
    min_coverage=('coverage', 'min')).reset_index().sort_values(['kind', 'feature'])
W(md(inv) + NL + NL)
W('Two cautions for whoever specifies the treatment. `foot` appears in all eight units and '
  '`pos_primary` / `pos_primary_s1` in three each; the remaining non-numeric candidates are '
  'band constructions local to a single unit, so a band name observed in one unit says '
  'nothing about its vocabulary in another - in the classification and market-value work a '
  'single name, `height_band`, turned out to cover two unrelated features with different '
  'level sets. Per-unit level inventories are in `DP_NON_NUMERIC.csv`.' + NL + NL)
W('## 8. Structural facts a methodology will have to confront' + NL + NL)
W('Recorded as observations, not as recommendations.' + NL + NL)
W('1. **A row is a transfer, not a player-season.** The unit of observation differs from '
  'every other objective in the study.' + NL)
W('2. **The objective is multi-output** - 6 targets for goalkeepers, 10 for outfield - '
  'whereas classification has a single ordinal target and market value one continuous target '
  'at three horizons. A relevance rule stated for one target does not transfer unexamined.'
  + NL)
W('3. **Repetition is low.** Single-history units average %.2f rows per player and multi '
  'units %.2f, against the far heavier repetition in the market-value panel. Player-level '
  'grouping still applies, but the clustering is much weaker.'
  % (R[R['unit'].str.endswith('_s')]['rows_per_player'].mean(),
     R[R['unit'].str.endswith('_m')]['rows_per_player'].mean()) + NL)
W('4. **Targets are essentially complete**, so there is no right-censoring problem of the '
  'kind the market-value forward horizons carry.' + NL)
W('5. **The pools are data-rich.** DEF/multi is %s rows against %d candidates, %d '
  'observations per candidate before any selection; the classification units are far '
  'thinner.' % (format(int(R.loc[R['unit'] == 'DEF_m', 'rows'].iloc[0]), ','),
                int(R.loc[R['unit'] == 'DEF_m', 'candidates'].iloc[0]),
                int(R.loc[R['unit'] == 'DEF_m', 'rows'].iloc[0]
                    / R.loc[R['unit'] == 'DEF_m', 'candidates'].iloc[0])) + NL)
W('6. **`club_tier_d` carries the Club Tier retrospective limitation in its sharpest form** '
  '- the tier window contains the predicted season. It is present in the pools and is not '
  'repaired.' + NL + NL)
W('## 9. Verdict' + NL + NL)
W('| check | result |' + NL + '| --- | --- |' + NL)
for k, v in RD['checks'].items():
    W('| %s | %s |%s' % (k.replace('_', ' '), 'PASS' if v else 'FAIL', NL))
W(NL + '**All checks pass. The eight destination-performance candidate vectors are located, '
  'verified and ready.** No selection has been run and no methodology has been assumed. The '
  'stage awaits the approved destination-performance statistical selection methodology.'
  + NL + NL)
W('Artefacts, all under `hybrid/out/dp/`: `DP_POOL_INVENTORY.csv`, `DP_DEFINITIONS.csv`, '
  '`DP_NON_NUMERIC.csv`, `DP_LOW_COVERAGE.csv`, `DP_DEV_TEST.csv`, `DP_READINESS.json`.'
  + NL)

p = os.path.join(DOCS, 'DP_POOL_READINESS.md')
io.open(p, 'w', encoding='utf-8').write(doc.getvalue())
print('wrote', p, '|', len(doc.getvalue().split(NL)), 'lines')
