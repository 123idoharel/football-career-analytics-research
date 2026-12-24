"""Checkpointing, integrity and resume -- the 32-cell production contract.

The failure being guarded against is on record. P1 completed four rounds and
78 paid calls and then died at the parquet export: the directory existed, the
logs were intact, every derived output was missing. A launcher that reads
"done" from a directory's existence would have skipped it.

So completion is a VERIFIED claim: `COMPLETE.json` is written only after the
integrity check passes, and it carries a SHA-256 per artefact so that a file
truncated afterwards fails the recheck instead of being inherited.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent
sys.path.insert(0, str(IMPL))
RUNS = IMPL.parent / 'runs'

from malmas_adapter import checkpoint as C                 # noqa: E402

ok = fail = 0


def check(label, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'  [ok ] {label}' + (f'   {detail}' if detail else ''))
    else:
        fail += 1
        print(f'  [FAIL] {label}' + (f'   {detail}' if detail else ''))


SRC = RUNS / 'p3d' / 'mv_DEF_m'
HAVE_SRC = SRC.is_dir()

print('A. the pilot runs, judged by the production integrity check:')
if HAVE_SRC:
    for rel, expect in (('p1d/cA_MID_s', False), ('p2d/dp_GK_m', True),
                        ('p3d/mv_DEF_m', True)):
        d = RUNS / rel
        if not d.is_dir():
            continue
        res = C.verify(d)
        check(f'{rel}: verify ok={expect}', res['ok'] == expect,
              '; '.join(res['problems'][:2]) or 'no problems')
    calls, spend = C.paid_calls_recorded(RUNS / 'p1d' / 'cA_MID_s')
    # P1's manifest never recorded the spend -- it died before writing one.
    # The append-only log is the only place the figure survives, which is the
    # reason the launcher reads spend from there and not from the manifest.
    check('P1 spend is recoverable from the append-only log alone',
          calls == 78 and abs(spend - 0.2040) < 0.001,
          f'{calls} calls, ${spend:.4f}')
else:
    check('a completed pilot run is available to test against', False)

print()
print('B. a copy of a REAL completed cell, put through the full cycle:')
tmp = Path(tempfile.mkdtemp(prefix='t22_'))
try:
    if HAVE_SRC:
        run = tmp / 'cell'
        shutil.copytree(SRC, run)
        (run / 'COMPLETE.json').unlink(missing_ok=True)

        done0, _ = C.is_complete(run)
        check('before marking, it is NOT complete', not done0)

        res = C.mark_complete(run)
        check('verify passes on a genuine completed cell', res['ok'],
              '; '.join(res['problems'][:2]))
        marker = json.loads((run / 'COMPLETE.json').read_text(encoding='utf-8'))
        check('the marker digests every artefact it names',
              len(marker['artefacts']) > 10,
              f'{len(marker["artefacts"])} artefacts')
        check('including the definitions, so a feature stays reproducible',
              any(k.startswith('definitions/') for k in marker['artefacts']))
        check('and the spend record, which is the money',
              'logs/api_calls.jsonl' in marker['artefacts'])
        done1, why1 = C.is_complete(run)
        check('and now it IS complete', done1, why1)

        # truncation after completion
        pq = run / 'accepted_features_development.parquet'
        keep = pq.read_bytes()
        pq.write_bytes(keep[:len(keep) // 2])
        done2, why2 = C.is_complete(run)
        check('a TRUNCATED artefact is not inherited as finished',
              not done2, why2)
        pq.write_bytes(keep)
        check('and restoring it makes the cell complete again',
              C.is_complete(run)[0])

        # silent rewrite of identical length is caught by the digest
        prov = run / 'feature_provenance.csv'
        raw = prov.read_bytes()
        prov.write_bytes(b'X' + raw[1:])
        done3, why3 = C.is_complete(run)
        check('a same-SIZE rewrite is caught by the digest, not just the size',
              not done3 and 'content' in why3, why3)
        prov.write_bytes(raw)

        # a deleted artefact
        prov.unlink()
        done4, why4 = C.is_complete(run)
        check('a DELETED artefact the marker names fails the recheck',
              not done4, why4)
        prov.write_bytes(raw)

    print()
    print('C. the P1 failure mode: paid rounds, dead export:')
    if HAVE_SRC:
        p1 = tmp / 'p1like'
        shutil.copytree(SRC, p1)
        (p1 / 'COMPLETE.json').unlink(missing_ok=True)
        (p1 / 'accepted_features_development.parquet').unlink()
        (p1 / 'feature_provenance.csv').unlink()
        m = json.loads((p1 / 'manifest.json').read_text(encoding='utf-8'))
        m['status'] = 'failed'
        (p1 / 'manifest.json').write_text(json.dumps(m), encoding='utf-8')

        res = C.verify(p1)
        check('it does NOT verify', not res['ok'],
              f'{len(res["problems"])} problems')
        check('and the reasons are named, not just a boolean',
              any('accepted_features' in p for p in res['problems']),
              res['problems'][0] if res['problems'] else '')
        C.mark_complete(p1)
        check('mark_complete refuses to write a marker for it',
              not (p1 / 'COMPLETE.json').exists())
        check('so a launcher re-runs it instead of skipping it',
              not C.is_complete(p1)[0])
        calls, spend = C.paid_calls_recorded(p1)
        check('while its paid calls remain recoverable', calls > 0,
              f'{calls} calls, ${spend:.4f}')

        print()
        print('D. a parquet that opens but contradicts the provenance:')
        bad = tmp / 'mismatch'
        shutil.copytree(SRC, bad)
        (bad / 'COMPLETE.json').unlink(missing_ok=True)
        import pandas as pd
        pv = pd.read_csv(bad / 'feature_provenance.csv')
        pv.loc[0, 'feature'] = 'a_feature_that_was_never_exported'
        pv.to_csv(bad / 'feature_provenance.csv', index=False,
                  encoding='utf-8-sig')
        res = C.verify(bad)
        check('a failed export wearing a successful one\'s clothes is caught',
              not res['ok'],
              res['problems'][0] if res['problems'] else '')

        print()
        print('E. a torn line in the spend record:')
        torn = tmp / 'torn'
        shutil.copytree(SRC, torn)
        (torn / 'COMPLETE.json').unlink(missing_ok=True)
        api = torn / 'logs' / 'api_calls.jsonl'
        api.write_text(api.read_text(encoding='utf-8')
                       + '{"cost_usd": 0.01, "tru', encoding='utf-8')
        res = C.verify(torn)
        check('a torn spend line fails verification',
              not res['ok'] and any('torn' in p for p in res['problems']),
              '; '.join(p for p in res['problems'] if 'torn' in p))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print()
print('F. the production plan: 32 cells, and the invariants that hold')
print('   at ANY point in the run -- before, during and after:')
sys.path.insert(0, str(IMPL))
import production_plan as PP                               # noqa: E402

rows = PP.status(recheck=False)
check('the plan enumerates exactly 32 cells', len(rows) == 32, str(len(rows)))
check('the tag is a three-character one, as MAX_PATH requires',
      len(PP.TAG) == 3, PP.TAG)
# These two checks replace "no production cell is marked done yet" and "no
# production cell has been paid for yet". Both were written before the grid
# was launched, and both could only ever hold until the first cell finished:
# they asserted a MOMENT, not a property, and they failed the moment
# production actually started -- the same defect t13 had. A battery that
# cannot be run during production is a battery that cannot be trusted to
# gate a resumed launch, which is exactly when it matters most. What follows
# holds whenever this is run, and is strictly stronger: it checks that the
# plan's accounting is INTERNALLY CONSISTENT rather than that it is EMPTY.
done_rows = [r for r in rows if r['done']]
unverified = [r['cell'] for r in done_rows if not C.is_complete(r['dir'])[0]]
check('every cell the plan calls done passes a full digest recheck',
      not unverified,
      f'{len(done_rows)} done; failures: {unverified[:3]}')
unpaid = [r['cell'] for r in done_rows if r['paid_calls'] <= 0]
check('every completed cell recorded the calls it paid for',
      not unpaid, f'completions with no spend recorded: {unpaid[:3]}')
ghosts = [r['cell'] for r in rows
          if r['paid_calls'] > 0 and not Path(r['dir']).exists()]
check('no cell records spend without a directory to account for it',
      not ghosts, str(ghosts[:3]))
check('done and not-done partition the 32 cells exactly',
      len(done_rows) + len([r for r in rows if not r['done']]) == 32,
      f'{len(done_rows)} done + {len(rows) - len(done_rows)} not')
longest = max(len(str(PP.run_dir_for(r['cell'])
                      / 'mem' / '3_crosscompositional_memory.json'))
              for r in rows)
check('the longest projected upstream path stays within MAX_PATH',
      longest < 260, f'{longest} characters')
objs = [r['cell'].split('/')[0] for r in rows]
check('cells are ordered by objective, cheapest first',
      objs == sorted(objs, key=lambda o: PP.OBJECTIVE_ORDER.index(o)),
      f'{objs[0]} ... {objs[-1]}')

print()
print('G. the launcher itself:')
ps1 = (IMPL / 'run_production.ps1').read_text(encoding='utf-8-sig')
check('it exists and is a PowerShell 5.1 script',
      ps1.startswith('#requires -Version 5.1'))
check('it never writes the key to disk or echoes it',
      'Read-Host -AsSecureString' in ps1
      and 'MALMAS_ANTHROPIC_API_KEY' in ps1)
check('it clears the key in a finally block',
      'finally' in ps1 and 'Remove-Item Env:\\MALMAS_ANTHROPIC_API_KEY' in ps1)
check('it never sets ANTHROPIC_API_KEY, which is Claude Code\'s own',
      'env:ANTHROPIC_API_KEY' not in ps1)
check('it asks production_plan.py what to run, hard-coding no cell',
      '--remaining' in ps1 and 'classification_A' not in ps1)
check('it runs the offline battery before asking for a key',
      ps1.index('tests/run_all.py') < ps1.index('Read-Host'))
check('it re-checks completion immediately before paying for a cell',
      ps1.count('is_complete') >= 2)
check('it reads spend from the append-only record, not its own arithmetic',
      'paid_calls_recorded' in ps1)
check('it carries a total ceiling and a per-cell ceiling',
      'MaxTotalSpendUsd' in ps1 and 'MaxSpendPerCellUsd' in ps1)
check('it stops after repeated failures rather than draining the budget',
      'MaxConsecutiveFailures' in ps1)
check('it offers a dry run that asks for no key',
      '-DryRunOnly' in ps1 and '--dry-run' in ps1)
# -Cell exists so a SECOND, concurrent launcher can reach a later cell while
# an earlier one is still being written: -Limit always takes the FIRST
# remaining cell. It filters the remaining list rather than bypassing it, so
# it can never re-pay for a cell that is already complete and verified.
check('it can target one named cell, for a concurrent second launcher',
      '$Cell' in ps1 and '-Cell' in ps1)
check('and -Cell filters the remaining list rather than bypassing it',
      '$remaining | Where-Object { $_ -eq $Cell }' in ps1
      and ps1.index('--remaining') < ps1.index('$picked'))

# The key prompt sits AFTER the battery, which costs 13-29 minutes to clear.
# A prompt that exits on the first miss therefore charges that whole battery
# again for a mistyped or unregistered paste -- and because the prompt is
# hidden, the user cannot tell an empty read from a wrong one. These four
# assertions hold the retrying, normalising, non-echoing shape in place.
check('the key prompt retries instead of exiting on the first miss',
      '$attempt -le 3' in ps1 and ps1.count('Read-Host') == 1)
check('it normalises a paste -- whitespace and wrapping quotes -- before judging it',
      '.Trim()' in ps1 and 'EndsWith($q)' in ps1)
check('it still refuses, storing nothing, when no attempt yields a key',
      'exit 4' in ps1
      and ps1.index('exit 4') < ps1.index('$env:MALMAS_ANTHROPIC_API_KEY = $plain'))
echoed = [ln.strip() for ln in ps1.splitlines()
          if 'Write-Host' in ln
          and ('$plain' in ln or '$cand' in ln or '$raw' in ln)
          and '.Length' not in ln]
check('no Write-Host can echo the key itself, only its length',
      not echoed, str(echoed[:2]))

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
