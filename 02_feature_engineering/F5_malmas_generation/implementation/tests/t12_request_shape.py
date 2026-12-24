# -*- coding: utf-8 -*-
"""Offline test 12 -- the REQUEST SHAPE, against the real SDK.

WHY THIS EXISTS
---------------
Every other offline test drives the adapter through `mock_responder`, which
bypasses the Anthropic client entirely. So the one thing 133 passing
assertions could not check was whether the request we actually build is a
request the SDK will send. It was not.

Paid run 1 truncated 22 of 24 generation calls, so `max_tokens` was raised
8,000 -> 24,000. The SDK refuses a NON-STREAMING request whose max_tokens
implies more than ten minutes of generation:

    expected_time = 3600 * max_tokens / 128_000
    if expected_time > 600: raise ValueError('Streaming is required ...')

which puts the non-streaming ceiling at max_tokens = 21,333. The corrected
pilot therefore died on its first call with
`ValueError: Streaming is required for operations that may take longer than
10 minutes` -- raised client-side, before any request, so **$0.0000 was
billed**. A one-line configuration change, invisible to the entire mocked
battery.

HOW IT STAYS FREE AND OFFLINE
-----------------------------
The real `anthropic.Anthropic` client is constructed with a dummy key and an
httpx transport that RAISES instead of connecting. Every client-side code
path -- parameter validation, the streaming decision, serialisation -- runs
exactly as in production, and nothing leaves the process. The sentinel the
transport raises proves the request reached the wire; any OTHER exception is
a client-side rejection, which is the failure this test is for.

NO KEY IS REQUESTED AND NO CALL IS MADE.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# the SDK vendors its own httpx fork; `httpx.Client` is rejected outright
import httpx2
import anthropic
from malmas_adapter.config import RunConfig
from malmas_adapter.llm import ClaudeAdapter

ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'   [ok ] {name}   {detail}')
    else:
        fail += 1
        print(f'   [FAIL] {name}   {detail}')


class WireReached(Exception):
    """Raised by the transport: the request passed every client-side check."""


class RefusingTransport(httpx2.BaseTransport):
    def __init__(self):
        self.seen = []

    def handle_request(self, request):
        self.seen.append(request)
        raise WireReached(request.url.path)


def build_client(transport):
    return anthropic.Anthropic(api_key='sk-ant-offline-not-a-real-key',
                               max_retries=0,
                               http_client=httpx2.Client(transport=transport))


cfg = RunConfig(cell='classification_A/MID/single', tag='t12', n_rounds=1)
print(f'configured max_tokens : {cfg.max_tokens}')
print(f'configured effort     : {cfg.effort}')
print(f'SDK version           : {anthropic.__version__}')
print()

# -- 1. the SDK's own non-streaming ceiling, stated as arithmetic -----------
print('1. the non-streaming ceiling the first corrected run hit:')
CEILING = int(600 * 128_000 / 3600)
print(f'   expected_time = 3600 * max_tokens / 128000, refused above 600 s')
print(f'   => the non-streaming ceiling is max_tokens = {CEILING}')
check('our max_tokens is ABOVE the non-streaming ceiling',
      cfg.max_tokens > CEILING,
      f'{cfg.max_tokens} > {CEILING}, so streaming is REQUIRED, not optional')

tr = RefusingTransport()
cl = build_client(tr)
try:
    cl.messages.create(model='claude-haiku-5-5', max_tokens=cfg.max_tokens,
                       messages=[{'role': 'user', 'content': 'x'}])
    check('messages.create is refused at this max_tokens', False, 'it was sent')
except WireReached:
    check('messages.create is refused at this max_tokens', False,
          'it reached the wire -- the ceiling has moved, revisit this test')
except ValueError as exc:
    check('messages.create is refused at this max_tokens', True,
          f'ValueError: {str(exc)[:46]}...')
check('and nothing was sent when it was refused', not tr.seen,
      f'{len(tr.seen)} requests attempted')

# -- 2. our ACTUAL request reaches the wire --------------------------------
print()
print('2. the request the adapter actually builds:')
tr2 = RefusingTransport()
ad = ClaudeAdapter(model='claude-haiku-5-5', log_path=None,
                   max_tokens=cfg.max_tokens, effort=cfg.effort,
                   send_temperature=cfg.send_temperature)
ad._client = build_client(tr2)          # bypass resolve_api_key: no key asked
try:
    ad.generate_response(model_name=None, key=None, url=None,
                         systemprompt='You are a feature engineering agent. '
                                      'Return JSON format with derived_features.',
                         prompt='Propose features.', temperature=None)
    check('the adapter request passes every client-side check', False,
          'it returned without reaching the transport')
except WireReached as exc:
    check('the adapter request passes every client-side check', True,
          f'reached the wire at {exc}')
except ValueError as exc:
    check('the adapter request passes every client-side check', False,
          f'CLIENT-SIDE REJECTION: {str(exc)[:70]}')
except Exception as exc:                                   # noqa: BLE001
    # an auth/connection error is fine; a ValueError is not
    cause = exc
    while getattr(cause, '__cause__', None) is not None:
        cause = cause.__cause__
    check('the adapter request passes every client-side check',
          isinstance(cause, WireReached),
          f'{type(exc).__name__} -> cause {type(cause).__name__}: '
          f'{str(cause)[:50]}')

req = tr2.seen[0] if tr2.seen else None
check('exactly one request was attempted', len(tr2.seen) == 1,
      f'{len(tr2.seen)}')
if req is not None:
    body = req.read().decode('utf-8', 'replace')
    check('it went to the messages endpoint', req.url.path.endswith('/messages'),
          req.url.path)
    check('it is a STREAMING request', '"stream":true' in body.replace(' ', ''),
          'stream=true present in the body')
    check(f'it carries max_tokens={cfg.max_tokens}',
          f'"max_tokens":{cfg.max_tokens}' in body.replace(' ', ''))
    check('it carries the approved effort, not budget_tokens',
          '"effort"' in body and 'budget_tokens' not in body,
          'output_config.effort present, budget_tokens absent')
    check('NO temperature is sent (plan 12.8.1 option A)',
          '"temperature"' not in body)
    check('the user message is non-empty (defect 13)',
          '"content":""' not in body.replace(' ', ''))
    # the key must be present as a header and NOWHERE in the body
    check('the key is sent as a header, never in the body',
          'sk-ant-offline' not in body
          and any('sk-ant-offline' in str(v) for v in req.headers.values()),
          'x-api-key header only')

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
