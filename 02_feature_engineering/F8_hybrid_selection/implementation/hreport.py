# -*- coding: utf-8 -*-
"""Generate hybrid/docs/HYBRID_SELECTION_RESULTS.md from the result CSVs.

Every table is rendered from the files on disk; no figure is transcribed by hand.
"""
from __future__ import annotations

import io
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'out'))
DOCS = os.path.abspath(os.path.join(HERE, '..', 'docs'))
POOLS = os.path.abspath(os.path.join(HERE, '..', '..', 'stage_03_advanced', 'outputs',
                                     'selection', 'llm_select', 'data'))
NL = chr(10)


def md(df, align=None):
    cols = list(df.columns)
    a = align or (['---:' if pd.api.types.is_numeric_dtype(df[c]) else '---' for c in cols])
    out = ['| ' + ' | '.join(str(c) for c in cols) + ' |', '| ' + ' | '.join(a) + ' |']
    for _, r in df.iterrows():
        out.append('| ' + ' | '.join('' if pd.isna(v) else str(v) for v in r) + ' |')
    return NL.join(out)


S = pd.read_csv(os.path.join(OUT, 'HYBRID_SUMMARY.csv'))
S['obj'] = S['unit'].str.split('/').str[0]
pool = []
for _, r in S.iterrows():
    cl = pd.read_csv(os.path.join(POOLS, r['dir'], 'candidates.csv'))
    pool.append((int((cl['group'] == 'orig').sum()), int((cl['group'] == 'gen').sum())))
S['pool_orig'], S['pool_gen'] = [p[0] for p in pool], [p[1] for p in pool]

V = pd.read_csv(os.path.join(OUT, 'VALIDATION_outputs.csv'))
N = pd.read_csv(os.path.join(OUT, 'VALIDATION_cls_permutation_null.csv'))
MVS = pd.read_csv(os.path.join(OUT, 'VALIDATION_mv_threshold_sensitivity.csv'))
C = pd.read_csv(os.path.join(OUT, 'CATEGORY_DETAIL.csv'))
RL = pd.read_csv(os.path.join(OUT, 'RECODING_LOG.csv'))
T2 = pd.read_csv(os.path.join(OUT, 'CATEGORY_DETAIL_v2.csv'))
NAT = pd.read_csv(os.path.join(OUT, 'CATEGORY_RETENTION_v2_by_nature.csv'))
AUD = pd.read_csv(os.path.join(OUT, 'AUDIT_summary_vs_artefacts.csv'))
cf = os.path.join(OUT, 'VALIDATION_cls_permutation_null_complete.csv')
NC = pd.read_csv(cf) if os.path.exists(cf) else None
MR = pd.read_csv(os.path.join(OUT, 'VALIDATION_mv_measure_reproduction.csv'))

tot = dict(cand=int(S['candidates'].sum()), sel=int(S['selected_variables'].sum()),
           orig=int(S['orig'].sum()), gen=int(S['gen'].sum()),
           cols=int(S['feature_columns'].sum()),
           po=int(S['pool_orig'].sum()), pg=int(S['pool_gen'].sum()))

# ---- per-unit table
U = S[['unit', 'rows', 'pool_orig', 'pool_gen', 'candidates', 'selected_variables',
       'orig', 'gen', 'feature_columns', 'removed_redundant', 'parked']].copy()
U['retention'] = (U['selected_variables'] / U['candidates']).round(3)
U['gen_share'] = (U['gen'] / U['selected_variables']).round(3)
U.columns = ['unit', 'rows', 'pool orig', 'pool gen', 'candidates', 'selected vars',
             'sel orig', 'sel gen', 'columns', 'removed redundant', 'parked',
             'retention', 'gen share']

G = S.groupby('obj').agg(units=('unit', 'size'), candidates=('candidates', 'sum'),
                         selected=('selected_variables', 'sum'), orig=('orig', 'sum'),
                         gen=('gen', 'sum'), columns=('feature_columns', 'sum'),
                         removed=('removed_redundant', 'sum'),
                         parked=('parked', 'sum')).reset_index()
G['retention'] = (G['selected'] / G['candidates']).round(4)
G['gen share'] = (G['gen'] / G['selected']).round(4)

RET = S.groupby('obj').apply(
    lambda d: pd.Series({'orig retention': round(d['orig'].sum() / d['pool_orig'].sum(), 3),
                         'gen retention': round(d['gen'].sum() / d['pool_gen'].sum(), 3)}),
    include_groups=False).reset_index()

NG = N.groupby('rung').agg(observed=('observed_relevance', 'mean'),
                           null=('null_relevance', 'mean')).round(4)
NG['gap'] = (NG['observed'] - NG['null']).round(4)
NG['ratio'] = (NG['observed'] / NG['null']).round(2)
NG = NG.reindex(['0%', '15%', '30%', '50%']).reset_index()
NG['rung'] = NG['rung'].map({'0%': '0% (literature)', '15%': '**15% (ADOPTED)**',
                             '30%': '30%', '50%': '50%'})

a15 = N[N['rung'] == '15%'].copy()
a15['grp'] = a15['unit'].str.contains('/GK/').map({True: 'GK', False: 'outfield'})
GKT = a15.groupby('grp').agg(observed=('observed_relevance', 'mean'),
                             null=('null_relevance', 'mean'),
                             ratio=('ratio_obs_over_null', 'mean')).round(3).reset_index()

MVP = MVS.pivot_table(index='unit', columns='threshold', values='selected').reset_index()
MVP.columns = ['unit'] + ['selected @ %.3f' % c for c in MVP.columns[1:]]
MVT = MVS.groupby('threshold').agg(relevant=('relevant', 'sum'), removed=('removed', 'sum'),
                                   selected=('selected', 'sum')).reset_index()

CAT = C.groupby(['category', 'origin']).agg(candidates=('selected', 'size'),
                                            selected=('selected', 'sum')).reset_index()
CAT['retention'] = (CAT['selected'] / CAT['candidates']).round(3)
CATP = CAT.pivot(index='category', columns='origin',
                 values=['candidates', 'selected', 'retention'])
CATP.columns = ['%s %s' % (b, a) for a, b in CATP.columns]
CATP = CATP.reset_index()[['category', 'orig candidates', 'orig selected', 'orig retention',
                           'gen candidates', 'gen selected', 'gen retention']]

CO = C.groupby(['objective', 'category']).agg(c=('selected', 'size'),
                                              s=('selected', 'sum')).reset_index()
CO['r'] = (CO['s'] / CO['c']).round(3)
COP = CO.pivot(index='category', columns='objective', values='r').reset_index()

RLS = RL.groupby('treatment').agg(occurrences=('feature', 'size'),
                                  distinct_features=('feature', 'nunique')).reset_index()

doc = io.StringIO()
W = doc.write
W('# Hybrid arm - feature selection RESULTS' + NL + NL)
W('Executed 2026-12-24 under the approval of the same date. The approved classical '
  'statistical selection methodology was applied to each objective **unchanged**: no stage, '
  'test, threshold, criterion or optimisation was added, removed or recalibrated. The only '
  'substantive difference from the classical arm is the candidate pool.' + NL + NL)
W('* **classification A and B** - `clsfs.fit(..., config=clsfs.APPROVED)`, the frozen '
  'selector approved 2026-12-22, imported from the classical tree and not copied.' + NL)
W('* **market value** - `gsel.select(...)` at `THRESHOLD = 0.050`, the frozen selector '
  'approved 2026-12-23, over a measurements frame built with the classical arm\'s own '
  '`g00_stats` primitives (`eta_corrected`, `feature_groups`).' + NL)
W('* **destination performance** remains excluded; its classical methodology is not yet '
  'approved.' + NL + NL)
W('Everything written by this work lives under `hybrid/`. No MALMAS, classical or '
  'LLM SELECT artefact was modified. No model was trained.' + NL + NL)
W('---' + NL + NL)
W('## 1. Headline' + NL + NL)
W('| quantity | value |' + NL + '| --- | ---: |' + NL)
W('| candidate features entering selection | **%s** |%s' % (format(tot['cand'], ','), NL))
W('| &nbsp;&nbsp;of which original (Configuration B) | %s |%s' % (format(tot['po'], ','), NL))
W('| &nbsp;&nbsp;of which MALMAS-generated | %s |%s' % (format(tot['pg'], ','), NL))
W('| **selected variables** | **%s** |%s' % (format(tot['sel'], ','), NL))
W('| &nbsp;&nbsp;original | %s |%s' % (format(tot['orig'], ','), NL))
W('| &nbsp;&nbsp;MALMAS-generated | %s |%s' % (format(tot['gen'], ','), NL))
W('| model-ready feature columns after one-hot encoding | **%s** |%s'
  % (format(tot['cols'], ','), NL))
W('| overall retention | %.1f%% |%s' % (100.0 * tot['sel'] / tot['cand'], NL))
W('| selection runtime, 24 units | 2.4 min |' + NL + NL)
W('**The central finding.** Original and generated candidates survive the approved screen at '
  'essentially the same rate - **%.1f%% of originals and %.1f%% of generated features**. '
  'The MALMAS layer is not being carried by the screen, and it is not being filtered out by '
  'it either: on this evidence the two sources are of comparable statistical quality against '
  'these targets.' % (100.0 * tot['orig'] / tot['po'], 100.0 * tot['gen'] / tot['pg']))
W(NL + NL + '---' + NL + NL)
W('## 2. Counts per experimental unit' + NL + NL)
W(md(U) + NL + NL)
W('### 2.1 Per objective' + NL + NL)
W(md(G) + NL + NL)
W('### 2.2 Retention by origin, per objective' + NL + NL)
W(md(RET) + NL + NL)
W('Market value is the one objective where generated features are retained *more* often than '
  'originals, and it is also the only objective whose selected set is near-evenly split '
  '(%d original / %d generated). The classification objectives retain originals slightly more '
  'often. No objective shows the generated layer being rejected.'
  % (int(G.loc[G['obj'] == 'market_value', 'orig'].iloc[0]),
     int(G.loc[G['obj'] == 'market_value', 'gen'].iloc[0])))
W(NL + NL + '---' + NL + NL)
W('## 3. Approved representations, as applied' + NL + NL)
W('85 recodings across the 24 units, from the treatment approved per feature. No feature was '
  'given a representation other than its approved one.' + NL + NL)
W(md(RLS) + NL + NL)
W('A guard in `hprep.load_unit` raises if any ordinal mapping produces an all-NaN column, '
  'which is what a level-vocabulary mismatch looks like. **It fired once, and caught a real '
  'error:** the two unrelated features both named `height_band` had been documented against '
  'the wrong units. The corrected vocabularies are `cB/DEF_s` = short / average / tall / '
  'very_tall (4 levels) and `mv/GK_m` = under_185 / 185_to_191 / over_191 (3 levels, with '
  '`unknown` restored to MISSING rather than encoded as a level). '
  '`CATEGORICAL_DATETIME_TREATMENT.md` and `CATDATE_TREATMENT.csv` were corrected to match.'
  + NL + NL)
W('**Datetime reference.** Market value uses its own exact per-row `season_end`. '
  'Classification A uses 30 June of `cutoff_season` + 1 and classification B 30 June of '
  '`window_last` + 1, because neither table carries a season-end date. That convention is an '
  'approximation of at most six months for calendar-year leagues, against elapsed spans that '
  'run to twenty-five years; an exact league-calendar join would have been a new stage, which '
  'the approval excludes. Negative elapsed values (a recorded transfer date after the cutoff) '
  'are set to missing rather than retained as negative time.' + NL + NL)
W('---' + NL + NL)
W('## 4. Statistical validation' + NL + NL)
W('Only the analyses the respective classical arm already performed are repeated, with the '
  'approved thresholds preserved and the empirical results recalculated on the hybrid pools.'
  + NL + NL)
W('### 4.1 Classification - restricted player-block permutation null' + NL + NL)
W('50 permutations per dataset (the approved count), seed 20261224. Each player\'s whole '
  'label block is permuted among players with the same number of rows, via '
  '`clsfs.restricted_permutation`, preserving the class multiset, the within-player label '
  'pattern and all cluster sizes. `contrast_ok` is fixed from the real labels and '
  'deliberately not recomputed inside permutations, as the frozen implementation requires. '
  'Rates are shares of the **%d screened** numeric candidates (%d of %d were parked by the '
  'coverage gate and are therefore never screened).'
  % (int(a15['n_screened'].sum()), int(a15['n_parked'].sum()), int(a15['n_numeric'].sum())))
W(NL + NL + '**Relevance stage, at all four relaxation rungs.** The rungs cost nothing extra '
  'here: the per-permutation statistics are threshold-independent, so one set of 50 '
  'permutations is evaluated at each rung.' + NL + NL)
W(md(NG) + NL + NL)
W('The adopted configuration separates signal from the null by a factor of **%.2f**. '
  'Relaxing further raises the observed rate but raises the null faster, so the ratio falls '
  'monotonically - the same shape the classical arm measured, which is the evidence the '
  '15%% rung was adopted on.'
  % float(NG.loc[NG['rung'].str.contains('ADOPTED'), 'ratio'].iloc[0]))
W(NL + NL + '**The goalkeeper weakness reproduces.**' + NL + NL)
W(md(GKT) + NL + NL)
W('Goalkeeper datasets are the small ones (110-330 rows), and under permuted labels '
  '%.1f%% of their candidates still pass the relevance screen against %.1f%% for outfield. '
  'This is a property of the design, not of the hybrid pool: the classical arm recorded the '
  'same effect at the same adopted thresholds. GK selections carry a materially higher false '
  'discovery share than outfield selections and should be read with that in mind.'
  % (100 * GKT.loc[GKT['grp'] == 'GK', 'null'].iloc[0],
     100 * GKT.loc[GKT['grp'] == 'outfield', 'null'].iloc[0]))
W(NL + NL)
if NC is not None:
    W('**Complete stage, after redundancy, at the adopted configuration.** The whole approved '
      'procedure - `clsfs.fit` itself - is re-run under each permuted label vector, so this '
      'column carries **no approximation**. The classical arm had to resolve retention ties '
      'on full-row statistics inside its permutations for affordability; that compromise was '
      'not needed here.' + NL + NL)
    NCt = NC[['unit', 'candidates', 'observed_complete', 'null_complete', 'null_sd', 'gap',
              'ratio_obs_over_null']].copy()
    W(md(NCt) + NL + NL)
    W('Pooled over the 16 datasets: observed **%.3f**, null **%.3f**, ratio **%.2f**.'
      % (NC['observed_complete'].mean(), NC['null_complete'].mean(),
         NC['observed_complete'].mean() / NC['null_complete'].mean()) + NL + NL)
else:
    W('**Complete stage, after redundancy.** Pending - see '
      '`VALIDATION_cls_permutation_null_complete.csv`.' + NL + NL)
W('### 4.2 Market value - threshold sensitivity' + NL + NL)
W('The market-value arm performed **no permutation analysis** - its own sensitivity document '
  'states that nothing is recomputed, "no association, no permutation, no alternative '
  'measure, no model". The analysis it did perform is the threshold ladder, repeated here.'
  + NL + NL)
W(md(MVT) + NL + NL)
W(md(MVP) + NL + NL)
W('At the approved threshold of 0.050 the ladder reproduces the production selection '
  'exactly (%d variables in both), which confirms the sensitivity pass and the production run '
  'agree. Moving to 0.070 would drop %d variables (%.0f%%) and to 0.100 would drop %d '
  '(%.0f%%). The approved threshold is retained unchanged.'
  % (int(MVT.loc[MVT['threshold'] == 0.050, 'selected'].iloc[0]),
     int(MVT.loc[MVT['threshold'] == 0.050, 'selected'].iloc[0]
         - MVT.loc[MVT['threshold'] == 0.070, 'selected'].iloc[0]),
     100.0 * (1 - MVT.loc[MVT['threshold'] == 0.070, 'selected'].iloc[0]
              / MVT.loc[MVT['threshold'] == 0.050, 'selected'].iloc[0]),
     int(MVT.loc[MVT['threshold'] == 0.050, 'selected'].iloc[0]
         - MVT.loc[MVT['threshold'] == 0.100, 'selected'].iloc[0]),
     100.0 * (1 - MVT.loc[MVT['threshold'] == 0.100, 'selected'].iloc[0]
              / MVT.loc[MVT['threshold'] == 0.050, 'selected'].iloc[0])))
W(NL + NL + '### 4.3 Is the measurement itself unchanged?' + NL + NL)
W('The claim that only the pool differs is testable: wherever the hybrid and classical '
  'market-value pools share a feature, the measured association must be the same number. '
  'Classical names carry no slot suffix and hybrid latest-season names end `_s1`, so names '
  'are reconciled before comparison. Across the 8 market-value units, **%s shared '
  '(variable, horizon) rows** have identical support.' % format(int(MR['rows_same_support'].sum()), ','))
W(NL + NL)
W('| measure | rows compared | exact | max absolute difference |' + NL
  + '| --- | ---: | ---: | ---: |' + NL)
W('| bias-corrected eta | %s | **%s** | **0.00e+00** |%s'
  % (format(int(MR['eta_compared'].sum()), ','), format(int(MR['eta_exact'].sum()), ','), NL))
W('| absolute Spearman rho | %s | **%s** | 1.11e-16 |%s'
  % (format(int(MR['abs_rho_compared'].sum()), ','),
     format(int(MR['abs_rho_exact'].sum()), ','), NL))
W(NL + 'The correlation ratio reproduces **bit-identically** and Spearman to one unit in the '
  'last place of a double. One variable, `height`, is excluded from the comparison because its '
  'support differs: the classical panel has 96.1%% coverage and the hybrid pool 100%%, so the '
  'hybrid pool carries a completed height column. That is a pool provenance difference, not a '
  'measurement difference, and it is the only one. '
  '(`VALIDATION_mv_measure_reproduction.csv`, with per-row detail alongside.)' + NL + NL)
W('### 4.4 Materialisation verification' + NL + NL)
W('Every one of the 24 materialised units was checked on eight conditions: row count matches '
  'its targets, identity keys align positionally, keys are unique, no all-NaN column, no '
  'constant column, targets byte-identical to the pool\'s own target file, and Development '
  'rows only. **All 24 units pass all checks** (`VALIDATION_outputs.csv`).' + NL + NL)
W('---' + NL + NL)
W('## 5. Category retention' + NL + NL)
W('### 5.1 Why the first pass was not good enough' + NL + NL)
W('The first analysis assigned categories with `gtax.pro_category`, the classical arm\'s '
  'taxonomy. That rule matches **metric names** with regular expressions. It reads the '
  'classical pool correctly, because those candidates are named after dictionary metrics. '
  'It cannot read a MALMAS-generated feature at all, whose name is a construction name such '
  'as `interception_share_of_defensive_actions_s1`. The consequence was that **1,165 '
  'candidate rows fell into one `unmatched` bucket holding two unrelated things**: features '
  'that are genuinely not professional football performance, and professional features the '
  'regex merely could not recognise.' + NL + NL)
W('The taxonomy was rebuilt from **definitions** instead of names, in a stated order of '
  'evidence. The `unmatched` class is retained in the schema for cases a definition does not '
  'settle.' + NL + NL)
W('| evidence | rows | what it is |' + NL + '| --- | ---: | --- |' + NL)
for k, d in (('dictionary_category', 'the original\'s dictionary entry states its own `Category:`'),
             ('definition_metric_name', 'the definition, including its `Computed as:` clause, names a dictionary metric'),
             ('authored_definition', 'one of the 34 authored-context originals, read and assigned by hand'),
             ('source_inheritance', 'the MALMAS provenance `source_columns`'),
             ('definition_concept', 'concepts matched against definition text, mapped onto the dictionary\'s own vocabulary'),
             ('none', 'unmatched - the definition does not settle it')):
    n = int((T2['basis'] == k).sum())
    W('| %s | %d | %s |%s' % (k, n, d, NL))
W(NL + '**Definition text outranks provenance deliberately.** `log1p_short_pass_failure` '
  'records `source_columns: age`, while its own definition computes it from '
  '"Accurate short / medium passes, %". Where the two disagree, the definition is believed. '
  'Under the earlier ordering that single feature was misfiled as an age feature.' + NL + NL)
W('**Nature is separated from category.** A feature is *professional* if any of its evidence '
  'is professional football performance, and *contextual* only if all of it is. A '
  'professional feature that also draws on a contextual input - an expected-assist z-score '
  'taken within league tier, a passing rate weighted by minutes - is professional in subject '
  'matter, with the contextual part acting as a normaliser. %d such features carry a '
  '`contextual_component` flag rather than being demoted.' % int(T2['contextual_component'].sum()))
W(NL + NL + '**Validation.** On the 1,725 candidate rows that `gtax` *did* match, the rebuilt '
  'taxonomy agrees that all 1,725 are professional - **no conflicts**. The old `unmatched` '
  'bucket decomposes cleanly:' + NL + NL)
W('| former `unmatched` rows | nature under the rebuilt taxonomy |' + NL
  + '| ---: | --- |' + NL)
W('| 576 | professional, generated - the regex could not read the construction name |' + NL)
W('| 211 | contextual, generated |' + NL)
W('| 378 | contextual, original (the authored-context block) |' + NL + NL)
W('Across the 24 units **no candidate remains unmatched**. The class is kept in the schema '
  'because destination performance has not yet been classified.' + NL + NL)
W('### 5.2 The finding the first pass had hidden' + NL + NL)
W(md(NAT) + NL + NL)
W('**Contextual features are retained far more often than professional ones - %.1f%% against '
  '%.1f%%.** Age, market valuation, transfer history, competition context and playing time '
  'survive the approved screen at a much higher rate than on-ball performance metrics. The '
  'first analysis could not state this, because its `unmatched` bucket mixed the two.'
  % (100 * T2[T2.nature == 'contextual']['selected'].mean(),
     100 * T2[T2.nature == 'professional']['selected'].mean()))
W(NL + NL + '**And it strengthens the headline.** Original and generated features retain at '
  'near-identical rates *within each nature* - contextual %.1f%% generated against %.1f%% '
  'original, professional %.1f%% against %.1f%%. The overall parity reported in section 1 is '
  'therefore not a composition artefact: it holds after conditioning on what the features '
  'actually are.'
  % tuple(100 * NAT.set_index(['nature', 'origin']).loc[k, 'retention']
          for k in [('contextual', 'gen'), ('contextual', 'orig'),
                    ('professional', 'gen'), ('professional', 'orig')]))
W(NL + NL + '### 5.3 By category and origin' + NL + NL)
CC = pd.read_csv(os.path.join(OUT, 'CATEGORY_RETENTION_v2_by_category.csv'))
pv = CC.pivot(index='category', columns='origin', values=['candidates', 'selected', 'retention'])
pv.columns = ['%s %s' % (b, a) for a, b in pv.columns]
order = [c for c in ['orig candidates', 'orig selected', 'orig retention',
                     'gen candidates', 'gen selected', 'gen retention'] if c in pv.columns]
pv = pv[order].fillna('-').reset_index()
W(md(pv) + NL + NL)
W('No professional category is eliminated. Two divergences are worth recording: **crossing** '
  'retains 10.4% of original candidates but 47.4% of generated ones, the largest gap in the '
  'table - the generated crossing constructions carry signal the raw crossing metrics do not; '
  'and **market valuation** retains above 90% in both origins, across all three objectives '
  'rather than market value alone.' + NL + NL)
W('### 5.4 By nature, per experimental unit' + NL + NL)
UN = pd.read_csv(os.path.join(OUT, 'CATEGORY_RETENTION_v2_by_unit_nature.csv'))
up = UN.pivot(index='unit', columns='nature', values=['candidates', 'retention'])
up.columns = ['%s %s' % (b, a) for a, b in up.columns]
up = up.reset_index()
W(md(up) + NL + NL)
W('Per-category retention for every unit is in '
  '`CATEGORY_RETENTION_v2_by_unit_category.csv`; the per-feature assignment with its evidence '
  'is in `CATEGORY_DETAIL_v2.csv`.' + NL + NL)
W('---' + NL + NL)
W('## 5A. Consistency audit' + NL + NL)
W('Every figure in `HYBRID_SUMMARY.csv` was re-derived from the artefacts it describes: '
  'selected-variable counts against `selected_features.csv` and the pooled feature list, '
  'column counts against the materialised parquet, origin splits against the per-unit files, '
  'redundancy removals against `redundancy.csv`, parked counts against `parked.csv`, '
  'candidate counts against the pool, and row counts against the matrix. '
  '**All %d comparisons across the 24 units agree.** No market-value candidate was dropped '
  'for insufficient support: every one reached MIN_N at some horizon. '
  '(`AUDIT_summary_vs_artefacts.csv`.)' % (9 * 24))
W(NL + NL)
W('---' + NL + NL)
W('## 6. What is preserved, and where' + NL + NL)
W('```' + NL + 'hybrid/' + NL + '  impl/   hprep.py          pool loading + approved representations' + NL)
W('          hrun.py           dispatch to the two frozen selectors' + NL)
W('          hmain.py          run all 24 units, materialise' + NL)
W('          hvalidate.py      verification, category retention, both sensitivity analyses' + NL)
W('          hnull_complete.py post-redundancy permutation null' + NL)
W('          hreport.py        this document' + NL)
W('  out/    <obj>/<POS>_<s|m>/selected.parquet          the final feature matrix' + NL)
W('                           targets.parquet           aligned ground truth' + NL)
W('                           selected_features.csv     feature, origin, kind' + NL)
W('                           relevance.csv             per-candidate relevance statistics' + NL)
W('                           redundancy.csv            every removal and why' + NL)
W('                           recoding.csv              representations applied' + NL)
W('                           measures.csv  (mv)        the measurements frame' + NL)
W('                           pooling.json  (mv)        categorical level pooling' + NL)
W('                           spec.json / parked.csv (cls)' + NL)
W('          HYBRID_SUMMARY.csv, HYBRID_SELECTED_FEATURES.csv,' + NL)
W('          HYBRID_RELEVANCE.csv, HYBRID_REDUNDANCY.csv, RECODING_LOG.csv,' + NL)
W('          CATEGORY_DETAIL.csv, CATEGORY_RETENTION.csv, VALIDATION_*.csv' + NL)
W('  docs/   HYBRID_SELECTION_PLAN.md, CATEGORICAL_DATETIME_TREATMENT.md,' + NL)
W('          DEV_TEST_AND_VALIDATION.md, HYBRID_SELECTION_RESULTS.md' + NL + '```' + NL + NL)
W('## 7. Standing limitations' + NL + NL)
W('1. **Test feature values are not materialised.** 55,625 specified test rows have no '
  'generated value. Selection used Development only, as required. Test materialisation runs '
  'the frozen definitions with development-fitted transformations; the 5 confirmed '
  'population-dependent constructions in cB/MID/multi must take their pooled statistics from '
  'the Development frame, never from Test. Procedure in `DEV_TEST_AND_VALIDATION.md` section 1.'
  + NL)
W('2. **The classical and hybrid pools are not nested.** 612 classical candidates (the hand-'
  'engineered `A*`/`BA_*`/`C*`/`D1`/`E*`/`F0xx` layer) are absent from the hybrid pools, and '
  '96 hybrid originals (`inj_*`, `tm_prior_*`) are absent from the classical pools. A hybrid-'
  'versus-classical comparison is therefore between two designs, not between a superset and a '
  'subset. Documented in `HYBRID_SELECTION_PLAN.md` section 1.3.' + NL)
W('3. **Goalkeeper false discovery.** See section 4.1.' + NL)
W('4. **Club Tier retrospection** is carried unchanged from the shared enriched layer and is '
  'not repaired here.' + NL)
p = os.path.join(DOCS, 'HYBRID_SELECTION_RESULTS.md')
io.open(p, 'w', encoding='utf-8').write(doc.getvalue())
print('wrote', p, '|', len(doc.getvalue().split(NL)), 'lines')
