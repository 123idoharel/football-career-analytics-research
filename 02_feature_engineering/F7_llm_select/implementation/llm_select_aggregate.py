# -*- coding: utf-8 -*-
"""Combine the LLM-Score and LLM-Rank repetitions.

Faithful to the reference implementation:
  * LLM-Score  -- nanmean of the repetition scores, per feature
  * LLM-Rank   -- Borda across repetitions, WITHIN the method only. A feature
                  at index i of an ordering of n receives n - i points; a
                  feature left unranked in a repetition receives no points from
                  that repetition and is not penalised in the others.
  * NO cross-method aggregation. Score and Rank are reported side by side and
    combined by nothing; the final selection rule is decided afterwards.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from export_for_selection import OBJ_CODE, SET_CODE, OUT      # noqa: E402
import selection_scope as SCOPE                              # noqa: E402

ROOT = OUT / 'selection' / 'llm_select'
RESULTS = ROOT / 'results'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='', help="'offline_', 'pilot_' or ''")
    SCOPE.add_scope_argument(ap)
    a = ap.parse_args()
    SCOPE.banner(a.scope)
    print()
    reg = pd.read_csv(OUT / 'REGISTRY.csv')
    reg = reg[reg['cell'].isin(SCOPE.cells(a.scope))]
    allrows, summary, incomplete = [], [], []
    for _, r in reg.iterrows():
        o, p, st = r['cell'].split('/')
        d = RESULTS / OBJ_CODE[o] / (p + '_' + SET_CODE[st])
        SCOPE.assert_writable(a.scope, d)
        sc = sorted(d.glob(a.tag + 'score_rep*.json'))
        rk = sorted(d.glob(a.tag + 'rank_rep*.json'))
        if not sc:
            continue
        per, reps_used = {}, 0
        for f in sc:
            j = json.loads(f.read_text(encoding='utf-8'))
            reps_used += 1
            for k, v in j['scores'].items():
                per.setdefault(k, []).append(float(v['score']))
        borda, rank_reps = {}, 0
        for f in rk:
            j = json.loads(f.read_text(encoding='utf-8'))
            order = j.get('ranking') or []
            # An incomplete ranking must NOT contribute Borda points: the
            # features it omitted would be penalised for the model's
            # enumeration slip rather than on merit.
            if not order or not j.get('complete'):
                incomplete.append((j.get('unit'), j.get('repetition'),
                                   j.get('error')))
                continue
            rank_reps += 1
            n = len(order)
            for i, name in enumerate(order):
                borda[name] = borda.get(name, 0.0) + (n - i)
        feats = pd.read_csv(ROOT / 'data' / OBJ_CODE[o] /
                            (p + '_' + SET_CODE[st]) / 'descriptions.csv')
        rows = []
        for _, c in feats.iterrows():
            f = c['feature']
            vals = per.get(f, [])
            rows.append({
                'unit': r['cell'], 'feature': f, 'group': c['group'],
                'llm_score_mean': float(np.nanmean(vals)) if vals else np.nan,
                'llm_score_sd': float(np.nanstd(vals, ddof=1))
                                if len(vals) > 1 else np.nan,
                'llm_score_n': len(vals),
                'llm_rank_borda': borda.get(f, np.nan),
                'llm_rank_reps': rank_reps})
        t = pd.DataFrame(rows)
        t['llm_score_rank'] = t['llm_score_mean'].rank(ascending=False,
                                                       method='min')
        t['llm_rank_rank'] = t['llm_rank_borda'].rank(ascending=False,
                                                      method='min')
        t.sort_values('llm_score_mean', ascending=False) \
         .to_csv(d / (a.tag + 'aggregate.csv'), index=False,
                 encoding='utf-8-sig')
        allrows.append(t)
        both = t.dropna(subset=['llm_score_mean', 'llm_rank_borda'])
        summary.append({
            'unit': r['cell'], 'candidates': len(t),
            'score_reps': reps_used, 'rank_reps': rank_reps,
            'scored': int(t['llm_score_n'].gt(0).sum()),
            'mean_sd_across_reps': float(t['llm_score_sd'].mean()),
            'score_min': float(t['llm_score_mean'].min()),
            'score_max': float(t['llm_score_mean'].max()),
            'spearman_score_vs_rank': float(
                both['llm_score_mean'].corr(both['llm_rank_borda'],
                                            method='spearman'))
            if len(both) > 2 else np.nan})
    if not allrows:
        print('  no results on disk for scope %r; nothing aggregated.'
              % a.scope)
        return 0
    sfx = SCOPE.suffix(a.scope)
    A = pd.concat(allrows, ignore_index=True)
    A.to_csv(ROOT / (a.tag + 'LLM_SELECT_RESULTS%s.csv' % sfx), index=False,
             encoding='utf-8-sig')
    S = pd.DataFrame(summary)
    S.to_csv(ROOT / (a.tag + 'LLM_SELECT_SUMMARY%s.csv' % sfx), index=False,
             encoding='utf-8-sig')
    pd.set_option('display.width', 220)
    print(S.to_string(index=False, float_format=lambda x: '%.3f' % x))
    print()
    print('  %s features aggregated over %d units' % (format(len(A), ','), len(S)))
    print('  mean within-feature SD across repetitions: %.4f'
          % S['mean_sd_across_reps'].mean())
    print('  median Spearman(Score, Rank) across units: %.3f'
          % S['spearman_score_vs_rank'].median())
    if incomplete:
        print()
        print('  REFUSED %d incomplete ranking(s); they contributed no '
              'Borda points:' % len(incomplete))
        for u, rep, e in incomplete:
            print('    %s rep%s: %s' % (u, rep, e))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
