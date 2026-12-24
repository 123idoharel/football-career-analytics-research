# -*- coding: utf-8 -*-
"""INC-07 watchdog: keeps exactly ONE healthy supervisor process alive.

WHY THIS EXISTS
---------------
The supervisor process in this environment has repeatedly stopped functioning in
two distinct ways:

    (a) it DIES   - the process disappears (8 occurrences, already logged)
    (b) it HANGS  - the process still exists and reports status=running, but its
                    poll loop never executes again: no log line is written, no
                    dead shard is relaunched, 0.000 cpu-seconds consumed over a
                    sampling interval (2 occurrences)

Case (b) is the damaging one. On 2026-10-09T23:43:01Z shard 2 recycled correctly
under the INC-06 bounded-lifetime policy, exited cleanly after a COMPLETE cell,
and was never relaunched because the supervisor had hung at 22:39:32Z. The run
operated at 3/4 capacity for ~77 minutes before it was noticed.

SCOPE - INFRASTRUCTURE ONLY
---------------------------
This watchdog supervises the SUPERVISOR PROCESS. It does not touch workers,
shard assignment, cells, grids, seeds, folds, estimator thread settings,
configuration order, winner selection or metrics. It cannot change any research
result: its entire authority is "a supervisor process should be running, and it
should be writing to its log".

Its only actions are:
    * kill a supervisor that is provably hung (no log write for HUNG_SECS AND no
      measurable CPU across a sampling interval - combined evidence, the same
      standard INC-05 established for workers)
    * start a supervisor when none is alive

A process is only ever considered to be "our supervisor" if its script argument
RESOLVES to this project's scripts/supervise.py. A filename match is not enough:
an unrelated program on this machine runs its own supervise.py, and under the
original substring test this watchdog killed three of its instances (INC-07a).

It does NOT cull duplicate supervisors. That authority was removed under INC-07a:
duplicate prevention is owned by supervise.py's own singleton guard, which is
proven to work, and a second less-informed killer caused three kills of
unidentifiable processes. When several supervisor-matching processes are seen the
watchdog reports them and takes no action.

It never kills a worker. A worker mid-cell is left strictly alone; the
supervisor it restarts re-applies the existing, unchanged scheduling rules, and
the atomic (dataset_id, algorithm, outer_fold) resume contract is untouched.

Exits when E08 is complete (all cells carry a .done marker) or on timeout.
"""
import glob
import io
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
E08 = os.path.join(ROOT, 'e08_outer_cv')
LOGS = os.path.join(E08, 'logs')
SUPLOG = os.path.join(LOGS, 'supervisor.log')
WDLOG = os.path.join(LOGS, 'watchdog.log')
EVENTS = os.path.join(ROOT, 'audit', 'INFRASTRUCTURE_EVENTS.json')

POLL = float(os.environ.get('E08_WD_POLL', '120'))        # 2 min
HUNG_SECS = float(os.environ.get('E08_WD_HUNG', '1200'))  # 20 min with no log line
CPU_SAMPLE = float(os.environ.get('E08_WD_CPU', '15'))
MAX_HOURS = float(os.environ.get('E08_WD_HOURS', '96'))
N_CELLS = 608

# The one file this watchdog is permitted to manage. A process qualifies only if
# its script argument resolves to exactly this path.
OUR_SUPERVISOR = os.path.normcase(os.path.realpath(
    os.path.join(HERE, 'supervise.py')))


def say(msg):
    line = '%s  %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), msg)
    try:
        with io.open(WDLOG, 'a', encoding='utf-8') as fh:
            fh.write(line + '\n')
    except Exception:
        pass
    print(line)
    sys.stdout.flush()


def record_event(kind, detail):
    """Append an infrastructure event. Kept strictly separate from research
    failures, which live in the audit's own failure accounting."""
    try:
        d = json.load(io.open(EVENTS, encoding='utf-8'))
    except Exception:
        d = {}
    sec = d.setdefault('watchdog_runtime_events', {})
    sec.setdefault('purpose', 'Append-only log written by scripts/watchdog.py '
                              'each time it intervenes on the supervisor process.')
    sec.setdefault('scope', 'Infrastructure only. No entry here can correspond '
                            'to a change in any research result.')
    sec.setdefault('events', []).append({
        'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'kind': kind, 'detail': detail,
        'research_impact': 'none - infrastructure only; no cell state altered'})
    tmp = EVENTS + '.tmp'
    io.open(tmp, 'w', encoding='utf-8').write(json.dumps(d, indent=2) + '\n')
    os.replace(tmp, EVENTS)


def supervisors():
    """Positively identify supervisor processes.

    A substring test against the whole command line is NOT safe: any python
    process whose argv merely mentions the script - a diagnostic one-liner, a
    grep, an editor - matches it. On 2026-10-10 that loose test caused three
    kills of processes this watchdog could not identify (see INC-07a). The test
    is now exact: the process must be a python interpreter invoked with a script
    argument whose basename is exactly 'supervise.py', and must not be a '-c'
    or '-m' invocation.
    """
    import psutil
    out = []
    mypid = os.getpid()
    for p in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
        try:
            if p.info['pid'] == mypid or p.info['name'] != 'python.exe':
                continue
            cl = list(p.info['cmdline'] or [])
            if len(cl) < 2:
                continue
            args = cl[1:]
            if any(a in ('-c', '-m') for a in args):
                continue
            script = next((a for a in args if not a.startswith('-')), None)
            if script is None:
                continue
            if os.path.basename(script).lower() != 'supervise.py':
                continue
            # A basename match is still NOT identity. An unrelated program on this
            # machine runs its own supervise.py (observed 2026-10-10:
            # "supervise.py --poll 60 --stall 25 --max-restarts 8 --reverify
            # --stages transfers"). Resolve the script argument against the
            # process's own working directory and require it to BE this project's
            # file. Anything that cannot be resolved is skipped, never managed.
            try:
                base = p.cwd() if not os.path.isabs(script) else ''
                resolved = os.path.realpath(os.path.join(base, script))
            except Exception:
                continue
            if os.path.normcase(resolved) != OUR_SUPERVISOR:
                continue
            out.append((p.info['pid'], p.info['create_time'], ' '.join(cl)))
        except Exception:
            pass
    out.sort(key=lambda r: r[1])
    return out


def cpu_delta(pid, sample=CPU_SAMPLE):
    import psutil
    try:
        p = psutil.Process(pid)
        c0 = p.cpu_times()
        t0 = c0.user + c0.system
        time.sleep(sample)
        c1 = p.cpu_times()
        return (c1.user + c1.system) - t0
    except Exception:
        return None


def kill(pid):
    subprocess.run(['taskkill', '/PID', str(pid), '/F'], capture_output=True)


def launch():
    env = dict(os.environ)
    env.update({'PYTHONHASHSEED': '42', 'TF_CPP_MIN_LOG_LEVEL': '3',
                'CUDA_VISIBLE_DEVICES': '-1', 'SUPERVISE_HOURS': '96',
                'E08_NSHARD': '4', 'E08_STALL': '2400', 'E08_HB_STALE': '900',
                'E08_POLL': os.environ.get('E08_POLL', '60'),
                'E08_STUCK_SECS': '5400', 'E08_CPU_SAMPLE': '20',
                'E08_RSS_LIMIT_MB': '1100', 'E08_CELLS_PER_WORKER': '25'})
    out = io.open(os.path.join(LOGS, 'supervisor_stdout.txt'), 'a',
                  encoding='utf-8')
    p = subprocess.Popen([sys.executable, os.path.join(HERE, 'supervise.py')],
                         cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT)
    return p.pid


def n_done():
    return len(glob.glob(os.path.join(E08, 'checkpoints', '*.done')))


def foreign_lookalikes():
    """Processes that merely SHARE the filename supervise.py but belong to some
    other program. Reported so the record shows they were seen and spared."""
    import psutil
    out = []
    for p in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cl = list(p.info['cmdline'] or [])
            if p.info['name'] != 'python.exe' or len(cl) < 2:
                continue
            args = cl[1:]
            if any(a in ('-c', '-m') for a in args):
                continue
            script = next((a for a in args if not a.startswith('-')), None)
            if not script or os.path.basename(script).lower() != 'supervise.py':
                continue
            try:
                base = p.cwd() if not os.path.isabs(script) else ''
                resolved = os.path.realpath(os.path.join(base, script))
            except Exception:
                resolved = None
            if resolved is None or os.path.normcase(resolved) != OUR_SUPERVISOR:
                out.append((p.info['pid'], ' '.join(cl)))
        except Exception:
            pass
    return out


def n_workers():
    import psutil
    n = 0
    for p in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cl = p.info['cmdline'] or []
            if p.info['name'] != 'python.exe' or len(cl) < 2:
                continue
            args = cl[1:]
            if any(a in ('-c', '-m') for a in args):
                continue
            script = next((a for a in args if not a.startswith('-')), None)
            if script and os.path.basename(script).lower() == 'e08_worker.py':
                n += 1
        except Exception:
            pass
    return n


def main():
    say('WATCHDOG START poll=%.0fs hung=%.0fs (supervisor-process health only; '
        'never touches workers, cells or research state)' % (POLL, HUNG_SECS))
    t_end = time.time() + MAX_HOURS * 3600.0
    while time.time() < t_end:
        done = n_done()
        if done >= N_CELLS:
            say('E08 COMPLETE: %d/%d cells carry a .done marker. Watchdog exiting.'
                % (done, N_CELLS))
            return 0
        sup = supervisors()

        foreign = foreign_lookalikes()
        if foreign and getattr(main, '_noted_foreign', None) != foreign:
            say('SPARED %d unrelated process(es) sharing the filename '
                'supervise.py but resolving elsewhere - NOT this project, NOT '
                'managed: %s' % (len(foreign), foreign))
            record_event('foreign_supervise_py_spared',
                         'not this project, left untouched: %s' % (foreign,))
            main._noted_foreign = foreign

        if not sup:
            pid = launch()
            say('NO SUPERVISOR -> launched pid %d (cells %d/%d, workers %d)'
                % (pid, done, N_CELLS, n_workers()))
            record_event('supervisor_absent_relaunched_by_watchdog',
                         'no supervisor process found; watchdog launched pid %d '
                         'at cells %d/%d' % (pid, done, N_CELLS))
            time.sleep(POLL)
            continue

        if len(sup) > 1:
            # OBSERVE ONLY. Duplicate prevention is owned by supervise.py's own
            # singleton guard, which is proven to work (it refused a second start
            # at 2026-10-09T22:39:32Z). Duplicating that authority here added a
            # second, less-informed killer; INC-07a removed it. The watchdog now
            # reports and takes no action, so an unidentified process can never
            # be killed by it.
            say('NOTE: %d processes resolve to the supervise.py OF THIS PROJECT; '
                'taking NO action (duplicate prevention belongs to the supervisor '
                'singleton guard). %s'
                % (len(sup), [(p, c) for p, _, c in sup]))
            record_event('multiple_supervisors_observed_no_action',
                         '%d matches: %s' % (len(sup), [(p, c) for p, _, c in sup]))

        pid, ctime, cmdl = sup[0]
        if time.time() - ctime < 180:
            # Never judge a supervisor that has not had time to write its first
            # log line - the INC-02 lesson, applied one level up.
            time.sleep(POLL)
            continue
        try:
            age = time.time() - os.path.getmtime(SUPLOG)
        except Exception:
            age = 0.0
        if age > HUNG_SECS:
            # Combined evidence, the INC-05 standard: silence alone is not proof.
            d = cpu_delta(pid)
            if d is not None and d < 0.05:
                say('HUNG SUPERVISOR pid %d: no log write for %.0fs AND %.3f '
                    'cpu-seconds over %.0fs -> kill and relaunch. cmdline=%s'
                    % (pid, age, d, CPU_SAMPLE, cmdl))
                kill(pid)
                time.sleep(3)
                new = launch()
                say('  relaunched supervisor pid %d (cells %d/%d, workers %d)'
                    % (new, done, N_CELLS, n_workers()))
                record_event('supervisor_hung_restarted_by_watchdog',
                             'pid %d silent %.0fs with %.3f cpu-seconds over %.0fs; '
                             'relaunched as pid %d at cells %d/%d'
                             % (pid, age, d, CPU_SAMPLE, new, done, N_CELLS))
            else:
                say('supervisor pid %d quiet %.0fs but consuming CPU (%.3f s) - '
                    'not killing' % (pid, age, d if d is not None else -1))
        time.sleep(POLL)
    say('WATCHDOG TIMEOUT after %.1f h' % MAX_HOURS)
    return 0


if __name__ == '__main__':
    sys.exit(main())
