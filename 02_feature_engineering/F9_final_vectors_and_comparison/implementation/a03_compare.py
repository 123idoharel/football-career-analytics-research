# -*- coding: utf-8 -*-
"""a03 -- the cross-approach comparison tables, generated from the authoritative artefacts.

T03  LLM SELECT scoring stability and Score-vs-Rank agreement, per unit
T04  the three approaches side by side, per experimental unit
T05  retention by objective, position and history setting
T06  overlap and disagreement between the hybrid and LLM SELECT selected sets
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
FE = os.path.join(os.path.dirname(RDIR), 'feature_engineering')
S3 = os.path.join(FE, 'stage_03_advanced')
HY = os.path.join(FE, 'hybrid')
LS = os.path.join(S3, 'outputs', 'selection', 'llm_select')
TAB = os.path.join(RDIR, 'tables')

CODE = {'classification_A': 'cA', 'classification_B': 'cB', 'market_value': 'mv',
        'destination_performance': 'dp'}


def unit_key(u):
    """'classification_A/DEF/multi' -> ('classification_A', 'DEF', 'multi', 'cA', 'DEF_m')"""
    obj, pos, setting = u.split('/')
    return obj, pos, setting, CODE[obj], '%s_%s' % (pos, setting[0])


def main():
    A = pd.read_csv(os.path.join(RDIR, 'tables', 'T01_completion_audit.csv'))

    # ---------------------------------------------------------------- T03 LLM SELECT stability
    S = pd.concat([pd.read_csv(os.path.join(LS, 'LLM_SELECT_SUMMARY.csv')),
                   pd.read_csv(os.path.join(LS, 'LLM_SELECT_SUMMARY_dp.csv'))],
                  ignore_index=True)
    S[['objective', 'position', 'setting', 'code', 'u']] = \
        pd.DataFrame([unit_key(u) for u in S['unit']], index=S.index)
    S.to_csv(os.path.join(TAB, 'T03_llmselect_stability.csv'), index=False,
             encoding='utf-8-sig')
    print('=== T03  LLM SELECT scoring stability ===')
    print('units %d | candidates %d | score reps %d | rank reps %d'
          % (len(S), S['candidates'].sum(), S['score_reps'].sum(), S['rank_reps'].sum()))
    print('mean SD across repetitions : mean %.4f  min %.4f  max %.4f'
          % (S['mean_sd_across_reps'].mean(), S['mean_sd_across_reps'].min(),
             S['mean_sd_across_reps'].max()))
    print('Spearman(Score, Rank)      : mean %.4f  min %.4f  max %.4f'
          % (S['spearman_score_vs_rank'].mean(), S['spearman_score_vs_rank'].min(),
             S['spearman_score_vs_rank'].max()))
    print('score range                : min %.3f  max %.3f'
          % (S['score_min'].min(), S['score_max'].max()))
    print()
    g = S.groupby('objective').agg(units=('unit', 'size'),
                                   sd=('mean_sd_across_reps', 'mean'),
                                   rho=('spearman_score_vs_rank', 'mean')).round(4)
    print(g.to_string())

    # ---------------------------------------------------------------- T04 three approaches
    T = A[['objective', 'position', 'setting', 'unit', 'development',
           'classical_candidates', 'classical_relevant', 'classical_selected',
           'classical_columns', 'pool_candidates', 'pool_orig', 'pool_gen',
           'llmselect_selected', 'hybrid_selected']].copy()
    T['classical_retention'] = (T['classical_selected'] /
                                T['classical_candidates']).round(4)
    T['llmselect_retention'] = (T['llmselect_selected'] /
                                T['pool_candidates']).round(4)
    T['hybrid_retention'] = (T['hybrid_selected'] / T['pool_candidates']).round(4)
    T.to_csv(os.path.join(TAB, 'T04_three_approaches.csv'), index=False,
             encoding='utf-8-sig')
    print()
    print('=== T04  the three approaches, by objective ===')
    G = T.groupby('objective').agg(
        cl_cand=('classical_candidates', 'sum'), cl_sel=('classical_selected', 'sum'),
        pool=('pool_candidates', 'sum'), orig=('pool_orig', 'sum'),
        gen=('pool_gen', 'sum'),
        llm=('llmselect_selected', 'sum'), hyb=('hybrid_selected', 'sum')).reset_index()
    G['cl_ret'] = (G['cl_sel'] / G['cl_cand']).round(3)
    G['llm_ret'] = (G['llm'] / G['pool']).round(3)
    G['hyb_ret'] = (G['hyb'] / G['pool']).round(3)
    pd.set_option('display.width', 240)
    print(G.to_string(index=False))
    print()
    print('=== T05  retention by position and setting (generated pool, both selectors) ===')
    P = T.groupby(['position', 'setting']).agg(
        pool=('pool_candidates', 'sum'), llm=('llmselect_selected', 'sum'),
        hyb=('hybrid_selected', 'sum'), cl_cand=('classical_candidates', 'sum'),
        cl=('classical_selected', 'sum')).reset_index()
    P['llm_ret'] = (P['llm'] / P['pool']).round(3)
    P['hyb_ret'] = (P['hyb'] / P['pool']).round(3)
    P['cl_ret'] = (P['cl'] / P['cl_cand']).round(3)
    P.to_csv(os.path.join(TAB, 'T05_retention_by_cell.csv'), index=False,
             encoding='utf-8-sig')
    print(P.to_string(index=False))

    # ---------------------------------------------------------------- T06 overlap
    rows = []
    for _, r in A.iterrows():
        obj, pos, setting = r['objective'], r['position'], r['setting']
        code = CODE[obj]
        u = '%s_%s' % (pos, setting[0])
        lp = os.path.join(LS, 'final', code, u, 'selected_features.csv')
        hp = (os.path.join(HY, 'out', 'dp', 'selection', u, 'selected_features.csv')
              if obj == 'destination_performance'
              else os.path.join(HY, 'out', code, u, 'selected_features.csv'))
        pp = os.path.join(LS, 'data', code, u, 'candidates.csv')
        if not (os.path.exists(lp) and os.path.exists(hp) and os.path.exists(pp)):
            continue
        L = pd.read_csv(lp)
        H = pd.read_csv(hp)
        P_ = pd.read_csv(pp)
        fl = [c for c in L.columns if c.lower() in ('feature', 'variable', 'name')][0]
        fh = [c for c in H.columns if c.lower() in ('feature', 'variable', 'name')][0]
        fp = [c for c in P_.columns if c.lower() in ('feature', 'variable', 'name')][0]
        ls_, hs_, ps_ = set(L[fl]), set(H[fh]), set(P_[fp])
        both = ls_ & hs_
        rows.append(dict(objective=obj, position=pos, setting=setting, unit=u,
                         pool=len(ps_), llmselect=len(ls_), hybrid=len(hs_),
                         both=len(both), llm_only=len(ls_ - hs_),
                         hybrid_only=len(hs_ - ls_),
                         neither=len(ps_ - ls_ - hs_),
                         jaccard=round(len(both) / max(len(ls_ | hs_), 1), 4),
                         agreement=round((len(both) + len(ps_ - ls_ - hs_)) /
                                         max(len(ps_), 1), 4)))
    O = pd.DataFrame(rows)
    O.to_csv(os.path.join(TAB, 'T06_selector_overlap.csv'), index=False,
             encoding='utf-8-sig')
    print()
    print('=== T06  overlap between LLM SELECT and the hybrid statistical selection ===')
    GO = O.groupby('objective').agg(
        pool=('pool', 'sum'), llm=('llmselect', 'sum'), hyb=('hybrid', 'sum'),
        both=('both', 'sum'), llm_only=('llm_only', 'sum'),
        hybrid_only=('hybrid_only', 'sum'), neither=('neither', 'sum')).reset_index()
    GO['jaccard'] = (GO['both'] / (GO['llm'] + GO['hyb'] - GO['both'])).round(4)
    GO['agreement'] = ((GO['both'] + GO['neither']) / GO['pool']).round(4)
    print(GO.to_string(index=False))
    print()
    print('TOTAL  pool %d | both %d | LLM only %d | hybrid only %d | neither %d'
          % (O['pool'].sum(), O['both'].sum(), O['llm_only'].sum(),
             O['hybrid_only'].sum(), O['neither'].sum()))
    print('       Jaccard %.4f | raw agreement %.4f'
          % (O['both'].sum() / (O['llmselect'].sum() + O['hybrid'].sum()
                                - O['both'].sum()),
             (O['both'].sum() + O['neither'].sum()) / O['pool'].sum()))
    return T, O


if __name__ == '__main__':
    main()
