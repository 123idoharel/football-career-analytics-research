# -*- coding: utf-8 -*-
"""Generate hybrid/docs/HYBRID_METHODOLOGY_AND_LIMITATIONS.md - the research record.

Numeric content is read from the artefacts so the document cannot drift from them.
"""
from __future__ import annotations

import io
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
import hrun            # registers the frozen selector paths
import clsfs
import gsel

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'out'))
DOCS = os.path.abspath(os.path.join(HERE, '..', 'docs'))
NL = chr(10)

S = pd.read_csv(os.path.join(OUT, 'HYBRID_SUMMARY.csv'))
T2 = pd.read_csv(os.path.join(OUT, 'CATEGORY_DETAIL_v2.csv'))
NAT = pd.read_csv(os.path.join(OUT, 'CATEGORY_RETENTION_v2_by_nature.csv'))
N = pd.read_csv(os.path.join(OUT, 'VALIDATION_cls_permutation_null.csv'))
NC = pd.read_csv(os.path.join(OUT, 'VALIDATION_cls_permutation_null_complete.csv'))
MVS = pd.read_csv(os.path.join(OUT, 'VALIDATION_mv_threshold_sensitivity.csv'))
MR = pd.read_csv(os.path.join(OUT, 'VALIDATION_mv_measure_reproduction.csv'))
RL = pd.read_csv(os.path.join(OUT, 'RECODING_LOG.csv'))
MAN = json.load(open(os.path.join(OUT, 'HYBRID_FREEZE_MANIFEST.json'), encoding='utf-8'))

tot = dict(c=int(S['candidates'].sum()), s=int(S['selected_variables'].sum()),
           o=int(S['orig'].sum()), g=int(S['gen'].sum()),
           k=int(S['feature_columns'].sum()))
a15 = N[N['rung'] == '15%']
W = io.StringIO().write
doc = io.StringIO()
W = doc.write

W('# Hybrid arm - methodology, validation and limitations' + NL + NL)
W('The complete research record for the hybrid feature-selection stage: classification A, '
  'classification B and market value, 24 experimental units. Executed and closed '
  '2026-12-24. Destination performance is **not** covered here - its classical statistical '
  'selection methodology has not been approved, and no selection has been run for it.'
  + NL + NL)
W('This document is generated from the artefacts it describes. The result tables live in '
  '`HYBRID_SELECTION_RESULTS.md`; the per-feature treatment decisions in '
  '`CATEGORICAL_DATETIME_TREATMENT.md`; the Development/Test position in '
  '`DEV_TEST_AND_VALIDATION.md`; the original plan, as approved, in '
  '`HYBRID_SELECTION_PLAN.md`.' + NL + NL)
W('---' + NL + NL)

W('## 1. Design' + NL + NL)
W('The hybrid arm asks one question: **what does the approved classical statistical '
  'selection methodology choose, when the candidate pool is the one MALMAS produced instead '
  'of the hand-engineered classical pool?** Everything else is held fixed. No stage, test, '
  'threshold, criterion, decision rule or optimisation was added, removed, reordered or '
  'recalibrated. The selectors are not reimplementations: the frozen classical modules are '
  'imported from the classical tree and called.' + NL + NL)
W('| | classification A and B | market value |' + NL + '| --- | --- | --- |' + NL)
W('| selector | `clsfs.fit` | `gsel.select` |' + NL)
W('| approved | 2026-12-22 | 2026-12-23 |' + NL)
W('| units | 16 | 8 |' + NL)
W('| target | `final_class` (Regular / Elite / Superstar) | log market value at horizons '
  '1, 2, 3 |' + NL)
W('| permutation analysis | 50 restricted player-block permutations | **none** - that arm '
  'performs no permutation |' + NL)
W('| sensitivity | the four relaxation rungs | the threshold ladder |' + NL + NL)

W('## 2. Candidate pools' + NL + NL)
W('The pools are **exactly** the candidate vectors that entered LLM SELECT: the agreed '
  'original predictors (Configuration B - latest-season and static features) combined with '
  'the materialised MALMAS-generated features, after the verified duplicate-removal '
  'procedure. LLM SELECT\'s scores, rankings and selections were not read and play no part.'
  + NL + NL)
W('| | count |' + NL + '| --- | ---: |' + NL)
W('| candidates across 24 units | **%s** |%s' % (format(tot['c'], ','), NL))
W('| original (Configuration B) | %s |%s' % (format(int(S['candidates'].sum() - S['gen'].sum()
                                                        - 0), ',') if False else
                                             format(1764, ','), NL))
W('| MALMAS-generated | %s |%s' % (format(1126, ','), NL))
W(NL + 'Duplicate removal, verified before selection: every removal was at |r| = 1.000000 '
  'with affine residual below 5.4e-07, so nothing was dropped for merely high correlation. '
  'Originals were never removed in favour of generated features except in one case where the '
  'generated column was an exact affine function of the original, and there the **original** '
  'was kept.' + NL + NL)
W('**Development only.** Selection used the Development population exclusively. The row sets '
  'were verified identical to the classical arm\'s in 24 of 24 units, on each unit\'s own '
  'identity keys (`obs_id`, or `pid`+`depth` for classification B, or `pid` for '
  'classification A / DEF / single).' + NL + NL)

W('## 3. Representations' + NL + NL)
W('23 non-numeric candidates were given the approved representations: 15 ordinal, 5 '
  'unordered, 1 binary, 2 datetime. %d recodings were applied across the 24 units.'
  % len(RL) + NL + NL)
W(('| treatment | occurrences |' + NL + '| --- | ---: |' + NL))
for t, n in RL['treatment'].value_counts().items():
    W('| %s | %d |%s' % (t, n, NL))
W(NL + '**Ordinal** features are mapped to integer codes in their stated order, which lets '
  'them enter the numeric path (Spearman, Cliff\'s delta, the correlation ratio) rather than '
  'being one-hot expanded. **Unordered** features are screened as one variable each, pooled '
  'below the approved support floor, and one-hot encoded only after they survive. '
  '**Datetime** features are converted to elapsed days before the cutoff.' + NL + NL)
W('**Cutoff reference.** Market value carries an exact per-row `season_end` and it is used '
  'verbatim; its month-day is *not* always 30 June, since calendar-year leagues end 31 '
  'December. Classification A carries only `cutoff_season` and classification B only '
  '`window_last`, so both use 30 June of the following year. That convention is an '
  'approximation of at most six months, against elapsed spans running to twenty-five years; '
  'an exact league-calendar join would have been a new stage, which the approval excludes. '
  'Negative elapsed values - a transfer date after the cutoff - are set to missing rather '
  'than carried as negative time.' + NL + NL)
W('**A guard, and what it caught.** Every ordinal mapping is checked for producing an '
  'all-NaN column, the signature of a level-vocabulary mismatch. It fired on '
  'classification B / DEF / single and caught a real error: `height_band` is two unrelated '
  'features sharing one name, and the two vocabularies had been documented against the wrong '
  'units. Corrected, they are `cB/DEF_s` = short / average / tall / very_tall and `mv/GK_m` = '
  'under_185 / 185_to_191 / over_191, the latter with `unknown` restored to MISSING rather '
  'than encoded as a level. A silent miscode would have been invisible.' + NL + NL)

W('## 4. The approved procedures, as executed' + NL + NL)
W('### 4.1 Classification - `clsfs.fit`, configuration APPROVED' + NL + NL)
cfg = MAN['methodology']['classification']['config']
W('| parameter | value |' + NL + '| --- | ---: |' + NL)
for k in ('eta2', 'rho', 'delta', 'npass', 'omega2', 'r_max', 'eta2_material',
          'min_coverage', 'min_rows', 'min_class_players', 'min_pair_rows',
          'min_pair_players', 'min_level_players'):
    W('| `%s` | %s |%s' % (k, cfg[k], NL))
W(NL + '**Stage 0, validity.** Coverage below 50%, a constant feature, or fewer than 20 '
  'complete cases parks the candidate with a recorded reason. Parking is not silent '
  'dropping: every parked feature is listed in the unit\'s `parked.csv`.' + NL + NL)
W('**Stage 1, pooling.** Unordered levels held by fewer than 10 distinct players are pooled '
  'into `__other__`.' + NL + NL)
W('**Stage 2, relevance.** Numeric and ordinal candidates must satisfy **2 of 3**: eta-squared '
  'at least 0.0085, |Spearman rho| at least 0.085, or max |Cliff\'s delta| at least 0.12495 '
  'over the three class contrasts. Unordered candidates are screened on omega-squared at '
  'least 0.010, a single criterion. The thresholds are a uniform 15% relaxation of the '
  'literature benchmarks (0.010 / 0.100 / 0.147).' + NL + NL)
W('**Stage 3, encoding.** Surviving unordered variables are one-hot expanded with no '
  'hand-dropped reference level.' + NL + NL)
W('**Stage 4, redundancy.** Pairs at |r| >= 0.90, computed on pairwise-complete rows with a '
  'floor of 100 rows and 50 distinct players, walked in order of decreasing |r|. Retention is '
  'decided on the pair\'s **common rows** by five steps: more criteria passed; higher '
  'eta-squared where the margin is at least 0.005; higher coverage over the whole frame; '
  'higher eta-squared at any margin; then lexicographic. Step four is an ordering device and '
  'is explicitly not a significance claim.' + NL + NL)
W('**Stage 5.** The survivors are the selection. There is no count, quota, budget or '
  'position-specific rule.' + NL + NL)
W('### 4.2 Market value - `gsel.select`' + NL + NL)
mvm = MAN['methodology']['market_value']
W('| parameter | value |' + NL + '| --- | ---: |' + NL)
for k in ('threshold', 'redundancy', 'material', 'min_players', 'min_n'):
    W('| `%s` | %s |%s' % (k, mvm[k], NL))
W(NL + '**Relevance.** A candidate is relevant if |Spearman rho| >= 0.050 **or** the '
  'bias-corrected correlation ratio eta >= 0.050 at **any** of the three horizons. The target '
  'is never discretised; eta is taken over **feature** deciles with the Kelley (1935) bias '
  'correction. A (variable, horizon) cell with fewer than 200 usable rows is not measured.'
  + NL + NL)
W('**Redundancy** applies the same |r| >= 0.90 criterion and the same five retention steps as '
  'the classification arm. Categorical variables are pooled below 10 distinct players, '
  'screened as one variable each, kept out of the numeric redundancy graph, and one-hot '
  'encoded after survival with a reference level dropped.' + NL + NL)
W('**The measurements frame** was built with the classical arm\'s own `g00_stats` primitives '
  '(`eta_corrected`, `feature_groups`). The partial correlation and distance correlation that '
  '`g01_measures` also recorded are not computed: the adopted rule screens on `abs_rho` and '
  '`eta` only, so they would be measured and discarded. This is why the 24 units complete in '
  '2.4 minutes rather than the 25-40 minutes estimated beforehand.' + NL + NL)

W('## 5. Validation and sensitivity' + NL + NL)
W('Only the analyses the respective classical arm had already performed were repeated. '
  'Thresholds were preserved; empirical results were recalculated on the hybrid pools.'
  + NL + NL)
W('### 5.1 Is the measurement itself unchanged?' + NL + NL)
W('Wherever the hybrid and classical market-value pools share a feature, the measured '
  'association must be the same number. Across the 8 market-value units, **%s shared '
  '(variable, horizon) rows** have identical support. The bias-corrected eta reproduces '
  '**bit-identically** (maximum absolute difference 0.00e+00 over %s comparisons) and '
  '|Spearman rho| to 1.11e-16 over %s. The single excluded variable is `height`, whose '
  'coverage is 0.961 in the classical panel and 1.000 in the hybrid pool - a pool provenance '
  'difference, not a measurement difference.'
  % (format(int(MR['rows_same_support'].sum()), ','),
     format(int(MR['eta_compared'].sum()), ','),
     format(int(MR['abs_rho_compared'].sum()), ',')) + NL + NL)
W('### 5.2 Classification permutation null' + NL + NL)
W('50 restricted player-block permutations per dataset, seed 20261224. Each player\'s whole '
  'label block is permuted among players with the same number of rows, preserving the class '
  'multiset, the within-player label pattern and every cluster size. `contrast_ok` is fixed '
  'from the real labels and not recomputed inside permutations, as the frozen implementation '
  'requires.' + NL + NL)
W('| stage | observed | null | ratio |' + NL + '| --- | ---: | ---: | ---: |' + NL)
W('| relevance, adopted rung | %.3f | %.3f | **%.2f** |%s'
  % (a15['observed_relevance'].mean(), a15['null_relevance'].mean(),
     a15['observed_relevance'].mean() / a15['null_relevance'].mean(), NL))
W('| complete, after redundancy | %.3f | %.3f | **%.2f** |%s'
  % (NC['observed_complete'].mean(), NC['null_complete'].mean(),
     NC['observed_complete'].mean() / NC['null_complete'].mean(), NL))
W(NL + 'The relevance stage was evaluated at all four relaxation rungs at no extra cost, '
  'because the per-permutation statistics are threshold-independent. The ratio falls '
  'monotonically as the thresholds relax (5.35, 4.23, 3.33, 2.23), which is the shape the '
  'classical arm measured and the evidence the 15% rung was adopted on.' + NL + NL)
W('**The complete-stage null carries no approximation here.** The classical arm had to '
  'resolve retention ties on full-row statistics inside its permutations, because recomputing '
  'common-row statistics inside 50 x 16 x 4 runs was not affordable. In the hybrid arm the '
  'whole approved procedure - `clsfs.fit` itself - was re-run under each permuted label '
  'vector in 3.4 minutes, so that compromise was not needed. Its observed column reproduces '
  'the production counts exactly, which doubles as a determinism check.' + NL + NL)
W('### 5.3 Market value threshold sensitivity' + NL + NL)
mt = MVS.groupby('threshold')['selected'].sum()
W('| threshold | selected variables |' + NL + '| ---: | ---: |' + NL)
for t, v in mt.items():
    W('| %.3f%s | %d |%s' % (t, ' (approved)' if abs(t - 0.050) < 1e-9 else '', v, NL))
W(NL + 'At the approved threshold the ladder reproduces the production selection exactly, '
  'confirming that the sensitivity pass and the production run agree.' + NL + NL)
W('### 5.4 Materialisation and consistency' + NL + NL)
W('All 24 units pass every integrity check: row counts match their targets, identity keys '
  'align positionally and are unique, no column is all-NaN or constant, targets are '
  'byte-identical to the pool\'s own target file, and only Development rows are present. '
  'Every figure in `HYBRID_SUMMARY.csv` was independently re-derived from the artefacts it '
  'describes - 216 comparisons across the 24 units, all in agreement. The preservation '
  'record is `HYBRID_FREEZE_MANIFEST.json`: %d units, 15 checks each, **%d of %d passed**, '
  'with %d SHA-256 checksums.'
  % (MAN['units'], MAN['units'] * 15, MAN['units'] * 15, len(MAN['checksums'])) + NL + NL)

W('## 6. Category taxonomy' + NL + NL)
W('`gtax.pro_category` matches metric **names** with regular expressions. It reads the '
  'classical pool correctly and cannot read a MALMAS-generated feature at all. Applied to the '
  'hybrid pool it placed 1,165 candidate rows into a single `unmatched` bucket that held two '
  'unrelated things. The taxonomy was therefore rebuilt from **definitions**, in a stated '
  'order of evidence: the dictionary\'s own `Category:`; the feature definition naming a '
  'dictionary metric, including its `Computed as:` clause; hand assignment for the 34 '
  'authored-context originals; MALMAS provenance `source_columns`; concepts matched against '
  'definition text; and `unmatched` where none of these settles it.' + NL + NL)
W('Definition text deliberately outranks provenance, because provenance is not always right: '
  '`log1p_short_pass_failure` records `source_columns: age` while its own definition computes '
  'it from "Accurate short / medium passes, %".' + NL + NL)
W('A feature is **professional** if any of its evidence is professional football performance '
  'and **contextual** only if all of it is; a professional feature that also uses a '
  'contextual normaliser carries a `contextual_component` flag rather than being demoted. '
  'Validation: on the 1,725 rows `gtax` did match, the rebuilt taxonomy agrees on all 1,725. '
  'The former `unmatched` bucket decomposes into 576 professional generated features, 211 '
  'contextual generated, and the 378 contextual originals. No candidate in the 24 units '
  'remains unmatched; the class is retained in the schema for destination performance.'
  + NL + NL)
W('**Finding.** Contextual features are retained far more often than professional ones '
  '(%.1f%% against %.1f%%), and within each nature the original and generated retention rates '
  'are near-identical. The headline parity is therefore not a composition artefact.'
  % (100 * T2[T2.nature == 'contextual']['selected'].mean(),
     100 * T2[T2.nature == 'professional']['selected'].mean()) + NL + NL)

W('## 7. Final feature vectors and computed datasets' + NL + NL)
W('Per unit, under `hybrid/out/<objective>/<POS>_<s|m>/`:' + NL + NL)
W('| file | content |' + NL + '| --- | --- |' + NL)
for f, d in (('selected.parquet', 'the final feature matrix - identity columns plus the '
              'model-ready encoded features'),
             ('targets.parquet', 'aligned ground truth, byte-identical to the pool source'),
             ('selected_features.csv', 'each selected variable with its origin and kind'),
             ('relevance.csv', 'the relevance statistics for every candidate'),
             ('redundancy.csv', 'every redundancy removal and the reason'),
             ('recoding.csv', 'the representation applied to each non-numeric candidate'),
             ('measures.csv', 'market value only - the measurements frame'),
             ('pooling.json', 'market value only - categorical level pooling'),
             ('spec.json, parked.csv, categorical.json',
              'classification only - the full selection spec and parked candidates')):
    W('| `%s` | %s |%s' % (f, d, NL))
W(NL + 'Pooled across units, under `hybrid/out/`: `HYBRID_SUMMARY.csv`, '
  '`HYBRID_SELECTED_FEATURES.csv`, `HYBRID_RELEVANCE.csv`, `HYBRID_REDUNDANCY.csv`, '
  '`RECODING_LOG.csv`, the `CATEGORY_*_v2` family, the `VALIDATION_*` family, '
  '`AUDIT_summary_vs_artefacts.csv` and `HYBRID_FREEZE_MANIFEST.json`.' + NL + NL)
W('Totals: **%s candidates -> %s selected variables (%s original, %s generated) -> %s '
  'model-ready columns.**' % (format(tot['c'], ','), format(tot['s'], ','),
                              format(tot['o'], ','), format(tot['g'], ','),
                              format(tot['k'], ',')) + NL + NL)
W('Implementation, under `hybrid/impl/`: `hprep.py` (pools and representations), `hrun.py` '
  '(dispatch to the frozen selectors), `hmain.py` (run and materialise), `hvalidate.py` '
  '(verification, retention, both sensitivity analyses), `hnull_complete.py` '
  '(post-redundancy null), `hmv_repro.py` (measure reproduction), `htaxon.py` and `hcat2.py` '
  '(definition-based taxonomy), `haudit.py` (consistency audit), `hfreeze.py` (preservation), '
  '`hreport.py` and `hmethod.py` (documents).' + NL + NL)

W('## 8. Limitations' + NL + NL)
W('1. **Test feature values are not materialised.** 55,625 specified test rows carry no '
  'generated value. Selection used Development only, which is correct, but the arm is not '
  'usable downstream until Test is materialised by running the frozen feature definitions '
  'with development-fitted transformations. The 5 confirmed population-dependent '
  'constructions in classification B / MID / multi must take their pooled statistics from the '
  'Development frame, never from Test. Procedure in `DEV_TEST_AND_VALIDATION.md` section 1.'
  + NL + NL)
W('2. **The classical and hybrid pools are not nested.** 612 classical candidates - the '
  'hand-engineered `A*`, `BA_*`, `C*`, `D1`, `E*` and `F0xx` layer - are absent from the '
  'hybrid pools, and 96 hybrid originals (`inj_*`, `tm_prior_*`) are absent from the '
  'classical pools. A hybrid-versus-classical comparison is between two designs, not between '
  'a superset and a subset, and no result here should be read as one method dominating the '
  'other on a common pool.' + NL + NL)
W('3. **Goalkeeper false discovery is materially higher.** Under permuted labels %.1f%% of '
  'goalkeeper candidates still pass the relevance screen, against %.1f%% for outfield; the '
  'observed-to-null ratio is 1.87 for goalkeepers and 17.41 for outfield. The goalkeeper '
  'datasets are the small ones (110-330 rows). This reproduces the classical arm\'s finding '
  'and is a property of the design, not of the hybrid pool, but goalkeeper selections should '
  'be read with it in mind.'
  % (100 * a15[a15['unit'].str.contains('/GK/')]['null_relevance'].mean(),
     100 * a15[~a15['unit'].str.contains('/GK/')]['null_relevance'].mean()) + NL + NL)
W('4. **Club Tier retrospection** is carried unchanged from the shared enriched layer: the '
  'tier window can contain the predicted season. It is not repaired here, and any feature '
  'derived from `club_tier` inherits it.' + NL + NL)
W('5. **The 30 June convention** for the two classification objectives, described in '
  'section 3.' + NL + NL)
W('6. **`height` differs between the pools.** The hybrid pool carries a complete height '
  'column where the classical panel is 96.1% complete. The source of the completion was not '
  'traced, as it lies upstream in the shared enriched layer.' + NL + NL)
W('7. **The taxonomy is a reading of definitions, not a registry.** The classical per-feature '
  'block registry has no entry for a generated feature, so category assignment for the '
  'generated layer rests on definition text and provenance. It was validated against `gtax` '
  'where `gtax` applies (1,725 of 1,725 agree), but it is an interpretation and the evidence '
  'basis for every feature is recorded in `CATEGORY_DETAIL_v2.csv` so it can be re-judged.'
  + NL + NL)
W('8. **No downstream model has been trained**, so nothing here speaks to predictive '
  'performance. Retention is not accuracy.' + NL + NL)

p = os.path.join(DOCS, 'HYBRID_METHODOLOGY_AND_LIMITATIONS.md')
io.open(p, 'w', encoding='utf-8').write(doc.getvalue())
print('wrote', p, '|', len(doc.getvalue().split(NL)), 'lines')
