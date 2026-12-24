# -*- coding: utf-8 -*-
"""The Claude adapter: substitution 1 (generate_response), with credentials
isolated and spending bounded.

CREDENTIAL HANDLING -- the binding requirements, and how each is met:

  'used exclusively for the LLM calls made by the MALMAS mechanism'
      the key is read here and passed explicitly to one Anthropic client owned
      by this module. Nothing else in the process constructs a client.
  'must not change the authentication or billing of normal Claude Code usage'
      ANTHROPIC_API_KEY is never read, never written, never set. The adapter
      uses MALMAS_ANTHROPIC_API_KEY, a different name, and does not consult any
      Claude Code configuration.
  'provide the key through a hidden terminal prompt or a process-scoped secret'
      both: MALMAS_ANTHROPIC_API_KEY if present, otherwise getpass.
  'the adapter should pass the key explicitly to the Anthropic client'
      anthropic.Anthropic(api_key=...). The SDK's own environment fallback is
      therefore never relied on.
  'never store it in configuration, version control, logs, manifests, artifacts'
      the key is held in a module-private variable, is excluded from every
      record written, and is scrubbed from os.environ as soon as it is read, so
      no child process inherits it.
  'never print or expose it'
      __repr__ is overridden; only a non-reversible fingerprint (sha256, first
      8 hex characters of the digest) is ever recorded, so two runs can be
      proven to have used the same key without the key being recoverable.
  'do not expose API credentials to generated feature code or its environment'
      generated code executes with a namespace of pd, np and math only, and any
      subprocess is launched with a scrubbed environment (see scrubbed_env).
"""
from __future__ import annotations

import contextvars
import getpass
import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

ENV_VAR = 'MALMAS_ANTHROPIC_API_KEY'

#: The agent-round a call belongs to. It MUST be context-local, not an
#: attribute: upstream runs the six agents concurrently with asyncio.gather and
#: awaits each LLM call through asyncio.to_thread, so a shared mutable field is
#: overwritten by whichever coroutine ran last and every call is attributed to
#: the wrong agent -- which also makes the per-agent-round budget fire on an
#: agent that made no calls at all. asyncio.to_thread copies the current
#: context into the worker thread, so a ContextVar set inside the coroutine
#: does reach the call. Measured before the fix: 19 calls across six agents,
#: 14 of them attributed to one agent, which aborted the run.
_SCOPE: contextvars.ContextVar = contextvars.ContextVar(
    'malmas_scope', default='startup')


def current_scope() -> str:
    return _SCOPE.get()


def set_scope(scope: str):
    return _SCOPE.set(scope)


def classify_call(systemprompt: str) -> str:
    """Which of upstream's three call sites this is, from its system prompt.

    Memory calls must not consume an agent-round's generation budget, and the
    global summary is not attributable to any single agent at all.
    """
    s = systemprompt or ''
    # ordered, and keyed on markers that are unique to one upstream call site
    if 'CodeAGenerationAgent' in s:
        return 'code'
    if 'conceptual rules' in s:
        return 'memory'
    if 'Router Agent' in s:
        return 'router'
    if 'derived_features' in s:
        return 'generation'
    return 'other' 

#: plan section 12.8
DEFAULT_MODEL = 'claude-haiku-5-5'

#: Claude Haiku 5.5 list price, USD per million tokens, at prompts of
#: 100K tokens or fewer. Our largest payload is ~14K tokens, so the cheap tier
#: applies to every call this study makes. Recorded here so the run manifest
#: can state the basis of its cost figure.
PRICE_USD_PER_MTOK = {
    'claude-haiku-5-5': {'input': 0.10, 'output': 0.50,
                         'input_above_100k': 0.50, 'output_above_100k': 2.50},
    'claude-haiku-4-5': {'input': 1.00, 'output': 5.00},
}
LARGE_PROMPT_THRESHOLD = 100_000

_API_KEY: Optional[str] = None
_KEY_FINGERPRINT: Optional[str] = None


class AgentRoundBudgetExceeded(BaseException):
    """Derived from BaseException, NOT Exception, deliberately.

    Upstream has three `except Exception` handlers on the generation path
    (pipeline.py:241, pipeline.py:268 and its own generate_response). An
    ordinary exception raised by the budget would be swallowed by the second
    and the run would loop forever. A BaseException subclass passes all three,
    exactly as KeyboardInterrupt does, and is caught only by wrapper W1, which
    scopes the abort to one agent-round. Plan section 12.5.
    """

    def __init__(self, message: str, snapshot: Optional[dict] = None):
        super().__init__(message)
        self.snapshot = snapshot or {}


class PersistentApiFailure(BaseException):
    """The API has failed the same way repeatedly: stop, do not keep retrying.

    Derived from BaseException for the same reason as the class above, and for
    a hazard measured during validation: an ordinary API error raised here is
    swallowed by upstream's `while True: except Exception: continue`, so a
    PERSISTENT failure -- a rejected key, a model that does not resolve, an
    exhausted organisation quota, a malformed request -- would make the run
    spin forever instead of failing. No money is spent on a rejected request,
    but an unattended run would hang indefinitely with no diagnosis.

    A TRANSIENT failure (429, 500, a dropped connection) is a different thing
    and upstream's retry is the right response to it, so the escalation only
    fires after MAX_CONSECUTIVE_API_FAILURES consecutive failures within the
    same agent-round, and any success resets the counter.
    """

    def __init__(self, message: str, errors: Optional[List[str]] = None):
        super().__init__(message)
        self.errors = errors or []


#: Consecutive failures in one agent-round before the adapter stops retrying.
#: 3 is upstream's own repair-attempt budget for generated code, so it keeps
#: the two bounds consistent.
MAX_CONSECUTIVE_API_FAILURES = 3


class EmptyPromptRefused(Exception):
    """Upstream asked for a call with no user content.

    An ordinary Exception, not a BaseException: this IS a candidate-level
    failure and upstream's retry is the right response to it. It only stops
    the run if it repeats, through the consecutive-failure counter.
    """


class TruncatedResponse(Exception):
    """The model ran out of output budget mid-answer.

    Measured on paid run 1: 22 of 24 generation calls stopped at
    `max_tokens`, and what came back was well-formed JSON that simply
    STOPPED -- an open brace, a half-written string. Upstream parsed it,
    failed, and retried; the console filled with
    `JSON 解析失败: Expecting ',' delimiter` that said nothing about the
    real cause.

    A truncated response must never be passed to the next agent. It is not
    a malformed answer to be repaired, it is an INCOMPLETE one, and the
    repair prompt ("your last code has an error") is the wrong instrument:
    the model is not told that the problem was length. So it is raised here
    instead, named, and counted toward the consecutive-failure escalation.
    """


class EmptyResponse(Exception):
    """The model returned no text at all.

    Measured on the first paid run: with `max_tokens` shared between thinking
    and text, 8 of 53 responses spent the whole budget on thinking and
    returned ZERO characters. Returning '' from here let the emptiness travel
    downstream and surface as a 400 on the NEXT call, which made the real
    cause almost invisible. Failing here names it.
    """


# ---------------------------------------------------------------------------
# Credentials
# ---------------------------------------------------------------------------
def _fingerprint(key: str) -> str:
    return hashlib.sha256(key.encode('utf-8')).hexdigest()[:8]


def resolve_api_key(allow_prompt: bool = True) -> str:
    """Read the key once, from the process-scoped secret or a hidden prompt.

    The environment variable is DELETED immediately after it is read, so that
    no subprocess -- in particular none that executes generated feature code --
    can inherit it.
    """
    global _API_KEY, _KEY_FINGERPRINT
    if _API_KEY is not None:
        return _API_KEY
    key = os.environ.pop(ENV_VAR, None)
    if not key and allow_prompt:
        key = getpass.getpass(
            'MALMAS Anthropic API key (input hidden, not echoed, not stored): ')
    if not key:
        raise RuntimeError(
            f'No API key. Set {ENV_VAR} for this process only, or run '
            'interactively to be prompted. The key is never read from '
            'ANTHROPIC_API_KEY and never written anywhere.')
    key = key.strip()
    if not key.startswith('sk-'):
        raise RuntimeError('That does not look like an Anthropic API key; '
                           'nothing was sent and nothing was stored.')
    _API_KEY = key
    _KEY_FINGERPRINT = _fingerprint(key)
    # belt and braces: ensure we did not and cannot leak into the global name
    if os.environ.get('ANTHROPIC_API_KEY') == key:
        raise RuntimeError('refusing to run: the MALMAS key is also set as the '
                           'global ANTHROPIC_API_KEY')
    return key


def key_fingerprint() -> Optional[str]:
    """A non-reversible identifier, safe to record in a manifest."""
    return _KEY_FINGERPRINT


def scrubbed_env() -> Dict[str, str]:
    """An environment for any child process: every credential removed."""
    env = {k: v for k, v in os.environ.items()
           if 'KEY' not in k.upper() and 'TOKEN' not in k.upper()
           and 'SECRET' not in k.upper() and 'PASSWORD' not in k.upper()}
    env.pop(ENV_VAR, None)
    env.pop('ANTHROPIC_API_KEY', None)
    return env


# ---------------------------------------------------------------------------
# Budget
# ---------------------------------------------------------------------------
@dataclass
class Budget:
    """Hard limits. Every one of them terminates the run rather than warning."""

    max_calls: int = 200
    max_spend_usd: float = 2.00
    max_input_tokens: int = 10_000_000
    max_output_tokens: int = 1_000_000
    max_calls_per_agent_round: int = 12

    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    spend_usd: float = 0.0
    per_agent_round: Dict[str, int] = field(default_factory=dict)

    def snapshot(self) -> dict:
        return {'calls': self.calls, 'input_tokens': self.input_tokens,
                'output_tokens': self.output_tokens,
                'cache_read_tokens': self.cache_read_tokens,
                'cache_write_tokens': self.cache_write_tokens,
                'spend_usd': round(self.spend_usd, 6),
                'max_calls': self.max_calls,
                'max_spend_usd': self.max_spend_usd}

    def check_before(self, scope: str, spend_possible: bool = True,
                     enforce_scope_cap: bool = True) -> None:
        """Pre-call limits.

        `spend_possible` is False on the mocked offline path, where no request
        leaves the process and no spend can occur, so a zero spend budget must
        not block an offline validation run.

        `enforce_scope_cap` is False for calls that do not belong to an
        agent-round. The per-agent-round cap exists to bound upstream's
        unbounded generation/repair loop; the memory summaries are structurally
        one per agent-round and one per round globally, and the GLOBAL summary
        is made outside run_agent_task, so wrapper W1 cannot scope an abort
        raised there -- enforcing the cap on it would end the whole run.
        """
        if self.calls >= self.max_calls:
            raise AgentRoundBudgetExceeded(
                f'call budget reached ({self.calls}/{self.max_calls})',
                self.snapshot())
        if spend_possible and self.spend_usd >= self.max_spend_usd:
            raise AgentRoundBudgetExceeded(
                f'spend budget reached (${self.spend_usd:.4f}/'
                f'${self.max_spend_usd:.2f})', self.snapshot())
        if self.input_tokens >= self.max_input_tokens:
            raise AgentRoundBudgetExceeded('input token budget reached',
                                           self.snapshot())
        if self.output_tokens >= self.max_output_tokens:
            raise AgentRoundBudgetExceeded('output token budget reached',
                                           self.snapshot())
        n = self.per_agent_round.get(scope, 0)
        if enforce_scope_cap and n >= self.max_calls_per_agent_round:
            raise AgentRoundBudgetExceeded(
                f'per-agent-round call budget reached for {scope} '
                f'({n}/{self.max_calls_per_agent_round})', self.snapshot())

    def record(self, scope: str, model: str, usage) -> float:
        inp = int(getattr(usage, 'input_tokens', 0) or 0)
        out = int(getattr(usage, 'output_tokens', 0) or 0)
        cr = int(getattr(usage, 'cache_read_input_tokens', 0) or 0)
        cw = int(getattr(usage, 'cache_creation_input_tokens', 0) or 0)
        price = PRICE_USD_PER_MTOK.get(model, PRICE_USD_PER_MTOK[DEFAULT_MODEL])
        billable_in = inp + cr * 0.1 + cw * 1.25
        large = (inp + cr + cw) > LARGE_PROMPT_THRESHOLD
        in_rate = price.get('input_above_100k', price['input']) if large \
            else price['input']
        out_rate = price.get('output_above_100k', price['output']) if large \
            else price['output']
        cost = (billable_in * in_rate + out * out_rate) / 1_000_000
        self.calls += 1
        self.input_tokens += inp
        self.output_tokens += out
        self.cache_read_tokens += cr
        self.cache_write_tokens += cw
        self.spend_usd += cost
        self.per_agent_round[scope] = self.per_agent_round.get(scope, 0) + 1
        return cost

    def reset_scope(self, scope: str) -> None:
        self.per_agent_round.pop(scope, None)


# ---------------------------------------------------------------------------
# The client
# ---------------------------------------------------------------------------
class ClaudeAdapter:

    #: The live path is `messages.stream`, never `messages.create`.
    #: Asserted, not assumed: `effective_request()` reports it and the
    #: startup assertions refuse a live run if it is not True.
    USES_STREAMING = True
    """Substitution 1. Upstream's call signature, preserved exactly.

    generate_response(model_name, key, url, systemprompt, prompt, temperature,
                      assistant_content=None, userprompt2=None)

    Upstream passes its own global_config values for model_name, key and url;
    all three are IGNORED here -- the model comes from this adapter's
    configuration and the key from resolve_api_key, so no credential ever
    travels through upstream's global_config or its logs.
    """

    def __init__(self, model: str = DEFAULT_MODEL, budget: Optional[Budget] = None,
                 log_path: Optional[Path] = None, effort: str = 'low',
                 max_tokens: int = 24000, send_temperature: bool = False,
                 dry_run_responses: Optional[List[str]] = None,
                 mock_responder=None, on_response=None,
                 on_prompt=None):
        self.model = model
        self.budget = budget or Budget()
        self.log_path = Path(log_path) if log_path else None
        self.effort = effort
        self.max_tokens = max_tokens
        #: Claude Haiku 5.5 rejects a non-default temperature with a 400 on
        #: every request (see MODEL_COMPATIBILITY in the implementation notes).
        #: Left False so the approved 0.2 / 0.6 values are not sent to a model
        #: that would reject them and hang upstream's unbounded retry loop.
        self.send_temperature = send_temperature
        self.dry_run_responses = dry_run_responses
        #: offline validation: a callable (system, prompt, scope) -> text.
        #: When set, NO API call is made and no spend is possible.
        self.mock_responder = mock_responder
        #: called with every response text. The integration uses it to capture
        #: the generation JSON for M5 without adding a seventh substitution.
        self.on_response = on_response
        #: called with (scope, kind, system, user, response) for every call.
        #: The run records the exact bytes sent, which the first paid run did
        #: NOT do -- its prompts could not be inspected afterwards.
        self.on_prompt = on_prompt
        self._dry_index = 0
        self._client = None
        self.calls: List[dict] = []
        #: consecutive API failures per budget scope, cleared by any success.
        #: Drives the PersistentApiFailure escalation.
        self._failures: Dict[str, List[str]] = {}
        #: digests of requests that stopped at max_tokens. An identical
        #: re-send is refused locally and costs nothing. See the note at the
        #: refusal site for the measurement behind this.
        self._truncated: set = set()

    # -------------------------------------------------------- failures
    def request_kwargs(self, systemprompt, messages, temperature=None) -> dict:
        """The EXACT keyword arguments bound for the SDK.

        The live path calls this; nothing else builds the request. That is the
        point: a verification that reads a separate copy of the request shape
        can agree with the approved configuration while the real call does
        not -- which is precisely how `effort='medium'` reached a paid run
        while every check in this repository reported 'low'.
        """
        kwargs = dict(model=self.model, max_tokens=self.max_tokens,
                      system=systemprompt, messages=messages,
                      output_config={'effort': self.effort})
        if self.send_temperature and temperature is not None:
            kwargs['temperature'] = temperature
        return kwargs

    def effective_request(self) -> dict:
        """What a verifier can assert on WITHOUT making a call.

        Built by `request_kwargs` from a placeholder prompt, so the model,
        token ceiling, effort and temperature policy are the real ones. It
        also reports `streaming`, which is not a kwarg but a call-site choice
        (`messages.stream`, never `messages.create` -- the SDK refuses a
        non-streaming request above max_tokens 21,333).
        """
        kwargs = self.request_kwargs('<probe>', [{'role': 'user',
                                                  'content': '<probe>'}])
        return {
            'model': kwargs['model'],
            'max_tokens': kwargs['max_tokens'],
            'effort': (kwargs.get('output_config') or {}).get('effort'),
            'temperature_sent': 'temperature' in kwargs,
            'send_temperature': bool(self.send_temperature),
            'streaming': self.USES_STREAMING,
        }

    def _record_call_failure(self, exc: Exception, agent_scope: str,
                             budget_scope: str, kind: str,
                             t_start: float,
                             billable: bool = True) -> BaseException:
        """Log a failed call and decide whether to stop retrying.

        Returns the exception to raise: the original while failures are still
        plausibly transient, and PersistentApiFailure once the same scope has
        failed MAX_CONSECUTIVE_API_FAILURES times in a row. Returning rather
        than raising keeps the `raise` at the call site, so the traceback
        points at the request, not at this helper.
        """
        detail = f'{type(exc).__name__}: {str(exc)[:400]}'
        self._failures.setdefault(budget_scope, []).append(detail)
        seen = self._failures[budget_scope]
        self._log({'scope': agent_scope, 'call_kind': kind,
                   'model': self.model if self.mock_responder is None else 'MOCK',
                   'error': type(exc).__name__, 'detail': str(exc)[:400],
                   'consecutive_failures': len(seen),
                   'billable': billable,
                   'latency_s': round(time.time() - t_start, 3)})
        if len(seen) >= MAX_CONSECUTIVE_API_FAILURES:
            return PersistentApiFailure(
                f'{len(seen)} consecutive API failures in {budget_scope}; '
                'refusing to retry further. Last: ' + detail,
                errors=list(seen))
        return exc

    # -- lifecycle ---------------------------------------------------------
    def __repr__(self) -> str:                       # never expose the key
        return (f'<ClaudeAdapter model={self.model} calls={self.budget.calls} '
                f'spend=${self.budget.spend_usd:.4f}>')

    def client(self):
        if self._client is None:
            import anthropic
            self._client = anthropic.Anthropic(api_key=resolve_api_key())
        return self._client

    @property
    def scope(self) -> str:
        return current_scope()

    def set_scope(self, scope: str):
        """Returns the contextvars token, so a caller can restore it."""
        return set_scope(scope)

    # -- the substituted function -----------------------------------------
    def generate_response(self, model_name, key, url, systemprompt, prompt,
                          temperature, assistant_content=None,
                          userprompt2=None):
        del model_name, key, url          # deliberately ignored, see class doc
        kind = classify_call(systemprompt)
        agent_scope = current_scope()
        # memory calls get their own budget scope so they cannot exhaust an
        # agent-round's generation allowance
        in_agent_round = ':' in agent_scope
        if kind in ('generation', 'code'):
            budget_scope = agent_scope
        elif in_agent_round:
            budget_scope = 'memory::' + agent_scope
        else:
            # the per-round global summary, made outside run_agent_task
            budget_scope = 'global_memory'
            agent_scope = 'global_memory'
        enforce_cap = kind in ('generation', 'code')
        # The API rejects an empty user message with a 400, and upstream DOES
        # produce one: when a generation response arrives empty (see the
        # max_tokens note below) the feature list is empty, and the code agent
        # is then called with nothing to act on. On the first paid run that
        # produced 7 BadRequestErrors -- billable round-trips guaranteed to
        # fail. Refuse locally instead, with a message the repair loop can use.
        if not (prompt or '').strip():
            raise EmptyPromptRefused(
                'refusing to send an empty user message: upstream passed no '
                'prompt, which usually means the preceding generation response '
                'was empty or unparseable')

        # --- never pay twice for the same truncation (approved 2026-12-20) --
        # Upstream's repair loop re-sends the SAME request after a failure.
        # For a truncation that is money thrown away: paid run 2 truncated
        # `localpattern` and `localtransform`, retried both, and both
        # truncated again at exactly 24,000 output tokens -- 4 of 4 retried
        # truncations failed identically, at full price. A request whose
        # prompt and budget are unchanged will produce the same overrun, so
        # it is refused here, BEFORE the client is touched: no call, no
        # tokens, no charge. A genuinely different prompt (a repair carrying
        # `userprompt2`, or a later round) has a different digest and is sent
        # normally.
        request_digest = hashlib.sha256(
            repr((agent_scope, kind, systemprompt, prompt, assistant_content,
                  userprompt2, self.max_tokens, self.effort)
                 ).encode('utf-8')).hexdigest()
        if request_digest in self._truncated:
            raise self._record_call_failure(
                TruncatedResponse(
                    'this exact request already stopped at max_tokens '
                    f'({self.max_tokens}); re-sending it unchanged would '
                    'overrun identically and be billed again, so it is '
                    'refused locally. NO API call was made and nothing was '
                    'charged. Shorten what the prompt asks for, or raise '
                    'max_tokens, to make it a different request.'),
                agent_scope, budget_scope, kind, t_start=time.time(),
                billable=False)

        messages = [{'role': 'user', 'content': prompt}]
        if assistant_content and userprompt2:
            messages.append({'role': 'assistant', 'content': assistant_content})
            messages.append({'role': 'user', 'content': (
                'Your last code has an error:' + chr(10) + chr(10)
                + str(userprompt2) + chr(10) + chr(10)
                + 'Please revise your previous code and output a corrected '
                  'version. Only output code, no explanation.')})

        if self.mock_responder is not None:
            # The same escalation as the live path below, so that offline
            # tests exercise the real failure behaviour rather than a
            # simplified one.
            try:
                text = self.mock_responder(systemprompt, prompt, agent_scope)
            except (AgentRoundBudgetExceeded, PersistentApiFailure):
                raise
            except Exception as exc:                 # noqa: BLE001
                raise self._record_call_failure(
                    exc, agent_scope, budget_scope, kind, t_start=time.time())
            self.budget.calls += 1
            self.budget.per_agent_round[budget_scope] = (
                self.budget.per_agent_round.get(budget_scope, 0) + 1)
            self._log({'scope': agent_scope, 'call_kind': kind,
                       'model': 'MOCK', 'cost_usd': 0.0,
                       'response_chars': len(text or ''),
                       'is_repair_attempt': bool(assistant_content)})
            self.budget.check_before(budget_scope, spend_possible=False,
                                     enforce_scope_cap=enforce_cap)
            if self.on_prompt is not None:
                try:
                    self.on_prompt(agent_scope, kind, systemprompt, prompt,
                                   text or '')
                except Exception:                        # noqa: BLE001
                    pass
            if not (text or '').strip():
                # identical to the live path, so an offline test of the
                # empty-response behaviour exercises the real escalation
                raise self._record_call_failure(
                    EmptyResponse('the mock returned no text'),
                    agent_scope, budget_scope, kind, t_start=time.time())
            # cleared only AFTER the response is known to be usable, or an
            # unbroken run of empty responses would reset the counter it is
            # supposed to be advancing and never escalate
            self._failures.pop(budget_scope, None)
            return self._notify(text)
        if self.dry_run_responses is not None:
            return self._notify(self._replay())

        self.budget.check_before(budget_scope,
                                 enforce_scope_cap=enforce_cap)
        kwargs = self.request_kwargs(systemprompt, messages, temperature)

        t0 = time.time()
        try:
            # STREAMING, not messages.create(). The SDK refuses a
            # non-streaming request whose max_tokens implies more than ten
            # minutes of generation:
            #
            #   expected_time = 3600 * max_tokens / 128_000
            #   if expected_time > 600: raise ValueError(...)
            #
            # which puts the non-streaming ceiling at max_tokens = 21,333.
            # Raising max_tokens to 24,000 to stop the truncation of paid run
            # 1 therefore crossed it, and the FIRST corrected run died on
            # `ValueError: Streaming is required for operations that may take
            # longer than 10 minutes` -- client-side, so $0.0000 was billed.
            #
            # Streaming is the right answer rather than backing max_tokens
            # down to 21,333: it removes the ceiling entirely, and it also
            # removes the risk of a request timing out mid-flight on a run
            # that is meant to proceed unattended for hours.
            # `get_final_message()` returns the same assembled Message that
            # `create()` returned, so usage, stop_reason and content below
            # are unchanged.
            with self.client().messages.stream(**kwargs) as stream:
                resp = stream.get_final_message()
        except (AgentRoundBudgetExceeded, PersistentApiFailure):
            raise
        except Exception as exc:                     # noqa: BLE001
            raise self._record_call_failure(exc, agent_scope, budget_scope,
                                            kind, t_start=t0)
        self._failures.pop(budget_scope, None)       # a success clears the run
        latency = time.time() - t0
        cost = self.budget.record(budget_scope, self.model, resp.usage)
        text = chr(10).join(b.text for b in resp.content
                            if getattr(b, 'type', '') == 'text')
        record = {
            'scope': agent_scope, 'call_kind': kind, 'model': resp.model,
            'stop_reason': resp.stop_reason,
            'input_tokens': resp.usage.input_tokens,
            'output_tokens': resp.usage.output_tokens,
            'cache_read_input_tokens': getattr(
                resp.usage, 'cache_read_input_tokens', 0),
            'cache_creation_input_tokens': getattr(
                resp.usage, 'cache_creation_input_tokens', 0),
            'cost_usd': round(cost, 6), 'latency_s': round(latency, 3),
            'system_chars': len(systemprompt or ''),
            'prompt_chars': len(prompt or ''),
            'response_chars': len(text),
            'is_repair_attempt': bool(assistant_content and userprompt2),
        }
        self._log(record)
        if resp.stop_reason == 'refusal':
            # no server-side fallback on this model; surface rather than retry
            return None
        if self.on_prompt is not None:
            try:
                self.on_prompt(agent_scope, kind, systemprompt, prompt, text)
            except Exception:                            # noqa: BLE001
                pass                                     # never fail a run on logging
        if resp.stop_reason == 'max_tokens':
            # Never hand a half-written answer to the next agent. See
            # TruncatedResponse. The text is logged above, so the truncated
            # content is preserved for inspection in exchanges.jsonl.
            # Remember the request so an identical re-send is refused for
            # free rather than billed again.
            self._truncated.add(request_digest)
            raise self._record_call_failure(
                TruncatedResponse(
                    f'the response stopped at max_tokens ({self.max_tokens}) '
                    f'after {resp.usage.output_tokens} output tokens and '
                    f'{len(text)} characters of text; it is INCOMPLETE, not '
                    'malformed, and is not passed on'),
                agent_scope, budget_scope, kind, t_start=t0)
        if not text.strip():
            # Counted as a failure so a run where EVERY response comes back
            # empty stops instead of looping. See EmptyResponse.
            raise self._record_call_failure(
                EmptyResponse(
                    f'no text in the response (stop_reason={resp.stop_reason}, '
                    f'{resp.usage.output_tokens} output tokens, all of them '
                    'spent before any text was emitted; raise max_tokens or '
                    'lower the thinking effort)'),
                agent_scope, budget_scope, kind, t_start=t0)
        self._failures.pop(budget_scope, None)
        return self._notify(text)

    def _notify(self, text):
        if text and self.on_response is not None:
            try:
                self.on_response(text, current_scope())
            except Exception:                            # noqa: BLE001
                pass            # provenance capture must never fail a run
        return text

    # -- replay, for the offline tests ------------------------------------
    def _replay(self):
        if not self.dry_run_responses:
            return None
        r = self.dry_run_responses[self._dry_index % len(self.dry_run_responses)]
        self._dry_index += 1
        self.budget.calls += 1
        self.budget.per_agent_round[current_scope()] = (
            self.budget.per_agent_round.get(current_scope(), 0) + 1)
        self._log({'scope': current_scope(), 'model': 'MOCK',
                   'cost_usd': 0.0, 'response_chars': len(r),
                   'replay_index': self._dry_index})
        return r

    # -- logging -----------------------------------------------------------
    def _log(self, record: dict) -> None:
        record = {'t': round(time.time(), 3), **record}
        if _KEY_FINGERPRINT:
            record['key_fingerprint'] = _KEY_FINGERPRINT   # not the key
        self.calls.append(record)
        if self.log_path is not None:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            # Serialised: six agent coroutines write this file from different
            # threads, and it is the spend record. See persistence.append_jsonl.
            from .persistence import append_jsonl
            append_jsonl(self.log_path, record)
