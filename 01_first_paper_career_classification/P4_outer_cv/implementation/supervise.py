# -*- coding: utf-8 -*-
"""Unattended supervisor for the E08 long run.

Every POLL seconds:
  - refresh EXECUTION_STATE.json and append a RUN_LOG.csv row
  - for each shard, if cells remain AND its progress file has been stale longer than
    STALL seconds, relaunch that shard (completed cells are skipped because the
    completion marker is only written after the bundle validates)
Exits when all cells are complete, or when WALL_LIMIT is reached.
"""
import csv
import io
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e08_lib as L
import state as S

NSHARD = int(os.environ.get('E08_NSHARD', '2'))
# Supervisor poll cadence. Monitoring/scheduling only: it controls how soon a
# shard with no live worker is relaunched, and nothing else. All liveness
# thresholds (STALL, HB_STALE, STUCK_SECS) are compared against measured ages
# and are therefore independent of how often we poll. INC-08: left at the
# original 300s by default, but configurable, because INC-06 recycling makes
# clean worker exits routine on MLP-heavy work and a 300s mean relaunch delay
# had already cost 31.7 minutes of idle worker time across 7 recycles.
POLL = int(os.environ.get('E08_POLL', '300'))
STALL = int(os.environ.get('E08_STALL', '2400'))   # relaunch a shard after this many seconds with no completed cell
WALL_LIMIT = float(os.environ.get('SUPERVISE_HOURS', '96')) * 3600

LOGS = os.path.join(L.RUN, 'e08_outer_cv', 'logs')
RUNLOG = os.path.join(L.RUN, 'RUN_LOG.csv')
SUPLOG = os.path.join(LOGS, 'supervisor.log')


def say(m):
    line = '%s  %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), m)
    with io.open(SUPLOG, 'a', encoding='utf-8', newline='') as fh:
        fh.write(line + '\n')
    print(line, flush=True)


def runlog(step, action, detail):
    new = not os.path.exists(RUNLOG)
    with io.open(RUNLOG, 'a', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if new:
            w.writerow(['utc', 'step', 'action', 'detail', 'wall_seconds'])
        w.writerow([time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), step, action,
                    detail, ''])


def shard_cells(idx):
    _, cells = L.all_cells()
    return [c for i, c in enumerate(cells) if i % NSHARD == idx]


def progress_file(idx):
    # the worker names it by its algo list; with all algos it is LOGREG-RF-XGB-MLP
    import common as C
    return os.path.join(LOGS, 'progress_%s_%02d.csv' % ('-'.join(C.ALGOS), idx))


HB_STALE = int(os.environ.get('E08_HB_STALE', '900'))   # 15 min with no heartbeat
# INC-05: a single configuration taking this long is SUSPICIOUS, never by itself
# sufficient to kill. Combined CPU evidence is required.
STUCK_SECS = int(os.environ.get('E08_STUCK_SECS', '5400'))      # 90 min
CPU_SAMPLE = float(os.environ.get('E08_CPU_SAMPLE', '20'))      # seconds
CPU_MIN_DELTA = float(os.environ.get('E08_CPU_MIN_DELTA', '1.0'))  # cpu-seconds


def process_is_working(pid, sample=CPU_SAMPLE, min_delta=CPU_MIN_DELTA):
    """Combined-evidence liveness: does this process actually consume CPU and do IO?

    Returns (working: bool, detail: dict). Used ONLY to corroborate a suspected
    stall; never as a standalone kill rule.
    """
    import psutil
    try:
        p = psutil.Process(pid)
        c0 = p.cpu_times()
        t0 = c0.user + c0.system
        try:
            io0 = p.io_counters()
            r0 = io0.read_count + io0.write_count
        except Exception:
            r0 = None
        nthreads0 = p.num_threads()
        time.sleep(sample)
        c1 = p.cpu_times()
        t1 = c1.user + c1.system
        try:
            io1 = p.io_counters()
            r1 = io1.read_count + io1.write_count
        except Exception:
            r1 = None
        d = {'cpu_seconds_delta': round(t1 - t0, 3),
             'io_ops_delta': (None if r0 is None or r1 is None else r1 - r0),
             'num_threads': nthreads0, 'sample_seconds': sample}
        working = (t1 - t0) >= min_delta
        if not working and d['io_ops_delta']:
            working = d['io_ops_delta'] > 0
        return working, d
    except Exception as e:
        return False, {'error': '%s: %s' % (type(e).__name__, e)}


def heartbeat_age(idx):
    """Seconds since this shard's worker last wrote a heartbeat, or None."""
    p = os.path.join(LOGS, 'heartbeat_%02d.json' % idx)
    if not os.path.exists(p):
        return None
    try:
        d = json.load(io.open(p, encoding='utf-8'))
        return max(0.0, time.time() - float(d.get('unix', 0))), d
    except Exception:
        return max(0.0, time.time() - os.path.getmtime(p)), {}


def live_workers(idx):
    """PIDs of actual running workers for this shard, found by cmdline."""
    import psutil
    out = []
    want = ('e08_worker.py', str(idx), str(NSHARD))
    for p in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if p.info['name'] not in ('python.exe', 'python'):
                continue
            cl = p.info['cmdline'] or []
            if len(cl) >= 3 and want[0] in cl[-3] and cl[-2] == want[1] \
                    and cl[-1] == want[2]:
                out.append(p.info['pid'])
        except Exception:
            continue
    return out


def kill_pid(pid):
    import subprocess
    subprocess.run(['taskkill', '/PID', str(pid), '/F'], capture_output=True)


def shard_incomplete(idx):
    import e08_worker as W
    n = 0
    for dsid, algo, fold in shard_cells(idx):
        if not W.is_complete(dsid, algo, fold):
            n += 1
    return n


LAUNCHED_AT = {}     # shard -> unix time of our most recent launch
GRACE = int(os.environ.get('E08_GRACE', '3600'))   # a new worker gets this long to
                                                   # finish its first cell


def launch(idx):
    env = dict(os.environ)
    env.update({'PYTHONHASHSEED': '42', 'TF_CPP_MIN_LOG_LEVEL': '3',
                'CUDA_VISIBLE_DEVICES': '-1'})
    out = io.open(os.path.join(LOGS, 'stdout_%d.txt' % idx), 'a', encoding='utf-8')
    p = subprocess.Popen(
        [sys.executable, os.path.join(HERE, 'e08_worker.py'), str(idx), str(NSHARD)],
        cwd=HERE, env=env, stdout=out, stderr=subprocess.STDOUT)
    LAUNCHED_AT[idx] = time.time()
    say('LAUNCH shard %d pid=%s' % (idx, p.pid))
    runlog('E08', 'launch_shard', 'shard=%d pid=%s' % (idx, p.pid))
    return p


OUR_SUPERVISOR = os.path.normcase(os.path.realpath(os.path.abspath(__file__)))


def other_supervisor_running():
    """Singleton guard. Two supervisors would each own a worker set the other
    cannot see, racing launches on the same shards. Observed twice in practice.

    INC-08a: identity must be established, not guessed. The original test asked
    whether the string 'supervise.py' appeared anywhere in a command line, which
    matched an UNRELATED program on this machine that runs its own supervise.py
    ("--poll 60 --stall 25 --max-restarts 8 --reverify --stages transfers"). The
    guard then refused to start THIS project's supervisor at all, leaving the run
    with no supervisor while workers drained away. The script argument is now
    resolved against the candidate process's own working directory and must equal
    this file exactly; anything that cannot be resolved is ignored rather than
    treated as a conflict, because a false conflict here halts the whole run.
    """
    import psutil
    me = os.getpid()
    out = []
    for p in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
        try:
            if p.info['name'] not in ('python.exe', 'python'):
                continue
            if p.info['pid'] == me:
                continue
            cl = list(p.info['cmdline'] or [])
            if len(cl) < 2 or any(a in ('-c', '-m') for a in cl[1:]):
                continue
            script = next((a for a in cl[1:] if not a.startswith('-')), None)
            if not script:
                continue
            if os.path.basename(script).lower() != 'supervise.py':
                continue
            try:
                base = p.cwd() if not os.path.isabs(script) else ''
                resolved = os.path.realpath(os.path.join(base, script))
            except Exception:
                continue
            if os.path.normcase(resolved) != OUR_SUPERVISOR:
                continue
            out.append((p.info['pid'], p.info['create_time']))
        except Exception:
            continue
    return out


def main():
    t0 = time.time()
    others = other_supervisor_running()
    if others:
        say('ABORT: another supervisor is already running (pids %s). Refusing to '
            'start a second one - duplicate supervisors race worker launches.'
            % [p for p, _ in others])
        print('supervisor already running: %s' % [p for p, _ in others])
        return 4
    say('SUPERVISOR START nshard=%d poll=%ds stall=%ds' % (NSHARD, POLL, STALL))
    runlog('E08', 'supervisor_start', 'nshard=%d' % NSHARD)
    own = {}
    last_done = -1
    while True:
        st = S.scan(validate=False)
        io.open(os.path.join(L.RUN, 'EXECUTION_STATE.json'), 'w', encoding='utf-8',
                newline='').write(json.dumps(st, indent=2) + '\n')
        done = st['cells_complete_valid']
        if done != last_done:
            say('PROGRESS cells %d/%d (%.2f%%)  fits %d/%d (%.2f%%)  '
                'LOGREG %d RF %d XGB %d MLP %d'
                % (done, st['cells_expected'], st['pct_cells'],
                   st['tuning_fits_completed'], st['tuning_fits_expected'],
                   st['pct_fits'],
                   st['by_algorithm']['LOGREG']['complete'],
                   st['by_algorithm']['RF']['complete'],
                   st['by_algorithm']['XGB']['complete'],
                   st['by_algorithm']['MLP']['complete']))
            runlog('E08', 'progress', 'cells=%d/%d fits=%d/%d'
                   % (done, st['cells_expected'], st['tuning_fits_completed'],
                      st['tuning_fits_expected']))
            last_done = done

        if done >= st['cells_expected']:
            say('ALL CELLS COMPLETE (%d) - supervisor exiting' % done)
            runlog('E08', 'all_cells_complete', '%d cells' % done)
            return 0

        now = time.time()
        for idx in range(NSHARD):
            rem = shard_incomplete(idx)
            if rem == 0:
                continue
            pids = live_workers(idx)
            pf = progress_file(idx)
            age = (now - os.path.getmtime(pf)) if os.path.exists(pf) else 1e9

            if len(pids) > 1:
                # never leave duplicates racing on the same shard
                say('DUPLICATE shard %d: pids %s -> keeping %d'
                    % (idx, pids, pids[0]))
                for extra in pids[1:]:
                    kill_pid(extra)
                continue

            if not pids:
                say('DEAD shard %d: %d cells remain, no live worker -> launch'
                    % (idx, rem))
                own[idx] = launch(idx)
                continue

            # INC-04: liveness is (process exists) + (heartbeat freshness).
            # Cell-completion age is NO LONGER an authoritative hung signal: a
            # legitimate RF or MLP cell can take 20+ minutes, and under swapping far
            # longer. The heartbeat is independent of cell completion, so a worker
            # grinding through a long grid is correctly seen as ALIVE.
            hb = heartbeat_age(idx)
            if hb is None:
                since_launch = now - LAUNCHED_AT.get(idx, 0)
                if since_launch > HB_STALE:
                    say('NO-HEARTBEAT shard %d: pid %d alive but never wrote a '
                        'heartbeat in %.0fs -> kill and relaunch'
                        % (idx, pids[0], since_launch))
                    kill_pid(pids[0])
                    time.sleep(3)
                    own[idx] = launch(idx)
                continue
            hb_age, hb_d = hb
            if hb_age > HB_STALE:
                say('STALE-HEARTBEAT shard %d: pid %d alive, heartbeat %.0fs old '
                    '(last: %s %s f%s config %s/%s) -> kill and relaunch'
                    % (idx, pids[0], hb_age, hb_d.get('dataset_id'),
                       hb_d.get('algorithm'), hb_d.get('outer_fold'),
                       hb_d.get('config_index'), hb_d.get('grid_size')))
                kill_pid(pids[0])
                time.sleep(3)
                own[idx] = launch(idx)
            else:
                # INC-05: heartbeat is fresh, so the worker is alive. Check whether it
                # is ADVANCING through the grid. A long single configuration is still
                # legitimate, so a suspected stall must be corroborated by the process
                # consuming no CPU and doing no IO before any intervention.
                since_adv = hb_d.get('seconds_since_advance')
                if since_adv is not None and since_adv > STUCK_SECS:
                    working, cpu_d = process_is_working(pids[0])
                    if working:
                        say('LONG-CONFIG shard %d: pid %d on %s %s f%s config %s/%s '
                            'for %.0fs, but CPU IS ADVANCING (%s). Legitimate long '
                            'configuration - NOT killing.'
                            % (idx, pids[0], hb_d.get('dataset_id'),
                               hb_d.get('algorithm'), hb_d.get('outer_fold'),
                               hb_d.get('config_index'), hb_d.get('grid_size'),
                               since_adv, cpu_d))
                    else:
                        say('STUCK shard %d: pid %d on %s %s f%s config %s/%s for '
                            '%.0fs AND no CPU/IO progress (%s) -> treating as a '
                            'technical incident; kill and relaunch under the atomic '
                            'restart rule'
                            % (idx, pids[0], hb_d.get('dataset_id'),
                               hb_d.get('algorithm'), hb_d.get('outer_fold'),
                               hb_d.get('config_index'), hb_d.get('grid_size'),
                               since_adv, cpu_d))
                        runlog('E08', 'stuck_worker',
                               'shard=%d pid=%s cell=%s|%s|f%s config=%s cpu=%s'
                               % (idx, pids[0], hb_d.get('dataset_id'),
                                  hb_d.get('algorithm'), hb_d.get('outer_fold'),
                                  hb_d.get('config_index'), cpu_d))
                        kill_pid(pids[0])
                        time.sleep(3)
                        own[idx] = launch(idx)
                elif age > STALL:
                    say('LONG-CELL shard %d: pid %d alive, heartbeat fresh (%.0fs), '
                        'advancing (%ss since last config advance), no completion for '
                        '%.0fs - %s %s f%s at config %s/%s. NOT killing: a long cell '
                        'is legitimate.'
                        % (idx, pids[0], hb_age, since_adv, age,
                           hb_d.get('dataset_id'), hb_d.get('algorithm'),
                           hb_d.get('outer_fold'), hb_d.get('config_index'),
                           hb_d.get('grid_size')))

        if time.time() - t0 > WALL_LIMIT:
            say('WALL LIMIT reached - supervisor exiting with %d/%d cells'
                % (done, st['cells_expected']))
            runlog('E08', 'supervisor_wall_limit', '%d cells' % done)
            return 2
        time.sleep(POLL)


if __name__ == '__main__':
    sys.exit(main())
