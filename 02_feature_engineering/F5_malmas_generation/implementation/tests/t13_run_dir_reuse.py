# -*- coding: utf-8 -*-
"""Offline test 13 -- prepare_run_dir.py, which now gates every paid stage.

It is the one piece of tooling that MOVES a directory, so what it refuses
matters more than what it allows. The rule it implements is "nothing paid for
is lost", not "nothing is ever moved":

  archive  a FAILED run whose recorded spend is exactly $0.00 over 0 calls
  refuse   a completed run, a FAILED run that spent anything, a directory
           with no manifest, a manifest that cannot be parsed, and -- added
           2026-12-20 -- a run whose MANIFEST reports no spend while its own
           api_calls.jsonl shows money was billed. That last case is not
           hypothetical: `p1`'s manifest is stale by $0.0201 against its log,
           because the run was interrupted after its final snapshot

Every case below is built in a temporary directory. No run directory of the
real project is touched, and no API call is made.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

HERE = Path(__file__).resolve().parents[1]
SCRIPT = HERE / 'prepare_run_dir.py'
ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'   [ok ] {name}   {detail}')
    else:
        fail += 1
        print(f'   [FAIL] {name}   {detail}')


def manifest(status, spend, calls):
    return {'status': status,
            'llm': {'budget': {'spend_usd': spend, 'calls': calls}}}


def run_case(name, populate, apply_it):
    """Build a fake run directory, point the script at it, return (code, out).

    paths.RUNS_DIR is patched for the child process through a tiny sitecustomize
    shim, so the real runs/ tree cannot be reached even by accident.
    """
    tmp = Path(tempfile.mkdtemp(prefix='t13_'))
    runs = tmp / 'runs'
    cellroot = runs / 'tg' / 'cA_MID_s'
    cellroot.mkdir(parents=True)
    populate(cellroot)
    shim = tmp / 'sitecustomize.py'
    shim.write_text(
        'import sys' + chr(10) +
        'sys.path.insert(0, ' + repr(str(HERE)) + ')' + chr(10) +
        'from malmas_adapter import paths' + chr(10) +
        'from pathlib import Path' + chr(10) +
        'paths.RUNS_DIR = Path(' + repr(str(runs)) + ')' + chr(10) +
        'paths.run_dir = lambda cell_key, tag: paths.RUNS_DIR / tag / '
        'paths.short_cell_code(cell_key)' + chr(10),
        encoding='utf-8')
    cmd = [sys.executable, '-X', 'utf8', str(SCRIPT),
           '--cell', 'classification_A/MID/single', '--tag', 'tg']
    if apply_it:
        cmd.append('--apply')
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(tmp),
                          env={'PYTHONPATH': str(tmp), 'PATH': ''},
                          encoding='utf-8', errors='replace')
    return proc.returncode, (proc.stdout or '') + (proc.stderr or ''), cellroot


print('the REFUSALS -- each must leave the directory exactly where it is:')

cases = [
    ('a COMPLETED run',
     lambda d: (d / 'manifest.json').write_text(
         json.dumps(manifest('complete', 0.42, 120)), encoding='utf-8'),
     'COMPLETED'),
    ('a FAILED run that SPENT money',
     lambda d: (d / 'manifest.json').write_text(
         json.dumps(manifest('FAILED', 0.1725, 49)), encoding='utf-8'),
     'SPENT MONEY'),
    ('a FAILED run with 0 spend but calls recorded',
     lambda d: (d / 'manifest.json').write_text(
         json.dumps(manifest('FAILED', 0.0, 7)), encoding='utf-8'),
     'SPENT MONEY'),
    ('a non-empty directory with NO manifest',
     lambda d: (d / 'candidates.csv').write_text('feature,gain', encoding='utf-8'),
     'no manifest.json'),
    ('a FAILED run whose MANIFEST says free but whose CALL LOG shows spend',
     lambda d: (
         (d / 'manifest.json').write_text(
             json.dumps(manifest('FAILED', 0.0, 0)), encoding='utf-8'),
         (d / 'logs').mkdir(exist_ok=True),
         (d / 'logs' / 'api_calls.jsonl').write_text(
             json.dumps({'scope': 'unaryfeature:r0', 'call_kind': 'generation',
                         'input_tokens': 18982, 'output_tokens': 24000,
                         'cost_usd': 0.0138}) + chr(10),
             encoding='utf-8')),
     'SPENT MONEY'),
    ('a FAILED run with a half-written final log line',
     lambda d: (
         (d / 'manifest.json').write_text(
             json.dumps(manifest('FAILED', 0.0, 0)), encoding='utf-8'),
         (d / 'logs').mkdir(exist_ok=True),
         (d / 'logs' / 'api_calls.jsonl').write_text(
             '{"scope": "localpattern:r0", "input_to',
             encoding='utf-8')),
     'SPENT MONEY'),
    ('a manifest that cannot be parsed',
     lambda d: (d / 'manifest.json').write_text('{not json', encoding='utf-8'),
     'could not be read'),
]
for label, populate, expect in cases:
    code, out, root = run_case(label, populate, apply_it=True)
    check(f'{label} is REFUSED', code == 1, f'exit {code}')
    check(f'   ... and says why ({expect!r})', expect in out,
          out.strip().splitlines()[0][:66] if out.strip() else '(no output)')
    check('   ... and the directory is still there',
          root.exists() and any(root.iterdir()),
          f'{len(list(root.parent.iterdir()))} entries beside it')

print()
print('the one case it may ARCHIVE:')
code, out, root = run_case(
    'a FAILED run that cost nothing',
    lambda d: (d / 'manifest.json').write_text(
        json.dumps(manifest('FAILED', 0.0, 0)), encoding='utf-8'),
    apply_it=True)
check('a FAILED run with $0.00 over 0 calls is archived', code == 0,
      f'exit {code}')
check('   ... the original path is now free', not root.exists(),
      'so run_directory_empty will pass')
sibs = [p.name for p in root.parent.iterdir()]
check('   ... and it was MOVED, not deleted',
      any(s.startswith('cA_MID_s__failed_') for s in sibs), str(sibs))
check('   ... the archive still holds the manifest',
      any((root.parent / s / 'manifest.json').exists() for s in sibs
          if s.startswith('cA_MID_s__failed_')), 'record preserved')

print()
print('report-only mode must change nothing:')
code, out, root = run_case(
    'the same case without --apply',
    lambda d: (d / 'manifest.json').write_text(
        json.dumps(manifest('FAILED', 0.0, 0)), encoding='utf-8'),
    apply_it=False)
check('it reports ready', code == 0, f'exit {code}')
check('   ... and does NOT move anything', root.exists(),
      'the directory is untouched until the paid path runs')
check('   ... and says the archive is deferred', 'report only' in out,
      out.strip().splitlines()[-1][:60] if out.strip() else '')

# ---------------------------------------------------------------- launcher
# The readiness block of run_pilot.ps1 is the one place that decides whether
# ANY money is spent, and on 2026-12-20 it reported "All three stages are
# ready." while prepare_run_dir.py had REFUSED a directory: the refusal was
# piped straight to Write-Host, which discards the exit code, and the next
# pipeline then overwrote $LASTEXITCODE. These are source-level assertions,
# which is the right strength here -- the battery is Python and cannot drive
# PowerShell, but a regression in this control flow must not pass unnoticed.
print()
print('the launcher readiness block -- it must not pass over a refusal:')
ps1 = (Path(__file__).resolve().parents[1] / 'run_pilot.ps1').read_text(
    encoding='utf-8-sig')

check('the run-directory exit code is CAPTURED, not piped away',
      '$dirExit = $LASTEXITCODE' in ps1,
      'assigned before anything can overwrite it')
check('a non-zero run-directory exit records the stage as not ready',
      '$notReady +=' in ps1 and 'run directory refused' in ps1)
check('the dry-run exit code is captured separately',
      '$dryExit = $LASTEXITCODE' in ps1)
# Comments are stripped for the next two checks: the block deliberately
# QUOTES the old message in a comment explaining the defect, and a comment
# recording a fixed bug must not be what fails the test for it.
code = chr(10).join(l for l in ps1.splitlines()
                    if not l.lstrip().startswith('#'))
check('"ready" is only printed when nothing is outstanding',
      'if ($notReady.Count -gt 0)' in code
      and code.index('if ($notReady.Count -gt 0)')
      < code.index('stages are ready.'),
      'the guard precedes the claim')
check('and only when every stage was actually checked',
      'if ($ready.Count -ne $Stages.Count)' in ps1,
      'an unexplained gap cannot report ready')
check('a not-ready verdict exits non-zero',
      ps1.count('exit 3') >= 2, f'{ps1.count("exit 3")} exit-3 paths')
check('the old unguarded claim is gone from the CODE',
      'All three stages are ready.' not in code,
      'replaced by a counted, guarded message (the comment still quotes it, '
      'on purpose)')

# the stage tags must be fresh, three characters, and distinct
tags = re.findall(r"Name = 'P\d'; Tag = '([^']+)'", ps1)
check('three stages, each with its own tag', len(tags) == 3 == len(set(tags)),
      ', '.join(tags))
check('every tag is 3 characters (the MAX_PATH budget is measured for 3)',
      all(len(x) == 3 for x in tags),
      'the longest upstream write measured 257 of 260 under a 3-char tag')
runs_dir = Path(__file__).resolve().parents[2] / 'runs'
# P1 (p1d) COMPLETED on 2026-12-20 -- four rounds, 78 paid calls, $0.2040 --
# and failed only at export; it was recovered offline and is deliberately
# preserved. So p1d exists ON PURPOSE, and the launcher must be started with
# `-FromStage 2`, which skips it. What must still hold is that no tag of a
# stage that will actually RUN points at an existing directory, and that the
# completed one is genuinely a paid run rather than a stale scratch directory.
done = [x for x in tags if (runs_dir / x).exists()]
import json as _json
paid = []
for x in done:
    for man in (runs_dir / x).glob('*/manifest.json'):
        m = _json.loads(man.read_text(encoding='utf-8'))
        if ((m.get('llm') or {}).get('budget') or {}).get('spend_usd', 0) > 0:
            paid.append(x)
            break
check('every existing stage tag belongs to a COMPLETED PAID run, not scratch',
      sorted(done) == sorted(paid),
      f'existing {sorted(done)}, of which paid {sorted(paid)}')
remaining = [x for x in tags if x not in done]
# The pilot is COMPLETE as of 2026-12-21: p1d, p2d and p3d all exist and all
# three were paid for. "A tag is still free" encoded a pilot in progress; the
# state to protect now is that a completed tag cannot be silently overwritten.
check('every stage tag is accounted for -- the pilot is finished',
      not remaining, f'free: {remaining} (none expected once P3 completed)')
check('and each completed tag holds its artefacts',
      all((runs_dir / tag).is_dir() for tag in tags),
      f'{sorted(tags)} all present')
check('the launcher can skip the completed stages', '-FromStage' in ps1
      or 'FromStage' in ps1,
      'run_pilot.ps1 -FromStage 2 continues from P2 without re-paying for P1')
# ---- the per-stage parameters the launcher actually specifies.
# `n_rounds` is not in APPROVED (it is per-stage), so the launcher is its
# authority and this is where it is pinned.
import re as _re
stage_rounds = [int(x) for x in _re.findall(r'Rounds = (\d+);', ps1)]
# P1's entry keeps Rounds = 4 because that is what P1 actually ran; rewriting
# it to 3 would misrepresent a completed, paid run. The approval applies to
# the stages still to run, which is what is pinned here.
check('every REMAINING stage specifies three rounds',
      stage_rounds[1:] == [3, 3],
      f'Rounds = {stage_rounds} (P1 kept at 4: what it ran)')
stage_agents = _re.findall(r"Agents = '([^']*)'", ps1)
check('no stage restricts the agent set (all six run)',
      all(a == '' for a in stage_agents),
      f'Agents = {stage_agents} -- empty means every agent in RunConfig')
check('the remaining stages are the two regression objectives',
      "destination_performance/GK/multi" in ps1
      and "market_value/DEF/multi" in ps1,
      'P3 is a full run, no longer a single-agent benchmark')
spends = [float(x) for x in _re.findall(r'MaxSpend = ([0-9.]+)', ps1)]
check('each stage carries its own spend ceiling', len(spends) == 3
      and all(s > 0 for s in spends), f'MaxSpend = {spends}')

check('the analysis call uses the same tags',
      all(f'--tags {tags[0]} {tags[1]} {tags[2]}' in ps1 for _ in (0,)),
      f'--tags {" ".join(tags)}')

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
