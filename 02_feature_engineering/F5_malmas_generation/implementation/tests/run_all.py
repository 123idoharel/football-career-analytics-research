# -*- coding: utf-8 -*-
"""Run the offline validation battery and write a single report.

Every test here is offline. None of them can make an API call: the LLM adapter
is either unused or driven by a mock responder, and the Anthropic client is
never constructed.

    python -X utf8 -I tests/run_all.py                 # the whole battery
    python -X utf8 -I tests/run_all.py --skip t02      # everything but t02
    python -X utf8 -I tests/run_all.py --only t02      # just t02

The battery is meant to be run WHOLE, under contention: two defects were caught
only by a full run and would have passed as isolated scripts. --skip and --only
exist for a machine too loaded to finish one (t02 alone ran 30x slower than its
baseline at 88% memory load), and a selected run is labelled PARTIAL everywhere
it is reported so it is never mistaken for a whole-battery result.
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent
REPORTS = IMPL / 'reports'
REPORTS.mkdir(exist_ok=True)

TESTS = [
    ('t01_bindings.py', 'the eight bindings, upstream digests, 32-cell startup assertions'),
    ('t03_sandbox_battery.py', 'the sandbox: imports, boundary, validity, depth, timeout'),
    ('t04_evaluator.py', 'the gain evaluators, the epsilon guard, folds in all 32 cells'),
    ('t05_test_stub_and_budget.py', 'the test short-circuit and bounded termination'),
    ('t08_schema_and_split.py', 'the payload for all 32 cells; test rows never read'),
    ('t06_recovery.py', 'a run that dies mid-flight still writes its record'),
    ('t13_run_dir_reuse.py',
     'prepare_run_dir.py -- what it archives and what it refuses'),
    ('t12_request_shape.py',
     'the REQUEST the adapter builds, against the real SDK (no call)'),
    ('t11_population_split.py',
     'plan 10.4 -- the fit/apply split for population features'),
    ('t14_parallel_population_safety.py',
     'parallel fits cannot contaminate a fold reference population'),
    ('t15_truncation_economics.py',
     'an identical request is never paid for twice; prompt policy'),
    ('t16_effective_config.py',
     'the EFFECTIVE configuration, launcher to SDK and to the estimator'),
    ('t17_duplicate_names.py', 'duplicate feature names across agents and rounds'),
    ('t18_candidate_budget.py', 'the 10-candidate budget, its order and its overflow record'),
    ('t19_analysis_script.py',
     'analyse_pilot.py itself -- the four reporting defects'),
    ('t20_population_sandbox_provenance.py',
     'leakage-free population ops, the blocklist, measured provenance'),
    ('t21_column_names_and_keys.py',
     'proposal A: literal column names, per-feature inputs, join keys'),
    ('t22_checkpoint_and_resume.py',
     'per-cell and per-round checkpoints, integrity, resume, the launcher'),
    ('t10_live_integration_defects.py',
     'the four integration defects the first PAID run exposed'),
    ('t02_offline_end_to_end.py', 'the whole loop against unmodified upstream, mocked'),
]

ap = argparse.ArgumentParser()
ap.add_argument('--skip', nargs='*', default=[],
                help='substrings of script names to leave out')
ap.add_argument('--only', nargs='*', default=[],
                help='substrings of script names to run, to the exclusion of the rest')
_a = ap.parse_args()

_all = list(TESTS)
if _a.only:
    TESTS = [x for x in TESTS if any(s in x[0] for s in _a.only)]
if _a.skip:
    TESTS = [x for x in TESTS if not any(s in x[0] for s in _a.skip)]
PARTIAL = len(TESTS) != len(_all)
LEFT_OUT = [x[0] for x in _all if x not in TESTS]
if not TESTS:
    raise SystemExit('no test scripts selected')

NOISE = re.compile(
    r"NameError: name 'open' is not defined|memory\.py\", line|"
    r'Exception ignored|^Traceback \(most recent call last\):$|^  File ')

print('MALMAS offline validation battery'
      + ('  [PARTIAL SELECTION]' if PARTIAL else ''))
print('=' * 78)
if PARTIAL:
    print(f'  NOT the whole battery. Left out: {", ".join(LEFT_OUT)}')
    print('  A selected run does not substitute for a whole one.')
    print('=' * 78)
results = []
transcript = []
for script, what in TESTS:
    t0 = time.time()
    print(f'  running {script:32s} {what}')
    proc = subprocess.run([sys.executable, '-X', 'utf8', '-I', str(HERE / script)],
                          capture_output=True, text=True, cwd=str(IMPL.parent))
    out = chr(10).join(ln for ln in (proc.stdout or '').split(chr(10))
                       if not NOISE.search(ln))
    elapsed = time.time() - t0
    # the battery scripts use [PASS]/[FAIL]; the others use [ok ]/[FAIL]
    n_ok = (len(re.findall(r'\[ok \]', out))
            + len(re.findall(r'\[PASS\]', out))
            + len(re.findall(r'^   PASS', out, re.M)))
    n_fail = (len(re.findall(r'\[FAIL\]', out))
              + len(re.findall(r'^   FAIL', out, re.M)))
    status = 'PASS' if (proc.returncode == 0 and n_fail == 0) else 'FAIL'
    results.append(dict(script=script, what=what, status=status,
                        assertions_ok=n_ok, assertions_failed=n_fail,
                        seconds=round(elapsed, 1), exit_code=proc.returncode))
    transcript.append(f'{"=" * 78}{chr(10)}### {script} -- {what}{chr(10)}'
                      f'{"=" * 78}{chr(10)}{out}{chr(10)}'
                      f'{(proc.stderr or "")[-1500:] if status == "FAIL" else ""}')
    print(f'      {status}  {n_ok} assertions ok, {n_fail} failed, '
          f'{elapsed:.0f}s')

print()
print('=' * 78)
total_ok = sum(r['assertions_ok'] for r in results)
total_fail = sum(r['assertions_failed'] for r in results)
failed_scripts = [r['script'] for r in results if r['status'] == 'FAIL']
print(f'  {len(results)} test scripts, {total_ok} assertions passed, '
      f'{total_fail} failed')
print(f'  {"ALL PASS" if not failed_scripts else "FAILURES: " + str(failed_scripts)}'
      + ('   [PARTIAL: ' + ', '.join(LEFT_OUT) + ' NOT RUN]' if PARTIAL else ''))
print(f'  total {sum(r["seconds"] for r in results):.0f}s')

import pandas as pd
_df = pd.DataFrame(results)
_df['partial_selection'] = PARTIAL
_df['not_run'] = ';'.join(LEFT_OUT)
# a partial run writes its own files, so it can never overwrite the record of
# the last WHOLE battery -- the number the validation report cites
_stem = 'offline_validation_summary_partial' if PARTIAL else 'offline_validation_summary'
_df.to_csv(REPORTS / f'{_stem}.csv', index=False, encoding='utf-8-sig')
_tname = ('offline_validation_transcript_partial.txt' if PARTIAL
          else 'offline_validation_transcript.txt')
(REPORTS / _tname).write_text(
    (f'PARTIAL SELECTION -- not run: {", ".join(LEFT_OUT)}{chr(10)}{chr(10)}'
     if PARTIAL else '') + chr(10).join(transcript), encoding='utf-8')
print()
print(f'  summary    : {REPORTS / (_stem + ".csv")}')
print(f'  transcript : {REPORTS / _tname}')
sys.exit(1 if failed_scripts else 0)
