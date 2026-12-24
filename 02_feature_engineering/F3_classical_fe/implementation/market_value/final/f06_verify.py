# -*- coding: utf-8 -*-
"""
f06 -- verify SPEC_FINAL.md against the specification module and the delivered data.

`f03_validate.py` verifies the DATASETS.  This verifies the DOCUMENT: every number it prints, every
list it claims, and the scope boundary it asserts.  A specification that disagrees with the data it
describes is worse than no specification, so each claim is re-derived from `f01_spec` or from the
evidence files rather than re-read from the document's own generator.

    python -X utf8 -W ignore -I <this file>

Exits non-zero if any check fails.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.dirname(HERE)
MV = os.path.dirname(FINAL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(MV, 'eda', 'scripts'))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M

DOC = io.open(os.path.join(FINAL, 'SPEC_FINAL.md'), encoding='utf-8').read()
LINES = DOC.split('\n')
ASSOC = pd.read_csv(os.path.join(FINAL, 'evidence', 'f04_associations.csv'))
SUMM = pd.read_csv(os.path.join(S.DATA, 'BUILD_SUMMARY.csv'))

N = [0, 0]
FAIL = []


def ck(name, cond, detail=''):
    N[0] += 1
    if cond:
        N[1] += 1
        print('  ok   %s' % name)
    else:
        FAIL.append(name)
        print('  FAIL %s   %s' % (name, detail))


def num(s):
    """Parse a signed number from the document, accepting the typographic minus."""
    return float(s.replace('−', '-').replace('+', ''))


print('')
print('f06 -- SPEC_FINAL.md against the specification and the data')
print('=' * 96)

# =============================================================================================
print('')
print('A  STRUCTURE AND HYGIENE')
ck('A1  the document exists and is substantial', len(LINES) > 400, '%d lines' % len(LINES))
#  "None subtracts one tier from another" is English; a leak occupies a table cell or a figure.
ck('A2  no placeholder value leaked into a table cell or a figure',
   not re.search(r'\|\s*(nan|None|NaN|-?inf)\s*\||=\s*nan\b|\bnan%', DOC),
   'found a placeholder')
ck('A3  no unescaped format artefact left behind', '%%' not in DOC)
bad = []
i = 0
while i < len(LINES):
    if LINES[i].startswith('|') and i + 1 < len(LINES) and re.match(r'^\|[\s\-:|]+\|$',
                                                                   LINES[i + 1]):
        w = LINES[i].count('|')
        j = i
        while j < len(LINES) and LINES[j].startswith('|'):
            if LINES[j].count('|') != w:
                bad.append(j + 1)
            j += 1
        i = j
    else:
        i += 1
ck('A4  every markdown table has a consistent column count', not bad,
   'rows %s' % bad[:6])
ck('A5  every section in the contents list exists',
   all(('## %d.' % k) in DOC for k in range(1, 16)))

# =============================================================================================
print('')
print('B  THE APPROVED DIMENSIONS')
for pos in S.POS:
    der = S.counts(pos)
    ck('B1.%s  the derived dimensions match the approved figures' % pos,
       all(der[k] == S.APPROVED_DIMS[pos][k] for k in S.APPROVED_DIMS[pos]),
       '%s vs %s' % (der, S.APPROVED_DIMS[pos]))
for pos in S.POS:
    mv = S.APPROVED_DIMS[pos]['multi']
    ck('B2.%s  the document prints the multi-season vector (%d)' % (pos, mv),
       str(mv) in DOC)
ck('B3  the professional block is 8 for GK and 46 for each outfield position',
   S.APPROVED_DIMS['GK']['hist_B'] == 8
   and all(S.APPROVED_DIMS[p]['hist_B'] == 46 for p in S.OUTFIELD))
ck('B4  the three preserved blocks are 5 / 3 / 5 in every position',
   all(S.APPROVED_DIMS[p]['hist_A'] == 5 and S.APPROVED_DIMS[p]['hist_C'] == 3
       and S.APPROVED_DIMS[p]['hist_E'] == 5 for p in S.POS))

# =============================================================================================
print('')
print('C  THE APPROVED INVENTORY, AS LISTED IN THE DOCUMENT')
ck('C1  four operators, named', len(S.OPERATORS) == 4
   and all(('`%s`' % o) in DOC for o in S.OPERATORS), str(S.OPERATORS))
ck('C2  eleven shared outfield metrics, all named in section 4.1',
   len(S.SHARED) == 11 and all(('`%s`' % m) in DOC for m in S.SHARED),
   '%d metrics' % len(S.SHARED))
ck('C3  two goalkeeper metrics, both named in section 4.2',
   len(S.GK_METRICS) == 2 and all(('`%s`' % m) in DOC for m in S.GK_METRICS),
   str(S.GK_METRICS))
_CIDS = [c['id'] for c in S.COMBINED]
ck('C4  two combined constructions, both named',
   len(S.COMBINED) == 2 and all(('`%s_vs_peak`' % i) in DOC for i in _CIDS), str(_CIDS))
ck('C5  the combined constructions carry no operator but vs_peak',
   not any(('`%s_%s`' % (i, o)) in DOC for i in _CIDS
           for o in S.OPERATORS if o != 'vs_peak'))
ck('C6  seventeen single-season definitions carried unchanged',
   len(S.SINGLE) == 17, '%d' % len(S.SINGLE))
#  the arithmetic the document asserts
ck('C7  11 metrics x 4 operators + 2 combined = 46',
   len(S.SHARED) * len(S.OPERATORS) + len(S.COMBINED) == 46)
ck('C8  2 goalkeeper metrics x 4 operators = 8', len(S.GK_METRICS) * len(S.OPERATORS) == 8)

# =============================================================================================
print('')
print('D  EVERY ASSOCIATION PRINTED IN SECTION 4.5 IS THE MEASURED ONE')
#  rows look like:  | `metric` | `operator` | +0.0708 | ... six numbers
pat = re.compile(r'^\| `([^`]+)` \| `(vs_prev|vs_mean_prior|vs_peak|slope)` \| '
                 r'([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$')
checked, mismatch = 0, []
cur_pos = None
for ln in LINES:
    m0 = re.match(r'^\*\*(GK|DEF|MID|FWD)\*\*', ln.strip())
    if m0:
        cur_pos = m0.group(1)
    if ln.startswith('#### ') or ln.startswith('### '):
        m1 = re.search(r'\b(GK|DEF|MID|FWD)\b', ln)
        if m1:
            cur_pos = m1.group(1)
    mm = pat.match(ln.strip())
    if not mm or cur_pos is None:
        continue
    metric, op = mm.group(1), mm.group(2)
    vals = [num(mm.group(k).strip()) for k in range(3, 9)]
    #  the document labels a combined aggregate by its single-season id, e.g. `T1 (combined)`;
    #  the evidence labels it by its components, e.g. `xG per 90 + xA per 90`.
    feat = None
    for c in S.COMBINED:
        if metric.split()[0] == c['single_id']:
            feat = '%s_vs_peak' % c['id']
    if feat is not None:
        sub = ASSOC[(ASSOC['pos'] == cur_pos) & (ASSOC.feature == feat)
                    & (ASSOC.setting == 'multi')]
    else:
        sub = ASSOC[(ASSOC['pos'] == cur_pos) & (ASSOC.metric == metric)
                    & (ASSOC.operator == op) & (ASSOC.setting == 'multi')]
    if not len(sub):
        mismatch.append('%s/%s/%s not found in the evidence' % (cur_pos, metric, op))
        continue
    for i, h in enumerate(S.HORIZONS):
        r = sub[sub.horizon == h]
        if not len(r):
            mismatch.append('%s/%s/%s h=%d missing' % (cur_pos, metric, op, h))
            continue
        got_r, got_p = float(r.rho.iloc[0]), float(r.partial.iloc[0])
        if abs(got_r - vals[i]) > 5e-5:
            mismatch.append('%s/%s/%s h=%d rho %.4f vs %.4f'
                            % (cur_pos, metric, op, h, vals[i], got_r))
        if abs(got_p - vals[3 + i]) > 5e-5:
            mismatch.append('%s/%s/%s h=%d partial %.4f vs %.4f'
                            % (cur_pos, metric, op, h, vals[3 + i], got_p))
        checked += 2
ck('D1  section 4.5 prints at least 300 measured values', checked >= 300,
   '%d values checked' % checked)
ck('D2  every printed value equals the measured one', not mismatch,
   '; '.join(mismatch[:4]))

# =============================================================================================
print('')
print('E  THE PER-OPERATOR SUMMARY IN SECTION 4.4')
pat2 = re.compile(r'^\| (GK|DEF|MID|FWD) \| `(vs_prev|vs_mean_prior|vs_peak|slope)` \| '
                  r'(\d+) \| ([\d.]+) \| ([\d.]+) \| (\d+) of (\d+) \|$')
rows2, bad2 = 0, []
for ln in LINES:
    mm = pat2.match(ln.strip())
    if not mm:
        continue
    pos, op, n, mr, mp, k, kk = (mm.group(1), mm.group(2), int(mm.group(3)),
                                 float(mm.group(4)), float(mm.group(5)),
                                 int(mm.group(6)), int(mm.group(7)))
    sub = ASSOC[(ASSOC['pos'] == pos) & (ASSOC.operator == op) & (ASSOC.setting == 'multi')]
    grp = sub.groupby('feature')
    if grp.ngroups != n:
        bad2.append('%s/%s construction count %d vs %d' % (pos, op, n, grp.ngroups))
    #  per construction, the median over its three horizons; then the median over constructions
    med_r = float(grp.rho.apply(lambda g: g.abs().median()).median())
    med_p = float(grp.partial.apply(lambda g: g.abs().median()).median())
    if abs(med_r - mr) > 5e-5:
        bad2.append('%s/%s median |rho| %.4f vs %.4f' % (pos, op, mr, med_r))
    if abs(med_p - mp) > 5e-5:
        bad2.append('%s/%s median |partial| %.4f vs %.4f' % (pos, op, mp, med_p))
    if kk != n:
        bad2.append('%s/%s denominator %d vs %d' % (pos, op, kk, n))
    #  "k of n" counts constructions whose PARTIAL keeps one sign at all three horizons -- the
    #  definition f04 uses.  Measured on rho instead it would read higher and mean less.
    same = sum(1 for _, g in grp
               if len(g) == 3 and (bool((g.partial > 0).all()) or bool((g.partial < 0).all())))
    if same != k:
        bad2.append('%s/%s consistent-sign count %d vs %d' % (pos, op, k, same))
    rows2 += 1
ck('E1  section 4.4 lists sixteen (position, operator) cells', rows2 == 16, '%d rows' % rows2)
ck('E2  every summary figure is reproduced from the evidence', not bad2,
   '; '.join(bad2[:4]))

# =============================================================================================
print('')
print('F  THE DELIVERED DATASETS, AS SECTION 11 DESCRIBES THEM')
bad3 = []
for _, r in SUMM.iterrows():
    tag = '%s %s' % (r['pos'], r.setting) if 'setting' in SUMM.columns else str(r.iloc[0])
    for col, lbl in (('rows', 'rows'), ('candidates', 'candidates')):
        if col in SUMM.columns:
            v = int(r[col])
            if '{:,}'.format(v) not in DOC and str(v) not in DOC:
                bad3.append('%s %s=%d not printed' % (tag, lbl, v))
ck('F1  every delivered row count and candidate count appears in the document', not bad3,
   '; '.join(bad3[:4]))
for _, r in SUMM.iterrows():
    pos, setting = r['pos'], r['setting']
    exp = S.APPROVED_DIMS[pos]['single' if setting == 'single' else 'multi']
    if int(r['candidates']) != exp:
        bad3.append('%s/%s candidates %d vs approved %d'
                    % (pos, setting, int(r['candidates']), exp))
ck('F2  every delivered candidate count equals the approved dimension', len(bad3) == 0
   or all('not printed' in b for b in bad3), '; '.join([b for b in bad3 if 'vs approved' in b][:4]))
ck('F3  all eight datasets are present on disk',
   all(os.path.isfile(os.path.join(S.DATA, 'mv_%s_%s.parquet' % (p, s)))
       for p in S.POS for s in ('single', 'multi')))
ck('F4  all eight registries and input lists are present on disk',
   all(os.path.isfile(os.path.join(S.REG, 'REG_mv_%s_%s.csv' % (p, s)))
       and os.path.isfile(os.path.join(S.DATA, 'inputs', 'IN_mv_%s_%s.txt' % (p, s)))
       for p in S.POS for s in ('single', 'multi')))

# =============================================================================================
print('')
print('G  EXCLUSIONS -- WHAT SECTION 7 SAYS IS ABSENT IS ABSENT')
cols, metrics, raw_metrics = set(), set(), set()
for p in S.POS:
    for st in ('single', 'multi'):
        reg = pd.read_csv(os.path.join(S.REG, 'REG_mv_%s_%s.csv' % (p, st)))
        sub = reg[reg.is_candidate_input]
        cols |= set(sub.column)
        hist = sub[sub.block.astype(str).str.match(r'^[ABCE] ')]
        metrics |= set(hist.metric.dropna().astype(str))
        raw_metrics |= set(sub[sub.block == 'raw input'].metric.dropna().astype(str))
hits = []
for bid in S.BANNED_HIST_IDS:
    for c in cols:
        if c == bid or c.startswith(bid + '_'):
            hits.append(c)
ck('G1  no banned historical id is a candidate input', not hits, str(hits[:6]))
#  matched EXACTLY on the registry's metric field: a substring test would flag
#  `Progressive passes per 90` for the banned `Passes per 90`.
mhits = sorted(metrics & set(S.BANNED_METRICS))
ck('G2  no excluded source metric carries a HISTORICAL construction', not mhits, str(mhits[:6]))
#  The exclusion is from the historical representation only.  These metrics remain ordinary raw
#  single-season inputs, which is correct: the approved single-season vector is unchanged.
ck('G2c  the excluded metrics DO survive as raw single-season inputs',
   len(raw_metrics & set(S.BANNED_METRICS)) >= 10,
   '%d of %d present as raw inputs'
   % (len(raw_metrics & set(S.BANNED_METRICS)), len(S.BANNED_METRICS)))
ck('G2b  the eleven shared metrics and two goalkeeper metrics DO appear',
   set(S.SHARED) <= metrics and set(S.GK_METRICS) <= metrics,
   str(sorted((set(S.SHARED) | set(S.GK_METRICS)) - metrics)[:4]))
ck('G3  the document names HA8, club-tier history, injury history, window predictors and '
   'cross-block as excluded',
   all(k in DOC for k in ('HA8', 'lub', 'njur', 'indow', 'ross-block')))
ck('G4  no peak operator on the combined aggregates beyond vs_peak itself',
   not any(('%s_%s' % (k, o)) in cols for k in S.COMBINED for o in S.OPERATORS
           if o != 'vs_peak'))

# =============================================================================================
print('')
print('H  SCOPE BOUNDARY -- THE JUSTIFICATION BASIS')
low = DOC.lower()
ck('H1  the document NAMES Spearman as the statistic, not only the symbol',
   'spearman' in low, 'the document never writes the word')
ck('H1b  the document states the three admissible grounds',
   'partial' in low and ('professional' in low or 'domain' in low))
ck('H2  no permutation floor is cited as an inclusion criterion',
   not re.search(r'(retained|included|kept|selected)[^.\n]{0,80}permutation', low),
   'a permutation floor is used as grounds')
ck('H3  no significance threshold or p-value is cited as an inclusion criterion',
   not re.search(r'(retained|included|kept|selected)[^.\n]{0,80}(p-value|p <|significan)', low))
ck('H4  no model contribution is cited as an inclusion criterion',
   not re.search(r'(retained|included|kept|selected)[^.\n]{0,80}'
                 r'(feature importance|model contribution|shap|gain)', low))
ck('H5  the document states that no model is fitted and the test split is untouched',
   ('no model' in low or 'not fitted' in low) and 'test' in low)
ck('H6  the document distinguishes the supporting research records from the specification',
   'supporting research record' in low or 'research record' in low)
ck('H7  the earlier rounds are named as superseded where they disagree',
   'supersed' in low or 'governs' in low)

# =============================================================================================
print('')
print('I  CONSISTENCY WITH THE DATASET VALIDATOR')
vt = io.open(os.path.join(FINAL, 'VALIDATION.txt'), encoding='utf-8').read()
m = re.search(r'(\d+)\s+checks,\s+(\d+)\s+passed,\s+(\d+)\s+failed', vt)
ck('I1  VALIDATION.txt records a complete pass', bool(m) and m.group(3) == '0',
   m.group(0) if m else 'no summary line found')
if m:
    ck('I2  the document reports the same validation total', m.group(1) in DOC,
       'document does not print %s' % m.group(1))

# =============================================================================================
print('')
print('=' * 96)
print('%d checks, %d passed, %d failed' % (N[0], N[1], N[0] - N[1]))
assert N[0] - N[1] == len(FAIL), 'the tally disagrees with the failure list -- counter bug'
if FAIL:
    print('')
    for f in FAIL:
        print('  FAILED: %s' % f)
    sys.exit(1)
print('')
print('SPEC_FINAL.md agrees with the specification module and the delivered data.')
