# -*- coding: utf-8 -*-
"""Offline test 15 -- never pay twice for the same truncation; prompt policy.

Two approved changes meet here, both about not spending money on a request
whose outcome is already known.

**A. The repeat refusal.** Upstream's repair loop re-sends the SAME request
after a failure. Paid run 2 truncated `localpattern` and `localtransform`,
retried both, and both truncated again at exactly 24,000 output tokens --
4 of 4 retried truncations failed identically, at full price. The adapter now
remembers the digest of a request that stopped at max_tokens and refuses an
identical re-send BEFORE touching the client. Asserted here: the refusal
happens, it costs nothing, it does not fire for a different request, and the
bounded-failure escalation still applies to it.

The truncation is produced by a FAKE STREAM, not by hand-seeding the digest
set -- so the test exercises the real `stop_reason == 'max_tokens'` path that
records it, and would catch the digest being computed differently at the two
sites.

**B. The prompt policy.** The per-field mandate is removed from exactly the
three agents that carried it, the replacement sets no feature count, the other
five prompts stay byte-identical to upstream, and a changed upstream line is
reported rather than edited on a guess.

No API call, no network.
"""
import shutil
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from malmas_adapter import paths, prompt_edits                  # noqa: E402
from malmas_adapter import llm as llm_mod                       # noqa: E402
from malmas_adapter.llm import (ClaudeAdapter, TruncatedResponse,
                                PersistentApiFailure, set_scope)  # noqa: E402

# This test must never be able to ask for an API key. If a refusal failed to
# fire, the client would fall through to `resolve_api_key()`, which prompts on
# a hidden terminal read -- and an offline test that blocks forever on stdin
# is worse than one that fails. The first run of this file did exactly that.
def _no_key(*a, **k):
    raise AssertionError(
        'resolve_api_key() was reached: a refusal that should have happened '
        'before the client did not fire. No key is ever requested here.')


llm_mod.resolve_api_key = _no_key

ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'   [ok ] {name}   {detail}')
    else:
        fail += 1
        print(f'   [FAIL] {name}   {detail}')


SYS = 'You are UnaryFeatureAgent.'
PROMPT = 'the field dictionary and the task'


class FakeUsage:
    input_tokens = 17000
    output_tokens = 24000
    cache_creation_input_tokens = 0
    cache_read_input_tokens = 0


class FakeFinal:
    stop_reason = 'max_tokens'
    usage = FakeUsage()
    model = 'claude-haiku-5-5'          # the log record reads resp.model
    content = [types.SimpleNamespace(type='text', text='{"partial": [')]


class FakeStream:
    """Minimal stand-in for the SDK's streaming context manager."""

    @property
    def text_stream(self):
        return iter(('{"partial": [',))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get_final_message(self):
        return FakeFinal()


def truncating_client():
    msgs = types.SimpleNamespace(stream=lambda **kw: FakeStream())
    return types.SimpleNamespace(messages=msgs)


print('A. a real truncation is recorded, and the repeat is refused for free')
with tempfile.TemporaryDirectory() as tmp:
    cli = ClaudeAdapter(model='claude-haiku-5-5', max_tokens=24000,
                        effort='low', log_path=Path(tmp) / 'exchanges.jsonl')
    cli._client = truncating_client()
    set_scope('unaryfeature:1')

    raised = None
    try:
        cli.generate_response(None, None, None, SYS, PROMPT, 1.0)
    except BaseException as exc:                               # noqa: BLE001
        raised = exc
    check('the first attempt truncates', isinstance(raised, TruncatedResponse),
          type(raised).__name__)
    check('the truncating call WAS billed', cli.budget.calls == 1,
          f'{cli.budget.calls} call, ${cli.budget.spend_usd:.6f} -- '
          'a truncation is paid for once; that is unavoidable')
    check('the request digest was remembered', len(cli._truncated) == 1,
          f'{len(cli._truncated)} digest stored by the live path')

    # now make any further wire traffic impossible: if the refusal did not
    # happen first, this would raise AttributeError instead
    spend_at = cli.budget.spend_usd
    calls_at = cli.budget.calls
    cli._client = None
    raised2 = None
    try:
        cli.generate_response(None, None, None, SYS, PROMPT, 1.0)
    except BaseException as exc:                               # noqa: BLE001
        raised2 = exc
    check('the identical repeat raises TruncatedResponse',
          isinstance(raised2, TruncatedResponse), type(raised2).__name__)
    check('it never reached the client',
          not isinstance(raised2, AttributeError)
          and 'NO API call' in str(raised2),
          'refused before the client is touched')
    check('no second call was counted', cli.budget.calls == calls_at,
          f'calls still {cli.budget.calls}')
    check('no second charge', cli.budget.spend_usd == spend_at,
          f'${spend_at:.6f} unchanged -- the second 24,000-token charge '
          'that paid run 2 incurred is gone')

print()
print('B. a DIFFERENT request is unaffected')
with tempfile.TemporaryDirectory() as tmp:
    cli = ClaudeAdapter(model='claude-haiku-5-5', max_tokens=24000,
                        effort='low', log_path=Path(tmp) / 'exchanges.jsonl')
    cli._client = truncating_client()
    set_scope('unaryfeature:1')
    # seed through the LIVE path, exactly as A does -- a hand-computed digest
    # would only prove that the test and the code agree on arithmetic, and the
    # first version of this file got it wrong and passed vacuously
    try:
        cli.generate_response(None, None, None, SYS, PROMPT, 1.0)
    except TruncatedResponse:
        pass
    cli.mock_responder = lambda s, p, a: 'a complete answer'
    out = cli.generate_response(None, None, None, SYS, PROMPT + ' REVISED', 1.0)
    check('a changed prompt still goes through', out == 'a complete answer',
          'only the identical request is refused')
    blocked = None
    try:
        cli.generate_response(None, None, None, SYS, PROMPT, 1.0)
    except BaseException as exc:                               # noqa: BLE001
        blocked = exc
    check('while the recorded one stays refused',
          isinstance(blocked, TruncatedResponse), type(blocked).__name__)

print()
print('C. the refusal is bounded, not an infinite loop')
with tempfile.TemporaryDirectory() as tmp:
    cli = ClaudeAdapter(model='claude-haiku-5-5', max_tokens=24000,
                        effort='low', log_path=Path(tmp) / 'exchanges.jsonl')
    cli._client = truncating_client()
    set_scope('localpattern:1')
    try:
        cli.generate_response(None, None, None, SYS, PROMPT, 1.0)
    except TruncatedResponse:
        pass
    paid_calls, paid_spend = cli.budget.calls, cli.budget.spend_usd
    cli._client = None                    # any wire access would now assert
    seen = []
    for _ in range(8):
        try:
            cli.generate_response(None, None, None, SYS, PROMPT, 1.0)
        except BaseException as exc:                           # noqa: BLE001
            seen.append(type(exc).__name__)
    check('every repeat raised', len(seen) == 8, f'{len(seen)} of 8')
    check('repeats escalate to PersistentApiFailure',
          'PersistentApiFailure' in seen,
          f'{seen[0]} -> {seen[-1]}' if seen else 'NOTHING RAISED')
    check('and NONE of the 8 repeats was billed',
          cli.budget.calls == paid_calls
          and cli.budget.spend_usd == paid_spend,
          f'still {paid_calls} call / ${paid_spend:.6f} -- '
          'paid run 2 would have charged for a second here')

print()
print('D. the per-field mandate is removed from exactly three prompts')
with tempfile.TemporaryDirectory() as tmp:
    dst = Path(tmp) / 'prompt_files'
    shutil.copytree(paths.upstream_root() / 'prompt_files', dst)
    before = {f.name: f.read_text(encoding='utf-8')
              for f in sorted(dst.glob('*.txt'))}
    edited, problems = prompt_edits.apply(dst)
    after = {f.name: f.read_text(encoding='utf-8')
             for f in sorted(dst.glob('*.txt'))}
    check('no problems applying the approved edits', not problems,
          '; '.join(problems) if problems else 'all three matched upstream')
    # six since 2026-12-21: three lose the per-field mandate, and all six
    # gain the feature budget and the prioritisation instruction
    check('all six agent prompts edited', len(edited) == 6,
          ', '.join(sorted(edited)))
    changed = sorted(k for k in before if before[k] != after[k])
    check('no NON-AGENT prompt changed by a byte',
          changed == sorted(prompt_edits.AGENT_FILES),
          f'{len(before) - len(changed)} of {len(before)} byte-identical '
          f'to upstream')
    for name in sorted(prompt_edits.MANDATES):
        check(f'{name}: the mandate line is gone',
              prompt_edits.MANDATES[name] not in after[name])
        check(f'{name}: the replacement is present',
              prompt_edits._MEANINGFUL in after[name])
        check(f'{name}: output format preserved',
              'transform' in after[name] and 'type' in after[name],
              'still returns transform and type')
    check('the replacement imposes NO feature count',
          not any(s in prompt_edits._MEANINGFUL.lower()
                  for s in ('at most', 'no more than', 'maximum of',
                            'limit of', 'up to ')),
          'a cap was explicitly ruled out')
    check('and says so explicitly',
          'no required or maximum number' in prompt_edits._MEANINGFUL)

print()
print('E. a changed upstream prompt is reported, never guessed at')
with tempfile.TemporaryDirectory() as tmp:
    dst = Path(tmp) / 'prompt_files'
    shutil.copytree(paths.upstream_root() / 'prompt_files', dst)
    victim = dst / 'localpattern.txt'
    victim.write_text(victim.read_text(encoding='utf-8').replace(
        prompt_edits.MANDATES['localpattern.txt'],
        '- For each field, recommend 1-3 transformed features.'),
        encoding='utf-8')
    tampered = victim.read_text(encoding='utf-8')
    edited, problems = prompt_edits.apply(dst)
    check('the mismatch is reported',
          any('localpattern' in p for p in problems),
          problems[0][:78] if problems else 'NO PROBLEM REPORTED')
    check('that prompt was left exactly as found',
          victim.read_text(encoding='utf-8') == tampered,
          'not edited on a guess')
    # 5 = the two surviving mandate prompts + the three budget-only agents.
    # The tampered prompt is absent from BOTH, because a prompt whose mandate
    # check fails is left wholly alone, budget included.
    check('the other five were still edited', len(edited) == 5,
          ', '.join(sorted(edited)))
    check('the tampered prompt got no budget either',
          'FEATURE BUDGET' not in victim.read_text(encoding='utf-8'),
          'a prompt we cannot recognise is not appended to')

print()
print('F. the runner cannot start with the edits unapplied')
import inspect                                                  # noqa: E402
from malmas_adapter import runner                               # noqa: E402
srcl = inspect.getsource(runner.MalmasRun.stage_prompts)
check('stage_prompts raises on a prompt-edit problem',
      'raise RuntimeError' in srcl and 'prompt_edit_problems' in srcl,
      'a silent skip is impossible')
check('the policy is recorded in prompt_digests.json',
      'prompt_policy' in srcl and 'per_field_mandate_removed' in srcl,
      'every run states its own prompt policy')

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
