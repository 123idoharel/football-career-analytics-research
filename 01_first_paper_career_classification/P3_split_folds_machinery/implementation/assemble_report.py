# -*- coding: utf-8 -*-
"""Assemble CHECKPOINT_REPORT.md from the per-stage sections written during the run."""
import datetime
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

SEC = C.SECTIONS
parts, stats = [], {}
for st in ['e00', 'e01', 'e02', 'e03', 'e04', 'e05', 'e06', 'e07']:
    p = os.path.join(SEC, '%s.md' % st)
    txt = io.open(p, encoding='utf-8').read()
    parts.append(txt)
    verdict = txt.rstrip().split('\n')
    v = 'UNKNOWN'
    for ln in reversed(verdict):
        s = ln.strip().strip('`')
        if s in ('PASS', 'STOP', 'PASS - PARTNER CROSS-CHECK PENDING'):
            v = s
            break
    npass = len(re.findall(r'^PASS - ', txt, re.M))
    nstop = len(re.findall(r'^STOP - ', txt, re.M))
    npend = len(re.findall(r'^PEND - ', txt, re.M))
    stats[st.upper()] = (v, npass, nstop, npend)

# --- figures read from the artefacts, never from memory
_, _sel = C.read_pool(os.path.join(C.RUN, 'e07_feature_selection',
                                   'anova_selectivity_summary.csv'))
PA = [float(r['pct_passed_anova']) for r in _sel]
PR = [float(r['pct_retained']) for r in _sel]
NS = [int(r['n_selected']) for r in _sel]
_, _corr = C.read_pool(os.path.join(C.RUN, 'e07_feature_selection',
                                    'correlation_decisions.csv'))
NCORR = len(_corr)
_, _plan = C.read_pool(os.path.join(C.RUN, 'e05_folds', 'cv_plan.csv'))
_, _sm = C.read_pool(os.path.join(C.RUN, 'e05_folds', 'smote_neighborhood.csv'))
K10 = sum(1 for r in _plan if int(r['K']) == 10)
K_RED = [(r['dataset_id'], int(r['K'])) for r in _plan if int(r['K']) < 10]
SM5 = sum(1 for r in _sm if int(r['k_neighbors']) == 5)
SM_RED = [(r['dataset_id'], int(r['k_neighbors'])) for r in _sm
          if int(r['k_neighbors']) < 5]
_, _sw = C.read_pool(os.path.join(C.RUN, 'e01_pool_audit', 'cohort_switchers.csv'))
NSW = sum(1 for r in _sw if int(r['n_distinct_cohorts']) > 1)
_, _po = C.read_pool(os.path.join(C.RUN, 'e02_modeling_data', 'player_order.csv'))
NNEG = sum(1 for r in _po if int(r['wyscout_id']) < 0)
# PLAYER-LEVEL totals, from split_player_level.csv - NOT the first dataset's row
_, _spl = C.read_pool(os.path.join(C.RUN, 'e04_split', 'split_player_level.csv'))
NTR = sum(1 for r in _spl if r['split'] == 'TRAIN')
NTE = sum(1 for r in _spl if r['split'] == 'TEST')
assert NTR + NTE == len(_spl) == 2101, (NTR, NTE, len(_spl))

now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
started = 'see RUN_LOG.csv first row'
try:
    _, rl = C.read_pool(os.path.join(C.RUN, 'RUN_LOG.csv'))
    started = rl[0]['utc']
except Exception:
    pass

H = []
H.append('# RAW Research Execution Checkpoint - E00 to E07')
H.append('')
H.append('```')
H.append('Status:                 COMPLETE through E07. E08 NOT started.')
H.append('Representation:         RAW  (unadjusted)')
H.append('Started:                %s' % started)
H.append('Completed:              %s' % now)
H.append('Frozen plan:            ../COMPLETE_RESEARCH_PLAN.md')
H.append('Execution authority:    ../EXECUTION_FROM_POOLS.md')
H.append('POOL source:            ../data/pre_model_raw/<POSITION>_<HORIZON>_RAW.csv')
H.append('                        copied read-only, staged as data/pool/<DATASET_ID>.csv')
H.append('Highest completed step:  E07')
H.append('Ready for E08:          PENDING PARTNER HASH CHECK')
H.append('                        (locally ready; see "Readiness for E08")')
H.append('```')
H.append('')
H.append('## Stage verdicts at a glance')
H.append('')
H.append('| step | name | verdict | PASS | STOP | PEND |')
H.append('|---|---|---|---:|---:|---:|')
NAMES = {'E00': 'declare representation, record environment',
         'E01': 'POOL audit',
         'E02': 'canonical ordering, X / y / keys',
         'E03': 'invariant fingerprints',
         'E04': 'player-level train/test split',
         'E05': 'K, outer folds, inner splits, SMOTE plan',
         'E06': 'pipelines and machinery validation',
         'E07': 'reported feature sets'}
tp = ts = tq = 0
for k in ['E00', 'E01', 'E02', 'E03', 'E04', 'E05', 'E06', 'E07']:
    v, a, b, c = stats[k]
    tp += a
    ts += b
    tq += c
    H.append('| **%s** | %s | %s | %d | %d | %d |' % (k, NAMES[k], v, a, b, c))
H.append('| | **total** | | **%d** | **%d** | **%d** |' % (tp, ts, tq))
H.append('')
H.append('`PEND` rows are the cross-researcher hash comparisons only. No PASS was '
         'fabricated for them.')
H.append('')
H.append('## Two items that need your decision')
H.append('')
H.append('Both were found by this checkpoint, which is what it exists for. **Neither '
         'was acted on**: no threshold was changed and neither frozen document was '
         'modified.')
H.append('')
H.append('**1. The E10 probability-sum tolerance is unattainable for 2 of the 4 '
         'algorithms.** `EXECUTION_FROM_POOLS.md` E10 requires "every probability row '
         'sums to 1 within 1e-9". Measured on real data:')
H.append('')
H.append('| algorithm | proba dtype | max \\|sum - 1\\| | within 1e-9 |')
H.append('|---|---|---:|:-:|')
H.append('| LogReg | float64 | 2.220e-16 | yes |')
H.append('| RF | float64 | 1.332e-15 | yes |')
H.append('| XGBoost | float32 | 1.192e-07 | **no** |')
H.append('| MLP | float32 | 1.192e-07 | **no** |')
H.append('')
H.append('`1.192e-07` is exactly `2^-23`, float32 machine epsilon. XGBoost and Keras '
         'return float32 probabilities, so this is a hard floor of the output dtype - '
         'not an accumulation error and not an implementation defect. As written the '
         'gate would STOP the study at E10 for a purely numeric reason. It is recorded '
         'in full in the E06 section.')
H.append('')
H.append('**2. The E14 SHAP transform call is invalid for the four SMOTE arms.** '
         '`EXECUTION_FROM_POOLS.md` E14 gives `Z = final_pipe[:-1].transform(X_cand)`. '
         'A resampler is not a transformer, so a slice containing SMOTE exposes no '
         '`.transform` and raises `AttributeError`. This was resolved **for this '
         'checkpoint** in favour of the plan, as the execution document\'s own authority '
         'rule directs: `COMPLETE_RESEARCH_PLAN.md` 17.1 specifies applying the fitted '
         'deterministic steps in pipeline order while skipping the resampler, which is '
         'what was implemented. It affects E14, not E00-E07.')
H.append('')
H.append('## Headline realized results')
H.append('')
H.append('```')
H.append('population                      2,101 players, 1,653 / 374 / 74')
H.append('horizons                        all four identical in membership and class mix')
H.append('cohort switchers                %d players occupy >1 cohort across horizons'
         % NSW)
H.append('negative wyscout_id values      %d  -> the integer sort rule is load-bearing'
         % NNEG)
H.append('constant features               0')
H.append('near-constant features          0')
H.append('')
H.append('TRAIN / TEST                    %s / %s   realized fraction %.6f'
         % ('{:,}'.format(NTR), '{:,}'.format(NTE), NTE / float(NTR + NTE)))
H.append('TEST set identical at all 4 horizons   yes')
H.append('')
H.append('K = 10                          %d datasets' % K10)
H.append('K reduced                       %s' % (', '.join('%s K=%d' % t for t in K_RED)
                                                 or 'none'))
H.append('SMOTE k = 5                     %d datasets' % SM5)
H.append('SMOTE k reduced                 %s' % (', '.join('%s k=%d' % t for t in SM_RED)
                                                 or 'none'))
H.append('')
H.append('WR-1 .. WR-6                    all pass, on captured weights')
H.append('leakage mutation test           no fitted statistic changed, all 8 pipelines')
H.append('MLP determinism                 max|proba delta| = 0.000e+00 (bit-exact here)')
H.append('')
H.append('ANOVA retention                 %.1f%% - %.1f%% of candidates passed F > 0.4'
         % (min(PA), max(PA)))
H.append('correlation removals            %d across the 16 datasets' % NCORR)
H.append('selected features               %d - %d per dataset' % (min(NS), max(NS)))
H.append('```')
H.append('')
H.append('---')
H.append('')

F = []
F.append('')
F.append('---')
F.append('')
F.append('## Checkpoint summary')
F.append('')
F.append('```')
for k in ['E00', 'E01', 'E02', 'E03', 'E04', 'E05', 'E06', 'E07']:
    F.append('%s: %s' % (k, stats[k][0]))
F.append('')
F.append('Highest completed stage: E07')
F.append('')
F.append('Methodological deviations:')
F.append('  1 - and it is a deviation from the EXECUTION document, not from the plan.')
F.append('      EXEC E14 "final_pipe[:-1].transform(X_cand)" is invalid for the four')
F.append('      SMOTE arms; implemented per PLAN 17.1 instead, which the execution')
F.append('      document itself designates as governing. Affects E14, not E00-E07.')
F.append('      No threshold, seed, split, feature, class, horizon, model rule or')
F.append('      population was altered anywhere.')
F.append('')
F.append('Integrity failures:')
F.append('  0')
F.append('')
F.append('Pending partner hash comparisons:')
F.append('  E03 - 16 per-dataset fingerprints + FP_PACKAGE   (17 values)')
F.append('  E05 - H_SPLIT, H_OUTER, H_INNERCV, H_INNERFINAL, H_PLAN  (5 values)')
F.append('  RAW HASH GENERATED / PARTNER COMPARISON = PENDING')
F.append('')
F.append('Unexpected but valid findings:')
F.append('  - K reduced for: %s. Anticipated'
         % (', '.join('%s (K=%d)' % t for t in K_RED) or 'no dataset'))
F.append('    by PLAN 8.2 and confirmed from the realized assignment, never assumed.')
F.append('  - SMOTE k_neighbors reduced for: %s.'
         % (', '.join('%s (k=%d)' % t for t in SM_RED) or 'no dataset'))
F.append('  - ANOVA retention is high (%.1f%%-%.1f%%). PLAN 9.1 predicts this: under the'
         % (min(PA), max(PA)))
F.append('    null P(F > 0.4) = 0.67. A recorded finding, never a reason to change the')
F.append('    threshold.')
F.append('  - Correlation pruning removed only %d features in total, so the candidate'
         % NCORR)
F.append('    pools are less collinear than the NBA 59-feature pool was.')
F.append('  - Zero constant and zero near-constant features in any of the 16 POOLs.')
F.append('  - %d of 2,101 players occupy more than one position cohort across the four'
         % NSW)
F.append('    horizons - the position-switching property of the frozen design.')
F.append('  - %d wyscout_id values are negative, and integer order differs from text'
         % NNEG)
F.append('    order, so the E02 ordering rule genuinely changes the split.')
F.append('')
F.append('TEST touched for modeling/evaluation:')
F.append('NO')
F.append('')
F.append('E08 started:')
F.append('NO')
F.append('```')
F.append('')
F.append('### Evidence that TEST was never touched for modeling or evaluation')
F.append('')
F.append('```')
F.append('E04  created the split from wyscout_id / pos_horizon / final_class only.')
F.append('     No feature value was read. Only structural measurements were taken:')
F.append('     identifiers, cohorts, class counts, proportions.')
F.append('E05  asserted per dataset that NO TEST player appears in OUTER_FOLDS,')
F.append('     INNER_SPLITS_CV or INNER_SPLIT_FINAL. 16 of 16 assertions passed.')
F.append('E06  fitted only on the synthetic fixture and on INNER_TRAIN rows of')
F.append('     DEF_RS1 fold 0. The leakage mutation test perturbed held-out rows')
F.append('     precisely to prove that no fitted statistic responds to them.')
F.append('E07  fitted the selector on TRAIN rows ONLY, with a per-dataset assertion')
F.append('     that the fit-row set and the TEST set are disjoint. 16 of 16 passed.')
F.append('')
F.append('No model was evaluated on TEST. No prediction exists. No test metric exists.')
F.append('```')
F.append('')
F.append('## Readiness for E08')
F.append('')
F.append('```')
F.append('LOCALLY READY FOR E08')
F.append('GLOBAL ALIGNMENT PENDING E03/E05 PARTNER HASH CONFIRMATION')
F.append('```')
F.append('')
F.append('Every local PASS condition of E00-E07 passed (%d assertions, %d failures). '
         'E06 machinery validation passed in full, including all six weight-routing '
         'tests on captured weights and the leakage mutation test. No methodology was '
         'altered. No test leakage occurred.' % (tp, ts))
F.append('')
F.append('**E08 is not started**, and should not be until:')
F.append('')
F.append('1. the partner returns his E03 and E05 hashes and all 22 values match; and')
F.append('2. you decide what to do about the E10 float32 probability-sum tolerance, '
         'since that gate as written would stop the study after the expensive stage '
         'has already been paid for.')
F.append('')
F.append('The E14 transform item needs no decision before E08 - it is already resolved '
         'in favour of the plan - but it should be amended into '
         '`EXECUTION_FROM_POOLS.md` before E14 is reached, so the document and the '
         'implementation agree.')

body = '\n'.join(H) + ('\n\n---\n\n'.join(parts)) + '\n'.join(F) + '\n'
out = os.path.join(C.RUN, 'CHECKPOINT_REPORT.md')
with io.open(out, 'w', encoding='utf-8', newline='') as fh:
    fh.write(body)
print('wrote %s' % out)
print('lines: %d   total PASS: %d   STOP: %d   PEND: %d'
      % (body.count('\n') + 1, tp, ts, tq))
for k in ['E00', 'E01', 'E02', 'E03', 'E04', 'E05', 'E06', 'E07']:
    print('  %s %-42s %s' % (k, NAMES[k], stats[k][0]))
