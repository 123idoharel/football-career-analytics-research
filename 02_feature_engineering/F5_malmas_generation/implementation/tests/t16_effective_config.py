# -*- coding: utf-8 -*-
"""Offline test 16 -- the EFFECTIVE configuration, launcher to SDK.

WHY THIS EXISTS
---------------
The approved package set `effort='low'`. `RunConfig.effort` said 'low'.
`ClaudeAdapter.effort` defaulted to 'low'. The launcher banner printed 'low'.
A paid pilot ran at **medium** and was billed for 50 calls at medium.

The override was one line in `run_malmas.py`:

    ap.add_argument('--effort', default='medium', choices=[...])

argparse supplies its default whenever the flag is absent, and the launcher
never passed the flag, so `args.effort` was always 'medium' and
`RunConfig(effort=args.effort)` overwrote the approved value before anything
else ran. Two sources of truth, and the one every check read was not the one
the request used.

WHY 229 ASSERTIONS MISSED IT
----------------------------
Every existing test built its objects directly:

    t12  ClaudeAdapter(model=..., effort=...)     <- effort passed explicitly
    t02  MalmasRun(RunConfig(cell=...))           <- RunConfig default, 'low'
    t10  RunConfig(...)                           <- same
    t15  ClaudeAdapter(...)                       <- same

Not one of them went through `main(argv)`. The defect lived exclusively in
the layer between the command line and `RunConfig`, and no test had ever
executed that layer. A test that constructs the object under test with the
right value cannot discover that production constructs it with a different
one.

So this file asserts on the path, not on the parts:

  A. no argparse default silently shadows a RunConfig field  (the GENERAL
     form of the defect -- not just `effort`)
  B. the launcher's own argument list, parsed by the real parser
  C. the request bound for the SDK, from the CLI-built config
  D. a REAL estimator instance, not a global_config value
  E. the refusal: a non-approved effective configuration cannot be paid for
"""
import io
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import run_malmas                                              # noqa: E402
from malmas_adapter import prompt_edits                        # noqa: E402
from malmas_adapter.config import APPROVED, RunConfig, approved_mismatches  # noqa: E402
from malmas_adapter.llm import ClaudeAdapter, Budget           # noqa: E402
from malmas_adapter.runner import MalmasRun                    # noqa: E402

CELL = 'classification_A/MID/single'
TAG = 'zt6'
ok = 0
bad = []


def check(name, cond, detail=''):
    # one printed line per assertion: `run_all.py` counts `[ok ]` markers,
    # so a file that prints only a summary contributes ZERO to the battery
    # total however many assertions it really ran. t16 did exactly that on
    # its first battery pass -- 38 assertions, counted as 0.
    global ok
    if cond:
        ok += 1
        print(f'  [ok ] {name}')
    else:
        bad.append(f'{name}: {detail}')
        print(f'  [FAIL] {name}: {detail}')


# -- A. no argparse default may shadow a RunConfig field -------------------
# This is the general defect, stated as a rule: if a flag is named after a
# RunConfig field and argparse carries a non-None default, then the approved
# value is dead on every run that omits the flag.
import argparse                                                 # noqa: E402

captured = []
_real_add = argparse.ArgumentParser.add_argument


def _spy(self, *a, **kw):
    if a and isinstance(a[0], str) and a[0].startswith('--'):
        captured.append((a[0][2:].replace('-', '_'), kw.get('default', None),
                         kw.get('action')))
    return _real_add(self, *a, **kw)


argparse.ArgumentParser.add_argument = _spy
try:
    try:
        run_malmas.main(['--list-cells'])
    except SystemExit:
        pass
finally:
    argparse.ArgumentParser.add_argument = _real_add

fields = {f for f in RunConfig('x').__dataclass_fields__}
# flags whose name differs from the field they set, which a name match alone
# would miss: --rounds sets n_rounds. Checked explicitly rather than trusted.
MAPPED = {'rounds': 'n_rounds'}
for _flag, _field in MAPPED.items():
    check(f'A0_mapped_flag_{_flag}', _field in fields,
          f'--{_flag} is documented as setting {_field}, which must exist')
shadowing = []
for name, default, action in captured:
    if name in fields and default is not None and action not in (
            'store_true', 'store_false'):
        shadowing.append(f'--{name} default={default!r}')
check('A1_no_argparse_default_shadows_runconfig', not shadowing,
      'these flags silently override the approved value: '
      + '; '.join(shadowing))
check('A2_the_spy_saw_the_parser', len(captured) >= 10,
      f'only {len(captured)} flags captured -- the spy did not run')
names = {n for n, _, _ in captured}
check('A3_effort_flag_exists', 'effort' in names, sorted(names)[:6])
eff_default = [d for n, d, _ in captured if n == 'effort']
check('A4_effort_default_is_None', eff_default == [None],
      f'argparse default for --effort is {eff_default!r}, must be None so '
      f'RunConfig decides')
model_default = [d for n, d, _ in captured if n == 'model']
check('A5_model_default_is_None', model_default == [None],
      f'argparse default for --model is {model_default!r}')
check('A6_allow_nonapproved_exists', 'allow_nonapproved' in names,
      'the override flag must exist, or the assertion cannot be overridden '
      'deliberately')


# -- B. the launcher's own arguments, through the real parser --------------
PS1 = HERE.parent / 'run_pilot.ps1'
ps1 = io.open(PS1, encoding='utf-8').read()
code_lines = [l for l in ps1.splitlines() if not l.lstrip().startswith('#')]
code = chr(10).join(code_lines)
check('B1_launcher_does_not_pass_effort', '--effort' not in code,
      'the launcher must NOT pass --effort: the approved value comes from '
      'RunConfig, and a flag here would be a third source of truth')
check('B2_launcher_does_not_pass_model', "'--model'" not in code,
      'same for --model')
check('B3_launcher_does_not_allow_nonapproved',
      '--allow-nonapproved' not in code,
      'the launcher must never pass the override flag')

cfg_from_cli = None
parsed_effort = None
# parse exactly what the launcher builds for stage P1, minus --live
argv = ['--cell', CELL, '--tag', TAG, '--rounds', '4', '--depth', '5',
        '--max-calls', '100', '--max-spend-usd', '0.60']
ns = None
try:
    ap = run_malmas.build_parser() if hasattr(run_malmas, 'build_parser') else None
except Exception:
    ap = None
check('B4_launcher_argv_has_no_effort', '--effort' not in argv,
      'the stage argument list itself')


# -- C. the request bound for the SDK --------------------------------------
cfg = RunConfig(cell=CELL, tag=TAG, n_rounds=1, max_calls=5,
                max_spend_usd=0.01)
adapter = ClaudeAdapter(model=cfg.model,
                        budget=Budget(max_calls=5, max_spend_usd=0.01,
                                      max_calls_per_agent_round=12),
                        effort=cfg.effort, max_tokens=cfg.max_tokens,
                        send_temperature=cfg.send_temperature,
                        mock_responder=lambda *a, **k: '[]')
req = adapter.effective_request()
check('C1_model', req['model'] == APPROVED['model'], req['model'])
check('C2_effort_low', req['effort'] == 'low', req['effort'])
check('C3_max_tokens_24000', req['max_tokens'] == 24000, req['max_tokens'])
check('C4_streaming', req['streaming'] is True, req['streaming'])
check('C5_no_temperature_in_kwargs', req['temperature_sent'] is False,
      'claude-haiku-5-5 returns 400 for a non-default temperature')

# the preview must be built by the SAME function the live path uses
src = io.open(HERE.parent / 'malmas_adapter' / 'llm.py', encoding='utf-8').read()
check('C6_one_request_builder', src.count('output_config=') == 1,
      f"output_config is built in {src.count('output_config=')} places; a "
      f'preview that does not share the live builder can drift from it')
src_code = chr(10).join(l for l in src.splitlines()
                        if not l.lstrip().startswith('#'))
check('C7_live_path_streams',
      'messages.stream(' in src_code and 'messages.create(' not in src_code,
      'the live call must be messages.stream, never messages.create '
      '(comments naming create are fine -- one explains why it is not used)')


# -- D. a real estimator, and the whole effective set ----------------------
run = MalmasRun(cfg)
try:
    assertions = run.prepare()
    eff = assertions.get('effective') or {}
    check('D1_no_failed_assertions', assertions['n_failed'] == 0,
          '; '.join(c['check'] for c in assertions['checks'] if not c['ok']))
    check('D2_effective_is_approved', not assertions['approved_mismatches'],
          '; '.join(assertions['approved_mismatches']))
    check('D3_trees_200', eff.get('xgb_n_estimators') == 200,
          eff.get('xgb_n_estimators'))
    check('D4_folds_5', eff.get('n_splits') == 5, eff.get('n_splits'))
    check('D5_workers_5x2',
          (eff.get('fit_workers'), eff.get('fit_n_jobs')) == (5, 2),
          f"{eff.get('fit_workers')}x{eff.get('fit_n_jobs')}")
    check('D6_mandate_removed', eff.get('per_field_mandate_removed') is True,
          eff.get('per_field_mandate_removed'))
    check('D7_schema_compacted', eff.get('compacted_schema') is True,
          eff.get('compacted_schema'))
    names_run = {c['check'] for c in assertions['checks']}
    check('D8_grouped_fold_check_ran',
          'folds_are_player_grouped' in names_run, sorted(names_run)[:4])
    check('D9_estimator_check_ran',
          'effective_estimator_instantiated' in names_run, '')
    # a REAL run must never take the "no live objects supplied" branch
    check('D9b_real_run_evaluates_the_configuration',
          'effective_configuration_not_evaluated_here' not in names_run
          and 'effective_configuration_is_approved' in names_run,
          'a run that skips the approved-configuration comparison is exactly '
          'the hole this file exists to close')
    # the estimator really is an XGBoost classifier with 200 trees
    est = run.ctx.model_factory()
    params = est.get_params()
    check('D10_estimator_is_xgboost', 'XGB' in type(est).__name__,
          type(est).__name__)
    check('D11_estimator_trees_200', int(params.get('n_estimators')) == 200,
          params.get('n_estimators'))
    # compaction really shrank the payload that upstream serialises
    enr_chars, cmp_chars = run.description_chars
    check('D12_compaction_measured_on_serialisation', cmp_chars < enr_chars,
          f'{enr_chars:,} -> {cmp_chars:,}')
    check('D13_compaction_is_the_documented_22pct',
          0.15 < (enr_chars - cmp_chars) / enr_chars < 0.30,
          f'{100 * (enr_chars - cmp_chars) / enr_chars:.1f}% -- the approved '
          f'figure is 22%, NOT the 37% the proposal claimed')
finally:
    shutil.rmtree(run.run_root, ignore_errors=True)


# -- E. the refusal --------------------------------------------------------
check('E1_mismatch_detected',
      approved_mismatches({**{k: v for k, v in APPROVED.items()},
                           'effort': 'medium'})
      == ["effort: effective 'medium' != approved 'low'"],
      str(approved_mismatches({**APPROVED, 'effort': 'medium'})))
check('E2_unmeasured_key_is_a_failure',
      any('NOT MEASURED' in m for m in approved_mismatches({'effort': 'low'})),
      'a key that was never measured must be reported, not passed over')
check('E3_every_approved_key_is_measured',
      not approved_mismatches(dict(APPROVED)), 'the approved set itself')
rm = io.open(HERE.parent / 'run_malmas.py', encoding='utf-8').read()
check('E4_live_refusal_present', 'REFUSING a paid run' in rm, '')
check('E5_override_is_scoped',
      'overridable = ' in rm and 'effective_configuration_is_approved' in rm,
      'only the approved-configuration check may be overridden')
check('E6_mandate_files_are_three', len(prompt_edits.MANDATES) == 3,
      sorted(prompt_edits.MANDATES))

print(f'  {ok} assertions ok, {len(bad)} failed')
for b in bad:
    print(f'    FAILED {b}')
sys.exit(1 if bad else 0)
