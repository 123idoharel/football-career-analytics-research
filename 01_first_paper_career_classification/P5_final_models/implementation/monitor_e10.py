# -*- coding: utf-8 -*-
"""Event stream for the E10 pre-TEST phase. Monitoring only; writes nothing.

Emits one line per event worth acting on:
    MILESTONE  every 8 completed units
    COMPLETE   all 64 units accepted (then exits)
    AUDIT      an accepted unit whose AUDIT 09-A did not pass  -> hard stop
    GRIDGAP    an accepted unit whose persisted grid is short  -> hard stop
    FAILURE    a new FAILURE_*.log
    RESTART    a worker abandoned a unit (TF-init MemoryError)
    RECYCLE    bounded worker lifetime, expected
    CAPACITY   fewer live workers than shards still holding work, twice running
    NORUNNER   no runner process for this project
    SEAL       any test artefact appearing during the pre-TEST phase -> hard stop
"""
import glob, io, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RUN = os.path.dirname(HERE)
OUT = os.path.join(RUN, 'e10_final_models')
CK = os.path.join(OUT, 'checkpoints'); GR = os.path.join(OUT, 'final_tuning_grid')
LOGS = os.path.join(OUT, 'logs')
OUR_W = os.path.normcase(os.path.realpath(os.path.join(HERE, 'e10_worker.py')))
OUR_R = os.path.normcase(os.path.realpath(os.path.join(HERE, 'e10_run.py')))
N, STEP, POLL = 64, 8, 120
GS = {'LOGREG': 8, 'RF': 1440, 'XGB': 480, 'MLP': 72}

def emit(m):
    print('%s  %s' % (time.strftime('%H:%M:%SZ', time.gmtime()), m)); sys.stdout.flush()

def procs():
    import psutil
    me = os.getpid(); w = r = 0
    for p in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cl = list(p.info['cmdline'] or [])
            if p.info['pid'] == me or p.info['name'] != 'python.exe' or len(cl) < 2:
                continue
            if any(x in ('-c', '-m') for x in cl[1:]):
                continue
            s = next((x for x in cl[1:] if not x.startswith('-')), None)
            if not s:
                continue
            base = p.cwd() if not os.path.isabs(s) else ''
            rp = os.path.normcase(os.path.realpath(os.path.join(base, s)))
            if rp == OUR_W:
                w += 1
            elif rp == OUR_R:
                r += 1
        except Exception:
            pass
    return r, w

def shards_with_work():
    try:
        import e10_lib as E
        a = E.shard_of_unit(4)
        return len(set(a[u] for u in E.all_units()
                       if not os.path.exists(E.done_path(u[0], u[1]))))
    except Exception:
        return 4

def integrity():
    bad_audit, bad_grid = [], []
    for p in glob.glob(os.path.join(CK, '*.json')):
        nm = os.path.basename(p)[:-5]
        if not os.path.exists(os.path.join(CK, nm + '.done')):
            continue
        try:
            b = json.load(io.open(p, encoding='utf-8'))
        except Exception:
            bad_audit.append(nm); continue
        if b.get('audit_09A_pass') is not True:
            bad_audit.append(nm)
        g = os.path.join(GR, '%s_%s_grid_results.csv'
                         % (b['dataset_id'], b['algorithm']))
        try:
            n = sum(1 for _ in io.open(g, encoding='utf-8')) - 1
            if n != GS[b['algorithm']]:
                bad_grid.append((nm, n, GS[b['algorithm']]))
        except Exception:
            bad_grid.append((nm, 'missing', GS[b['algorithm']]))
    nf = len(glob.glob(os.path.join(LOGS, 'FAILURE_*.log')))
    rec = rst = 0
    for f in glob.glob(os.path.join(LOGS, 'progress_*.csv')):
        try:
            for ln in io.open(f, encoding='utf-8-sig'):
                if ',RECYCLE,' in ln:
                    rec += 1
                elif ',WORKER_RESTART,' in ln:
                    rst += 1
        except Exception:
            pass
    seal = bool(glob.glob(os.path.join(OUT, 'predictions', '*'))
                or glob.glob(os.path.join(OUT, 'test_*')))
    return bad_audit, bad_grid, nf, rec, rst, seal

def main():
    n0 = len(glob.glob(os.path.join(CK, '*.done')))
    emit('MONITOR ARMED at %d/%d units; milestones every %d, plus audit, grid, '
         'failure and seal events' % (n0, N, STEP))
    nxt = (n0 // STEP + 1) * STEP
    base = integrity(); low = 0
    while True:
        try:
            n = len(glob.glob(os.path.join(CK, '*.done')))
            ba, bg, nf, rec, rst, seal = integrity()
            if seal:
                emit('SEAL a test artefact appeared during the PRE-TEST phase - '
                     'HARD STOP, investigate immediately'); return 1
            if ba:
                emit('AUDIT %d accepted unit(s) failed AUDIT 09-A: %s - HARD STOP'
                     % (len(ba), ba[:3])); return 1
            if bg:
                emit('GRIDGAP %d accepted unit(s) with a short grid: %s - HARD '
                     'STOP' % (len(bg), bg[:3])); return 1
            if n >= N:
                emit('COMPLETE all %d units accepted, AUDIT 09-A clean, grids '
                     'complete - ready for the pre-TEST gate' % N); return 0
            if n >= nxt:
                r, w = procs()
                emit('MILESTONE %d/%d units (%.0f%%)  workers=%d/%d runner=%d'
                     % (n, N, 100.0 * n / N, w, min(4, shards_with_work()), r))
                nxt = (n // STEP + 1) * STEP
            if nf > base[2]:
                emit('FAILURE %d new FAILURE log(s), total %d'
                     % (nf - base[2], nf))
            if rst > base[4]:
                emit('RESTART %d new worker restart(s), total %d'
                     % (rst - base[4], rst))
            if rec > base[3]:
                emit('RECYCLE %d new recycle(s), total %d - expected under the '
                     'bounded-lifetime policy' % (rec - base[3], rec))
            base = (ba, bg, nf, rec, rst, seal)
            r, w = procs()
            if r == 0:
                emit('NORUNNER no E10 runner process is alive')
            want = min(4, shards_with_work())
            if w < want:
                low += 1
                if low >= 2:
                    emit('CAPACITY only %d live worker(s); %d shard(s) still hold '
                         'work' % (w, want)); low = 0
            else:
                low = 0
        except Exception as e:
            emit('MONITOR-ERROR %s: %s' % (type(e).__name__, e))
        time.sleep(POLL)

if __name__ == '__main__':
    sys.exit(main())
