# -*- coding: utf-8 -*-
"""Make a run directory safe to reuse, or refuse to touch it.

The startup assertion `run_directory_empty` exists so a run can never write
over another run's record, and it is right to have. But it also means a stage
that failed cannot simply be re-run: the first corrected pilot died on its
first API call having spent **$0.0000 over 0 calls**, and the directory it
left behind would have blocked the retry.

The principle that actually matters is "nothing paid for is lost", not
"nothing is ever moved". So:

  * a previous run whose manifest says `status: FAILED` **and** whose
    recorded spend is exactly 0 over 0 calls is ARCHIVED beside itself as
    `<cell>__failed_<timestamp>` -- moved, never deleted -- and the retry
    proceeds;
  * anything else -- a completed run, a failed run that spent money, a
    directory with no manifest at all -- is REFUSED, and the operator is told
    what is there and what to do. Deleting it is their decision.

Exit codes: 0 ready, 1 refused (and why), 2 bad arguments.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from malmas_adapter import paths                       # noqa: E402


def short(p: Path) -> str:
    """'runs/<tag>/<cell>', not the absolute path.

    The project sits under a Hebrew directory name, and when this script's
    stdout is piped through PowerShell the console codepage mangles it into
    line-noise. Everything here lives under `runs/`, so the tail is both
    readable and unambiguous.
    """
    try:
        return 'runs/' + p.relative_to(paths.RUNS_DIR).as_posix()
    except ValueError:
        return str(p)


def spend_of(manifest: dict, run_dir: Path) -> tuple[float, int, str]:
    """What this run actually cost -- from BOTH records, taking the larger.

    **The manifest alone is not trustworthy for this decision.** It holds a
    SNAPSHOT, rewritten as the run proceeds, so a run interrupted between two
    writes reports less than it spent. Measured on the real `p1`: its manifest
    says 49 calls / $0.172544, and the first 49 lines of its own
    `logs/api_calls.jsonl` sum to $0.172545 -- but the log holds **53** calls
    totalling **$0.192608**. Four calls and $0.020063 were billed after the
    last manifest write and are absent from it.

    That is precisely the case this module exists to refuse: a run that died
    after spending money would have been read as free and archived. The log is
    written per call, so it is the authoritative record; the manifest can only
    ever be stale, never ahead. Taking the maximum is therefore safe in the
    direction that matters -- it can refuse an archive that would have been
    allowed, and can never allow one that should be refused.
    """
    bud = (manifest.get('llm') or {}).get('budget') or {}
    m_spend = float(bud.get('spend_usd') or 0.0)
    m_calls = int(bud.get('calls') or 0)

    l_spend, l_calls = 0.0, 0
    log = Path(run_dir) / 'logs' / 'api_calls.jsonl'
    if log.exists():
        for line in log.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                # A half-written final line is possible if the process was
                # killed mid-write. Treat the run as having spent money
                # rather than guess that it did not.
                l_calls += 1
                continue
            if 'input_tokens' in rec:
                l_calls += 1
                l_spend += float(rec.get('cost_usd') or 0.0)

    spend = max(l_spend, m_spend)
    calls = max(l_calls, m_calls)
    # A tolerance for the WORDING only. The two records round differently --
    # p1b's log sums to $0.103571 against a manifest figure of $0.103569 --
    # and announcing a $0.000002 gap as a stale snapshot would teach the
    # reader to ignore the notice on the day it matters. The larger figure is
    # used either way; only the explanation changes.
    if l_calls > m_calls or l_spend > m_spend + 0.0005:
        return (spend, calls,
                f'from logs/api_calls.jsonl ({l_calls} calls, ${l_spend:.6f}); '
                f'the manifest snapshot says {m_calls} / ${m_spend:.6f} and is '
                'STALE -- the run was interrupted after its last write')
    return spend, calls, 'manifest and call log agree'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--cell', required=True)
    ap.add_argument('--tag', required=True)
    ap.add_argument('--apply', action='store_true',
                    help='actually archive; without it, only report')
    a = ap.parse_args()

    try:
        root = paths.run_dir(a.cell, a.tag)
    except Exception as exc:                                   # noqa: BLE001
        print(f'  cannot resolve cell {a.cell!r}: {exc}')
        return 2

    if not root.exists():
        print(f'  ready: {short(root)} does not exist yet')
        return 0

    entries = sorted(p.name for p in root.iterdir())
    if not entries:
        print(f'  ready: {short(root)} exists but is empty')
        return 0

    mf = root / 'manifest.json'
    if not mf.exists():
        print(f'  REFUSED: {short(root)} is not empty and has no manifest.json, so')
        print('           there is no record of what it cost or whether it')
        print(f'           completed. Contents: {", ".join(entries[:6])}')
        print('           Move or delete it yourself if it is not wanted.')
        return 1

    try:
        manifest = json.loads(mf.read_text(encoding='utf-8'))
    except Exception as exc:                                   # noqa: BLE001
        print(f'  REFUSED: {short(mf)} could not be read ({exc}).')
        return 1

    status = manifest.get('status', 'complete')
    spend, calls, spend_source = spend_of(manifest, root)

    if status == 'complete':
        print(f'  REFUSED: {short(root)} holds a COMPLETED run '
              f'(${spend:.4f}, {calls} calls). Nothing here is overwritten.')
        print('           Use a different tag, or move this directory aside.')
        return 1

    if spend > 0.0 or calls > 0:
        print(f'  REFUSED: {short(root)} holds a FAILED run that still SPENT MONEY '
              f'(${spend:.4f} over {calls} calls).')
        print(f'           Figure {spend_source}.')
        print('           That record is evidence and is not moved '
              'automatically.')
        print('           Archive it yourself, then re-run.')
        return 1

    dest = root.with_name(f'{root.name}__failed_{time.strftime("%Y%m%d_%H%M%S")}')
    print(f'  a previous FAILED run is here and it cost nothing '
          f'(${spend:.4f}, {calls} calls; {spend_source}):')
    print(f'    {short(root)}')
    print(f'  archiving it to:')
    print(f'    {short(dest)}')
    if not a.apply:
        print('  (report only. The archive happens automatically on the')
        print('   paid path, just before this stage runs.)')
        return 0
    try:
        root.rename(dest)
    except Exception as exc:                                   # noqa: BLE001
        print(f'  REFUSED: the archive move failed ({exc}).')
        print('           On Windows this is usually a file still held open '
              'by OneDrive or an editor.')
        return 1
    print('  archived. Nothing was deleted.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
