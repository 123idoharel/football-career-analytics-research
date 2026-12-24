# -*- coding: utf-8 -*-
"""a08 -- verify every headline quantity in the research document against the
generated tables, and verify the tables against each other.

Run this after regenerating the tables.  It asserts nothing; it prints a pass/fail
line per check and exits non-zero if any fails, so an inconsistency between the
prose and the artefacts is visible rather than silent.
"""
from __future__ import annotations

import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
TAB = os.path.join(RDIR, 'tables')
APP = os.path.join(RDIR, 'appendices')

OK, BAD = [], []


def chk(name, got, want):
    (OK if got == want else BAD).append((name, got, want))


def main():
    # ---------------------------------------------------------------- completion audit
    a = pd.read_csv(os.path.join(TAB, 'T01_completion_audit.csv'))
    chk('T01 experimental units', len(a), 32)
    chk('T01 classical candidates', int(a['classical_candidates'].sum()), 3568)
    chk('T01 classical selected variables', int(a['classical_selected'].sum()), 2039)
    chk('T01 classical encoded columns', int(a['classical_columns'].sum()), 2165)
    chk('T01 shared pool', int(a['pool_candidates'].sum()), 3857)
    chk('T01 pool orig + gen = pool',
        int(a['pool_orig'].sum() + a['pool_gen'].sum()), 3857)
    chk('T01 pool originals', int(a['pool_orig'].sum()), 2368)
    chk('T01 pool generated', int(a['pool_gen'].sum()), 1489)
    chk('T01 LLM SELECT selected', int(a['llmselect_selected'].sum()), 2246)
    chk('T01 hybrid selected', int(a['hybrid_selected'].sum()), 2093)
    chk('T01 development rows', int(a['development'].sum()), 298316)

    # ---------------------------------------------------------------- MALMAS production
    m = pd.read_csv(os.path.join(TAB, 'T02_malmas_production.csv'))
    chk('T02 cells', len(m), 32)
    chk('T02 candidates generated', int(m['candidates'].sum()), 4491)
    chk('T02 accepted (gain > 0)', int(m['accepted_gain_pos'].sum()), 1953)
    chk('T02 materialised features', int(m['features'].sum()), 1893)
    chk('T02 distinct definitions', int(m['definitions'].sum()), 751)
    chk('T02 API calls', int(m['calls'].sum()), 1947)
    chk('T02 total spend USD', round(float(m['spend_usd'].sum()), 4), 4.8727)
    chk('T02 min features in a cell', int(m['features'].min()), 9)
    chk('T02 max features in a cell', int(m['features'].max()), 119)
    # D.5.1: acceptance is NOT monotone in target count within dp
    dp = m[m['objective'] == 'destination_performance'].copy()
    dp['rate'] = dp['accepted_gain_pos'] / dp['candidates']
    chk('D.5.1 dp acceptance min', round(float(dp['rate'].min()), 3), 0.188)
    chk('D.5.1 dp acceptance max', round(float(dp['rate'].max()), 3), 0.767)

    # ---------------------------------------------------------------- LLM SELECT stability
    s = pd.read_csv(os.path.join(TAB, 'T03_llmselect_stability.csv'))
    chk('T03 units', len(s), 32)
    chk('T03 candidates scored', int(s['scored'].sum()), 3857)
    chk('T03 mean SD across reps', round(float(s['mean_sd_across_reps'].mean()), 4), 0.0349)
    chk('T03 mean Spearman(Score, Rank)',
        round(float(s['spearman_score_vs_rank'].mean()), 4), 0.6829)

    # ---------------------------------------------------------------- selector overlap
    o = pd.read_csv(os.path.join(TAB, 'T06_selector_overlap.csv'))
    chk('T06 both', int(o['both'].sum()), 1344)
    chk('T06 LLM only', int(o['llm_only'].sum()), 902)
    chk('T06 hybrid only', int(o['hybrid_only'].sum()), 749)
    chk('T06 neither', int(o['neither'].sum()), 862)
    chk('T06 partition sums to the pool',
        int((o['both'] + o['llm_only'] + o['hybrid_only'] + o['neither']).sum()), 3857)
    jac = o['both'].sum() / (o['llmselect'].sum() + o['hybrid'].sum() - o['both'].sum())
    chk('G.6 Jaccard', round(float(jac), 3), 0.449)
    agr = (o['both'].sum() + o['neither'].sum()) / o['pool'].sum()
    chk('G.6 raw agreement', round(float(agr) * 100, 1), 57.2)
    # F.2 the two arms acted on identical pools
    chk('F.2 pools identical in every unit',
        int((o['pool'] == o['both'] + o['llm_only'] + o['hybrid_only']
             + o['neither']).sum()), 32)

    # ---------------------------------------------------------------- pool nesting
    n = pd.read_csv(os.path.join(TAB, 'T07_pool_nesting.csv'))
    chk('T07 classical pool', int(n['classical'].sum()), 3568)
    chk('T07 hybrid pool', int(n['hybrid'].sum()), 3857)
    chk('T07 shared, raw names', int(n['shared_raw'].sum()), 1426)
    chk('T07 shared, slot-normalised', int(n['shared_norm'].sum()), 2224)
    chk('T07 classical-only', int(n['classical_only'].sum()), 1344)
    chk('T07 hybrid-only', int(n['hybrid_only'].sum()), 1633)
    chk('F.4 neither pool contains the other, in all 32 units',
        int(((n['classical_only'] > 0) & (n['hybrid_only'] > 0)).sum()), 32)
    jn = n['shared_norm'].sum() / n['union_norm'].sum()
    chk('F.4 pool Jaccard', round(float(jn), 3), 0.428)

    # ---------------------------------------------------------------- taxonomy
    t8 = pd.read_csv(os.path.join(TAB, 'T08_nature_origin_retention.csv'))
    chk('T08 pool', int(t8['pool'].sum()), 3857)
    chk('T08 LLM SELECT', int(t8['llmselect'].sum()), 2246)
    chk('T08 hybrid', int(t8['hybrid'].sum()), 2093)
    g = t8.groupby('origin')[['pool', 'llmselect', 'hybrid']].sum()
    chk('G.5 LLM retains generated %',
        round(float(g.loc['gen', 'llmselect'] / g.loc['gen', 'pool']) * 100, 1), 65.2)
    chk('G.5 LLM retains original %',
        round(float(g.loc['orig', 'llmselect'] / g.loc['orig', 'pool']) * 100, 1), 53.8)
    chk('G.5 hybrid retains generated %',
        round(float(g.loc['gen', 'hybrid'] / g.loc['gen', 'pool']) * 100, 1), 51.5)
    chk('G.5 hybrid retains original %',
        round(float(g.loc['orig', 'hybrid'] / g.loc['orig', 'pool']) * 100, 1), 56.0)

    t9 = pd.read_csv(os.path.join(TAB, 'T09_category_retention.csv'))
    r = t9.set_index('category')
    chk('G.4.1 position and identity, LLM',
        float(r.loc['position and identity', 'llm_pct']), 0.0)
    chk('G.4.1 competition and club context, LLM',
        float(r.loc['competition and club context', 'llm_pct']), 100.0)
    chk('G.4.1 playing time, LLM',
        float(r.loc['playing time and availability', 'llm_pct']), 98.1)

    # ---------------------------------------------------------------- classical blocks
    b = pd.read_csv(os.path.join(TAB, 'T12_classical_block_retention.csv'))
    chk('T12 candidates', int(b['candidates'].sum()), 3568)
    chk('T12 selected', int(b['selected'].sum()), 2039)
    pd_ = b[b['block'] == 'professional development']
    chk('G.8 cls A professional development %',
        float(pd_[pd_['objective'] == 'classification_A']['retention_pct'].iloc[0]), 15.4)
    chk('G.8 cls B professional development %',
        float(pd_[pd_['objective'] == 'classification_B']['retention_pct'].iloc[0]), 7.1)
    chk('G.8 mv B professional development %',
        float(b[b['block'] == 'B professional development']['retention_pct'].iloc[0]), 84.2)

    # ---------------------------------------------------------------- appendices
    p1 = pd.read_csv(os.path.join(APP, 'APP_A1_selected_inventory.csv'))
    chk('APP_A1 rows', len(p1), 6378)
    chk('APP_A1 classical', int((p1['approach'] == 'classical').sum()), 2039)
    chk('APP_A1 hybrid', int((p1['approach'] == 'hybrid').sum()), 2093)
    chk('APP_A1 llm_select', int((p1['approach'] == 'llm_select').sum()), 2246)
    p2 = pd.read_csv(os.path.join(APP, 'APP_A2_shared_pool_record.csv'))
    chk('APP_A2 rows', len(p2), 3857)
    chk('APP_A2 both', int((p2['verdict'] == 'both').sum()), 1344)

    # ---------------------------------------------------------------- cross-table
    t4 = pd.read_csv(os.path.join(TAB, 'T04_three_approaches.csv'))
    chk('T01 and T04 agree on hybrid',
        int(t4['hybrid_selected'].sum()), int(a['hybrid_selected'].sum()))
    chk('T04 and T06 agree on LLM SELECT',
        int(t4['llmselect_selected'].sum()), int(o['llmselect'].sum()))
    chk('T08 and T06 agree on hybrid', int(t8['hybrid'].sum()), int(o['hybrid'].sum()))
    chk('T01 and T12 agree on classical selected',
        int(a['classical_selected'].sum()), int(b['selected'].sum()))

    for name, got, want in OK:
        print('  ok    %-48s %s' % (name, got))
    if BAD:
        print()
        for name, got, want in BAD:
            print('  FAIL  %-48s got %s, expected %s' % (name, got, want))
    print()
    print('%d checks, %d passed, %d failed' % (len(OK) + len(BAD), len(OK), len(BAD)))
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
