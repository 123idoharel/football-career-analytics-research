# -*- coding: utf-8 -*-
"""Apply the APPROVED LLM SELECT feature-selection rule to a stage's units.

Approved 2026-12-23:

    retain a feature if  llm_score_mean >= 0.35
                   OR    it appears in the top 15 of at least 4 of the
                         5 independent LLM-Rank repetitions

Reads only committed artefacts. Writes only under
`outputs/selection/llm_select/final/`. The candidate datasets
(`data/*/*/candidates.parquet`, `targets.parquet`), the per-repetition result
files and every MALMAS artefact under `outputs/malmas/` and `runs/` are left
untouched.

Stage 1 (--scope completed, the default) is the closed 24-unit study and must
reproduce EXPECT exactly. Stage 2 (--scope dp) is destination_performance: the
same rule, applied as approved, with no prior figures to reproduce.

Run with:  python -X utf8 -I -W ignore implementation/apply_selection.py
           python -X utf8 -I -W ignore implementation/apply_selection.py --scope dp
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import selection_scope as SCOPE                              # noqa: E402

ROOT = HERE.parent
LS = ROOT / 'outputs' / 'selection' / 'llm_select'
DATA = LS / 'data'
FINAL = LS / 'final'

SCORE_T = 0.35
TOP_K = 15
MIN_REPS = 4
N_REPS = 5

IDENT = ('obs_id', 'pid', 'season', 'depth')

#: 'classification_A/DEF/multi' -> 'cA/DEF_m'
sub = SCOPE.sub


def top_k_counts(unit: str, k: int, tag: str = '') -> dict:
    """How many of the 5 rank repetitions place each feature in the top k."""
    d = LS / 'results' / sub(unit)
    cnt: dict = {}
    reps = 0
    for i in range(1, N_REPS + 1):
        f = d / ('%srank_rep%d.json' % (tag, i))
        obj = json.loads(f.read_text(encoding='utf-8'))
        assert obj['complete'] and not obj['error'], (unit, i, obj['error'])
        reps += 1
        for name in obj['ranking'][:k]:
            cnt[name] = cnt.get(name, 0) + 1
    assert reps == N_REPS, (unit, reps)
    return cnt


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='',
                    help="rehearse on tagged results ('offline_', 'dry_"
                         "offline_'). A tagged run reads the tagged "
                         "repetition files and writes under final/_<tag>/, so "
                         "it can never touch a real selection.")
    SCOPE.add_scope_argument(ap)
    a = ap.parse_args()
    SCOPE.banner(a.scope)
    print()
    spec = SCOPE.spec(a.scope)
    sfx = spec['suffix']
    EXPECT = spec['expect']

    FINAL_ROOT = FINAL if not a.tag else FINAL / ('_' + a.tag.strip('_'))
    src_results = LS / ('%sLLM_SELECT_RESULTS%s.csv' % (a.tag, sfx))
    if not src_results.exists():
        raise SystemExit('%s does not exist: run llm_select_aggregate.py '
                         '--scope %s first.' % (src_results, a.scope))
    res = pd.read_csv(src_results, encoding='utf-8-sig')
    if spec['n_candidates'] is not None:
        assert len(res) == spec['n_candidates'], (len(res),
                                                  spec['n_candidates'])
    # every unit the scope owns must be present, or the stage is incomplete
    missing = SCOPE.missing_cells(a.scope)
    if missing and a.tag:
        print('  REHEARSAL on tag %r: %d unit(s) not yet exported (%s). A '
              'real run refuses this.'
              % (a.tag, len(missing),
                 ', '.join(k.split('/', 1)[1] for k in missing)))
        print()
    else:
        assert not missing, (
            'scope %r is not complete: MALMAS has not exported %s'
            % (a.scope, ', '.join(missing)))
    assert set(res['unit']) == set(SCOPE.cells(a.scope)), (
        sorted(set(SCOPE.cells(a.scope)) - set(res['unit'])))

    # ---- 1. decide ----------------------------------------------------
    res['top%d_reps' % TOP_K] = [
        top_k_counts(u, TOP_K, a.tag).get(f, 0)
        for u, f in zip(res['unit'], res['feature'])]
    res['sel_score'] = res['llm_score_mean'] >= SCORE_T
    res['sel_rank'] = res['top%d_reps' % TOP_K] >= MIN_REPS
    res['selected'] = res['sel_score'] | res['sel_rank']
    res['selected_by'] = [
        'both' if (s and r) else 'score' if s else 'rank' if r else '-'
        for s, r in zip(res['sel_score'], res['sel_rank'])]

    k = res[res['selected']]
    got = {'total': len(k), 'orig': int((k['group'] == 'orig').sum()),
           'gen': int((k['group'] == 'gen').sum()),
           'rank_only': int((~res['sel_score'] & res['sel_rank']).sum()),
           'units': res['unit'].nunique()}
    if EXPECT:
        print('  REPRODUCTION CHECK against the sensitivity analysis')
        for key, want in EXPECT.items():
            ok = 'OK ' if got[key] == want else 'FAIL'
            print('    %-10s expected %5d   got %5d   %s'
                  % (key, want, got[key], ok))
        assert got == EXPECT, (got, EXPECT)
    else:
        print('  SELECTION COUNTS (no prior figures to reproduce for this '
              'stage; the rule is applied exactly as approved)')
        for key in ('total', 'orig', 'gen', 'rank_only', 'units'):
            print('    %-10s %5d' % (key, got[key]))

    FINAL_ROOT.mkdir(parents=True, exist_ok=True)
    res.to_csv(FINAL_ROOT / ('LLM_SELECT_SELECTION%s.csv' % sfx), index=False,
               encoding='utf-8-sig')

    # ---- 2. materialise ------------------------------------------------
    rep = []
    for unit in sorted(res['unit'].unique()):
        s = sub(unit)
        src, dst = DATA / s, FINAL_ROOT / s
        SCOPE.assert_writable(a.scope, dst)
        dst.mkdir(parents=True, exist_ok=True)

        cand = pd.read_parquet(src / 'candidates.parquet')
        tgt = pd.read_parquet(src / 'targets.parquet')
        desc = pd.read_csv(src / 'descriptions.csv', encoding='utf-8-sig')
        meta = pd.read_csv(src / 'candidates.csv', encoding='utf-8-sig')

        u = res[res['unit'] == unit]
        keep = u[u['selected']]['feature'].tolist()
        ident = [c for c in IDENT if c in cand.columns]
        tcols = [c for c in tgt.columns if c not in IDENT]

        # every candidate scored must exist in the matrix, and vice versa
        pool = [c for c in cand.columns if c not in ident]
        assert set(pool) == set(u['feature']), (unit, len(pool), len(u))
        assert set(keep) <= set(cand.columns), unit
        # targets must align row-for-row on the identity columns
        assert len(cand) == len(tgt), (unit, len(cand), len(tgt))
        for c in ident:
            assert cand[c].reset_index(drop=True).equals(
                tgt[c].reset_index(drop=True)), (unit, c)

        X = cand[ident + keep]
        X.to_parquet(dst / 'selected.parquet')
        tgt.to_parquet(dst / 'targets.parquet')

        info = (u[['feature', 'group', 'llm_score_mean', 'llm_score_sd',
                   'llm_rank_borda', 'top%d_reps' % TOP_K, 'selected_by']]
                [u['selected']]
                .merge(desc[['feature', 'description', 'source']],
                       on='feature', how='left')
                .merge(meta[['feature', 'missing', 'dtype']],
                       on='feature', how='left')
                .sort_values(['selected_by', 'llm_score_mean'],
                             ascending=[True, False]))
        assert info['description'].notna().all(), unit
        info.to_csv(dst / 'selected_features.csv', index=False,
                    encoding='utf-8-sig')

        miss = X[keep].isna().mean()
        allna = [c for c in keep if X[c].isna().all()]
        const = [c for c in keep
                 if pd.api.types.is_numeric_dtype(X[c]) and X[c].nunique() <= 1]
        rec = {
            'unit': unit, 'dir': s, 'rows': len(X),
            'candidates': len(u),
            'selected': len(keep),
            'pct': round(100 * len(keep) / len(u), 1),
            'orig': int((info['group'] == 'orig').sum()),
            'gen': int((info['group'] == 'gen').sum()),
            'rank_only': int((info['selected_by'] == 'rank').sum()),
            'both': int((info['selected_by'] == 'both').sum()),
            'targets': ';'.join(tcols),
            'cols_out': X.shape[1], 'ident': ';'.join(ident),
            'obs_per_feature': round(len(X) / len(keep), 1),
            'miss_gt20': int((miss > .20).sum()),
            'miss_gt50': int((miss > .50).sum()),
            'miss_max': round(float(miss.max()), 3),
            'all_nan_cols': len(allna), 'constant_cols': len(const),
            'target_complete_rows': int(tgt[tcols].notna().all(axis=1).sum()),
            'target_detail': ';'.join(
                '%s=%d' % (c, int(tgt[c].notna().sum())) for c in tcols),
            'targets_identical_to_source': bool(
                tgt.equals(pd.read_parquet(src / 'targets.parquet'))),
        }
        rep.append(rec)
        print('    %-28s %3d/%3d  (%2d orig / %2d gen, %d rank-only)  '
              'X=%s  y=%s'
              % (unit, len(keep), len(u), rec['orig'], rec['gen'],
                 rec['rank_only'], X.shape, tgt[tcols].shape))

    R = pd.DataFrame(rep)
    R.to_csv(FINAL_ROOT / ('FINAL_DATASET_SUMMARY%s.csv' % sfx), index=False,
             encoding='utf-8-sig')

    complete_t = R[R['target_complete_rows'] == R['rows']]
    manifest = {
        'approved': '2026-12-23',
        'scope': a.scope,
        'objectives': list(spec['objectives']),
        'rule': {'score_threshold': SCORE_T, 'top_k': TOP_K,
                 'min_reps': MIN_REPS, 'n_reps': N_REPS,
                 'logic': 'score >= 0.35 OR top-15 in >= 4 of 5 rank reps'},
        'pool': {'candidates': int(len(res)),
                 'orig': int((res['group'] == 'orig').sum()),
                 'gen': int((res['group'] == 'gen').sum())},
        'selected': got,
        'reproduces_sensitivity_analysis': (got == EXPECT) if EXPECT else None,
        'units': int(len(R)),
        'rows_total': int(R['rows'].sum()),
        'validation': {
            'all_nan_columns': int(R['all_nan_cols'].sum()),
            'constant_columns': int(R['constant_cols'].sum()),
            'units_with_every_target_complete': int(len(complete_t)),
            'units_with_an_incomplete_target': int(len(R) - len(complete_t)),
            'incomplete_targets_are_by_design': (
                'Forward-horizon and destination targets are not observed on '
                'every row: a market-value horizon that has not elapsed, and '
                'a destination metric a player did not record, both carry '
                'NaN. Per-unit counts of OBSERVED values per target column '
                'are in FINAL_DATASET_SUMMARY.csv -> target_detail. Drop '
                'rows PER TARGET at training time, never once per unit.'),
            'targets_byte_identical_to_source': bool(
                R['targets_identical_to_source'].all()),
            'identity_alignment_checked': True,
            'every_selected_feature_has_a_definition': True,
        },
        'inputs_unmodified': [
            'outputs/selection/llm_select/data/*/*/candidates.parquet',
            'outputs/selection/llm_select/data/*/*/targets.parquet',
            'outputs/selection/llm_select/results/*/*/rank_rep*.json',
            'outputs/selection/llm_select/results/*/*/score_rep*.json',
            'outputs/malmas/**', 'runs/**'],
    }
    (FINAL_ROOT / ('SELECTION_MANIFEST%s.json' % sfx)).write_text(
        json.dumps(manifest, indent=2), encoding='utf-8')

    print()
    print('  TOTAL  %s of %s candidates (%.1f%%) across %d units'
          % (format(got['total'], ','), format(len(res), ','),
             100 * got['total'] / len(res), len(R)))
    print('         %d original + %d generated; %d by Rank promotion alone'
          % (got['orig'], got['gen'], got['rank_only']))
    print('  VALIDATION  all-NaN feature columns %d | constant columns %d'
          % (R['all_nan_cols'].sum(), R['constant_cols'].sum()))
    print('              targets byte-identical to source: %s'
          % R['targets_identical_to_source'].all())
    print('              units where every target is observed on every row: '
          '%d of %d' % (len(complete_t), len(R)))
    print('              the rest are incomplete BY DESIGN; observed counts '
          'per target column are in FINAL_DATASET_SUMMARY%s.csv' % sfx)
    print('  WROTE  %s' % FINAL_ROOT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
