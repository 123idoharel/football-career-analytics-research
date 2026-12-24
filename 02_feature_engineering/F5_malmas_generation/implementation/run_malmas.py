# -*- coding: utf-8 -*-
"""Standalone MALMAS runner.

The API key is never an argument and is never echoed. It is taken from the
process-scoped secret MALMAS_ANTHROPIC_API_KEY, or, if that is not set, from a
hidden terminal prompt. It is passed explicitly to the Anthropic client, scrubbed
from the environment as soon as it is read, and never written to any file: only
a non-reversible sha256 fingerprint appears in the run manifest.

  python -X utf8 -I run_malmas.py --cell classification_A/MID/single --offline
  python -X utf8 -I run_malmas.py --cell classification_A/MID/single --live \
      --max-calls 60 --max-spend-usd 0.50

--offline is the default and makes an API call structurally impossible.
--live requires BOTH an explicit spend ceiling and an explicit call ceiling.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from malmas_adapter import paths                                   # noqa: E402
from malmas_adapter.cells import Cell, cell_keys                   # noqa: E402
from malmas_adapter.config import RunConfig                         # noqa: E402
from malmas_adapter.runner import MalmasRun                         # noqa: E402


def offline_responder(system: str, prompt: str, scope: str) -> str:
    """Deterministic stand-in used by --offline. Never contacts a network."""
    s = system or ''
    if 'derived_features' in s:
        tag = scope.replace(':', '_')
        return json.dumps([{
            'base_columns': ['tier', 'age'],
            'derived_features': [
                {'name': f'offline_tier_per_age_{tag}', 'type': 'numerical',
                 'transform': 'ratio',
                 'logic': 'competitive level relative to age'},
            ]}], ensure_ascii=False)
    if 'code' in s.lower() or 'function' in s.lower():
        tag = scope.replace(':', '_')
        return ('```python' + chr(10) +
                'def generate_features(df):' + chr(10) +
                '    out = pd.DataFrame(index=df.index)' + chr(10) +
                f"    out['offline_tier_per_age_{tag}'] = "
                "df['tier'] / df['age'].replace(0, np.nan)" + chr(10) +
                '    return out' + chr(10) + '```')
    return '- Prefer ratios with a named denominator.'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--cell', help='e.g. classification_A/MID/single')
    ap.add_argument('--tag', default=None,
                    help='short run tag (keep it short: MAX_PATH); default: RunConfig')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--offline', action='store_true', default=True,
                      help='mocked responses; no API call is possible (default)')
    mode.add_argument('--live', action='store_true',
                      help='real Claude calls; requires explicit budgets')
    ap.add_argument('--rounds', type=int, default=4)
    ap.add_argument('--depth', type=int, default=None)
    ap.add_argument('--configuration', choices=['A', 'B'], default=None)
    # These default to None ON PURPOSE. An argparse default is a SECOND
    # source of truth, and when it disagreed with RunConfig it won silently:
    # `--effort` defaulted to 'medium' here, overrode RunConfig's approved
    # 'low' on every run that did not pass the flag, and a paid pilot ran at
    # medium while the launcher's banner -- which read RunConfig -- said low.
    # None means "take the approved value"; a flag is now an explicit,
    # recorded override rather than an invisible default.
    ap.add_argument('--model', default=None,
                    help='override the approved model (default: RunConfig)')
    ap.add_argument('--effort', default=None,
                    choices=['low', 'medium', 'high'],
                    help='override the approved thinking effort '
                         '(default: RunConfig, which is the approved value)')
    ap.add_argument('--allow-nonapproved', action='store_true',
                    help='permit a LIVE run whose effective configuration '
                         'differs from the approved one. Without it such a '
                         'run is refused, not warned about.')
    ap.add_argument('--max-calls', type=int, default=None)
    ap.add_argument('--max-spend-usd', type=float, default=None)
    ap.add_argument('--max-calls-per-agent-round', type=int, default=None)
    ap.add_argument('--send-temperature', action='store_true',
                    help='only for a model that accepts a non-default '
                         'temperature; claude-haiku-5-5 returns 400')
    ap.add_argument('--agents', default=None,
                    help='comma-separated subset; default is all six')
    ap.add_argument('--fresh', action='store_true',
                    help='delete an existing run directory for this cell/tag')
    ap.add_argument('--list-cells', action='store_true')
    ap.add_argument('--dry-run', action='store_true',
                    help='bind, stage prompts and run the startup assertions, '
                         'then stop. Never asks for a key, never calls, never '
                         'evaluates. Use it to prove a live command is ready.')
    args = ap.parse_args(argv)

    if not args.list_cells and not args.cell:
        ap.error('--cell is required (or use --list-cells)')

    if args.list_cells:
        for k in cell_keys():
            c = Cell.load_spec(k)
            print(f'{k:40s} {paths.short_cell_code(k):12s} '
                  f'dev={c._development_rows():6d} targets={len(c.targets)} '
                  f'inputs={len(c.predictive_inputs):4d} '
                  f'{"SAMPLED" if c.is_sampled else ""}')
        return 0

    live = bool(args.live)
    if live and (args.max_calls is None or args.max_spend_usd is None):
        ap.error('--live requires both --max-calls and --max-spend-usd. '
                 'A live run never starts without an explicit ceiling.')

    cfg = RunConfig(
        cell=args.cell, n_rounds=args.rounds,
        send_temperature=args.send_temperature,
        max_calls=args.max_calls if args.max_calls is not None else 400,
        max_spend_usd=args.max_spend_usd if args.max_spend_usd is not None else 0.0)
    # Every override is applied HERE, after the approved defaults, and only
    # when the flag was actually passed. `None` means "keep the approved
    # value" for all of them -- not just the two that were caught.
    for _flag, _field in (('tag', 'tag'), ('depth', 'depth'),
                          ('configuration', 'configuration'),
                          ('max_calls_per_agent_round',
                           'max_calls_per_agent_round'),
                          ('model', 'model'), ('effort', 'effort')):
        _v = getattr(args, _flag, None)
        if _v is not None:
            setattr(cfg, _field, _v)
    if args.agents:
        cfg.agents = tuple(a.strip() for a in args.agents.split(',') if a.strip())

    run = MalmasRun(cfg, mock_responder=None if live else offline_responder)
    if args.fresh and run.run_root.exists():
        shutil.rmtree(run.run_root)

    print(f'cell           : {cfg.cell}')
    print(f'mode           : {"LIVE (billable)" if live else "OFFLINE (mocked, $0)"}')
    print(f'run directory  : {run.run_root}')
    if live:
        print(f'budget         : <= {cfg.max_calls} calls, '
              f'<= ${cfg.max_spend_usd:.2f}, '
              f'<= {cfg.max_calls_per_agent_round} calls per agent-round')
        print(f'model          : {cfg.model}  effort={cfg.effort}  '
              f'temperature_sent={cfg.send_temperature}')

    assertions = run.prepare()
    print()
    print(f'startup assertions: {assertions["n_checks"]} checks, '
          f'{assertions["n_failed"]} failed')
    for c in assertions['checks']:
        if not c['ok']:
            print(f'   FAILED {c["check"]}: {c["detail"]}')
    # The approved-configuration check is the ONE assertion an operator may
    # knowingly override, and only by typing the flag. Everything else is
    # unconditional. Without this, --allow-nonapproved was dead code: the
    # assertion aborted first and the flag could never take effect.
    overridable = {'effective_configuration_is_approved'}
    failed_names = {c['check'] for c in assertions['checks'] if not c['ok']}
    if failed_names and not (args.allow_nonapproved
                             and failed_names <= overridable):
        print('aborting: startup assertions must pass before any call.')
        return 2
    if failed_names:
        print()
        print('PROCEEDING WITH A NON-APPROVED CONFIGURATION, by '
              '--allow-nonapproved. The deviation is recorded in the manifest.')

    # The EFFECTIVE configuration, printed every time so the operator reads
    # what the adapter and the estimator actually hold -- not what a banner
    # believes. This is the check the p1c pilot needed and did not have.
    eff = assertions.get('effective') or {}
    print()
    print('effective configuration (measured, not defaults):')
    for k in sorted(eff):
        print(f'   {k:28s} {eff[k]}')
    mismatches = assertions.get('approved_mismatches') or []
    if mismatches:
        print()
        for m in mismatches:
            print(f'   DIFFERS FROM APPROVED: {m}')
        if live and not args.allow_nonapproved:
            print()
            print('REFUSING a paid run: the effective configuration is not '
                  'the approved one.')
            print('Pass --allow-nonapproved to run it deliberately; nothing '
                  'has been spent.')
            return 4
        if live:
            print('   proceeding under --allow-nonapproved (recorded in the '
                  'manifest).')

    if args.dry_run:
        print()
        print('DRY RUN: the run is ready. No key was requested, no call was '
              'made, nothing was evaluated.')
        print(f'  evaluation baseline : Configuration {cfg.configuration}, '
              f'{len(run.ctx.baseline_columns)} columns')
        print(f'  evaluation rows     : {int(run.ctx.eval_mask.sum()):,}'
              f'{"  (approved sample)" if run.cell.is_sampled else ""}')
        print(f'  targets             : {len(run.cell.targets)}')
        print(f'  agents x rounds     : {len(cfg.agents)} x {cfg.n_rounds}')
        print(f'  outputs would go to : {run.run_root}')
        shutil.rmtree(run.run_root, ignore_errors=True)
        return 0

    if live:
        import getpass
        from malmas_adapter.llm import ENV_VAR, resolve_api_key
        print()
        print(f'A key is required. Set {ENV_VAR} for this process, or enter it '
              'now (hidden).')
        resolve_api_key(allow_prompt=True)
        print('key accepted; it is held in memory only and never written.')

    manifest = run.execute()
    print()
    print(json.dumps({k: manifest[k] for k in
                      ('cell', 'wall_clock_s', 'candidates', 'llm')},
                     ensure_ascii=False, indent=1, default=str))
    print()
    print(f'manifest: {run.run_root / "manifest.json"}')
    return 0


def _main_guarded() -> int:
    """Turn the two deliberate aborts into clear messages and exit codes.

    Both are BaseException subclasses so that they can escape upstream's
    `except Exception` handlers; without this guard Python would print a bare
    traceback, which tells an operator nothing about what to do next. The
    partial run record has already been written by MalmasRun.execute() before
    either of these is seen here.
    """
    from malmas_adapter.llm import AgentRoundBudgetExceeded, PersistentApiFailure
    try:
        return main()
    except PersistentApiFailure as exc:
        print()
        print('STOPPED: the API failed repeatedly and the adapter refused to '
              'keep retrying.')
        print(f'  {exc}')
        print()
        print('  Nothing was retried automatically and no later stage was '
              'started.')
        print('  Common causes: a rejected or expired key, a model id that '
              'does not resolve')
        print('  for this account, or an exhausted organisation quota. A '
              'rejected request')
        print('  is not billed, so this costs wall clock rather than money.')
        print('  The partial run record, including the exact spend, is in the '
              'run directory.')
        return 5
    except AgentRoundBudgetExceeded as exc:
        # W1 scopes these to one agent-round, so reaching here means one was
        # raised outside an agent-round -- a global ceiling, not a per-agent one.
        print()
        print(f'STOPPED: a global budget ceiling was reached. {exc}')
        print('  This is the ceiling doing its job. Nothing was retried.')
        return 6
    except KeyboardInterrupt:
        print()
        print('INTERRUPTED. The partial run record was written and the key was '
              'never stored.')
        return 130


if __name__ == '__main__':
    raise SystemExit(_main_guarded())
