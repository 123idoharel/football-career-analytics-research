# -*- coding: utf-8 -*-
"""
f02 -- build the eight pre-selection datasets.

Four positions x two history settings.  Each dataset carries its identifier, target and
structural metadata plus exactly the candidate inputs `f01_spec` approves, and is written
alongside a per-dataset feature registry and a plain candidate-input list.

TEMPORAL VALIDITY.  Two approved definitions need a population reference (`A5`, `C2`).  Both are
computed over DEVELOPMENT rows of seasons at or before the row's own season and then applied as a
fixed map to every row, so no row is referenced against its own future and no test row
contributes to any reference.  This is the one place where the build touches test rows at all,
and it touches them only to WRITE a value, never to read one into a statistic.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import f01_spec as S
from f02_engineer import engineered, historical, registry_rows
import _mv as M
import _hist as H
import _hcand as C
import _cand as C1
import _cand2 as C2
import _cand3 as C3

MIN_REF_A5 = S.MIN_REF_A5


LINES = []


def say(t=''):
    print(t)
    LINES.append(t)


say('f02 -- building the eight pre-selection datasets')
say('=' * 100)
summary, refnotes = [], []

for setting in ('single', 'multi'):
    for pos in S.POS:
        path = os.path.join(M.ENR, 'data', 'market_value', '%s_%s.parquet' % (pos, setting))
        d = pd.read_parquet(path)
        dev = d['split'] == 'development'
        #  The current-season component is the APPROVED SINGLE-SEASON vector in both settings.
        #  `M.inputs(pos, 'multi')` is the slot-expanded list -- `_s1` through `_s5` -- and the
        #  deeper slots are the SOURCE of the historical constructions, not candidate inputs of
        #  their own.  `cutoff_frame` is what turns a multi-season row into a single-season one,
        #  and it is the same code the whole historical investigation screened against.
        raw_inputs = M.inputs(pos, 'single')

        if setting == 'single':
            frame = d
            hist = {}
        else:
            frame = H.cutoff_frame(d, pos)
            frame['split'] = d['split'].to_numpy()
            hist = historical(d, pos)
        base, notes = engineered(frame, pos, dev)

        out = {}
        for c in S.metadata_cols(setting):
            if c in d.columns:
                out[c] = d[c].to_numpy()
            elif '%s_s1' % c in d.columns:
                out[c] = d['%s_s1' % c].to_numpy()
        for c in raw_inputs:
            if c in frame.columns:
                ok = M.valid(frame, c).to_numpy()
                out[c] = frame[c].where(pd.Series(ok, index=frame.index)).to_numpy()
        for sid in S.single_ids(pos):
            out[sid] = base[sid]
        for c in S.hist_ids(pos) if setting == 'multi' else []:
            out[c] = hist[c]

        F = pd.DataFrame(out, index=d.index)
        name = 'mv_%s_%s' % (pos, setting)
        F.to_parquet(os.path.join(S.DATA, '%s.parquet' % name), index=False)

        reg = pd.DataFrame(registry_rows(pos, setting, raw_inputs, S.single_ids(pos),
                                         S.hist_ids(pos) if setting == 'multi' else []))
        reg.insert(0, 'setting', setting)
        reg.insert(0, 'position', pos)
        reg.insert(0, 'family', S.FAMILY)
        reg.to_csv(os.path.join(S.REG, 'REG_%s.csv' % name), index=False, encoding='utf-8')
        cand = reg[reg.is_candidate_input].column.tolist()
        io.open(os.path.join(S.INP, 'IN_%s.txt' % name), 'w', encoding='utf-8').write(
            '\n'.join(cand) + '\n')

        c = S.counts(pos)
        summary.append(dict(
            setting=setting, family=S.FAMILY, pos=pos, rows=len(F), columns=F.shape[1],
            rows_development=int(dev.sum()), rows_test=int((~dev).sum()),
            metadata=len([x for x in S.metadata_cols(setting) if x in F.columns]),
            candidates=len(cand), raw=c['raw'], engineered=c['engineered'],
            hist_A=c['hist_A'] if setting == 'multi' else 0,
            hist_B=c['hist_B'] if setting == 'multi' else 0,
            hist_C=c['hist_C'] if setting == 'multi' else 0,
            hist_E=c['hist_E'] if setting == 'multi' else 0,
            historical=c['historical'] if setting == 'multi' else 0))
        for k, v in notes.items():
            refnotes.append(dict(setting=setting, pos=pos, definition=k, **v))
        say('  %-6s %-4s  rows %7s (dev %7s / test %6s)  columns %4d  candidates %4d'
            % (setting, pos, '{:,}'.format(len(F)), '{:,}'.format(int(dev.sum())),
               '{:,}'.format(int((~dev).sum())), F.shape[1], len(cand)))
        if setting == 'multi':
            M.unload(pos, 'multi')
        del d, F

SUM = pd.DataFrame(summary)
SUM.to_csv(os.path.join(S.DATA, 'BUILD_SUMMARY.csv'), index=False, encoding='utf-8')
pd.DataFrame(refnotes).to_csv(os.path.join(S.EVID, 'f02_reference_groups.csv'), index=False,
                              encoding='utf-8')

say('')
say('BUILD SUMMARY')
say(SUM.to_string(index=False))
say('')
say('population reference group sizes (A5 needs >= %d; C2 has no approved floor)' % MIN_REF_A5)
say(pd.DataFrame(refnotes).to_string(index=False))
say('')
say('f02 complete')
io.open(os.path.join(S.DATA, 'BUILD_LOG.txt'), 'w', encoding='utf-8').write('\n'.join(LINES))
