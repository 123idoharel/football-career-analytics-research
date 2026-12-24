# -*- coding: utf-8 -*-
"""Stage-report writer. One consistent shape for E11_REPORT.md .. E18_REPORT.md."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

NL = S.NEWLINE


def write_report(stage, title, outdir, purpose, inputs, procedure,
                 findings, anomalies, deviations, accepted,
                 downstream='', extra_sections=()):
    """Assemble and write <STAGE>_REPORT.md at the run root."""
    aud = json.load(io.open(os.path.join(outdir, 'audit',
                                         '%s_AUDIT.json' % stage),
                            encoding='utf-8'))
    inv = S.rcsv(os.path.join(outdir, 'audit',
                              '%s_OUTPUT_INVENTORY.csv' % stage))
    L = []
    a = L.append
    a('# %s — %s' % (stage, title))
    a('')
    a('**Status:** %s · **Audit:** %s (%d assertions, %d failed) · '
      '**Outputs:** %d files'
      % ('ACCEPTED AND FROZEN for downstream use' if accepted
         else 'NOT ACCEPTED', 'PASS' if aud['all_pass'] else 'FAIL',
         aud['n_assertions'], aud['n_failed'], len(inv)))
    a('')
    a('Analysis-only stage: **no model is fitted, refitted, tuned, reselected '
      'or re-evaluated**, and TEST predictions are read from the frozen E10 '
      'artefacts.' if stage != 'E18' else
      'Assembly-only stage: artefacts are collected, verified and hashed; '
      'nothing is computed from data.')
    a('')
    a('## 1. Purpose')
    a('')
    a(purpose)
    a('')
    a('## 2. Exact inputs')
    a('')
    for i in inputs:
        a('- %s' % i)
    a('')
    a('## 3. Procedure actually executed')
    a('')
    for p in procedure:
        a(p)
    a('')
    for head, body in extra_sections:
        a('## %s' % head)
        a('')
        for b in body:
            a(b)
        a('')
    a('## 4. Audit and gate results')
    a('')
    a('| # | Assertion | Verdict | Detail |')
    a('|---:|---|---|---|')
    for i, r in enumerate(aud['assertions'], 1):
        a('| %d | %s | **%s** | %s |'
          % (i, r['assertion'].replace('|', '/'), r['verdict'],
             str(r['detail']).replace('|', '/')[:140]))
    a('')
    a('## 5. Output inventory')
    a('')
    a('%d files, each with its SHA-256 recorded in '
      '`audit/%s_OUTPUT_INVENTORY.csv`.' % (len(inv), stage))
    a('')
    a('| Path | Bytes |')
    a('|---|---:|')
    for r in sorted(inv, key=lambda x: x['path'])[:80]:
        a('| `%s` | %s |' % (r['path'], r['size_bytes']))
    if len(inv) > 80:
        a('| … %d more | |' % (len(inv) - 80))
    a('')
    a('## 6. Numerical findings')
    a('')
    for f in findings:
        a(f)
    a('')
    a('## 7. Anomalies and undefined cases')
    a('')
    for x in anomalies:
        a('- %s' % x)
    a('')
    a('## 8. Deviations from the frozen plan')
    a('')
    for d in deviations:
        a('- %s' % d)
    a('')
    a('## 9. Acceptance')
    a('')
    a('%s' % ('**%s is ACCEPTED and frozen for downstream use.** %s'
              % (stage, downstream) if accepted
              else '**%s is NOT accepted.** See the failures above.' % stage))
    a('')
    txt = NL.join(L) + NL
    S.write_atomic(os.path.join(S.RUN, '%s_REPORT.md' % stage), txt)
    print('wrote %s_REPORT.md  (%d lines)' % (stage, len(L)))
    return txt
