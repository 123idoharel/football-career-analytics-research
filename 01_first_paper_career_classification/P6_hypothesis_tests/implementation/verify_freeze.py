# -*- coding: utf-8 -*-
"""Independent verification of the frozen RAW set, from the manifest alone.

Recomputes every file digest and the root hash without trusting any value E18
reported, and confirms that set membership on disk equals the manifest exactly.
"""
import csv
import hashlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

RES = os.path.join(S.RUN, 'e18_freeze', 'results')
SEP = chr(92)
NUL = chr(0)
LF = chr(10)


def sha(p):
    h = hashlib.sha256()
    with io.open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    man = S.rcsv(os.path.join(RES, 'ARTEFACT_MANIFEST.csv'))
    print('=' * 86)
    print('INDEPENDENT VERIFICATION OF THE FROZEN RAW SET')
    print('=' * 86)
    bad = [r['path'] for r in man
           if sha(os.path.join(RES, r['path'])) != r['sha256']]
    print('  manifest rows                 : %d' % len(man))
    print('  content digest mismatches     : %d' % len(bad))
    sz = [r['path'] for r in man
          if os.path.getsize(os.path.join(RES, r['path']))
          != int(r['size_bytes'])]
    print('  size mismatches               : %d' % len(sz))
    h = hashlib.sha256()
    for r in man:
        h.update(('%s%s%s%s%s%s' % (r['path'], NUL, r['size_bytes'], NUL,
                                    r['sha256'], LF)).encode('utf-8'))
    root = h.hexdigest()
    ftxt = io.open(os.path.join(RES, 'FROZEN.txt'), encoding='utf-8').read()
    rec = [ln.split()[-1] for ln in ftxt.split(LF)
           if ln.startswith('root_sha256')][0]
    print('  recomputed root_sha256        : %s' % root)
    print('  recorded   root_sha256        : %s' % rec)
    print('  root hash MATCH               : %s' % (root == rec))
    on = set()
    for rt, _d, fs in os.walk(RES):
        for n in fs:
            rel = os.path.relpath(os.path.join(rt, n), RES).replace(SEP, '/')
            if rel not in ('FROZEN.txt', 'ARTEFACT_MANIFEST.csv'):
                on.add(rel)
    want = set(r['path'] for r in man)
    print('  files on disk                  : %d' % len(on))
    print('  membership set equal           : %s' % (on == want))
    if on != want:
        print('     only on disk: %s' % sorted(on - want)[:5])
        print('     only in manifest: %s' % sorted(want - on)[:5])
    lon = S.rcsv(os.path.join(RES, 'results_long.csv'))
    print('  results_long.csv rows          : %d' % len(lon))
    print('  Table J present (must be False): %s'
          % os.path.exists(os.path.join(RES, 'tables', 'TABLE_J.csv')))
    print('  H3_FINDINGS present (False)    : %s'
          % os.path.exists(os.path.join(RES, 'findings', 'H3_FINDINGS.md')))
    ok = (not bad and not sz and root == rec and on == want
          and not os.path.exists(os.path.join(RES, 'tables', 'TABLE_J.csv')))
    print()
    print('FREEZE VERIFICATION: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
