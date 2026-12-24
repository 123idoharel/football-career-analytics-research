# -*- coding: utf-8 -*-
"""Offline test 10 -- the four integration defects the FIRST PAID RUN exposed.

Every case here is driven by a real artefact from `runs/p1/cA_MID_s`, the
interrupted pilot of 2026-12-20, not by invented input. No API call is made.

  12  entry-point selection: a helper defined above the entry point was being
      called with the DataFrame ("missing 1 required positional argument",
      "non_dataframe_output: list"). 6 of 18 accepted definitions hit this.
  13  an empty user message was sent to the API and 400'd -- 7 billable
      round-trips that could not have succeeded.
  14  an empty response (whole output budget spent on thinking, zero text)
      was passed downstream as '' instead of being named where it happened.
  15  the sandbox's restrictions were never stated to the model, so it kept
      writing `import warnings`. The contract text must state them and must
      RELAX NOTHING.
"""
import ast, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from malmas_adapter import sandbox, prompt_edits
from malmas_adapter.sandbox import CandidateRejected, select_entry_point
from malmas_adapter.llm import ClaudeAdapter, EmptyPromptRefused, EmptyResponse
from malmas_adapter.runner import MalmasRun
from malmas_adapter.config import RunConfig

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / 'runs' / 'p1' / 'cA_MID_s'
ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'   [ok ] {name}   {detail}')
    else:
        fail += 1
        print(f'   [FAIL] {name}   {detail}')


# -- 12. entry-point selection, against every real definition ---------------
print('DEFECT 12 -- entry point, against the 18 real definitions:')
if not PILOT.exists():
    print('   (pilot artefacts absent; skipping the corpus check)')
else:
    picked, rejected = {}, {}
    for f in sorted((PILOT / 'definitions').glob('*.py')):
        tree = ast.parse(io.open(f, encoding='utf-8').read())
        try:
            picked[f.name] = select_entry_point(tree)
        except CandidateRejected as exc:
            rejected[f.name] = str(exc)
    # the six that previously resolved to a helper
    was_wrong = {
        'r0_aggregationconstruct_r0_002.py': 'build_derived_features',
        'r0_crosscompositional_r0_015.py': 'derive_features',
        'r0_crosscompositional_r0_018.py': 'derive_features',
        'r0_unaryfeature_r0_009.py': 'derive_features',
        'r0_unaryfeature_r0_010.py': 'derive_features',
        'r0_unaryfeature_r0_017.py': 'derive_features',
    }
    for fname, want in was_wrong.items():
        check(f'{fname[:38]:38s} -> {want}', picked.get(fname) == want,
              f'got {picked.get(fname)}')
    # the one genuinely non-conformant candidate must be REJECTED, not
    # silently run against a helper
    check('two-arg entry point is rejected, not silently mis-called',
          'r0_unaryfeature_r0_014.py' in rejected,
          rejected.get('r0_unaryfeature_r0_014.py', 'NOT rejected')[:70])
    # and no definition may now resolve to an underscore helper
    helpers = {k: v for k, v in picked.items() if v.startswith('_')}
    check('no definition resolves to a private helper', not helpers, str(helpers))

print()
print('DEFECT 12 -- synthetic ordering cases:')
src_helper_first = ('def _missing_cols(df, cols):' + chr(10) +
                    '    return [c for c in cols if c not in df.columns]' + chr(10) +
                    'def build(df):' + chr(10) +
                    "    return pd.DataFrame({'x': df['a'] * 2})" + chr(10))
an = sandbox.analyse(src_helper_first)
check('helper first, entry last', an.function_name == 'build', an.function_name)

src_public_first = ('def build(df):' + chr(10) +
                    "    return pd.DataFrame({'x': df['a']})" + chr(10) +
                    'def _helper(df):' + chr(10) +
                    '    return df' + chr(10))
check('public entry first, private helper last',
      sandbox.analyse(src_public_first).function_name == 'build',
      sandbox.analyse(src_public_first).function_name)

try:
    sandbox.analyse('def build(df, defs):' + chr(10) + '    return df' + chr(10))
    check('two required args rejected', False, 'no rejection raised')
except CandidateRejected as exc:
    check('two required args rejected', 'no_single_argument_function' in str(exc),
          str(exc)[:60])

# a default second argument is still a one-argument entry point
check('second arg WITH a default is still callable as f(df)',
      sandbox.analyse('def build(df, k=3):' + chr(10) +
                      '    return df' + chr(10)).function_name == 'build')

# -- 13/14. the two empty cases -------------------------------------------
print()
print('DEFECTS 13 and 14 -- empty prompt and empty response:')
calls = []
ad = ClaudeAdapter(model='claude-haiku-5-5', log_path=None,
                   mock_responder=lambda s, p, sc: calls.append(p) or '')
GR = dict(model_name=None, key=None, url=None, temperature=None)
try:
    ad.generate_response(systemprompt='sys', prompt='   ', **GR)
    check('empty user message refused before billing', False, 'no refusal')
except EmptyPromptRefused as exc:
    check('empty user message refused before billing', True, str(exc)[:58])
check('no call was made for the empty prompt', not calls, f'{len(calls)} calls')

# an empty RESPONSE must be named, not returned as ''
ad2 = ClaudeAdapter(model='claude-haiku-5-5', log_path=None,
                    mock_responder=lambda s, p, sc: '')
got = None
try:
    ad2.generate_response(systemprompt='sys', prompt='a real prompt', **GR)
except (EmptyResponse, BaseException) as exc:   # noqa: BLE001
    got = exc
check('empty response raises rather than returning the empty string',
      isinstance(got, (EmptyResponse,)) or 'PersistentApiFailure' in type(got).__name__,
      type(got).__name__ if got else 'returned normally')

# repeated empties must terminate rather than loop forever
ad3 = ClaudeAdapter(model='claude-haiku-5-5', log_path=None,
                    mock_responder=lambda s, p, sc: '')
n = 0
last = None
for _ in range(10):
    try:
        ad3.generate_response(systemprompt='sys', prompt='p', **GR)
    except BaseException as exc:                 # noqa: BLE001
        n += 1
        last = exc
        if type(exc).__name__ == 'PersistentApiFailure':
            break
check('an all-empty agent-round escalates and stops',
      type(last).__name__ == 'PersistentApiFailure', f'after {n} attempts')

# -- 15. the execution contract -------------------------------------------
print()
print('DEFECT 15 -- the execution contract states restrictions, relaxes none:')
contract = MalmasRun.EXECUTION_CONTRACT
for token in ('warnings', 'ONE argument', 'LAST', 'NO import'):
    check(f'contract mentions {token!r}', token in contract)
check('contract does not permit any import',
      'you may import' not in contract.lower(), '')
check('sandbox whitelist unchanged (pandas, numpy, math only)',
      set(sandbox.ALLOWED_IMPORTS) == {'pandas', 'numpy', 'math', 'pd', 'np'},
      str(sorted(sandbox.ALLOWED_IMPORTS)))
# the restriction itself must still bite
FENCED = ('```python' + chr(10) + 'import warnings' + chr(10) +
          'def f(df):' + chr(10) + '    return df' + chr(10) + '```')
try:
    sandbox.compile_candidate(FENCED, boundary=None, permitted_columns=[])
    check('`import warnings` is STILL rejected', False, 'it was accepted!')
except CandidateRejected as exc:
    check('`import warnings` is STILL rejected', 'warnings' in str(exc), str(exc)[:50])

# An UNFENCED response is trimmed to the first `def` by extract_code_block, so
# the import line never reaches check_imports. That is not an escape -- the
# module is never imported and the sandbox env holds only pd/np/math, so the
# name is simply undefined -- but it must be shown to be so, not assumed.
UNFENCED = ('import os' + chr(10) + 'def f(df):' + chr(10) +
            "    os.system('echo pwned')" + chr(10) + '    return df' + chr(10))
cand = sandbox.compile_candidate(UNFENCED, boundary=None, permitted_columns=[])
try:
    cand._execute(pd.DataFrame({'a': [1, 2]}))
    check('an unfenced import cannot be used anyway', False, 'it RAN')
except Exception as exc:                                  # noqa: BLE001
    check('an unfenced import cannot be used anyway',
          isinstance(exc, NameError) or 'NameError' in str(exc)
          or isinstance(exc, CandidateRejected),
          f'{type(exc).__name__}: {str(exc)[:46]}')

# and the staged prompt must actually carry it
print()
print('DEFECT 15 -- the contract reaches the staged prompt file:')
cfg = RunConfig(cell='classification_A/MID/single', tag='t10', n_rounds=1,
                max_calls=1, max_spend_usd=0.0)
run = MalmasRun(cfg, mock_responder=lambda s, p, sc: '')
import shutil
if run.run_root.exists():
    shutil.rmtree(run.run_root)
run.run_root.mkdir(parents=True, exist_ok=True)
dst = run.stage_prompts()
staged = (dst / 'codegeneration.txt').read_text(encoding='utf-8')
check('codegeneration.txt carries the contract',
      'EXECUTION ENVIRONMENT' in staged, f'{len(staged)} chars')
others = [p.name for p in dst.glob('*.txt')
          if p.name != 'codegeneration.txt'
          and 'EXECUTION ENVIRONMENT' in p.read_text(encoding='utf-8')]
# the execution contract still goes to ONE prompt only; the per-field edits
# are a different change to different files and are checked separately below
check('no OTHER prompt was modified', not others, str(others))
dig = json.loads((run.run_root / 'prompt_digests.json').read_text(encoding='utf-8'))
check('digests record upstream-as-published AND as-sent',
      dig['upstream_as_published']['codegeneration.txt']
      != dig['as_sent']['codegeneration.txt'],
      'both recorded, and they differ for the one changed file')
# The set of prompts this run is ENTITLED to change, and nothing else. Four
# files are modified as of 2026-12-20: codegeneration.txt carries the
# execution contract (M12), and the three per-field agents have had their
# mandatory enumeration removed (approved). Naming them explicitly is the
# point -- this assertion exists so that a prompt changing for any OTHER
# reason fails the battery. It is what caught the approved edits themselves.
# since 2026-12-21: codegeneration, plus ALL SIX agent prompts (three lose
# the per-field mandate, all six gain the feature budget)
EXPECTED_CHANGED = {'codegeneration.txt'} | set(prompt_edits.AGENT_FILES)
changed = {k for k in dig['as_sent']
           if dig['upstream_as_published'][k] != dig['as_sent'][k]}
check('exactly the seven entitled prompts differ from upstream',
      changed == EXPECTED_CHANGED,
      f'changed={sorted(changed)}')
check('every other prompt is byte-identical to upstream',
      all(dig['upstream_as_published'][k] == dig['as_sent'][k]
          for k in dig['as_sent'] if k not in EXPECTED_CHANGED),
      f'{len(dig["as_sent"]) - len(EXPECTED_CHANGED)} untouched')
check('the run records WHICH agents lost the per-field mandate',
      sorted(dig.get('per_field_mandate_removed') or [])
      == sorted(prompt_edits.MANDATES),
      ', '.join(sorted(dig.get('per_field_mandate_removed') or [])))
check('and records the approved feature budget of ten',
      (dig.get('prompt_policy') or {}).get('feature_count_cap') == 10,
      f"feature_count_cap: "
      f"{(dig.get('prompt_policy') or {}).get('feature_count_cap')}")
check('and which prompts carry the prioritisation instruction',
      len((dig.get('prompt_policy') or {})
          .get('prioritisation_instruction_applied_to') or []) == 6,
      'all six agents')
shutil.rmtree(run.run_root, ignore_errors=True)

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
