# -*- coding: utf-8 -*-
"""STAGE 1 - the single reconciliation table: every construction check that carries a published
reference figure, with its observed value and the difference. Writes validation/v02_reconciliation.csv
"""
import os, sys, json, glob
import pandas as pd
STG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for f in sorted(glob.glob(os.path.join(STG, 'logs', '*.json'))):
    j = json.load(open(f, encoding='utf-8'))
    for c in j.get('checks', []):
        if c.get('expected') is None: continue
        try:
            o, e = int(c['observed']), int(c['expected'])
        except (TypeError, ValueError):
            continue
        rows.append({'script': j['script'], 'check': c['check'], 'observed': o, 'published': e,
                     'difference': o - e,
                     'pct': round(100.0 * (o - e) / e, 3) if e else None,
                     'status': c['status']})
D = pd.DataFrame(rows)
D.to_csv(os.path.join(STG, 'validation', 'v02_reconciliation.csv'), index=False,
         encoding='utf-8-sig')
print('checks with a published reference: %d   MATCH %d   DIFF %d'
      % (len(D), (D.status == 'MATCH').sum(), (D.status == 'DIFF').sum()))
print()
print(D[D.status == 'DIFF'][['script', 'check', 'observed', 'published', 'difference', 'pct']]
      .to_string(index=False))
