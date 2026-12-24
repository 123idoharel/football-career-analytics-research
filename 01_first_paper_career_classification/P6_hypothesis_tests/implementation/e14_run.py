# -*- coding: utf-8 -*-
"""E10 pre-TEST runner: keeps N shard workers alive until all 64 units are done.

Scheduling only. It cannot change any result - E08 output was already proven
byte-identical across concurrency levels 2 through 6, and nothing here touches
estimator thread settings, grids, seeds, the final inner split, configuration
order, winner selection or metrics.

Liveness follows the rules the E08 run arrived at the hard way:
  * a shard with no live worker and units remaining is relaunched immediately
  * a worker whose heartbeat is FRESH is alive, however long its unit runs - a
    long single configuration is legitimate and is never a kill reason (INC-02)
  * a stale heartbeat is only acted on when the process also shows no CPU
    progress across a sampling interval (INC-05, combined evidence)
  * processes are identified by RESOLVED SCRIPT PATH, never by a substring of a
    command line (INC-07a / INC-08a)
"""
import glob
import io
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RUN = os.path.dirname(HERE)
OUT = os.path.join(RUN, 'e14_shap')
CKDIR = os.path.join(OUT, 'checkpoints')
LOGS = os.path.join(OUT, 'logs')
LOG = os.path.join(LOGS, 'runner.log')
OUR_WORKER = os.path.normcase(os.path.realpath(
    os.path.join(HERE, 'e14_worker.py')))

NSHARD = int(os.environ.get('E14_NSHARD', '4'))
POLL = int(os.environ.get('E14_POLL', '60'))
HB_STALE = int(os.environ.get('E14_HB_STALE', '900'))
CPU_SAMPLE = float(os.environ.get('E14_CPU_SAMPLE', '20'))
CPU_MIN_DELTA = float(os.environ.get('E14_CPU_MIN_DELTA', '1.0'))
MAX_HOURS = float(os.environ.get('E14_HOURS', '48'))
N_UNITS = 48


def say(m):
    line = '%s  %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), m)
    try:
        with io.open(LOG, 'a', encoding='utf-8') as fh:
            fh.write(line + '\n')
    except Exception:
        pass
    print(line)
    sys.stdout.flush()


def remaining_by_shard():
    """Remaining cells grouped by their deterministic cost-balanced shard."""
    import e14_lib as E
    import e14_worker as W
    assign, _load = W.shard_of(NSHARD)
    rem = {}
    for u in E.units():
        if not os.path.exists(E.done_path(u[0], u[1])):
            rem.setdefault(assign[u], []).append(u)
    return rem


def live_workers(idx):
    """pids of workers for this shard, identified by resolved script path."""
    import psutil
    out = []
    me = os.getpid()
    for p in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if p.info['pid'] == me or p.info['name'] != 'python.exe':
                continue
            cl = list(p.info['cmdline'] or [])
            if len(cl) < 4 or any(x in ('-c', '-m') for x in cl[1:]):
                continue
            script = next((x for x in cl[1:] if not x.startswith('-')), None)
            if not script:
                continue
            try:
                base = p.cwd() if not os.path.isabs(script) else ''
                resolved = os.path.realpath(os.path.join(base, script))
            except Exception:
                continue
            if os.path.normcase(resolved) != OUR_WORKER:
                continue
            if str(cl[-2]) == str(idx):
                out.append(p.info['pid'])
        except Exception:
            pass
    return out


def heartbeat_age(idx):
    p = os.path.join(LOGS, 'heartbeat_%02d.json' % idx)
    try:
        import json
        d = json.load(io.open(p, encoding='utf-8'))
        return time.time() - float(d['unix']), d
    except Exception:
        return None, {}


def process_is_working(pid):
    import psutil
    try:
        q = psutil.Process(pid)
        c0 = q.cpu_times()
        t0 = c0.user + c0.system
        time.sleep(CPU_SAMPLE)
        c1 = q.cpu_times()
        d = (c1.user + c1.system) - t0
        return d >= CPU_MIN_DELTA, round(d, 3)
    except Exception as exc:
        return False, 'probe failed: %s' % exc


def launch(idx):
    env = dict(os.environ)
    env.update({'PYTHONHASHSEED': '42', 'TF_CPP_MIN_LOG_LEVEL': '3',
                'CUDA_VISIBLE_DEVICES': '-1'})
    out = io.open(os.path.join(LOGS, 'worker_stdout_%02d.txt' % idx), 'a',
                  encoding='utf-8')
    p = subprocess.Popen(
        [sys.executable, os.path.join(HERE, 'e14_worker.py'), str(idx),
         str(NSHARD)], cwd=RUN, env=env, stdout=out,
        stderr=subprocess.STDOUT)
    say('LAUNCH shard %d pid=%d' % (idx, p.pid))
    return p.pid


def n_done():
    return len(glob.glob(os.path.join(CKDIR, '*.done')))


def main():
    say('E14 RUNNER START nshard=%d poll=%ds (pre-TEST phase only; the sealed '
        'test set is NOT touched by this phase)' % (NSHARD, POLL))
    t_end = time.time() + MAX_HOURS * 3600.0
    while time.time() < t_end:
        nd = n_done()
        rem = remaining_by_shard()
        if nd >= N_UNITS or not rem:
            say('ALL UNITS COMPLETE: %d/%d .done markers. Runner exiting.'
                % (nd, N_UNITS))
            return 0
        for idx in sorted(rem):
            pids = live_workers(idx)
            if not pids:
                say('DEAD shard %d: %d unit(s) remain, no live worker -> launch'
                    % (idx, len(rem[idx])))
                launch(idx)
                time.sleep(2)
                continue
            age, hb = heartbeat_age(idx)
            if age is not None and age > HB_STALE:
                working, delta = process_is_working(pids[0])
                if working:
                    say('shard %d: heartbeat stale (%.0fs) but pid %d IS '
                        'consuming CPU (%s) - not killing' % (idx, age, pids[0],
                                                              delta))
                else:
                    say('STUCK shard %d: pid %d heartbeat %.0fs stale AND no CPU '
                        'progress (%s) -> kill and relaunch; the unit is '
                        'abandoned incomplete and re-run in full'
                        % (idx, pids[0], age, delta))
                    subprocess.run(['taskkill', '/PID', str(pids[0]), '/F'],
                                   capture_output=True)
                    time.sleep(3)
                    launch(idx)
        time.sleep(POLL)
    say('RUNNER TIMEOUT after %.1f h' % MAX_HOURS)
    return 0


if __name__ == '__main__':
    sys.exit(main())
