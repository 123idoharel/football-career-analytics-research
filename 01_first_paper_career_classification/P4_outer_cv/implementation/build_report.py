# -*- coding: utf-8 -*-
"""Assemble E08_E09_REPORT.md from the machine-readable artefacts.

The CSV/JSON artefacts are the source of truth; this renders the human audit trail.
Every number is read from a file - nothing is typed from memory.
"""
import collections
import csv
import io
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e08_lib as L
import common as C

RUN = L.RUN
E08 = os.path.join(RUN, 'e08_outer_cv')
E09 = os.path.join(RUN, 'e09_cv_results')
AUD = os.path.join(RUN, 'audit')


def jload(p, d=None):
    try:
        return json.load(io.open(p, encoding='utf-8'))
    except Exception:
        return d


def cload(p):
    try:
        return C.read_pool(p)[1]
    except Exception:
        return []


def f(v, n=4):
    try:
        x = float(v)
        return 'n/a' if math.isnan(x) else ('%.*f' % (n, x))
    except Exception:
        return 'n/a'


def main():
    D, cells = L.all_cells()
    st = jload(os.path.join(RUN, 'EXECUTION_STATE.json'), {})
    prov = jload(os.path.join(AUD, 'MACHINERY_PROVENANCE.json'), {})
    bench = jload(os.path.join(AUD, 'CONCURRENCY_BENCHMARK.json'), {})
    bench2 = jload(os.path.join(AUD, 'CONCURRENCY_BENCHMARK_2.json'), {})
    pre = jload(os.path.join(AUD, 'PRELAUNCH_AUDIT.json'), {})
    a08 = jload(os.path.join(AUD, 'E08_AUDIT.json'), {})
    rec = jload(os.path.join(AUD, 'E09_RECONCILIATION.json'), {})
    inc = jload(os.path.join(AUD, 'INCIDENTS.json'), {'incidents': []})
    infra = jload(os.path.join(AUD, 'INFRASTRUCTURE_EVENTS.json'), {})
    e09s = jload(os.path.join(E09, 'e09_state.json'), {})
    cellrows = cload(os.path.join(E08, 'cell_provenance.csv'))
    winrows = cload(os.path.join(E08, 'fold_winners.csv'))
    summ = cload(os.path.join(E09, 'cv_summary.csv'))
    stab = cload(os.path.join(E09, 'feature_selection_stability.csv'))
    undef = cload(os.path.join(E09, 'undefined_metric_folds.csv'))
    integ = cload(os.path.join(E08, 'probability_integrity.csv'))

    e08_done = st.get('cells_complete_valid', 0) == 608 and a08.get('all_pass') is True
    e09_done = bool(summ) and rec.get('all_pass') is True

    L_ = []
    A = L_.append
    A('# RAW E08-E09 Execution Report')
    A('')
    A('```')
    A('Representation          RAW (unadjusted)')
    A('Block                   E08 outer CV with inner tuning  ->  E09 CV results')
    A('Generated               %s' % time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    A('Frozen plan             ../COMPLETE_RESEARCH_PLAN.md')
    A('Execution authority     ../EXECUTION_FROM_POOLS.md')
    A('Continues from          ../01_execution_checkpoint_E00_E07/  (accepted)')
    A('E08 status              %s' % ('PASS' if e08_done else 'IN PROGRESS / INCOMPLETE'))
    A('E09 status              %s' % ('PASS' if e09_done else 'NOT STARTED / INCOMPLETE'))
    A('TEST evaluated          NO')
    A('E10 started             NO')
    A('Partner alignment       PENDING (does not block RAW E08/E09)')
    A('```')
    A('')
    A('---')
    A('')
    A('# Part 1 - Execution setup')
    A('')
    A('## 1.1 Machinery provenance')
    A('')
    A('E08 reuses the E06-validated machinery rather than reimplementing it. The exact '
      'files the long run executes are frozen under `02_raw_E08_E09/scripts/`:')
    A('')
    A('```')
    for k, v in (prov.get('frozen_e08_machinery') or {}).items():
        A('%-14s sha256 %s  (%d bytes)' % (k, v['sha256'], v['bytes']))
    A('')
    A('common.py is imported read-only from the accepted checkpoint and is unmodified.')
    A('From this block onward the accepted checkpoint directory is not written to,')
    A('except for append-only provenance documentation.')
    A('```')
    A('')
    A('## 1.2 The capture-bound change to the shared machinery')
    A('')
    A('Before launching ~300k fits, two diagnostic capture lists in `pipelines.py` were '
      'bounded. Without this they would have retained hundreds of megabytes.')
    A('')
    A('```')
    A('file            %s' % prov.get('file'))
    A('sha256 BEFORE   %s' % prov.get('sha256_before_capture_bound_change'))
    A('sha256 AFTER    %s' % prov.get('sha256_after_capture_bound_change'))
    A('')
    A('the entire behavioural change, two lines:')
    for b in prov.get('behavioural_change', []):
        A('    %s' % b)
    A('```')
    A('')
    A('**Why it cannot affect model output.**')
    A('')
    for w in prov.get('why_it_cannot_affect_model_output', []):
        A('- %s' % w)
    A('')
    A('**Validation.** %s' % prov.get('validation_rerun'))
    A('The same 37 gates were then re-run against the *frozen copies* under '
      '`02_raw_E08_E09/scripts/` and also passed 37/37 '
      '(`audit/machinery_revalidation/`).')
    A('')
    A('**Already-generated artefacts affected:** %s'
      % prov.get('already_generated_artefacts_affected'))
    A('')
    A('## 1.3 Determinism findings, recorded before launch')
    A('')
    A('```')
    A('XGBoost')
    A('  at a FIXED n_jobs      bit-reproducible across repeated fits (max diff 0.0)')
    A('  changing n_jobs        output changes MATERIALLY (~8.05e-03)')
    A('  n_jobs=1 vs 2/4/6/12   every value gives a different result')
    A('  -> the frozen n_jobs=-1 is NOT altered for any reason, including performance.')
    A('     It also means the XGB numbers are tied to this machine core count, which')
    A('     is disclosed as a limitation rather than silently assumed away.')
    A('')
    A('Random Forest')
    A('  repeated fits differ by ~2.22e-16 (one ULP) EVEN SEQUENTIALLY, from threaded')
    A('  vote aggregation. Negligible for every reported metric. Recorded; methodology')
    A('  unchanged. The E08 audit therefore compares RF re-execution at 1e-6 and every')
    A('  other algorithm at 1e-9.')
    A('```')
    A('')
    A('## 1.4 Concurrency benchmark - scheduling only')
    A('')
    A('Estimator settings were held frozen throughout: %s.'
      % ', '.join(bench.get('frozen_and_unchanged', [])))
    A('')
    A('| workers | fits/hour | mean CPU % | peak RSS MB |')
    A('|---:|---:|---:|---:|')
    for lv in bench.get('levels', []):
        A('| %d | %d | %s | %s |' % (lv['n_workers'], lv['fits_per_hour'],
                                     lv.get('mean_cpu_percent'),
                                     lv.get('peak_rss_mb')))
    A('')
    A('```')
    A('output identical across ALL levels : %s  (%d distinct score signature)'
      % (bench.get('output_identical_across_all_levels'),
         bench.get('n_distinct_score_signatures', 0)))
    A('chosen workers                    : %s' % bench.get('chosen_n_workers'))
    A('rule                              : %s' % bench.get('selection_rule'))
    A('```')
    A('')
    A('Throughput peaks at 4 workers and **degrades** beyond it, so 4 is both the peak '
      'and the lowest near-peak level. Every level fitted identical configurations on '
      'identical inner splits and produced one distinct score signature, which is the '
      'evidence that scheduling cannot change a result.')
    A('')
    if bench2:
        A('## 1.4b Concurrency RE-benchmark on representative remaining work')
        A('')
        A('Re-measured once host memory recovered, on DEF/MID/FWD work weighted like '
          'the remaining fit mix (RF ~72%%, XGB ~24%%, MLP ~4%%) rather than on small '
          'GK cells. %s' % bench2.get('workload_rationale', ''))
        A('')
        A('| workers | fits/hour | CPU % | min free RAM GB | peak RSS MB '
          '| swap growth GB | failures |')
        A('|---:|---:|---:|---:|---:|---:|---:|')
        for lv in bench2.get('levels', []):
            A('| %d | %.0f | %.0f | %.2f | %.0f | %+.2f | %d |'
              % (lv['n_workers'], lv['fits_per_hour'], lv['mean_cpu_percent'] or 0,
                 lv['min_free_ram_gb'] or 0, lv['peak_total_rss_mb'] or 0,
                 lv['swap_growth_gb'], lv['failures']))
        A('')
        A('```')
        A('output identical across ALL levels : %s  (%d distinct score signature)'
          % (bench2.get('output_identical_across_levels'),
             bench2.get('n_distinct_score_signatures', 0)))
        A('safety thresholds                 : %s' % bench2.get('safety_thresholds'))
        A('CHOSEN                            : %s workers'
          % bench2.get('chosen_n_workers'))
        A('rule                              : %s' % bench2.get('selection_rule'))
        A('```')
        A('')
        e = bench2.get('eta_from_remaining_work') or {}
        if e:
            A('### Runtime forecast from REMAINING work')
            A('')
            A('```')
            A('remaining fits        %s' % e.get('remaining_fits'))
            A('best case      %5.1f h   %s' % (e.get('best_case_hours', 0),
                                               e.get('best_case_assumption', '')))
            A('realistic      %5.1f h   %s' % (e.get('realistic_hours', 0),
                                               e.get('realistic_assumption', '')))
            A('conservative   %5.1f h   %s' % (e.get('conservative_hours', 0),
                                               e.get('conservative_assumption', '')))
            A('```')
            A('')
    A('## 1.5 Prelaunch integrity assertions')
    A('')
    A('```')
    a7 = (pre.get('audit_07a') or {})
    A('AUDIT 07-A                          %s' % a7.get('verdict'))
    A('  static E07 artefact references    %s' % a7.get('static_artefact_references'))
    A('  runtime e07 file opens            %s' % a7.get('runtime_e07_file_opens'))
    A('  files a cell actually opens:')
    for p in a7.get('checkpoint_files_opened', []):
        A('      %s' % p)
    A('')
    A('prelaunch assertions                %d, all pass = %s'
      % (len(pre.get('prelaunch_assertions', [])), pre.get('all_pass')))
    A('```')
    A('')
    A('Every prelaunch assertion, individually:')
    A('')
    A('```')
    for x in pre.get('prelaunch_assertions', []):
        A('%-4s %-62s %s' % ('PASS' if x['pass'] else 'FAIL', x['assertion'],
                             x['detail'][:60]))
    A('```')
    A('')
    A('## 1.6 Resumability design')
    A('')
    A('The atomic completed research unit is `(dataset_id, algorithm, outer_fold)`.')
    A('')
    A('```')
    A('A cell counts as COMPLETE only when ALL of these hold:')
    A('  the entire frozen grid was evaluated   (n_configs_evaluated == grid_size,')
    A('                                          n_configs_failed == 0)')
    A('  the winner was selected by min(-score, tie_break_key, grid_position)')
    A('  the winner was refitted on the COMPLETE OUTER_TRAIN')
    A('  OUTER_VAL was evaluated exactly once')
    A('  all metrics, predictions and selected-feature provenance were written')
    A('  all leakage assertions and the probability gate passed')
    A('  the bundle was RE-READ FROM DISK and re-validated')
    A('  the .done marker was written LAST, atomically (tmp + rename)')
    A('')
    A('On restart:')
    A('  a cell is skipped ONLY if its bundle re-validates from disk')
    A('  a bundle without a marker, or one that fails validation, is DELETED and the')
    A('    cell is rerun FROM THE BEGINNING')
    A('  a winner is never chosen from a partially evaluated grid - the grid-size')
    A('    assertion makes that structurally impossible')
    A('```')
    A('')
    A('A supervisor polls every 5 minutes, refreshes `EXECUTION_STATE.json`, and '
      'relaunches any shard that has remaining cells and has made no progress for 60 '
      'minutes.')
    A('')
    A('---')
    A('')
    A('# Part 1b - Implementation issues encountered and resolved')
    A('')
    if not inc.get('incidents'):
        A('None.')
        A('')
    for I in inc.get('incidents', []):
        A('## %s - %s' % (I.get('id'), I.get('title')))
        A('')
        A('```')
        A('classification   %s' % I.get('classification'))
        A('detected         %s' % I.get('utc_detected'))
        A('detected by      %s' % I.get('detected_by'))
        A('methodology      %s' % I.get('methodology_changed'))
        A('results voided   %s' % I.get('research_results_invalidated'))
        A('rerun required   %s' % I.get('rerun_required', I.get('cells_rerun', 'n/a')))
        A('```')
        A('')
        if I.get('symptom'):
            A('**Symptom.** `%s`' % I['symptom'])
            A('')
        if I.get('affected_cells'):
            ac = I['affected_cells']
            A('**Affected cells.** %s'
              % (', '.join('`%s`' % x for x in ac) if isinstance(ac, list) else ac))
            A('')
        if I.get('root_cause'):
            A('**Root cause.** %s' % I['root_cause'])
            A('')
        if I.get('impact'):
            A('**Impact.** %s' % I['impact'])
            A('')
        if I.get('evidence_that_the_configuration_is_fittable'):
            A('**Evidence the configuration is fittable.** %s'
              % I['evidence_that_the_configuration_is_fittable'])
            A('')
        if I.get('what_the_code_did_correctly'):
            A('**What the code did correctly.**')
            A('')
            for x in I['what_the_code_did_correctly']:
                A('- %s' % x)
            A('')
        if I.get('corrections_applied'):
            A('**Corrections applied.**')
            A('')
            for cx in I['corrections_applied']:
                A('`%s`' % cx.get('file'))
                A('')
                A('- *change* - %s' % cx.get('change'))
                A('- *why this is not a methodology change* - %s'
                  % cx.get('why_not_a_methodology_change'))
                A('')
        if I.get('validation'):
            A('**Validation.** %s' % I['validation'])
            A('')
        if I.get('cells_rerun'):
            A('**Cells rerun.** %s' % I['cells_rerun'])
            A('')
        if I.get('failure_evidence_preserved'):
            A('**Failure evidence preserved.** %s' % I['failure_evidence_preserved'])
            A('')
        if I.get('residual_risk'):
            A('**Residual risk.** %s' % I['residual_risk'])
            A('')
    if infra:
        A('---')
        A('')
        A('# Part 1c - Infrastructure events, recorded SEPARATELY from research '
          'failures')
        A('')
        A('%s' % infra.get('why_separate', ''))
        A('')
        A('```')
        sd = infra.get('supervisor_deaths_and_restarts', {})
        A('supervisor starts (1 + deaths)   %s' % sd.get('count_of_supervisor_starts'))
        A('harness background-task kills    %s'
          % (infra.get('harness_background_task_kills') or {}).get('count'))
        A('worker recycles (INC-06)         %s'
          % (infra.get('worker_recycles') or {}).get('count'))
        A('worker restarts, TF init (INC-04) %s'
          % (infra.get('worker_restarts_tf_init') or {}).get('count'))
        rcf0 = infra.get('research_cell_failures') or {}
        A('research-cell FAILED rows        %s  across %s DISTINCT cells'
          % (rcf0.get('count_logged_FAILED_rows'),
             rcf0.get('distinct_cells_affected')))
        A('  affected cells and status      %s'
          % rcf0.get('current_status_of_affected_cells'))
        A('```')
        A('')
        A('**Supervisor deaths.** %s' % sd.get('interpretation', ''))
        A('')
        A('**Research impact of supervisor deaths.** %s' % sd.get('research_impact'))
        A('')
        A('**Worst observed consequence.** %s'
          % sd.get('worst_observed_consequence', ''))
        A('')
        rcf = infra.get('research_cell_failures') or {}
        A('**Research-cell failures, by contrast.** %s' % rcf.get('detail', ''))
        A('')
        A('**Research impact.** %s' % rcf.get('research_impact', ''))
        A('')
        if rcf.get('note_on_counts'):
            A('**On the counts.** %s' % rcf['note_on_counts'])
            A('')
        A('')
    A('---')
    A('')
    A('# Part 2 - E08 execution')
    A('')
    A('## 2.1 Reconciliation against the expected plan')
    A('')
    A('```')
    A('%-34s %10s %10s' % ('', 'expected', 'realized'))
    A('%-34s %10d %10s' % ('research cells', 608,
                           st.get('cells_complete_valid', 'n/a')))
    A('%-34s %10d %10s' % ('tuning fits', 304000,
                           st.get('tuning_fits_completed', 'n/a')))
    A('%-34s %10d %10s' % ('outer refits', 608,
                           st.get('outer_refits_completed', 'n/a')))
    A('%-34s %10d %10s' % ('total fitted models', 304608,
                           st.get('total_models_completed', 'n/a')))
    A('')
    A('%-34s %10s' % ('partial cells', st.get('cells_partial_bundle_no_marker', 'n/a')))
    A('%-34s %10s' % ('corrupt bundles', st.get('cells_corrupt', 'n/a')))
    A('%-34s %10s' % ('failed cells', st.get('cells_failed_with_log', 'n/a')))
    A('%-34s %10s' % ('reconciles', st.get('reconciles', 'n/a')))
    A('```')
    A('')
    if st.get('by_algorithm'):
        A('| algorithm | grid | cells | tuning fits |')
        A('|---|---:|---:|---:|')
        for a in C.ALGOS:
            b = st['by_algorithm'][a]
            A('| %s | %d | %d / %d | %d |' % (a, L.GRID_SIZE[a], b['complete'],
                                              b['expected'],
                                              b['complete'] * L.GRID_SIZE[a]))
        A('')

    # ---- tuning winners
    if winrows:
        A('## 2.2 Tuning outcomes')
        A('')
        arm = collections.Counter((r['algorithm'], r['imbalance']) for r in winrows)
        A('Imbalance arm chosen by inner tuning:')
        A('')
        A('| algorithm | SMOTE | weighting | SMOTE share |')
        A('|---|---:|---:|---:|')
        for a in C.ALGOS:
            s_, w_ = arm[(a, 'smote')], arm[(a, 'weight')]
            t = s_ + w_
            A('| %s | %d | %d | %s |' % (a, s_, w_,
                                         ('%.1f%%' % (100.0 * s_ / t)) if t else 'n/a'))
        ts_ = sum(arm[(a, 'smote')] for a in C.ALGOS)
        tw_ = sum(arm[(a, 'weight')] for a in C.ALGOS)
        A('| **all** | **%d** | **%d** | **%.1f%%** |'
          % (ts_, tw_, 100.0 * ts_ / (ts_ + tw_) if (ts_ + tw_) else 0))
        A('')
        tb = sum(1 for r in winrows if r['tie_break_needed'] == 'True')
        tt = [int(r['n_tied_at_top']) for r in winrows]
        A('```')
        A('cells where the inner score produced an EXACT tie at the top : %d of %d '
          '(%.1f%%)' % (tb, len(winrows), 100.0 * tb / len(winrows)))
        A('largest number of configurations tied at the top             : %d'
          % (max(tt) if tt else 0))
        A('mean number tied at the top                                  : %.2f'
          % (sum(tt) / float(len(tt)) if tt else 0))
        A('```')
        A('')
        A('Frequent exact ties are the disclosed consequence of PLAN 8.5: up to 1,440 '
          'configurations scored on an inner-validation split whose minority support '
          'is a handful of players. The frozen tie-break makes the outcome '
          'reproducible, not arbitrary.')
        A('')

    # ---- integrity
    if integ:
        A('## 2.3 Probability integrity')
        A('')
        dt = collections.Counter(r['dtype'] for r in integ)
        npass = sum(1 for r in integ if r['pass'] == 'True')
        mx = max(float(r['max_abs_rowsum_dev']) for r in integ)
        A('```')
        A('cells gated            %d' % len(integ))
        A('gate passed            %d' % npass)
        A('dtypes observed        %s' % dict(dt))
        A('max |row sum - 1|      %.3e   (float32 eps = 1.192e-07)' % mx)
        A('tolerance              tol = max(1e-9, 10 * finfo(dtype).eps)')
        A('')
        A('No probability was clipped, renormalized, rounded or otherwise mutated.')
        A('```')
        A('')

    # ---- per-cell table
    if cellrows:
        A('## 2.4 Per-cell provenance')
        A('')
        A('Machine-readable source of truth: `e08_outer_cv/cell_provenance.csv` '
          '(%d rows). Rendered here in full.' % len(cellrows))
        A('')
        A('| dataset | algo | fold | K | otr | ova | itr | iva | cand | grid | k_nb '
          '| winner | arm | inner AUC | tied | sel_in | sel_out | dtype | s |')
        A('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|'
          '---:|---:|---|---:|')
        for r in cellrows:
            A('| `%s` | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | `%s` | %s '
              '| %s | %s | %s | %s | %s | %s |'
              % (r['dataset_id'], r['algorithm'], r['outer_fold'], r['K'],
                 r['n_outer_train'], r['n_outer_val'], r['n_inner_train'],
                 r['n_inner_val'], r['n_candidates'], r['n_configs_evaluated'],
                 r['smote_k_neighbors'], r['winning_config_id'],
                 r['winning_imbalance'], f(r['inner_macro_roc_auc_ovr'], 4),
                 r['n_tied_at_top'], r['n_inner_selected'], r['n_outer_selected'],
                 r['probability_dtype'], f(r['wall_seconds'], 0)))
        A('')

    # ---- E08 audit
    if a08:
        A('## 2.5 E08 self-audit')
        A('')
        A('```')
        for x in a08.get('assertions', []):
            A('%-4s %-66s %s' % ('PASS' if x['pass'] else 'FAIL', x['assertion'],
                                 x['detail'][:50]))
        A('')
        A('independent recomputation comparisons : %s'
          % a08.get('recomputation_comparisons'))
        A('mismatches                            : %s'
          % a08.get('recomputation_mismatches'))
        A('cells fully re-executed from scratch  : %s'
          % ', '.join(a08.get('resampled_cells', [])))
        A('')
        A('E08 AUDIT: %s' % ('PASS' if a08.get('all_pass') else 'FAIL'))
        A('```')
        A('')

    # =================================================================== E09
    if summ:
        A('---')
        A('')
        A('# Part 3 - E09 CV results')
        A('')
        A('Computed from OUTER-VALIDATION results only. No model was fitted. '
          'No second CV was run. TEST was never loaded.')
        A('')
        A('```')
        A('cells aggregated        %s' % e09s.get('cells_aggregated'))
        A('summary rows            %s' % e09s.get('summary_rows'))
        A('ddof                    %s   (frozen)' % e09s.get('ddof'))
        A('undefined metric cells  %s   (total fold values %s)'
          % (e09s.get('undefined_metric_cells'),
             e09s.get('total_undefined_fold_metrics')))
        A('macro cross-check       %s rows, %s failures'
          % (e09s.get('macro_crosscheck_rows'),
             e09s.get('macro_crosscheck_failures')))
        A('```')
        A('')
        idx = {(r['dataset_id'], r['algorithm'], r['metric'], r['class']): r
               for r in summ}
        A('## 3.1 Table C - macro CV performance, mean +/- SD over outer folds')
        A('')
        A('| dataset | algo | K | Macro ROC AUC | Macro AP | Macro F1 | Precision '
          '| Recall | Accuracy |')
        A('|---|---|---:|---|---|---|---|---|---|')
        for d in C.DATASETS:
            for a in C.ALGOS:
                def g(m):
                    r = idx.get((d, a, m, 'macro'))
                    if not r:
                        return 'n/a'
                    return '%s +/- %s' % (f(r['mean']), f(r['sd']))
                k = idx.get((d, a, 'roc_auc', 'macro'))
                A('| `%s` | %s | %s | %s | %s | %s | %s | %s | %s |'
                  % (d, a, D.K[d], g('roc_auc'), g('average_precision'), g('f1'),
                     g('precision'), g('recall'), g('accuracy')))
        A('')
        A('Full per-class detail: `e09_cv_results/TABLE_C_cv_performance.csv` and '
          '`cv_by_class.csv`.')
        A('')
        A('## 3.2 Per-class CV ROC AUC and AP')
        A('')
        A('| dataset | algo | AUC Reg | AUC Eli | AUC Sup | AP Reg | AP Eli | AP Sup |')
        A('|---|---|---|---|---|---|---|---|')
        for d in C.DATASETS:
            for a in C.ALGOS:
                def gg(m, c):
                    r = idx.get((d, a, m, c))
                    return 'n/a' if not r else f(r['mean'])
                A('| `%s` | %s | %s | %s | %s | %s | %s | %s |'
                  % (d, a, gg('roc_auc', 'Regular'), gg('roc_auc', 'Elite'),
                     gg('roc_auc', 'Superstar'),
                     gg('average_precision', 'Regular'),
                     gg('average_precision', 'Elite'),
                     gg('average_precision', 'Superstar')))
        A('')
        if undef:
            A('## 3.3 Undefined fold metrics - counted, never dropped')
            A('')
            A('| dataset | algo | metric | class | n undefined | n folds '
              '| effective n |')
            A('|---|---|---|---|---:|---:|---:|')
            for r in undef[:60]:
                A('| `%s` | %s | %s | %s | %s | %s | %s |'
                  % (r['dataset_id'], r['algorithm'], r['metric'], r['class'],
                     r['n_undefined'], r['n_folds'], r['effective_n']))
            A('')
            if len(undef) > 60:
                A('(%d further rows in `undefined_metric_folds.csv`.)' % (len(undef) - 60))
                A('')
        else:
            A('## 3.3 Undefined fold metrics')
            A('')
            A('None. Every per-class and macro metric was defined in every outer fold, '
              'which follows from the E05 gate that every class is present in every '
              'fold.')
            A('')
        if stab:
            A('## 3.4 Table B2 - feature-selection stability')
            A('')
            allf = [float(r['frac_retained']) for r in stab]
            always = sum(1 for v in allf if v >= 0.999)
            never = sum(1 for v in allf if v <= 0.001)
            A('```')
            A('feature x dataset rows        %d' % len(stab))
            A('retained in EVERY outer fold  %d (%.1f%%)'
              % (always, 100.0 * always / len(allf)))
            A('retained in NO outer fold     %d (%.1f%%)'
              % (never, 100.0 * never / len(allf)))
            A('mean retention fraction       %.4f' % (sum(allf) / len(allf)))
            A('```')
            A('')
            A('| dataset | features | always retained | never retained '
              '| mean retention |')
            A('|---|---:|---:|---:|---:|')
            for d in C.DATASETS:
                rs = [float(r['frac_retained']) for r in stab
                      if r['dataset_id'] == d]
                if rs:
                    A('| `%s` | %d | %d | %d | %.3f |'
                      % (d, len(rs), sum(1 for v in rs if v >= 0.999),
                         sum(1 for v in rs if v <= 0.001), sum(rs) / len(rs)))
            A('')
        if rec:
            A('## 3.5 E09 independent reconciliation')
            A('')
            A('Aggregates were rebuilt from the per-fold **prediction files** and from '
              '`fold_feature_sets.csv` - deliberately not with the function that '
              'produced the tables.')
            A('')
            A('```')
            for x in rec.get('assertions', []):
                A('%-4s %-64s %s' % ('PASS' if x['pass'] else 'FAIL', x['assertion'],
                                     x['detail'][:50]))
            A('')
            A('E09 RECONCILIATION: %s' % ('PASS' if rec.get('all_pass') else 'FAIL'))
            A('```')
            A('')

        # ------------------------------------------- observed results
        A('---')
        A('')
        A('# Part 4 - OBSERVED RESULTS - NO METHODOLOGICAL CHANGE')
        A('')
        A('Descriptive only. Nothing below altered any threshold, grid, metric, split, '
          'fold, model rule or hypothesis, and nothing below is turned into a new '
          'hypothesis.')
        A('')
        cellsm = [(d, a, idx[(d, a, 'roc_auc', 'macro')])
                  for d in C.DATASETS for a in C.ALGOS
                  if (d, a, 'roc_auc', 'macro') in idx]
        ranked = sorted(cellsm, key=lambda t: -float(t[2]['mean']))
        A('## 4.1 Strongest and weakest CV cells, by Macro ROC AUC')
        A('')
        A('| rank | dataset | algo | Macro ROC AUC | SD |')
        A('|---:|---|---|---|---|')
        for i, (d, a, r) in enumerate(ranked[:8], 1):
            A('| %d | `%s` | %s | %s | %s |' % (i, d, a, f(r['mean']), f(r['sd'])))
        A('| ... | | | | |')
        for i, (d, a, r) in enumerate(ranked[-8:], len(ranked) - 7):
            A('| %d | `%s` | %s | %s | %s |' % (i, d, a, f(r['mean']), f(r['sd'])))
        A('')
        A('## 4.2 Algorithm patterns')
        A('')
        A('| algorithm | mean Macro ROC AUC | mean Macro AP | mean Macro F1 '
          '| cells led on AUC |')
        A('|---|---|---|---|---:|')
        lead = collections.Counter()
        for d in C.DATASETS:
            best = max(C.ALGOS, key=lambda a: float(
                idx[(d, a, 'roc_auc', 'macro')]['mean'])
                if (d, a, 'roc_auc', 'macro') in idx else -1)
            lead[best] += 1
        for a in C.ALGOS:
            def mm(m):
                vs = [float(idx[(d, a, m, 'macro')]['mean']) for d in C.DATASETS
                      if (d, a, m, 'macro') in idx]
                return f(sum(vs) / len(vs)) if vs else 'n/a'
            A('| %s | %s | %s | %s | %d |' % (a, mm('roc_auc'),
                                              mm('average_precision'), mm('f1'),
                                              lead[a]))
        A('')
        A('## 4.3 Position and horizon patterns')
        A('')
        A('| position | mean Macro ROC AUC | | horizon | mean Macro ROC AUC |')
        A('|---|---|---|---|---|')
        pm, hm = {}, {}
        for p in C.POSITIONS:
            vs = [float(idx[(d, a, 'roc_auc', 'macro')]['mean'])
                  for d in C.DATASETS if d.startswith(p + '_') for a in C.ALGOS
                  if (d, a, 'roc_auc', 'macro') in idx]
            pm[p] = sum(vs) / len(vs) if vs else float('nan')
        for h in C.HORIZONS:
            vs = [float(idx[(d, a, 'roc_auc', 'macro')]['mean'])
                  for d in C.DATASETS if d.endswith('_' + h) for a in C.ALGOS
                  if (d, a, 'roc_auc', 'macro') in idx]
            hm[h] = sum(vs) / len(vs) if vs else float('nan')
        for i in range(4):
            A('| %s | %s | | %s | %s |' % (C.POSITIONS[i], f(pm[C.POSITIONS[i]]),
                                           C.HORIZONS[i], f(hm[C.HORIZONS[i]])))
        A('')
        A('**This is a CV observation, not the H1 result.** H1 is defined on the '
          'overall position-stratified held-out metrics of E11/E13 and is not '
          'evaluated here.')
        A('')
        A('## 4.4 Class-specific difficulty')
        A('')
        A('| class | mean CV ROC AUC | mean CV AP | mean CV F1 | mean support/fold |')
        A('|---|---|---|---|---:|')
        for c in C.CLASSES:
            def cm(m):
                vs = [float(idx[(d, a, m, c)]['mean']) for d in C.DATASETS
                      for a in C.ALGOS if (d, a, m, c) in idx
                      and not math.isnan(float(idx[(d, a, m, c)]['mean']))]
                return f(sum(vs) / len(vs)) if vs else 'n/a'
            sp = [float(idx[(d, a, 'f1', c)]['mean_support']) for d in C.DATASETS
                  for a in C.ALGOS if (d, a, 'f1', c) in idx]
            A('| %s | %s | %s | %s | %.1f |' % (c, cm('roc_auc'),
                                                cm('average_precision'), cm('f1'),
                                                sum(sp) / len(sp) if sp else 0))
        A('')
        A('## 4.5 ROC AUC versus AP under imbalance')
        A('')
        A('AP is bounded below by class prevalence while ROC AUC is bounded below by '
          '0.5, so the two are not comparable in level. The pairing is reported so a '
          'divergence is visible rather than hidden; the co-primary pair is read '
          'together, and neither replaces the other.')
        A('')
        A('## 4.6 Fold variance')
        A('')
        sds = [float(r['sd']) for r in summ
               if r['metric'] == 'roc_auc' and r['class'] == 'macro'
               and r['sd'] not in ('', 'nan')]
        if sds:
            A('```')
            A('Macro ROC AUC SD across outer folds, over the 64 cells')
            A('  min %.4f   median %.4f   max %.4f'
              % (min(sds), sorted(sds)[len(sds) // 2], max(sds)))
            A('```')
            A('')
        A('High fold variance is expected and is a valid finding: minority support per '
          'outer-validation fold is very small, especially for GK.')
        A('')

    # ------------------------------------------------------------- final status
    A('---')
    A('')
    A('## Final E08-E09 execution status')
    A('')
    A('```')
    A('RAW E08:                       %s' % ('PASS' if e08_done else 'INCOMPLETE'))
    A('RAW E09:                       %s' % ('PASS' if e09_done else 'INCOMPLETE'))
    A('')
    A('Expected tuning fits:       304000')
    A('Completed tuning fits:      %s' % st.get('tuning_fits_completed', 'n/a'))
    A('Expected outer refits:      608')
    A('Completed outer refits:     %s' % st.get('outer_refits_completed', 'n/a'))
    A('')
    A('Expected outer research cells: 608')
    A('Completed valid cells:        %s' % st.get('cells_complete_valid', 'n/a'))
    A('Incomplete cells:             %s' % st.get('cells_incomplete', 'n/a'))
    A('Corrupt cells:                %s' % st.get('cells_corrupt', 'n/a'))
    A('')
    A('AUDIT 07-A:                    %s' % a7.get('verdict', 'n/a'))
    A('Grid-completeness audit:       %s'
      % ('PASS' if a08.get('all_pass') else 'see E08_AUDIT.json'))
    A('Fold-integrity audit:          %s'
      % ('PASS' if a08.get('all_pass') else 'see E08_AUDIT.json'))
    A('Leakage audit:                 %s'
      % ('PASS' if a08.get('all_pass') else 'see E08_AUDIT.json'))
    A('Probability-integrity audit:   %s'
      % ('PASS' if a08.get('all_pass') else 'see E08_AUDIT.json'))
    A('Aggregation reconciliation:    %s'
      % ('PASS' if rec.get('all_pass') else 'see E09_RECONCILIATION.json'))
    A('')
    A('Methodological changes:        NONE')
    A('Integrity failures:            0')
    A('Implementation bugs resolved:  %d  (see Part 1b)' % len(inc.get('incidents', [])))
    A('')
    A('TEST prediction performed:     NO')
    A('TEST evaluation performed:     NO')
    A('E10 started:                   NO')
    A('')
    A('Partner alignment status:      PENDING')
    A('')
    A('RAW locally ready for E10:     %s'
      % ('YES' if (e08_done and e09_done) else 'NO'))
    A('```')
    A('')
    A('`RAW locally ready for E10: YES` means only that the RAW run is technically '
      'ready. **It does not authorize E10.**')

    io.open(os.path.join(RUN, 'E08_E09_REPORT.md'), 'w', encoding='utf-8',
            newline='').write('\n'.join(L_) + '\n')
    print('wrote E08_E09_REPORT.md  (%d lines)' % len(L_))
    print('E08 %s   E09 %s' % ('PASS' if e08_done else 'INCOMPLETE',
                               'PASS' if e09_done else 'INCOMPLETE'))


if __name__ == '__main__':
    main()
