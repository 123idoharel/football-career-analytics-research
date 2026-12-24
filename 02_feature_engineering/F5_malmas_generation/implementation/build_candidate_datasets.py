# -*- coding: utf-8 -*-
"""Materialise the INTENDED candidate datasets for feature selection.

Approved 2026-12-22. The candidate vector is:

    Configuration B originals  (latest season + static columns)
  + the materialised MALMAS-generated features

The raw S2-S5 slot columns are NOT candidates. They were source material for
feature generation and were never part of MALMAS's own evaluation baseline --
`runner.configuration_b_columns` restricts that baseline to "static columns plus
slot 1 only", so this preparation agrees with what MALMAS actually measured.

Reads `outputs/malmas/` and the cell parquets. Writes ONLY under
`outputs/selection/llm_select/`. No original MALMAS artefact is modified.
Targets are written to a SEPARATE file and never sit beside the candidates.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from malmas_adapter.cells import Cell                        # noqa: E402
from malmas_adapter.runner import configuration_b_columns     # noqa: E402
from export_for_selection import OBJ_CODE, SET_CODE, OUT      # noqa: E402
import selection_scope as SCOPE                              # noqa: E402

DEST = OUT / 'selection' / 'llm_select' / 'data'
IDENT = ('obs_id', 'pid', 'season', 'depth')


def _affine_resid(frame, a, b):
    """Residual SD of a ~ alpha*b + beta, relative to a's SD, on the overlap.

    0 means `a` is an exact rescaling of `b` and therefore carries no
    information `b` does not already carry. Anything above 0 means `a` has
    residual variance of its own and is NOT a duplicate, however high the
    correlation.
    """
    x = pd.to_numeric(frame[b], errors='coerce').astype('float64')
    y = pd.to_numeric(frame[a], errors='coerce').astype('float64')
    m = x.notna() & y.notna()
    if m.sum() < 10:
        return 1.0
    xv, yv = x[m].values, y[m].values
    sy = float(np.std(yv))
    if sy == 0:
        return 0.0
    A = np.vstack([xv, np.ones_like(xv)]).T
    coef, *_ = np.linalg.lstsq(A, yv, rcond=None)
    return float(np.std(yv - A @ coef) / sy)


AFFINE_TOL = 1e-6


def dedupe(frame, group):
    """Remove ONLY genuine duplicates: features that are an exact rescaling of
    another candidate.

    Two stages. Components at |r| > 0.999 narrow the search; within a component
    the features are partitioned into AFFINE-EQUIVALENCE CLASSES, and one
    representative is kept per class. Features that merely correlate highly but
    carry independent residual variance stay in the pool -- a within-tier
    z-score, a volume-gated percentage and a 'completed passes' count are
    different professional quantities from the raw metric and are retained.

    Keeper preference within a class: an original over a generated feature,
    then the lowest missingness, then the name.
    """
    num = [c for c in frame.columns if pd.api.types.is_numeric_dtype(frame[c])]
    if len(num) < 2:
        return set(), []
    C = frame[num].corr().abs().fillna(0.0).values
    pos = {c: i for i, c in enumerate(num)}
    adj = {c: set() for c in num}
    for a, b in itertools.combinations(num, 2):
        if C[pos[a], pos[b]] > 0.999:
            adj[a].add(b); adj[b].add(a)

    miss = frame.isna().mean()

    def rank(c):
        return (0 if group[c] == 'orig' else 1, float(miss[c]), c)

    drop, seen, rows = set(), set(), []
    for c in num:
        if c in seen or not adj[c]:
            continue
        comp, stack = set(), [c]
        while stack:
            z = stack.pop()
            if z in comp:
                continue
            comp.add(z); stack.extend(adj[z] - comp)
        seen |= comp

        # partition the component into affine-equivalence classes
        classes = []            # list of lists; first element is the pivot
        for z in sorted(comp, key=rank):
            for cl in classes:
                if _affine_resid(frame, z, cl[0]) < AFFINE_TOL:
                    cl.append(z); break
            else:
                classes.append([z])

        for cl in classes:
            if len(cl) == 1:
                continue
            keeper = min(cl, key=rank)
            kinds = {group[z] for z in cl}
            kind = ('orig-orig' if kinds == {'orig'} else
                    'gen-gen' if kinds == {'gen'} else 'orig-gen')
            for z in sorted(set(cl) - {keeper}):
                base = frame[keeper].astype('float64').values
                v = frame[z].astype('float64').values
                rows.append({
                    'removed': z, 'kept': keeper, 'kind': kind,
                    'class_size': len(cl), 'component_size': len(comp),
                    'reason': 'bit-identical' if np.allclose(
                        v, base, rtol=0, atol=1e-12, equal_nan=True)
                    else 'exact rescaling of the kept feature',
                    'affine_resid_rel': _affine_resid(frame, z, keeper),
                    'r': float(C[pos[z], pos[keeper]]),
                    'missing_removed': float(frame[z].isna().mean()),
                    'missing_kept': float(frame[keeper].isna().mean())})
                drop.add(z)
    return drop, rows


def assert_no_outcome_columns(key: str, cell, columns) -> None:
    """No candidate may BE a target or a prohibited outcome-period column.

    Originals cannot be, by construction -- they come from
    `predictive_inputs`. The generated features are agent-authored and arrive
    from the MALMAS matrix, so they are checked by name here. This matters most
    for destination_performance, whose schema carries the whole destination
    outcome block (`minutes_d`, `dst_*`, `y_*`) that stage-1 objectives do not.
    """
    banned = set(cell.targets) | set(cell.spec.get('prohibited') or [])
    hit = sorted(banned & set(columns))
    assert not hit, (
        '%s: %d candidate column(s) are targets or prohibited outcome '
        'columns: %s' % (key, len(hit), hit[:10]))


def build(key: str, scope: str = 'completed') -> dict:
    cell = Cell.load_spec(key)
    o, p, st = key.split('/')
    orig = configuration_b_columns(list(cell.predictive_inputs), st)
    src = OUT / 'malmas' / OBJ_CODE[o] / (p + '_' + SET_CODE[st])
    mx = pd.read_parquet(src / 'features.parquet')
    gen = [c for c in mx.columns if c not in IDENT]

    ident = [c for c in IDENT if c in mx.columns]
    jk = ident[0]
    dev = cell.development(list(dict.fromkeys(
        orig + list(cell.targets) + ident)))
    assert len(dev) == len(mx), (key, len(dev), len(mx))
    # the exported matrix was built on these same development rows; prove it
    assert dev[jk].reset_index(drop=True).equals(
        mx[jk].reset_index(drop=True)), key
    frame = pd.concat([dev[orig].reset_index(drop=True),
                       mx[gen].reset_index(drop=True)], axis=1)
    group = {**{c: 'orig' for c in orig}, **{c: 'gen' for c in gen}}
    assert_no_outcome_columns(key, cell, frame.columns)
    drop, dup_rows = dedupe(frame, group)
    keep = [c for c in frame.columns if c not in drop]

    dest = DEST / OBJ_CODE[o] / (p + '_' + SET_CODE[st])
    SCOPE.assert_writable(scope, dest)
    dest.mkdir(parents=True, exist_ok=True)
    pd.concat([mx[ident].reset_index(drop=True), frame[keep]], axis=1) \
        .to_parquet(dest / 'candidates.parquet')
    pd.concat([mx[ident].reset_index(drop=True),
               dev[list(cell.targets)].reset_index(drop=True)], axis=1) \
        .to_parquet(dest / 'targets.parquet')
    pd.DataFrame([{'feature': c, 'group': group[c],
                   'missing': float(frame[c].isna().mean()),
                   'dtype': str(frame[c].dtype)} for c in keep]) \
        .to_csv(dest / 'candidates.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(dup_rows).to_csv(dest / 'duplicates_removed.csv',
                                  index=False, encoding='utf-8-sig')

    kinds = pd.DataFrame(dup_rows)['kind'].value_counts().to_dict() \
        if dup_rows else {}
    miss = frame[keep].isna().mean()
    return {'unit': key, 'rows': len(mx), 'targets': len(cell.targets),
            'orig': len(orig), 'gen': len(gen), 'combined': len(frame.columns),
            'd_oo': kinds.get('orig-orig', 0), 'd_gg': kinds.get('gen-gen', 0),
            'd_og': kinds.get('orig-gen', 0), 'removed': len(drop),
            'candidates': len(keep),
            'miss_gt5': int((miss > .05).sum()), 'miss_gt20': int((miss > .20).sum()),
            'miss_gt50': int((miss > .50).sum()), 'miss_gt80': int((miss > .80).sum()),
            'miss_mean': float(miss.mean()), 'miss_max': float(miss.max())}


def main() -> int:
    ap = argparse.ArgumentParser()
    SCOPE.add_scope_argument(ap)
    a = ap.parse_args()
    SCOPE.banner(a.scope)
    print()
    keys = SCOPE.cells(a.scope)
    if not keys:
        print('  nothing exported for this scope yet; nothing built.')
        return 0
    out = [build(k, a.scope) for k in keys]
    u = pd.DataFrame(out)
    u.to_csv(OUT / 'selection' / 'llm_select' /
             ('candidate_summary%s.csv' % SCOPE.suffix(a.scope)),
             index=False, encoding='utf-8-sig')
    print(u[['unit', 'orig', 'gen', 'combined', 'd_oo', 'd_gg', 'd_og',
             'removed', 'candidates']].to_string(index=False))
    s = u.sum(numeric_only=True)
    print()
    print('  %s original (Configuration B) + %s generated = %s, '
          '- %s duplicates = %s CANDIDATES'
          % (format(int(s['orig']), ','), format(int(s['gen']), ','),
             format(int(s['combined']), ','), format(int(s['removed']), ','),
             format(int(s['candidates']), ',')))
    print('  duplicate groups: orig-orig %d, gen-gen %d, orig-gen %d'
          % (s['d_oo'], s['d_gg'], s['d_og']))
    print('  candidates per unit: min %d, median %.0f, max %d'
          % (u['candidates'].min(), u['candidates'].median(),
             u['candidates'].max()))
    print()
    print('  missingness over the FINAL candidate pools:')
    print(u[['unit', 'candidates', 'miss_gt5', 'miss_gt20', 'miss_gt50',
             'miss_gt80', 'miss_max']].to_string(index=False,
             float_format=lambda x: '%.3f' % x))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
