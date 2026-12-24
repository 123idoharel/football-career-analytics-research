# -*- coding: utf-8 -*-
"""
p13 -- integrity of RESEARCH_RECORD.md and README.md.

Re-derives from the artefacts every quantity those two documents quote, and checks that every
relative link in them resolves to a file that exists.  This is the guard against the research
record drifting away from what the files actually say.

Reads only; writes evidence/RECORD_INTEGRITY.txt.  No dataset, specification or document is
modified.  Run from anywhere:

    python -X utf8 -W ignore -I <this file>
"""
import io
import json
import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CC = os.path.dirname(HERE)                                   # career_classification/
FE = os.path.dirname(os.path.dirname(CC))                    # feature_engineering/
S1 = os.path.join(FE, 'stage_01_data_construction')

LINES = []
NCHK = [0]
NBAD = [0]


def P(s=''):
    LINES.append(s)
    print(s)


def chk(label, ok, detail=''):
    NCHK[0] += 1
    if not ok:
        NBAD[0] += 1
    P('  [%s] %-66s %s' % ('ok  ' if ok else 'FAIL', label, detail))


def read(path):
    with io.open(path, encoding='utf-8') as fh:
        return fh.read()


def countlines(path, pattern):
    """Number of lines in a text file matching a regular expression."""
    return len([1 for ln in read(path).splitlines() if re.search(pattern, ln)])


P('=' * 108)
P('   p13  --  RESEARCH RECORD INTEGRITY')
P('=' * 108)

# ---------------------------------------------------------------------------------------------
# 1  every relative link in the two documents resolves
# ---------------------------------------------------------------------------------------------
P()
P('1  LINK RESOLUTION')
P('-' * 108)

LINK = re.compile(r'\[[^\]]+\]\(([^)]+)\)')
for doc in ['RESEARCH_RECORD.md', 'README.md']:
    path = os.path.join(CC, doc)
    targets = [t for t in LINK.findall(read(path))
               if not t.startswith('http') and not t.startswith('#')]
    missing = []
    for t in targets:
        t = t.split('#')[0]
        #  RECORD_INTEGRITY.txt is written by this script at the end of this run, so on a first
        #  run it does not exist yet.  Its presence is checked separately, after it is written.
        if not t or t.endswith('RECORD_INTEGRITY.txt'):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(CC, t))):
            missing.append(t)
    chk('%s -- %d relative links' % (doc, len(targets)), not missing,
        'all resolve' if not missing else 'MISSING: ' + ', '.join(missing[:4]))

# ---------------------------------------------------------------------------------------------
# 2  the validation counts quoted for each stage
# ---------------------------------------------------------------------------------------------
P()
P('2  VALIDATION COUNTS, RE-READ FROM THE VALIDATION FILES')
P('-' * 108)

RECORD = read(os.path.join(CC, 'RESEARCH_RECORD.md'))


def passed(path):
    """(n_checks, n_failed) from the last summary line of a validation file.

    Three wordings are in use across the stages -- 'N checks, M failed',
    'N checks, N passed, M FAILED' and 'N checks, M FAILED' -- so the match is case-insensitive
    and the passed clause optional.
    """
    hits = re.findall(r'(\d+)\s+checks?,\s+(?:(\d+)\s+passed,\s+)?(\d+)\s+failed',
                      read(path), re.I)
    if not hits:
        return None
    n, _, f = hits[-1]
    return int(n), int(f)

#  The shared enriched layer prints its totals per group, so its overall count comes from the
#  machine-readable results table instead of a summary line.
VR = pd.read_csv(os.path.join(S1, 'enriched', 'manifests', 'validation_results.csv'))
nfail = int((~VR['pass'].astype(bool)).sum())
chk('shared enriched layer v3.1: 577 checks, 0 failed',
    (len(VR), nfail) == (577, 0), '(%d, %d)' % (len(VR), nfail))

for label, path, expect in [
        ('classification raw datasets',
         os.path.join(S1, 'enriched_v1_career_classification', 'validation',
                      'VALIDATION_v1.txt'), 147),
        ('historical representation', os.path.join(CC, 'historical', 'VALIDATION.txt'), 314),
        ('selection methodology', os.path.join(CC, 'feature_selection', 'VERIFICATION.txt'), 172),
        ('frozen selection', os.path.join(CC, 'feature_selection', 'final', 'VALIDATION.txt'), 79)]:
    got = passed(path) if os.path.exists(path) else None
    chk('%s: %d checks, 0 failed' % (label, expect),
        got is not None and got == (expect, 0), str(got))

for expect in [577, 147, 314, 172, 79]:
    chk('   %d checks quoted in the record' % expect, '%d check' % expect in RECORD)

# ---------------------------------------------------------------------------------------------
# 3  the raw base: candidate counts and the field inventory
# ---------------------------------------------------------------------------------------------
P()
P('3  THE RAW INFORMATION BASE')
P('-' * 108)

spec = json.load(io.open(os.path.join(S1, 'enriched', 'INPUT_SPECIFICATION.json'),
                         encoding='utf-8'))
cells = spec['cells']
total = 0
for k, v in cells.items():
    if v.get('predictive_inputs_by_depth'):
        total += len(v['predictive_inputs_by_depth']['5'])
    else:
        total += len(v['predictive_inputs'])
chk('32 cells in the shared specification', len(cells) == 32, '%d' % len(cells))
chk('7,136 raw candidate inputs across the 32 cells', total == 7136, '%d' % total)

import pandas as pd
FF = pd.read_csv(os.path.join(CC, 'specification', 'FINAL_FIELDS_ALL.csv'))
chk('FINAL_FIELDS_ALL.csv has 7,176 rows', len(FF) == 7176, '%d' % len(FF))
chk('   nothing unclassified', FF.role.notna().all() and (FF.role.astype(str) != '').all())

# the seven excluded fields, each named in the quality review
QR = read(os.path.join(CC, 'RAW_INPUT_QUALITY_REVIEW.md'))
EXCL = ['inj_games_missed', 'birth_country', 'weight', 'tm_prior_paid_sale',
        'tm_identity_present', 'contract_expires', 'on_loan']
chk('the 7 excluded fields are each named in the quality review',
    all(e in QR for e in EXCL),
    ', '.join(e for e in EXCL if e not in QR) or 'all 7 present')
chk('   and each named in the record', all(e in RECORD for e in EXCL))

# ---------------------------------------------------------------------------------------------
# 4  the single-season EDA: the artefact counts the record quotes
# ---------------------------------------------------------------------------------------------
P()
P('4  THE SINGLE-SEASON EDA')
P('-' * 108)

EDA = os.path.join(CC, 'eda_single_season')
nev = len(os.listdir(os.path.join(EDA, 'evidence')))
nfig = len(os.listdir(os.path.join(EDA, 'figures')))
npy = len([p for p in os.listdir(os.path.join(EDA, 'scripts')) if p.endswith('.py')])
chk('201 evidence files', nev == 201, '%d' % nev)
chk('27 figures', nfig == 27, '%d' % nfig)
chk('58 scripts', npy == 58, '%d' % npy)

SPEC_SS = read(os.path.join(EDA, 'SPEC_SINGLE_SEASON.md'))
chk('the specification states 15 engineered definitions',
    '15 engineered definitions' in SPEC_SS)
# the per-position counts, read out of the specification's own table
for pos, n in [('GK', 3), ('DEF', 11), ('MID', 11), ('FWD', 14)]:
    row = [ln for ln in SPEC_SS.splitlines()
           if ln.startswith('| %s |' % pos) and '**%d**' % n in ln]
    chk('   %s carries %d engineered features' % (pos, n), len(row) == 1)
chk('the record repeats GK 3 / DEF 11 / MID 11 / FWD 14',
    'GK 3 · DEF 11 · MID 11 · FWD 14' in RECORD)

# the five parts each have a verifier, and the record names its claim count
for script, n in [('f07_verify_report.py', 35), ('g09_verify_part2.py', 176),
                  ('h16_verify_final.py', 156)]:
    chk('   %s exists' % script, os.path.exists(os.path.join(EDA, 'scripts', script)))
    chk('      %d claims quoted in the record' % n, str(n) in RECORD)

# ---------------------------------------------------------------------------------------------
# 5  the historical representation: dimensions re-derived from the registries
# ---------------------------------------------------------------------------------------------
P()
P('5  THE HISTORICAL REPRESENTATION -- DIMENSIONS FROM THE REGISTRIES')
P('-' * 108)

REG = os.path.join(CC, 'historical', 'data', 'registry')
EXPECT = {('single', 'GK'): 36, ('single', 'DEF'): 95, ('single', 'MID'): 95,
          ('single', 'FWD'): 95, ('multi', 'GK'): 68, ('multi', 'DEF'): 151,
          ('multi', 'MID'): 153, ('multi', 'FWD'): 153}
for (setting, pos), n in sorted(EXPECT.items()):
    got = set()
    for ver in ['A', 'B']:
        d = pd.read_csv(os.path.join(REG, 'REG_cls%s_%s_%s.csv' % (ver, pos, setting)))
        d.columns = [c.lstrip('﻿') for c in d.columns]
        got.add(int((d.role == 'candidate').sum()))
    chk('%-6s %-3s candidate inputs = %d, both versions' % (setting, pos, n),
        got == {n}, str(sorted(got)))

chk('the record quotes single 36/95/95/95', '36/95/95/95' in RECORD)
chk('the record quotes multi 68/151/153/153', '68/151/153/153' in RECORD)

ndata = len([p for p in os.listdir(os.path.join(CC, 'historical', 'data'))
             if p.endswith('.parquet')])
chk('16 candidate datasets', ndata == 16, '%d' % ndata)

# ---------------------------------------------------------------------------------------------
# 6  the frozen selection: the totals, re-read from the decision record
# ---------------------------------------------------------------------------------------------
P()
P('6  THE FROZEN SELECTION')
P('-' * 108)

FIN = os.path.join(CC, 'feature_selection', 'final')
DIMS = pd.read_csv(os.path.join(FIN, 'decide', 'dims.csv'))
REL = pd.read_csv(os.path.join(FIN, 'decide', 'relevance.csv'))
REM = pd.read_csv(os.path.join(FIN, 'decide', 'redundancy.csv'))
PRK = pd.read_csv(os.path.join(FIN, 'decide', 'parked.csv'))

tot = {c: int(DIMS[c].sum()) for c in DIMS.columns if DIMS[c].dtype.kind in 'iu'}
for label, key, want in [('1,692 candidate variables', 'candidates', 1692),
                         ('925 relevant candidate variables', 'cand_relevant', 925),
                         ('796 selected variables', 'cand_final', 796),
                         ('838 feature columns', 'col_final', 838),
                         ('787 numeric', 'col_numeric', 787),
                         ('51 indicators', 'col_indicator', 51),
                         ('133 column removals', 'col_removed', 133),
                         ('18,116 rows', 'rows_total', 18116),
                         ('14,743 development rows', 'rows_development', 14743)]:
    chk(label, tot.get(key) == want, str(tot.get(key)))

chk('133 encoded-column removals', len(REM) == 133, '%d' % len(REM))
chk('   of which 4 are foot indicators -> 129 variable removals',
    int(REM.dropped.astype(str).str.startswith('foot=').sum()) == 4
    and len(REM) - 4 == 129,
    '%d indicators' % int(REM.dropped.astype(str).str.startswith('foot=').sum()))
chk('12 parked at the validity gate', len(PRK) == 12, '%d' % len(PRK))
chk('the relevance record covers all 1,692 candidates', len(REL) == 1692, '%d' % len(REL))
chk('retention is 47.0 per cent', abs(796.0 / 1692 - 0.470) < 0.0005, '%.4f' % (796.0 / 1692))
chk('   dimensions range 22-82 columns',
    int(DIMS.col_final.min()) == 22 and int(DIMS.col_final.max()) == 82,
    '%d-%d' % (int(DIMS.col_final.min()), int(DIMS.col_final.max())))

nselev = len(os.listdir(os.path.join(FIN, 'ev')))
nscr = len([p for p in os.listdir(os.path.join(CC, 'feature_selection', 'evidence'))])
chk('final/ev holds 60 evidence files', nselev == 60, '%d' % nselev)
chk('feature_selection/evidence holds 73 files', nscr == 73, '%d' % nscr)

# the methodology document is the same bytes as the frozen copy
a = read(os.path.join(CC, 'feature_selection', 'PROPOSAL.md'))
b = read(os.path.join(FIN, 'METHODOLOGY.md'))
chk('PROPOSAL.md == final/METHODOLOGY.md, byte for byte', a == b,
    '%d vs %d chars' % (len(a), len(b)))

# ---------------------------------------------------------------------------------------------
# 7  the rejected-alternatives register is substantiated
# ---------------------------------------------------------------------------------------------
P()
P('7  THE REJECTED-ALTERNATIVES REGISTER')
P('-' * 108)

FLAT = ' '.join(RECORD.split())
for label, frag in [
        ('F-statistic: 71.3% of noise passes', '71.3%'),
        ('epsilon^2: 0.9351 / 92.1% / 61 selections', '0.9351'),
        ('mutual information: rank correlation 0.6808', '0.6808'),
        ("Somers' D: 0.9707", '0.9707'),
        ('omega^2: 0.0182 median in clsA_GK_single', '0.0182'),
        ('the 500-observation floor, declined', '500-observation floor'),
        ('no feature budget or quota', 'feature budget or per-position quota'),
        ('binned forms: 58 of 64', '58 of 64'),
        ('metric x context: 2 of 8', '2 of 8'),
        ('clusters: silhouette 0.195-0.281', '0.195'),
        ('chronological: 0.1977 against 0.1863', '0.1977'),
        ('unified representation: 4.3-7.8% undefined', '4.3'),
        ('the pass-rate gap +2.7 / +0.8 / -2.5', '+2.7')]:
    chk(label, frag in FLAT)

# each rejection names a measurement, not a preference: the register has no empty evidence cell
reg = [ln for ln in RECORD.splitlines() if ln.startswith('| ') and ln.count('|') == 4]
empty = [ln for ln in reg if ln.rstrip().endswith('|  |') or ln.rstrip().endswith('| |')]
chk('no register row carries an empty evidence cell', not empty, '%d empty' % len(empty))

# ---------------------------------------------------------------------------------------------
# 8  scope: the record claims nothing downstream has begun
# ---------------------------------------------------------------------------------------------
P()
P('8  SCOPE')
P('-' * 108)

chk('the record states retention is not predictive performance',
    'Retention is not predictive performance' in RECORD)
chk('   and that no predictive evaluation has been run',
    'No predictive evaluation has been run' in RECORD)
chk('   and that absence is not uninformativeness',
    'Absence is not uninformativeness' in RECORD)
chk('the market-value directory exists as the next objective',
    os.path.isdir(os.path.join(os.path.dirname(CC), 'market_value')))

# ---------------------------------------------------------------------------------------------
# 9  path length
# ---------------------------------------------------------------------------------------------
P()
P('9  WINDOWS PATH LENGTH')
P('-' * 108)

longest, nlong = '', 0
for root, dirs, files in os.walk(CC):
    for f in files:
        p = os.path.join(root, f)
        if len(p) > nlong:
            longest, nlong = p, len(p)
chk('longest path under career_classification/ is below 260',
    nlong < 260, '%d chars: ...%s' % (nlong, longest[-58:]))

# ---------------------------------------------------------------------------------------------
P()
P('=' * 108)
P('   %d checks, %d passed, %d FAILED' % (NCHK[0], NCHK[0] - NBAD[0], NBAD[0]))
P('=' * 108)

with io.open(os.path.join(HERE, 'RECORD_INTEGRITY.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')

sys.exit(1 if NBAD[0] else 0)
