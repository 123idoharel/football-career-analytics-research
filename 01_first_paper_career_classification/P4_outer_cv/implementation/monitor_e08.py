# -*- coding: utf-8 -*-
"""Event stream for the E08 run. Monitoring only - reads the filesystem and
process table, writes nothing. Emits one line per event the agent would act on:

    MILESTONE  every 25 completed cells
    COMPLETE   all 608 cells carry a .done marker (then exits)
    INTEGRITY  any partial / corrupt / failed count becomes non-zero
    FAILURE    a new FAILURE_*.log appears (a cell attempt raised)
    RESTART    a new RESTART_*.log appears (worker abandoned a cell and restarted)
    RECYCLE    a new RECYCLE row appears (bounded worker lifetime, INC-06)
    CAPACITY   fewer live workers than SHARDS WITH WORK LEFT, twice running.
               Work is assigned statically by (index % n_shards), so near the end
               shards retire as their slice finishes and a retired shard is
               correctly never relaunched. Expecting a fixed 4 produces false
               alarms in the endgame, so the expectation is computed.
    NOSUPER    no supervisor process for this project

Coverage is deliberately wider than the happy path: a crashed supervisor, a lost
worker, or a corrupt bundle all produce a line, so silence genuinely means
"running normally" rather than "failed quietly".
"""
import glob
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E08 = os.path.join(ROOT, 'e08_outer_cv')
CK = os.path.join(E08, 'checkpoints')
LOGS = os.path.join(E08, 'logs')
OUR_SUP = os.path.normcase(os.path.realpath(
    os.path.join(ROOT, 'scripts', 'supervise.py')))
N = 608
STEP = 25
POLL = 120


def emit(m):
    print('%s  %s' % (time.strftime('%H:%M:%SZ', time.gmtime()), m))
    sys.stdout.flush()


def scripts_running():
    import psutil
    me = os.getpid()
    sup, wk = 0, 0
    for p in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if p.info['pid'] == me or p.info['name'] != 'python.exe':
                continue
            cl = list(p.info['cmdline'] or [])
            if len(cl) < 2 or any(a in ('-c', '-m') for a in cl[1:]):
                continue
            s = next((a for a in cl[1:] if not a.startswith('-')), None)
            if not s:
                continue
            b = os.path.basename(s).lower()
            if b == 'e08_worker.py':
                wk += 1
            elif b == 'supervise.py':
                try:
                    base = p.cwd() if not os.path.isabs(s) else ''
                    if os.path.normcase(os.path.realpath(
                            os.path.join(base, s))) == OUR_SUP:
                        sup += 1
                except Exception:
                    pass
        except Exception:
            pass
    return sup, wk


def shards_with_work(nshard=4):
    """How many shards still hold at least one unfinished cell. This is the real
    expected worker count: the supervisor does not relaunch a shard whose slice
    is complete."""
    try:
        sys.path.insert(0, os.path.join(ROOT, 'scripts'))
        import e08_lib as L
        done = set(os.path.basename(f)[:-5]
                   for f in glob.glob(os.path.join(CK, '*.done')))
        _, cells = L.all_cells()
        rem = set()
        for i, c in enumerate(cells):
            if '%s__%s__f%02d' % (c[0], c[1], c[2]) not in done:
                rem.add(i % nshard)
        return len(rem)
    except Exception:
        return nshard


def integrity():
    """Count anything that should never be non-zero."""
    tmp = len(glob.glob(os.path.join(CK, '*.tmp')))
    bad = 0
    for f in glob.glob(os.path.join(CK, '*.json')):
        if not os.path.exists(f[:-5] + '.done'):
            continue
        try:
            with open(f, encoding='utf-8') as fh:
                json.load(fh)
        except Exception:
            bad += 1
    failed = recyc = 0
    for f in glob.glob(os.path.join(LOGS, 'progress_*.csv')):
        try:
            with open(f, encoding='utf-8-sig') as fh:
                for ln in fh:
                    if ',FAILED,' in ln:
                        failed += 1
                    elif ',RECYCLE,' in ln:
                        recyc += 1
        except Exception:
            pass
    nfail = len(glob.glob(os.path.join(LOGS, 'FAILURE_*.log')))
    nrest = len(glob.glob(os.path.join(LOGS, 'RESTART_*.log')))
    return tmp, bad, failed, recyc, nfail, nrest


def main():
    n0 = len(glob.glob(os.path.join(CK, '*.done')))
    emit('MONITOR ARMED at %d/%d cells; milestones every %d, plus integrity '
         'and capacity events' % (n0, N, STEP))
    nextms = (n0 // STEP + 1) * STEP
    low = 0
    base = integrity()
    while True:
        try:
            n = len(glob.glob(os.path.join(CK, '*.done')))
            if n >= N:
                emit('COMPLETE 608/608 cells have .done markers - E08 finished')
                return 0
            if n >= nextms:
                sup, wk = scripts_running()
                emit('MILESTONE %d/%d (%.1f%%)  workers=%d/%d supervisor=%d'
                     % (n, N, 100.0 * n / N, wk, min(4, shards_with_work()), sup))
                nextms = (n // STEP + 1) * STEP
            cur = integrity()
            tmp, bad, failed, recyc, nfail, nrest = cur
            if tmp or bad or failed > base[2]:
                emit('INTEGRITY tmp=%d corrupt=%d new_FAILED_rows=%d - '
                     'investigate' % (tmp, bad, failed - base[2]))
            if nfail > base[4]:
                emit('FAILURE %d new FAILURE_*.log (total %d) - a cell attempt '
                     'raised; check the newest log' % (nfail - base[4], nfail))
            if nrest > base[5]:
                emit('RESTART %d new RESTART_*.log (total %d) - a worker '
                     'abandoned a cell and restarted' % (nrest - base[5], nrest))
            if recyc > base[3]:
                emit('RECYCLE %d new recycle(s) (total %d) - bounded worker '
                     'lifetime, expected under INC-06' % (recyc - base[3], recyc))
            base = cur
            sup, wk = scripts_running()
            if sup == 0:
                emit('NOSUPER no supervisor process for this project is running')
            want = min(4, shards_with_work())
            if wk < want:
                low += 1
                if low >= 2:
                    emit('CAPACITY only %d live worker(s) on two consecutive '
                         'polls; %d shard(s) still hold work' % (wk, want))
                    low = 0
            else:
                low = 0
        except Exception as e:
            emit('MONITOR-ERROR %s: %s' % (type(e).__name__, e))
        time.sleep(POLL)


if __name__ == '__main__':
    sys.exit(main())
