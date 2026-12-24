# -*- coding: utf-8 -*-
"""Monitoring only: logs E08 completion progress and exits when all 608 cells
carry a .done marker. Reads the filesystem; writes nothing but its own log."""
import glob, io, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CK = os.path.join(ROOT, 'e08_outer_cv', 'checkpoints')
LOG = os.path.join(ROOT, 'e08_outer_cv', 'logs', 'waiter.log')
N = 608

def say(m):
    line = '%s  %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), m)
    try:
        with io.open(LOG, 'a', encoding='utf-8') as fh:
            fh.write(line + '\n')
    except Exception:
        pass
    print(line); sys.stdout.flush()

t0 = time.time(); n0 = len(glob.glob(os.path.join(CK, '*.done')))
say('WAITER START %d/%d' % (n0, N))
lastlog = 0.0
while True:
    n = len(glob.glob(os.path.join(CK, '*.done')))
    if n >= N:
        say('E08 COMPLETE %d/%d after %.2f h of waiting' % (n, N, (time.time() - t0) / 3600.))
        break
    if time.time() - lastlog > 900:
        el = (time.time() - t0) / 3600.
        rate = (n - n0) / el if el > 0.25 else 0
        say('%d/%d (%.2f%%)  +%d in %.2fh  %s' % (
            n, N, 100. * n / N, n - n0, el,
            ('%.1f cells/h  ETA %.1f h' % (rate, (N - n) / rate)) if rate > 0 else 'warming up'))
        lastlog = time.time()
    time.sleep(60)
