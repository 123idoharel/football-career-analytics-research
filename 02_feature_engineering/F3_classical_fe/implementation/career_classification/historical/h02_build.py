# -*- coding: utf-8 -*-
"""
h02_build -- generate the multi-season candidate datasets.

Each output is ONE table per (version, position) holding

    identifiers and metadata   (prefix-free, listed in META)   -- kept OUT of the candidate block
    the CURRENT-SEASON base    evaluated at the cutoff slot `_s1`
    the HISTORICAL additions   from h01_spec

and a companion registry naming every column's role, so no downstream reader has to guess which
columns are model inputs.

The current-season base is the approved single-season representation evaluated at this window's own
cutoff. Its raw membership comes from the authoritative field specification
(`specification/FIELDS_<POS>_single.csv`, `kind == 'input'`), never from whatever happens to be in
the panel -- the panel carries a superset. Injury and availability columns are excluded from the
candidate block, matching the single-season candidate definition.

Nothing here imputes, normalises or otherwise preprocesses. A value is absent only where it is
genuinely absent in the approved source or where the construction is mathematically undefined.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import h01_spec as S

# metadata: identifiers, target, split, window bookkeeping. NEVER candidate inputs.
META = ['pid', 'player_name', 'obs_id', 'setting', 'version', 'pos', 'pos_career',
        'final_class', 'split', 'depth', 'n_qual_seasons', 'window_first', 'window_last',
        'window_len', 'route', 'wy', 'cutoff_season']
# slot bookkeeping also kept as metadata
META += ['slot_rs%d' % i for i in range(1, 6)] + ['rs_s%d' % i for i in range(1, 6)]

# Current-season context is taken from the authoritative field specification rather than a hand
# list: every `kind == 'input'` column outside the professional-performance and injury categories.
# `club_tier` is added because the approved base includes current-season Club Tier; it postdates
# the field specification, which is why it is named explicitly here.
EXTRA_CONTEXT = ['club_tier']

# ---------------------------------------------------------------------------- categorical roles
# Reconciled against the approved shared input specification. Every one of these carries
# `kind == 'input'` in `FIELDS_<POS>_single.csv`; the decision below is about which of them act as
# DIRECT CANDIDATE INPUTS, and it narrows that set without altering the approved specification.
#
#   birth_country     EXCLUDED outright -- not carried in the candidate datasets at all.
#   passport_country  SUPPORTING structured raw information: carried, not a candidate input.
#   pos_list          SUPPORTING, same reasoning -- it is the multi-position evidence behind
#                     `pos_primary`, not an input in its own right.
#   foot              CANDIDATE for every position.
#   pos_primary       CANDIDATE for outfield positions only; SUPPORTING for GK, where a single
#                     goalkeeping role makes it degenerate.
#
# No categorical encoding is applied anywhere. These columns are stored exactly as they arrive.
CAT_EXCLUDE = ['birth_country']
CAT_SUPPORTING = ['passport_country', 'pos_list']
CAT_CANDIDATE_ALL = ['foot']
CAT_CANDIDATE_OUTFIELD = ['pos_primary']


def categorical_role(name, pos):
    """'candidate', 'supporting' or 'excluded' for an approved categorical field."""
    if name in CAT_EXCLUDE:
        return 'excluded'
    if name in CAT_SUPPORTING:
        return 'supporting'
    if name in CAT_CANDIDATE_ALL:
        return 'candidate'
    if name in CAT_CANDIDATE_OUTFIELD:
        return 'candidate' if pos in S.OUTFIELD else 'supporting'
    return 'candidate'


def _ratio(num, den):
    """x / 0 is UNDEFINED, never 0 -- the single-season rule, carried over unchanged."""
    out = np.full(len(num), np.nan)
    ok = np.isfinite(num) & np.isfinite(den) & (np.abs(den) > 1e-12)
    out[ok] = num[ok] / den[ok]
    return out


# the 15 approved single-season engineered definitions, evaluated at the cutoff
ENG_ALL = ['F041', 'F042']
ENG_GK = ['F024']
ENG_OUT = ['F001', 'F009', 'F005', 'F086', 'F087', 'F027', 'F029', 'F034', 'F046']
ENG_FWD = ['F006', 'Q_XG', 'Q_SH']


def engineered(cut, pos):
    """`cut` maps an approved raw field name to its cutoff-season values."""
    def g(n):
        return cut.get(n, np.full(len(next(iter(cut.values()))), np.nan))
    E = {}
    E['F041'] = g('mv_end_eur') - g('mv_start_eur')
    E['F042'] = _ratio(g('mv_end_eur'), g('mv_start_eur'))
    if pos == 'GK':
        E['F024'] = _ratio(g('Forward passes per 90'), g('Passes per 90'))
    else:
        E['F001'] = g('xG per 90') + g('xA per 90')
        E['F009'] = g('Goals per 90') + g('Assists per 90')
        E['F005'] = _ratio(g('Offensive duels per 90'), g('Duels per 90'))
        E['F086'] = _ratio(g('Smart passes per 90'), g('Passes per 90'))
        E['F087'] = _ratio(g('Through passes per 90'), g('Passes per 90'))
        E['F027'] = g('Shots per 90') * g('Shots on target, %') / 100.0
        E['F029'] = g('Through passes per 90') * g('Accurate through passes, %') / 100.0
        E['F034'] = g('Smart passes per 90') * g('Accurate smart passes, %') / 100.0
        E['F046'] = _ratio(g('xG per 90'), g('Shots per 90'))
        if pos == 'FWD':
            E['F006'] = g('Offensive duels per 90') * g('Offensive duels won, %') / 100.0
            E['Q_XG'] = g('xG per 90') ** 2
            E['Q_SH'] = g('Shots per 90') ** 2
    return E


ENG_FORMULA = {
    'F041': 'mv_end_eur - mv_start_eur', 'F042': 'mv_end_eur / mv_start_eur',
    'F024': 'Forward passes per 90 / Passes per 90', 'F001': 'xG per 90 + xA per 90',
    'F009': 'Goals per 90 + Assists per 90', 'F005': 'Offensive duels per 90 / Duels per 90',
    'F086': 'Smart passes per 90 / Passes per 90',
    'F087': 'Through passes per 90 / Passes per 90',
    'F027': 'Shots per 90 x Shots on target, % / 100',
    'F029': 'Through passes per 90 x Accurate through passes, % / 100',
    'F034': 'Smart passes per 90 x Accurate smart passes, % / 100',
    'F046': 'xG per 90 / Shots per 90',
    'F006': 'Offensive duels per 90 x Offensive duels won, % / 100',
    'Q_XG': '(xG per 90) ^ 2', 'Q_SH': '(Shots per 90) ^ 2',
}


def approved_inputs(pos):
    """The approved single-season candidate inputs for this position, from the authoritative field
    specification: `kind == 'input'`, excluding injuries and availability. Returns
    (performance metrics, context fields)."""
    f = pd.read_csv(os.path.join(S.SPECDIR, 'FIELDS_%s_single.csv' % pos))
    inp = f[(f.kind == 'input') & (~f.category.str.startswith('7'))]
    perf = inp[inp.category.str.startswith('1')].research_column.tolist()
    ctx = inp[~inp.category.str.startswith('1')].research_column.tolist()
    return perf, ctx + EXTRA_CONTEXT


def resolve(d, name):
    """A context field lives either at `<name>_s1` (season-varying) or `<name>` (time-invariant)."""
    for c in ('%s_s1' % name, name):
        if c in d.columns:
            return c
    return None


def load(version, pos, setting):
    return pd.read_parquet(os.path.join(S.ENR, version, '%s_%s.parquet' % (pos, setting)))


def build_one(version, pos, setting='multi'):
    """`setting` is 'multi' or 'single'. The current-season base is identical in both; only the
    multi-season setting receives the historical additions."""
    multi = setting == 'multi'
    d = load(version, pos, setting)
    n = len(d)
    out = pd.DataFrame(index=range(n))
    reg = []

    # ---- metadata
    for c in META:
        if c in d.columns:
            out[c] = d[c].values
            reg.append(dict(column=c, role='metadata', block='', group='', formula='',
                            source=c, interpretation='', higher_is_better='', metric=''))
    out['version'] = version
    out['pos'] = pos
    out['setting'] = setting
    for c in ('version', 'pos', 'setting'):
        if c not in set(r['column'] for r in reg):
            reg.append(dict(column=c, role='metadata', block='', group='', formula='',
                            source=c, interpretation='', higher_is_better='', metric=''))

    # ---- current-season base: approved raw performance metrics at the cutoff
    perf, ctx = approved_inputs(pos)
    cutvals = {}
    missing = []
    for m in perf:
        col = ('%s_s1' % m) if multi else m
        if col not in d.columns:
            missing.append(m)
            continue
        v = S.cutoff(d, m) if multi else pd.to_numeric(d[m], errors='coerce').astype(float).values
        cutvals[m] = v
        out[m] = v
        reg.append(dict(column=m, role='candidate', block='current', group='raw performance',
                        formula='%s at the cutoff season' % m, source=col,
                        interpretation='Approved single-season professional metric.',
                        higher_is_better='', metric=m))
    # ---- current-season context (numeric kept numeric; categoricals kept AS THEY ARE --
    #      encoding them would be preprocessing, which is out of scope here)
    for name in ctx:
        src = resolve(d, name) if multi else (name if name in d.columns else None)
        if src is None:
            missing.append(name)
            continue
        col = d[src]
        if pd.api.types.is_numeric_dtype(col) or pd.api.types.is_bool_dtype(col):
            v = pd.to_numeric(col, errors='coerce').astype(float).values
            cutvals[name] = v
            out[name] = v
            kind, role = 'context (numeric)', 'candidate'
        else:
            role = categorical_role(name, pos)
            if role == 'excluded':
                continue
            out[name] = col.astype('object').values
            kind = 'context (categorical, unencoded)'
        reg.append(dict(column=name, role=role, block='current', group=kind,
                        formula='%s at the cutoff season' % name, source=src,
                        interpretation='Approved single-season contextual input.'
                                       if role == 'candidate' else
                                       'Approved structured raw information, carried for '
                                       'reference; not a direct candidate input.',
                        higher_is_better='', metric=name))
    # ---- current-season engineered (the 15 approved definitions, unchanged)
    for k, v in engineered(cutvals, pos).items():
        out[k] = v
        reg.append(dict(column=k, role='candidate', block='current', group='engineered',
                        formula=ENG_FORMULA[k], source='cutoff-season raw fields',
                        interpretation='Approved single-season engineered feature, evaluated at '
                                       'this window\'s own cutoff.',
                        higher_is_better='', metric=''))

    # ---- historical additions (multi-season only)
    F, REG = S.build_features(d, pos) if multi else ({}, [])
    for k, v in F.items():
        out[k] = v
    for r in REG:
        reg.append(dict(column=r['feature'], role='candidate', block='historical ' + r['block'],
                        group=r['group'], formula=r['formula'], source=r['source'],
                        interpretation=r['interpretation'],
                        higher_is_better=r['higher_is_better'], metric=r['metric']))

    R = pd.DataFrame(reg)
    return out, R, missing


def main():
    os.makedirs(S.OUT, exist_ok=True)
    os.makedirs(os.path.join(S.OUT, 'registry'), exist_ok=True)
    os.makedirs(os.path.join(S.OUT, 'inputs'), exist_ok=True)
    rows = []
    allmissing = {}
    for setting in ('single', 'multi'):
      for version in S.VERSIONS:
        for pos in S.POSITIONS:
            out, R, missing = build_one(version, pos, setting)
            out.to_parquet(S.ds_path(version, pos, setting), index=False)
            R.to_csv(S.reg_path(version, pos, setting), index=False, encoding='utf-8-sig')
            # the plain input list, one column name per line, for the selection stage
            with open(S.inp_path(version, pos, setting), 'w', encoding='utf-8') as fh:
                fh.write('\n'.join(R.loc[R.role == 'candidate', 'column'].tolist()) + '\n')
            cand = R[R.role == 'candidate']
            rows.append(dict(
                setting=setting, version=version, pos=pos, rows=len(out), columns=out.shape[1],
                metadata=int((R.role == 'metadata').sum()),
                supporting=int((R.role == 'supporting').sum()),
                candidates=len(cand),
                current=int((cand.block == 'current').sum()),
                hist_A=int((cand.block == 'historical A').sum()),
                hist_B=int((cand.block == 'historical B').sum()),
                hist_C=int((cand.block == 'historical C').sum()),
                hist_D=int((cand.block == 'historical D').sum()),
                hist_E=int((cand.block == 'historical E').sum()),
                historical=int(cand.block.str.startswith('historical').sum())))
            if missing:
                allmissing['%s/%s/%s' % (setting, version, pos)] = missing
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(S.OUT, 'BUILD_SUMMARY.csv'), index=False, encoding='utf-8-sig')
    print(T.to_string(index=False))
    if allmissing:
        print('\nAPPROVED FIELDS ABSENT FROM THE PANEL (reported, never fabricated):')
        for k, v in allmissing.items():
            print('  %-28s %s' % (k, v))
    else:
        print('\nevery approved field was present in the panel')
    return T


if __name__ == '__main__':
    main()
