# -*- coding: utf-8 -*-
"""
f02_engineer -- the column builders, as importable functions.

Separated from the build driver so that `f03_validate` can re-derive every column with
EXACTLY the code that produced it, without executing a build as a side effect of an
import.  A verifier that restates a formula tests its own restatement; this one does not.
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import f01_spec as S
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


def engineered(frame, pos, dev):
    """The approved single-season engineered features, on a single-season-shaped frame."""
    cols, notes = {}, {}
    for s in S.SINGLE:
        if pos not in s['scope']:
            continue
        sid = s['id']
        if sid == 'A5':
            ref, cnt = S.trailing_median(frame, 'mv_anchor_comp', dev, MIN_REF_A5)
            cols[sid] = (S._log(S._num(frame, 'mv_season_end_eur')) - ref).to_numpy(float)
            notes['A5'] = dict(min_group=float(np.nanmin(cnt)) if cnt.notna().any() else np.nan,
                               median_group=float(np.nanmedian(cnt)) if cnt.notna().any()
                               else np.nan)
        elif sid == 'C2':
            ref, cnt = S.trailing_median(frame, 'club_tier', dev, 1)
            cols[sid] = (S._log(S._num(frame, 'mv_season_end_eur')) - ref).to_numpy(float)
            notes['C2'] = dict(min_group=float(np.nanmin(cnt)) if cnt.notna().any() else np.nan,
                               median_group=float(np.nanmedian(cnt)) if cnt.notna().any()
                               else np.nan)
        else:
            mod = {'_cand': C1, '_cand2': C2, '_cand3': C3}[s['src']]
            cand = [c for c in mod.CANDIDATES if c['id'] == sid][0]
            cols[sid] = np.asarray(mod.build(frame, pos, cand), dtype=float)
    return cols, notes


def _vals(entry):
    """The block builders return (values, label); the aggregate builder returns bare values."""
    if isinstance(entry, tuple):
        entry = entry[0]
    return np.asarray(entry, dtype=float)


def historical(d, pos):
    """The approved historical additions for one multi-season frame."""
    cols = {}
    eco = C.economic(d, pos)
    for hid in S.BLOCK_A:
        cols[hid] = _vals(eco[S.A_KEY[hid]])
    for cid, metric, operator in S.hist_professional(pos):
        if cid.startswith('HG_'):
            agg = [a for a in S.COMBINED if cid.startswith(a['id'])][0]
            V = sum(H.chrono(d, c) for c in agg['components'])
            cols[cid] = np.asarray(H.vs_peak(V, True), dtype=float)
        else:
            V = H.chrono(d, metric)
            cols[cid] = np.asarray(C.op(operator, V, metric not in C.LOWER_IS_BETTER), dtype=float)
    comp = C.competitive(d, pos)
    for hid in S.BLOCK_C:
        cols[hid] = _vals(comp[S.C_KEY[hid]])
    expo = C.exposure(d, pos)
    for hid in S.BLOCK_E:
        cols[hid] = _vals(expo[S.E_KEY[hid]])
    return cols


def registry_rows(pos, setting, raw_inputs, eng_ids, hist_cols):
    """One row per column of the dataset: what it is, where it came from, whether it is a candidate."""
    rows = []
    for c in S.metadata_cols(setting):
        rows.append(dict(column=c, role='metadata', block='identifier/target/structure',
                         group='', metric='', operator='', formula='', source=c,
                         is_candidate_input=False, higher_is_better=''))
    for c in raw_inputs:
        rows.append(dict(column=c, role='candidate', block='raw input',
                         group=M.category_of(c), metric=c if M.category_of(c) == 'professional'
                         else '', operator='', formula='approved raw input, as delivered',
                         source=c if setting == 'single' else '%s_s1' % c,
                         is_candidate_input=True, higher_is_better=''))
    for sid in eng_ids:
        s = S.SINGLE_BY_ID[sid]
        rows.append(dict(column=sid, role='candidate', block='single-season engineered',
                         group=s['block'], metric='', operator='', formula=s['formula'],
                         source='approved single-season definition %s' % sid,
                         is_candidate_input=True, higher_is_better=''))
    if setting == 'multi':
        prof = {c: (m, o) for c, m, o in S.hist_professional(pos)}
        for c in hist_cols:
            if c in prof:
                m, o = prof[c]
                if c.startswith('HG_'):
                    agg = [a for a in S.COMBINED if c.startswith(a['id'])][0]
                    rows.append(dict(
                        column=c, role='candidate', block='B professional development',
                        group='combined peak', metric=' + '.join(agg['components']),
                        operator='vs_peak',
                        formula='sum the components WITHIN each season, then %s'
                                % S.OPERATOR_DEF['vs_peak'][0],
                        source='historical window of %s' % ' + '.join(agg['components']),
                        is_candidate_input=True, higher_is_better=True))
                else:
                    rows.append(dict(
                        column=c, role='candidate', block='B professional development',
                        group='shared outfield core' if pos != 'GK' else 'goalkeeper',
                        metric=m, operator=o, formula=S.OPERATOR_DEF[o][0],
                        source='historical window of `%s`' % m, is_candidate_input=True,
                        higher_is_better=m not in C.LOWER_IS_BETTER))
            else:
                blk = ('A economic development' if c.startswith('HA')
                       else 'C league-level development' if c.startswith('HC')
                       else 'E playing-time development')
                import _hentries as HEN
                src = (HEN.A.get(c) if c.startswith('HA')
                       else HEN.C.get(c[-1]) if c.startswith('HC') else HEN.E.get(c))
                rows.append(dict(column=c, role='candidate', block=blk, group='',
                                 metric='', operator='',
                                 formula=src[1] if src else '', source=src[0] if src else '',
                                 is_candidate_input=True, higher_is_better=''))
    return rows


