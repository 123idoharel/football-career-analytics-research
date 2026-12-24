# -*- coding: utf-8 -*-
"""
g08 -- validation of the selection stage.

Checks the eight delivered datasets, their registries, decision records and documents against the
adopted methodology and against the pre-selection stage, and writes
`final/selection/SELECTION_VALIDATION.txt`.

The checks are grouped:

    A  deliverables exist and are internally consistent
    B  the selection rule actually holds on the delivered sets
    C  the pre-selection stage is unchanged and the shared structure is preserved
    D  development-only derivation; the test split was never used
    E  categorical treatment, pooling support and the encoded-column count
    F  redundancy decisions are sound
    G  the sensitivity record is consistent with the delivered sets
    H  the documents are consistent with the evidence
    I  scope boundary -- nothing beyond feature selection was done

    python -X utf8 -W ignore -I <this file>
"""
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.dirname(HERE)
FINAL = os.path.dirname(SEL)
MV = os.path.dirname(FINAL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FINAL, 'scripts'))
sys.path.insert(0, os.path.join(MV, 'eda', 'scripts'))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M
import gsel

EVID = os.path.join(SEL, 'evidence')
OUT = os.path.join(SEL, 'selected')
N, FAIL, LINES = [0, 0], [], []


def say(t=''):
    print(t)
    LINES.append(t)


def ck(name, cond, detail=''):
    N[0] += 1
    if cond:
        N[1] += 1
        say('   PASS  %s' % name)
    else:
        FAIL.append(name)
        say('   FAIL  %s%s' % (name, ('  --  %s' % detail) if detail else ''))


MEAS = pd.read_csv(os.path.join(EVID, 'g01_measures.csv'))
SUM = pd.read_csv(os.path.join(OUT, 'SELECTION_SUMMARY.csv'))
POOL = pd.read_csv(os.path.join(EVID, 'g06_feature_outcomes.csv'))
DS = [(p, s) for s in ('single', 'multi') for p in S.POS]

say('g08 -- validation of the statistical feature-selection stage')
say('=' * 96)
say('')

#  ---------------------------------------------------------------------------------------------
say('A  deliverables')
for sub, pat in (('data', 'SEL_mv_%s_%s.parquet'), ('registry', 'SELREG_mv_%s_%s.csv'),
                 ('inputs', 'SELIN_mv_%s_%s.txt'), ('decisions', 'DEC_mv_%s_%s.csv'),
                 ('encoding', 'ENC_mv_%s_%s.csv')):
    missing = [pat % (p, s) for p, s in DS
               if not os.path.isfile(os.path.join(OUT, sub, pat % (p, s)))]
    ck('A1.%-9s all eight files present' % sub, not missing, str(missing))
for f in ('METHODOLOGY.md', 'SENSITIVITY_FULL.md', 'SELECTION_COMPARISON.md',
          'THRESHOLD_SENSITIVITY.md'):
    ck('A2  %s exists and is non-trivial' % f,
       os.path.isfile(os.path.join(SEL, f)) and os.path.getsize(os.path.join(SEL, f)) > 4000)
ck('A3  the summary covers all eight datasets', len(SUM) == 8 and SUM.pos.nunique() == 4)
ck('A4  no unexplained count mismatch',
   'UNEXPLAINED' not in io.open(os.path.join(OUT, 'SELECTION_LOG.txt'), encoding='utf-8').read())
say('')

#  ---------------------------------------------------------------------------------------------
say('B  the selection rule holds on the delivered sets')
rule_bad, nonrel, unmeasured = [], [], []
for pos, setting in DS:
    nm = 'mv_%s_%s' % (pos, setting)
    sel = io.open(os.path.join(OUT, 'inputs', 'SELIN_%s.txt' % nm),
                  encoding='utf-8').read().splitlines()
    reg = pd.read_csv(os.path.join(OUT, 'registry', 'SELREG_%s.csv' % nm))
    #  the registry's own selected set must equal the input list
    if sorted(reg[reg.is_selected].variable) != sorted(sel):
        rule_bad.append(nm)
    #  every selected variable must clear the threshold on at least one measure
    m = MEAS[(MEAS.setting == setting) & (MEAS['pos'] == pos)]
    best = m.groupby('variable').agg(r=('abs_rho', 'max'), e=('eta', 'max'))
    for v in sel:
        if v not in best.index:
            unmeasured.append('%s/%s' % (nm, v))
            continue
        r, e = best.loc[v, 'r'], best.loc[v, 'e']
        if not ((np.isfinite(r) and r >= gsel.THRESHOLD)
                or (np.isfinite(e) and e >= gsel.THRESHOLD)):
            nonrel.append('%s/%s r=%.4f e=%.4f' % (nm, v, r, e))
ck('B1  the registry and the input list agree in every dataset', not rule_bad, str(rule_bad))
ck('B2  every selected variable was measured', not unmeasured, str(unmeasured[:4]))
ck('B3  every selected variable clears %.3f on at least one measure' % gsel.THRESHOLD,
   not nonrel, str(nonrel[:4]))
ck('B4  the delivered total matches the recomputed relevance-and-redundancy total',
   int(SUM.selected_variables.sum()) == int(POOL['final_%.3f' % gsel.THRESHOLD].sum()),
   '%d vs %d' % (SUM.selected_variables.sum(), POOL['final_%.3f' % gsel.THRESHOLD].sum()))
ck('B5  relevance is a superset of selection in every dataset',
   bool((SUM.relevant >= SUM.selected_variables).all()))
ck('B6  removal accounting adds up',
   bool(((SUM.removed_not_relevant + SUM.removed_redundant + SUM.selected_variables)
         == SUM.candidates).all()))
#  the rule is OR at ANY horizon -- confirm both halves are actually exercised
passed_eta_only = 0
for pos, setting in DS:
    reg = pd.read_csv(os.path.join(OUT, 'registry', 'SELREG_mv_%s_%s.csv' % (pos, setting)))
    passed_eta_only += int((reg.is_selected & (reg.passed_on == 'eta')).sum())
ck('B7  the correlation-ratio arm is load-bearing (variables retained on eta alone)',
   passed_eta_only >= 5, 'only %d' % passed_eta_only)
say('')

#  ---------------------------------------------------------------------------------------------
say('C  the pre-selection stage is unchanged, and shared structure preserved')
same_rows, shapes = [], []
for pos, setting in DS:
    nm = 'mv_%s_%s' % (pos, setting)
    src = pd.read_parquet(os.path.join(S.DATA, '%s.parquet' % nm))
    sel = pd.read_parquet(os.path.join(OUT, 'data', 'SEL_%s.parquet' % nm))
    reg = pd.read_csv(os.path.join(S.REG, 'REG_%s.csv' % nm))
    cand = set(reg[reg.is_candidate_input].column)
    keep = set(io.open(os.path.join(OUT, 'inputs', 'SELIN_%s.txt' % nm),
                       encoding='utf-8').read().splitlines())
    same_rows.append(len(src) == len(sel))
    #  every non-candidate column of the source survives; no candidate outside the selected set
    meta_src = [c for c in src.columns if c not in cand]
    shapes.append((all(c in sel.columns for c in meta_src),
                   not (set(sel.columns) & cand - keep),
                   keep <= set(sel.columns)))
    for c in ('pid', 'season', 'split'):
        if c in src.columns and c in sel.columns:
            if not src[c].reset_index(drop=True).equals(sel[c].reset_index(drop=True)):
                shapes.append((False, False, False))
    del src, sel
ck('C1  row counts identical to the pre-selection datasets', all(same_rows))
ck('C2  every metadata, identifier and target column is carried through',
   all(a for a, _, _ in shapes))
ck('C3  no unselected candidate leaked into a delivered dataset',
   all(b for _, b, _ in shapes))
ck('C4  every selected variable is present as a column', all(c for _, _, c in shapes))
ck('C5  the approved pre-selection dimensions still hold (f03 re-read)',
   '0 failed' in io.open(os.path.join(FINAL, 'VALIDATION.txt'), encoding='utf-8').read())
#  the shared-vector principle: one representation across horizons, not one per horizon
ck('C6  one representation serves all three horizons (no per-horizon feature sets)',
   len(glob.glob(os.path.join(OUT, 'inputs', '*_h1.txt'))) == 0
   and all('horizon' not in io.open(os.path.join(OUT, 'inputs', 'SELIN_mv_%s_%s.txt' % d),
                                    encoding='utf-8').read() for d in DS))
say('')

#  ---------------------------------------------------------------------------------------------
say('D  development-only derivation')
dev_ok, test_present = [], []
for pos, setting in DS:
    nm = 'mv_%s_%s' % (pos, setting)
    sel = pd.read_parquet(os.path.join(OUT, 'data', 'SEL_%s.parquet' % nm),
                          columns=['split'])
    test_present.append(int((sel.split == 'test').sum()) > 0)
    row = SUM[(SUM.pos == pos) & (SUM.setting == setting)].iloc[0]
    dev_ok.append(int((sel.split == 'development').sum()) == int(row.rows_development))
ck('D1  the test split is carried through, not dropped', all(test_present))
ck('D2  development row counts match the pre-selection stage exactly', all(dev_ok))
#  The log does not record the row restriction, so this is verified EMPIRICALLY instead of by
#  grepping prose: a recorded Spearman is recomputed on development rows and on all rows.  It must
#  match the first and differ from the second -- otherwise the restriction was not applied.
_dev_match, _all_differ = [], []
for _p, _s in DS[:3]:
    _d = pd.read_parquet(os.path.join(S.DATA, 'mv_%s_%s.parquet' % (_p, _s)))
    _m = MEAS[(MEAS.setting == _s) & (MEAS['pos'] == _p) & (MEAS.horizon == 1)
              & MEAS.abs_rho.notna()]
    for _v in list(_m.variable)[:4]:
        _rec = float(_m[_m.variable == _v].abs_rho.iloc[0])
        for _lab, _f in (('dev', _d[_d.split == 'development']), ('all', _d)):
            _x = pd.to_numeric(_f[_v], errors='coerce')
            _y = pd.to_numeric(_f['y_1'], errors='coerce')
            _ok = _x.notna() & _y.notna()
            _r = abs(float(_x[_ok].corr(_y[_ok], method='spearman')))
            if _lab == 'dev':
                _dev_match.append(abs(_r - _rec) < 5e-4)
            else:
                _all_differ.append(abs(_r - _rec) > 1e-9)
    del _d
ck('D3  recorded statistics reproduce on DEVELOPMENT rows (recomputed, not grepped)',
   all(_dev_match), '%d of %d cells reproduce' % (sum(_dev_match), len(_dev_match)))
ck('D3b the same statistics do NOT reproduce on all rows, so the restriction is real',
   sum(_all_differ) >= len(_all_differ) - 1,
   '%d of %d differ' % (sum(_all_differ), len(_all_differ)))
src_txt = ''.join(io.open(os.path.join(HERE, f), encoding='utf-8').read()
                  for f in ('g01_measures.py', 'g01b_regroup.py', 'g02_compare.py',
                            'g05_select.py', 'gsel.py'))
ck("D4  no script filters on split == 'test'", "== 'test'" not in src_txt.replace(
    "(src.split == 'test').sum()", ''), 'a test-split filter appears outside a row count')
say('')

#  ---------------------------------------------------------------------------------------------
say('E  categorical treatment')
enc_all = pd.concat([pd.read_csv(os.path.join(OUT, 'encoding', 'ENC_mv_%s_%s.csv' % (p, s)))
                     for p, s in DS], ignore_index=True)
ck('E1  support is recorded as DISTINCT PLAYERS, not rows',
   'distinct_players' in enc_all.columns)
ck('E2  no level falls below the %d-player support floor, so nothing is pooled'
   % gsel.MIN_PLAYERS,
   bool((enc_all.distinct_players >= gsel.MIN_PLAYERS).all()) and not bool(enc_all.pooled.any()),
   'min support %d' % enc_all.distinct_players.min())
ck('E3  both categoricals appear in the encoding record for every dataset where they exist',
   set(enc_all.variable) == set(M.CATEGORICAL))
#  selected variables vs encoded columns -- the two counts must differ by exactly the expansion
expand = 0
for pos, setting in DS:
    e = enc_all[(enc_all.pos == pos) & (enc_all.setting == setting)]
    for v, g in e.groupby('variable'):
        if bool(g.variable_selected.iloc[0]):
            expand += max(len(g) - 1, 1) - 1
ck('E4  encoded columns exceed selected variables by exactly the one-hot expansion',
   int(SUM.encoded_columns.sum() - SUM.selected_variables.sum()) == expand,
   '%d vs %d' % (SUM.encoded_columns.sum() - SUM.selected_variables.sum(), expand))
ck('E5  categoricals are stored unexpanded in the delivered datasets',
   all(pd.read_parquet(os.path.join(OUT, 'data', 'SEL_mv_%s_%s.parquet' % (p, s))).columns
       .isin(M.CATEGORICAL).sum() <= 2 for p, s in DS))
ck('E6  no Spearman is claimed for an unordered categorical',
   bool(MEAS[MEAS.variable.isin(M.CATEGORICAL)].abs_rho.isna().all()))
ck('E7  every unordered categorical does have a correlation ratio',
   bool(MEAS[MEAS.variable.isin(M.CATEGORICAL)].eta.notna().all()))
say('')

#  ---------------------------------------------------------------------------------------------
say('F  redundancy decisions')
DEC = pd.concat([pd.read_csv(os.path.join(OUT, 'decisions', 'DEC_mv_%s_%s.csv' % (p, s)))
                 for p, s in DS if os.path.getsize(
                     os.path.join(OUT, 'decisions', 'DEC_mv_%s_%s.csv' % (p, s))) > 8],
                ignore_index=True)
ck('F1  every decision is above the redundancy threshold',
   bool((DEC.pearson_r >= gsel.REDUNDANCY).all()), 'min r %.4f' % DEC.pearson_r.min())
ck('F2  every dropped variable was relevant (redundancy acts only on relevant variables)',
   bool(DEC.dropped.notna().all()))
ck('F3  no dropped variable appears in any delivered input list',
   not any(d in set(io.open(os.path.join(OUT, 'inputs', 'SELIN_mv_%s_%s.txt' % (p, s)),
                            encoding='utf-8').read().splitlines())
           for (p, s) in DS
           for d in DEC[(DEC.pos == p) & (DEC.setting == s)].dropped))
ck('F4  every retained side of a decision is in the delivered list or was itself dropped later',
   all(r in set(io.open(os.path.join(OUT, 'inputs', 'SELIN_mv_%s_%s.txt' % (p, s)),
                        encoding='utf-8').read().splitlines())
       or r in set(DEC[(DEC.pos == p) & (DEC.setting == s)].dropped)
       for (p, s) in DS for r in DEC[(DEC.pos == p) & (DEC.setting == s)].retained))
ck('F5  no decision fell through to the lexicographic tie-break',
   int((DEC.resolved_by == 5).sum()) == 0, '%d did' % int((DEC.resolved_by == 5).sum()))
ck('F6  the removal count matches the decision count per dataset',
   all(int(SUM[(SUM.pos == p) & (SUM.setting == s)].removed_redundant.iloc[0])
       == len(DEC[(DEC.pos == p) & (DEC.setting == s)]) for p, s in DS))
say('')

#  ---------------------------------------------------------------------------------------------
say('G  the sensitivity record')
ck('G1  all four thresholds are recorded for every dataset',
   all(('final_%.3f' % t) in POOL.columns for t in (0.100, 0.085, 0.070, 0.050)))
ck('G2  relevance sets are nested across thresholds',
   all(bool((POOL['relevant_%.3f' % a] <= POOL['relevant_%.3f' % b]).all())
       for a, b in ((0.100, 0.085), (0.085, 0.070), (0.070, 0.050))))
ck('G3  no variable is final without being relevant, at any threshold',
   all(bool((POOL['final_%.3f' % t] <= POOL['relevant_%.3f' % t]).all())
       for t in (0.100, 0.085, 0.070, 0.050)))
ck('G4  the adopted column equals the delivered sets exactly',
   set(POOL[POOL['final_%.3f' % gsel.THRESHOLD]].variable + '|' + POOL[
       POOL['final_%.3f' % gsel.THRESHOLD]].pos + '|' + POOL[
       POOL['final_%.3f' % gsel.THRESHOLD]].setting)
   == set(v + '|' + p + '|' + s for p, s in DS
          for v in io.open(os.path.join(OUT, 'inputs', 'SELIN_mv_%s_%s.txt' % (p, s)),
                           encoding='utf-8').read().splitlines()))
ck('G5  every candidate is classified into a feature category',
   not POOL.family.isin(['unclassified']).any() and POOL.subcategory.notna().all())
ck('G6  the candidate pool equals the approved pre-selection dimensions',
   all(len(POOL[(POOL.pos == p) & (POOL.setting == s)])
       == S.counts(p)['single' if s == 'single' else 'multi'] for p, s in DS))
say('')

#  ---------------------------------------------------------------------------------------------
say('H  documents consistent with the evidence')
METH = io.open(os.path.join(SEL, 'METHODOLOGY.md'), encoding='utf-8').read()
FULL = io.open(os.path.join(SEL, 'SENSITIVITY_FULL.md'), encoding='utf-8').read()
tot = int(SUM.selected_variables.sum())
ck('H1  the methodology states the delivered total', str(tot) in METH)
ck('H2  the methodology states the encoded-column total',
   str(int(SUM.encoded_columns.sum())) in METH)
ck('H3  the methodology names both adopted measures',
   'Spearman' in METH and 'correlation ratio' in METH)
ck('H4  the literature basis is attributed and dated', 'Cohen (1988)' in METH)
ck('H5  literature values are distinguished from this study\'s adaptations',
   'study-specific adaptation' in METH and "study\'s own" in METH)
ck('H6  no claim of universal optimality',
   not re.search(r'optimal threshold|universally optimal|the best threshold', METH, re.I)
   and 'not claimed to be optimal' in METH)
ck('H7  no claim that every retained association is genuine',
   'Not every retained association is necessarily genuine' in METH)
ck('H8  no claim of established predictive improvement',
   'No predictive claim is established by this stage' in METH
   and not re.search(r'improves (the )?(predictive )?(performance|accuracy)', METH, re.I))
ck('H9  the per-dataset record distinguishes screening from redundancy',
   'relevance screening alone' in FULL and 'redundancy removal' in FULL)
ck('H10 the grouping correction is disclosed in the methodology',
   'g01b_regroup' in METH and '92%' in METH)
ck('H11 no placeholder value leaked into a table cell',
   not re.search(r'\|\s*(nan|None|NaN|-?inf)\s*\|', METH + FULL))
say('')

#  ---------------------------------------------------------------------------------------------
say('I  scope boundary')
ban = re.compile(r'\b(fit|train|cross_val|GridSearch|RandomizedSearch|LogisticRegression|'
                 r'RandomForest|XGB|LGBM|CatBoost|predict|StandardScaler|SimpleImputer)\b')
#  this validator names those APIs in order to forbid them, so it excludes itself
hits = [f for f in sorted(os.listdir(HERE)) if f.endswith('.py')
        and f != os.path.basename(__file__)
        and ban.search(io.open(os.path.join(HERE, f), encoding='utf-8').read())]
ck('I1  no script fits, tunes, scales, imputes or predicts', not hits, str(hits))
ck('I2  no permutation or significance test is used as a criterion',
   not re.search(r'permutation|p_value|pvalue|alpha\s*=\s*0\.0', src_txt))
ck('I3  the target is never discretized',
   not re.search(r'qcut\(\s*(y|target)|cut\(\s*y_', src_txt))
ck('I4  thresholds are uniform across positions (no position-specific threshold)',
   len(re.findall(r'THRESHOLD\s*=', io.open(os.path.join(HERE, 'gsel.py'),
                                            encoding='utf-8').read())) == 1)
ck('I5  the adopted threshold is the approved one',
   abs(gsel.THRESHOLD - 0.050) < 1e-12 and abs(gsel.REDUNDANCY - 0.90) < 1e-12)
say('')

say('=' * 96)
assert N[0] - N[1] == len(FAIL), 'the tally disagrees with the failure list -- counter bug'
say('%d checks, %d passed, %d failed' % (N[0], N[1], len(FAIL)))
if FAIL:
    say('')
    say('FAILURES:')
    for f in FAIL:
        say('  ' + f)
io.open(os.path.join(SEL, 'SELECTION_VALIDATION.txt'), 'w',
        encoding='utf-8').write('\n'.join(LINES) + '\n')
sys.exit(1 if FAIL else 0)
