# -*- coding: utf-8 -*-
"""Offline test 18 -- the candidate budget, approved 2026-12-21.

At most ten candidate features from one agent in one round reach evaluation.
There is no minimum. The measured case: upstream persists at most `top_k` per
agent-round (P1 observed 4), so `crosscompositional` generating 56 candidates
in round 0 had 52 evaluated at full price and discarded, and 46% of P1's pool
near-duplicated itself at |corr| > 0.95.

The subtle part is ORDER. The cap keeps the agent's own first ten, because
gain is not known until the evaluation the cap exists to avoid -- ranking by
gain would cost exactly what the cap saves. So the prompt has to ASK for
ordering, and P1 shows why it must: with no such instruction, 14 of the 45
locatable persisted features came after position 10, and their median gain
exceeded the median of all persisted features.

This test holds four things: the cap is applied before evaluation and in the
agent's order, the overflow is recorded rather than dropped silently, the
instruction is on every agent prompt, and no approved setting moved.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from malmas_adapter import prompt_edits                       # noqa: E402
from malmas_adapter.config import APPROVED, RunConfig          # noqa: E402

ok = fail = 0


def check(cond, label, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'  [ok ] {label}' + (f'   {detail}' if detail else ''))
    else:
        fail += 1
        print(f'  [FAIL] {label}' + (f'   {detail}' if detail else ''))


print('A. the approved configuration')
c = RunConfig(cell='classification_A/MID/single')
check(c.n_rounds == 3, 'three rounds', f'n_rounds={c.n_rounds}')
check(c.max_candidates_per_agent_round == 10,
      'ten candidates per agent per round',
      f'cap={c.max_candidates_per_agent_round}')
check(c.evaluation_sample_rows == 10000, 'a 10,000-row internal sample',
      f'{c.evaluation_sample_rows:,}')
check(len(c.agents) == 6, 'all six agents', ', '.join(c.agents))
for k, v in (('xgb_n_estimators', 200), ('n_splits', 5), ('effort', 'low')):
    check(getattr(c, k) == v, f'{k} is still {v} (unchanged by this change)')
check(APPROVED['gain_rule'] == 'gain > 0',
      'the acceptance rule is untouched')
for k in ('max_candidates_per_agent_round', 'evaluation_sample_rows',
          'agents', 'prioritisation_instruction'):
    check(k in APPROVED, f'APPROVED records {k}')
# n_rounds is deliberately NOT in APPROVED. APPROVED holds settings that must
# be identical on EVERY run; the round count is per-stage -- the launcher sets
# 3 for both remaining stages and offline tests legitimately use 1 or 2.
# Having it there made every short test run report an approval violation and
# abort, which is noise rather than safety. t13 asserts the launcher's value.
check('n_rounds' not in APPROVED,
      'n_rounds is NOT in APPROVED -- it is per-stage, set by the launcher',
      't13 asserts the launcher specifies 3 for both remaining stages')

print()
print('B. the prompt instruction, on every agent')
blk = prompt_edits.AGENT_PRIORITISATION
check(len(prompt_edits.AGENT_FILES) == 6,
      'the budget is appended to all six agent prompts')
check('at most 10' in blk.lower(), 'it states the limit')
check('no minimum' in blk.lower(), 'it states there is NO minimum')
check('order your features by promise' in blk.lower(),
      'it asks the agent to ORDER by promise')
check('position one' in blk.lower(),
      'and says the order is the selection being made')
for word in ('professionally meaningful', 'diverse', 'mechanical variations',
             'near-duplicates'):
    check(word in blk.lower(), f'it names {word!r}')
d = prompt_edits.describe()
check(d['feature_count_cap'] == 10, 'the manifest records the cap')
check(len(d['prioritisation_instruction_applied_to']) == 6,
      'and which prompts carry the instruction')
mandate = set(prompt_edits.MANDATES)
check(mandate <= set(prompt_edits.AGENT_FILES),
      'every mandate-carrying prompt is also a budget-carrying prompt')

print()
print('C. the cap itself')


class _Store:
    def __init__(self):
        self.events = []

    def record_event(self, kind, **kw):
        self.events.append((kind, kw))


class _Shim:
    """Only what _apply_candidate_cap touches."""
    def __init__(self, cap):
        self.config = RunConfig(cell='classification_A/MID/single')
        object.__setattr__(self.config, 'max_candidates_per_agent_round', cap) \
            if False else None
        self._cap = cap
        self.round_idx = 2
        self.overflow_events = []
        self.store = _Store()

        class _L:
            scope = 'crosscompositional'
        self.llm = _L()


from malmas_adapter.adapter import MalmasIntegration                # noqa: E402

shim = _Shim(10)
apply_cap = MalmasIntegration._apply_candidate_cap.__get__(shim)
idx = pd.RangeIndex(30)
rng = np.random.default_rng(1)
wide = pd.DataFrame(
    {f'f{i:02d}': rng.normal(size=30) for i in range(56)}, index=idx)
out = apply_cap(wide)
check(out.shape[1] == 10, 'a 56-column agent is cut to ten',
      f'{wide.shape[1]} -> {out.shape[1]}')
check(list(out.columns) == list(wide.columns[:10]),
      "the ten kept are the agent's OWN first ten, in its own order")
check((out['f00'].to_numpy() == wide['f00'].to_numpy()).all(),
      'values are carried through unchanged')
check(len(shim.overflow_events) == 1, 'the overflow is recorded')
ev = shim.overflow_events[0]
check(ev['produced'] == 56 and ev['cap'] == 10,
      'the record states how many were produced and the cap',
      f"produced={ev['produced']} cap={ev['cap']}")
check(len(ev['set_aside']) == 46,
      'every set-aside feature is NAMED, not just counted',
      f"{len(ev['set_aside'])} names")
check(ev['agent'] == 'crosscompositional' and ev['round'] == 2,
      'the agent and round are recorded')
check(shim.store.events and shim.store.events[0][0] == 'candidate_overflow',
      'and it reaches the run event log')

print()
print('D. no truncation when the agent respects the budget')
shim2 = _Shim(10)
apply2 = MalmasIntegration._apply_candidate_cap.__get__(shim2)
for n in (1, 3, 9, 10):
    small = pd.DataFrame(
        {f'g{i}': rng.normal(size=30) for i in range(n)}, index=idx)
    got = apply2(small)
    check(got.shape[1] == n, f'{n} features pass through untouched (no minimum)')
check(not shim2.overflow_events,
      'and nothing is recorded as overflow when nothing overflowed')

print()
print('E. the cap runs BEFORE evaluation, not after')
src = (Path(__file__).parents[1] / 'malmas_adapter' / 'adapter.py').read_text(
    encoding='utf-8')
i_cap = src.index('_apply_candidate_cap(new_features_df)')
i_eval = src.index('gain = evaluate_candidates(', i_cap - 400)
check(i_cap < i_eval,
      'the frame is capped before evaluate_candidates is called')
check('sort' not in src[i_cap:i_eval].lower(),
      'and is not reordered by gain on the way')

print()
print('F. live startup REFUSES a staged prompt without the budget')
# The gap this closes: the earlier check read `describe()`, which reports what
# the module INTENDS. The failure mode is a staged file that does not match
# the intention -- upstream text changed and the edit refused, or the staged
# copy was touched afterwards. An agent prompt without the budget is an
# UNCAPPED live agent, so it has to stop a paid run, not warn in a log.
import shutil                                                    # noqa: E402
from malmas_adapter import prompt_edits as _pe                   # noqa: E402
from malmas_adapter.runner import MalmasRun, startup_assertions   # noqa: E402

check(hasattr(_pe, 'staged_without_budget'),
      'there is a function that reads the STAGED BYTES')
check(_pe.BUDGET_MARKER in _pe.AGENT_PRIORITISATION,
      'the marker it looks for is the one the block actually writes')

_run = MalmasRun(RunConfig(cell='classification_A/MID/single', tag='t18f',
                           n_rounds=1, max_calls=1, max_spend_usd=0.01))
try:
    _a = _run.prepare()
    _c = [x for x in _a['checks']
          if 'staged agent prompt' in x['check']]
    check(len(_c) == 1, 'startup carries the staged-prompt check')
    check(_c and _c[0]['ok'],
          'and it passes on a clean run', f'{_a["n_failed"]} failed')
    _pf = Path(_run.run_root) / 'prompt_files'
    check(not _pe.staged_without_budget(_pf),
          'all six staged prompts carry the budget')

    # strip it from ONE prompt, as an unexpected modification would
    for victim_name in ('temporalfeature.txt', 'unaryfeature.txt'):
        victim = _pf / victim_name
        keep = victim.read_text(encoding='utf-8')
        victim.write_text(keep.split(_pe.BUDGET_MARKER)[0], encoding='utf-8')
        miss = _pe.staged_without_budget(_pf)
        check(miss == [victim_name],
              f'{victim_name} stripped: it is detected, and only it',
              f'{miss}')
        _b = startup_assertions(
            _run.cell, _run.config, _run.run_root, integration=None,
            was_empty=_run.was_empty, llm=_run.llm, ctx=_run.ctx,
            prompt_edits_applied=_run.prompt_edits,
            description_is_compacted=_run.description_is_compacted)
        names = {x['check'] for x in _b['checks'] if not x['ok']}
        check('every staged agent prompt carries the candidate budget' in names,
              f'{victim_name} stripped: startup FAILS', f'{sorted(names)}')
        check(_b['n_failed'] >= 1, 'with a non-zero failure count',
              f'{_b["n_failed"]} failed')
        victim.write_text(keep, encoding='utf-8')
        check(not _pe.staged_without_budget(_pf),
              f'{victim_name} restored: clean again')

    # deleting the file entirely is also caught
    gone = _pf / 'localpattern.txt'
    keep = gone.read_text(encoding='utf-8')
    gone.unlink()
    check(any('localpattern' in m for m in _pe.staged_without_budget(_pf)),
          'a MISSING agent prompt is caught too, not skipped')
    gone.write_text(keep, encoding='utf-8')
finally:
    shutil.rmtree(_run.run_root, ignore_errors=True)

# and the gate is not one an operator can wave through
_cli = (Path(__file__).parents[1] / 'run_malmas.py').read_text(encoding='utf-8')
_i = _cli.index('overridable = {')
_j = _cli.index('}', _i)
check('staged' not in _cli[_i:_j] and 'budget' not in _cli[_i:_j],
      'the budget check is NOT in the overridable set',
      '--allow-nonapproved cannot wave it through; only '
      'effective_configuration_is_approved is overridable')

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
