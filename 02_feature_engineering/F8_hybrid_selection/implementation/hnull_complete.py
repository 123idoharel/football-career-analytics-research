# -*- coding: utf-8 -*-
"""The POST-REDUNDANCY ("complete") permutation null for the classification units.

The classical arm reported this column with one disclosed approximation: retention ties
inside permutations were resolved on full-row statistics, because recomputing common-row
statistics inside 50 x 16 x 4 runs was not affordable. Here the approved procedure is run
WHOLE under each permuted label vector - `clsfs.fit` itself, at the adopted configuration -
so the hybrid "complete" null carries NO approximation. Adopted rung only: the relaxation
ladder is reported for the relevance stage, where it costs nothing extra.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
import hrun  # registers the frozen selector paths
import clsfs

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
NPERM, SEED = 50, 20261224
INV = {v: k for k, v in clsfs.CLASS_ORDER.items()}

rows = []
t0 = time.time()
for key in hprep.units('classification'):
    frame, cands, unordered, tgts, _ = hprep.load_unit(key)
    obs = clsfs.fit(frame, cands, unordered=unordered, config=clsfs.APPROVED)
    nnum = len([c for c in cands if c not in unordered])
    y = frame['final_class'].map(clsfs.CLASS_ORDER).values.astype(float)
    pid = frame['pid'].to_numpy()
    rng = np.random.default_rng(SEED)
    nulls = []
    for _ in range(NPERM):
        f2 = frame.copy()
        f2['final_class'] = pd.Series(clsfs.restricted_permutation(y, pid, rng)).map(INV).values
        s = clsfs.fit(f2, cands, unordered=unordered, config=clsfs.APPROVED)
        nulls.append(len(s.variables) / len(cands))
    o = len(obs.variables) / len(cands)
    n = float(np.mean(nulls))
    rows.append(dict(unit=key, candidates=len(cands), n_numeric=nnum,
                     observed_complete=round(o, 4), null_complete=round(n, 4),
                     null_sd=round(float(np.std(nulls)), 4),
                     gap=round(o - n, 4),
                     ratio_obs_over_null=round(o / n, 3) if n > 0 else np.nan))
    print('  %-30s observed %.3f  null %.3f (sd %.3f)  ratio %s  [%.0fs]'
          % (key, o, n, np.std(nulls), rows[-1]['ratio_obs_over_null'], time.time() - t0))

N = pd.DataFrame(rows)
N.to_csv(os.path.join(OUT, 'VALIDATION_cls_permutation_null_complete.csv'), index=False,
         encoding='utf-8-sig')
print()
print('pooled: observed %.3f  null %.3f  ratio %.2f   (%.1f min)'
      % (N['observed_complete'].mean(), N['null_complete'].mean(),
         N['observed_complete'].mean() / N['null_complete'].mean(),
         (time.time() - t0) / 60))
