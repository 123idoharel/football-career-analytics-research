# -*- coding: utf-8 -*-
"""
J08 -- RE-ASSERTS EVERY NUMBER PROPOSAL_44.md PRINTS

Organised by the reviewer's own section numbering so a claim in the document can be traced to the
check that proves it. Every expectation here is a MEASURED value copied back after the measurement
ran; where one was guessed it failed and was corrected, which is the only reason this file is
worth running.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, EDA, POS, VER, Out, load, metrics, fmt
from _c44 import SPECS, BY_ID, NEW_IDS, CAT_NAME, definable, positions_for, available

O = Out('j08_verify_proposal.txt')
O.head('J08 -- VERIFICATION OF THE CONSOLIDATED PROPOSAL')

CK, FAIL = [], []


def ck(name, got, want, tol=0.0):
    ok = (abs(float(got) - float(want)) <= tol) if isinstance(want, (int, float, np.floating)) \
        and isinstance(got, (int, float, np.integer, np.floating)) else (got == want)
    CK.append((name, got, want, ok))
    if not ok:
        FAIL.append((name, got, want))
    return ok


PW = pd.read_csv(os.path.join(EV, 'j01_part_whole.csv'), encoding='utf-8-sig')
DU = pd.read_csv(os.path.join(EV, 'j01_duel_complementarity.csv'), encoding='utf-8-sig')
F74 = pd.read_csv(os.path.join(EV, 'j01_f074.csv'), encoding='utf-8-sig')
ZU = pd.read_csv(os.path.join(EV, 'j01_zero_undefined.csv'), encoding='utf-8-sig')
INC = pd.read_csv(os.path.join(EV, 'j02_incremental.csv'), encoding='utf-8-sig')
ESD = pd.read_csv(os.path.join(EV, 'j03_effect_sizes.csv'), encoding='utf-8-sig')
CCD = pd.read_csv(os.path.join(EV, 'j03_constituents.csv'), encoding='utf-8-sig')
GSD = pd.read_csv(os.path.join(EV, 'j03_group_summaries.csv'), encoding='utf-8-sig')
FT = pd.read_csv(os.path.join(EV, 'j04_formal_test.csv'), encoding='utf-8-sig')
SPR = pd.read_csv(os.path.join(EV, 'j04_spread.csv'), encoding='utf-8-sig')
SPC = pd.read_csv(os.path.join(EV, 'j04_tier_spacing.csv'), encoding='utf-8-sig')
QD = pd.read_csv(os.path.join(EV, 'j05_quadratic.csv'), encoding='utf-8-sig')
DIM = pd.read_csv(os.path.join(EV, 'j07_dimensions.csv'), encoding='utf-8-sig')
INC_C = INC[INC.scope == 'components']
INC_B = INC[INC.scope == 'broad_block']
DOC = open(os.path.join(EDA, 'PROPOSAL_44.md'), encoding='utf-8').read()

# ------------------------------------------------------------------ the approval list
O.head('A. THE APPROVAL LIST IS REPRODUCED EXACTLY')
ck('44 candidates', len(SPECS), 44)
ck('two are new', len(NEW_IDS), 2)
ck('NEW1 is minutes x league tier', BY_ID['NEW1']['formula'], 'minutes x tier')
ck('NEW2 is age squared', BY_ID['NEW2']['formula'], '(age) ^ 2')
for cat, n in [(1, 3), (2, 9), (3, 11), (4, 5), (5, 2), (6, 4), (7, 3), (9, 1), (10, 4), (11, 2)]:
    ck('category %d has %d candidates' % (cat, n),
       sum(1 for s in SPECS if s['cat'] == cat), n)
ck('category 8 is empty (no new log representations)',
   sum(1 for s in SPECS if s['cat'] == 8), 0)
ck('3+9+11+5+2+4+3+1+4+2 = 44', 3 + 9 + 11 + 5 + 2 + 4 + 3 + 1 + 4 + 2, 44)
ck('definable candidate-cells',
   sum(1 for s in SPECS for v in VER for p in POS if definable(s, v, p)), 278)
# the reviewer's own instructions, as scope guards
ck('no leading-metric template survives',
   sum(1 for s in SPECS if 'leading' in s['formula'].lower()), 0)
ck('no logarithm anywhere in the pool',
   sum(1 for s in SPECS if 'log' in s['formula'].lower()), 0)
ck('no derived injury feature',
   sum(1 for s in SPECS if any('inj' in c for c in s['comps'])), 0)
ck('no percentile or quantile construction',
   sum(1 for s in SPECS if any(k in s['formula'].lower()
                               for k in ('percentile', 'quantile', 'rank', 'quartile'))), 0)
ck('pos is not a feature', sum(1 for s in SPECS if 'pos' == s['formula'].strip()), 0)
ck('tier_best appears nowhere', 1 if 'tier_best' not in str(SPECS) else 0, 1)
ck('weight appears nowhere', sum(1 for s in SPECS if 'weight' in s['comps']), 0)

# ------------------------------------------------------------------ positions
O.head('B. APPLICABLE POSITIONS ARE COMPUTED FROM THE VOCABULARY, NOT ASSERTED')
ck('GK has no Duels per 90', 1 if 'Duels per 90' not in available('classification_B', 'GK') else 0,
   1)
ck('GK HAS Passes per 90', 1 if 'Passes per 90' in available('classification_B', 'GK') else 0, 1)
ck('GK HAS Forward passes per 90',
   1 if 'Forward passes per 90' in available('classification_B', 'GK') else 0, 1)
ck('F024 is goalkeeper-definable', 'GK' in positions_for(BY_ID['F024']), True)
ck('F035 is goalkeeper-definable', 'GK' in positions_for(BY_ID['F035']), True)
ck('F036 is goalkeeper-definable', 'GK' in positions_for(BY_ID['F036']), True)
ck('F005 is NOT goalkeeper-definable', 'GK' in positions_for(BY_ID['F005']), False)
ck('F052 is DEF and MID only', ','.join(positions_for(BY_ID['F052'])), 'DEF,MID')
ck('F015 is forwards only', ','.join(positions_for(BY_ID['F015'])), 'FWD')
ck('F018 is goalkeepers only', ','.join(positions_for(BY_ID['F018'])), 'GK')
ck('NEW2 applies to all four', len(positions_for(BY_ID['NEW2'])), 4)

# ------------------------------------------------------------------ validity
O.head('C. VALIDITY (reviewer section 4, and the two named ratios)')
sh = PW[PW.semantic_class == 'part-whole']
ck('9 composition shares have zero excesses',
   int((sh[sh.id != 'F044'].excesses == 0).sum()), 9)
ck('composition-share player-seasons tested',
   int(sh[sh.id != 'F044'].rows.sum()), 40182)
ck('F046 has zero excesses', int(PW[PW.id == 'F046'].excesses.iloc[0]), 0)
ck('F044 fails its bound', int(PW[PW.id == 'F044'].excesses.iloc[0]), 62)
ck('F074 fails its bound', int(PW[PW.id == 'F074'].excesses.iloc[0]), 114)
ck('F075 exceeds 1 as designed', int(PW[PW.id == 'F075'].excesses.iloc[0]), 1476)
ck('F077 exceeds 1 as designed', int(PW[PW.id == 'F077'].excesses.iloc[0]), 1431)
ck('overperformance ratios are NOT marked as failing',
   int(PW[PW.id.isin(['F075', 'F077'])].fails_bound.sum()), 0)
ck('F074 zero-denominator-with-positive-numerator rows',
   int(F74.kp_zero_xa_pos.sum()), 116)
ck('duel shares do not sum to 1 anywhere',
   1 if DU.max_oda.max() < 1.0 else 0, 1)
ck('mean off+def+aerial share of duels', round(float(DU.mean_oda.mean()), 3), 0.841, 0.002)
ck('max off+def+aerial share in any cell', round(float(DU.max_oda.max()), 3), 0.944, 0.002)
ck('rho(off share, def share) is strong ONLY for MID',
   1 if (DU[DU.pos == 'MID'].rho_off_def.max() < -0.8
         and DU[DU.pos != 'MID'].rho_off_def.min() > -0.35) else 0, 1)

# ------------------------------------------------------------------ incremental
O.head('D. INCREMENTAL CONTRIBUTION (reviewer section 3)')
ck('component-scope cells', len(INC_C), 262)
ck('broad-block cells', len(INC_B), 176)
ck('262 = 278 definable minus the 16 pos_list cells', 278 - 16, 262)
ck('delta AUC positive', int((INC_C.delta > 0).sum()), 103)
ck('exceeding the random-column null', int(INC_C.beats_null.sum()), 204)
ck('exceeding its 95th percentile', int(INC_C.beats_null_p95.sum()), 28)
ck('the null itself is NEGATIVE', 1 if INC_C.null_mean.mean() < 0 else 0, 1)
ck('mean null', round(float(INC_C.null_mean.mean()), 5), -0.00789, 0.0002)
ck('F002 has no incremental test', int((INC_C.id == 'F002').sum()), 0)
ck('F003 has no incremental test', int((INC_C.id == 'F003').sum()), 0)
ck('42 candidates were testable', INC_C.id.nunique(), 42)
ck('F052 leads the broad-block test',
   INC_B.groupby('id').excess.mean().idxmax(), 'F052')
ck('F052 broad-block delta is positive',
   1 if INC_B[INC_B.id == 'F052'].delta.mean() > 0 else 0, 1)

# ------------------------------------------------------------------ evidence
O.head('E. EFFECT SIZES AND POWER (reviewer section 2)')
ck('effect-size tests', len(ESD), 834)
ck('278 cells x 3 contrasts', 278 * 3, 834)
for c, n in [('Reg|Eli', 278), ('Reg|Sup', 278), ('Eli|Sup', 278)]:
    ck('%s tests' % c, int((ESD.contrast == c).sum()), n)
es = ESD[ESD.contrast == 'Eli|Sup']
ck('Elite|Superstar underpowered nulls',
   int(((~es.powered) & (~es.established)).sum()), 242)
ck('Elite|Superstar median detectable delta', round(float(es.mde.median()), 3), 0.371, 0.002)
ck('group-summary cells', len(GSD), 278)
mu = GSD[(GSD.med_Elite > GSD.med_Regular) & (GSD.med_Superstar > GSD.med_Elite)]
md = GSD[(GSD.med_Elite < GSD.med_Regular) & (GSD.med_Superstar < GSD.med_Elite)]
ck('monotone rising cells', len(mu), 114)
ck('monotone falling cells', len(md), 51)
ck('non-monotone cells', 278 - len(mu) - len(md), 113)
ck('non-monotone is a MINORITY, not a majority',
   1 if (278 - len(mu) - len(md)) < 139 else 0, 1)
ck('volume x efficiency constituents are mostly independent',
   1 if CCD[CCD.id.isin(['F006', 'F027', 'F028', 'F097'])].rho.abs().mean() < 0.3 else 0, 1)
# 9, not 2: the constituent measurement was extended from the 20 share/volume pairs to ALL 37
# two-component candidates, because element 1 is required for every one of the 44.
ck('candidates with a measured constituent relationship', CCD.id.nunique(), 37)
ck('candidates whose constituents are near-substitutes',
   int(CCD.groupby('id').rho.mean().abs().gt(0.7).sum()), 9)
ck('F013 constituents are nearly the same quantity',
   round(float(CCD[CCD.id == 'F013'].rho.mean()), 3), 0.942, 0.002)

# ------------------------------------------------------------------ interactions
O.head('F. WHY MULTIPLICATION (reviewer section 6)')
ck('formal-test cells', len(FT), 32)
ck('four interactions x 8 cells', 4 * 8, 32)
for cid in ['F007', 'F008', 'F039', 'NEW1']:
    g = FT[FT.id == cid]
    ck('%s positive excess in most cells' % cid, 1 if (g.excess > 0).sum() >= 6 else 0, 1)
ck('stratified cells measurable', len(SPR), 12)
ck('stratified cells with a disjoint level pair', int((SPR.disjoint_pairs > 0).sum()), 1)
ck('the stratified evidence is therefore NOT established',
   1 if int((SPR.disjoint_pairs > 0).sum()) <= 2 else 0, 1)
ck('tier 1 is the strongest tier',
   1 if SPC.r1.mean() > max(SPC.r2.mean(), SPC.r3.mean(), SPC.r4.mean()) else 0, 1)
s12 = float(SPC.step12.abs().mean())
srest = float(np.nanmean(SPC[['step23', 'step34']].abs().values.ravel()))
ck('tier 1->2 step', round(s12, 4), 0.0766, 0.0005)
ck('later steps', round(srest, 4), 0.0213, 0.0005)
ck('the first step is about 3.6x the later ones', round(s12 / srest, 1), 3.6, 0.1)
ck('mean Superstar rate at tier 1', round(float(SPC.r1.mean()), 3), 0.126, 0.002)
ck('mean Superstar rate at tier 2', round(float(SPC.r2.mean()), 3), 0.050, 0.002)

# ------------------------------------------------------------------ quadratics
O.head('G. NON-LINEARITY (reviewer section 10)')
ck('quadratic cells', len(QD), 14)
ck('cells clearing the null 95th percentile', int(QD.beats_p95.sum()), 8)
ck('F015 clears in both versions', int(QD[QD.id == 'F015'].beats_p95.sum()), 2)
ck('F017 clears in both versions', int(QD[QD.id == 'F017'].beats_p95.sum()), 2)
ck('F015 is convex INCREASING, not an optimum',
   int((QD[QD.id == 'F015'].curve_shape == 'convex increasing').sum()), 2)
ck('F015 mass below the vertex is tiny',
   1 if QD[QD.id == 'F015'].mass_below_vertex.max() < 0.05 else 0, 1)
ck('F018 clears in only one version', int(QD[QD.id == 'F018'].beats_p95.sum()), 1)
gk2 = QD[(QD.id == 'NEW2') & (QD.pos == 'GK')]
ck('NEW2 FAILS for goalkeepers in both versions', int((gk2.excess > 0).sum()), 0)
out2 = QD[(QD.id == 'NEW2') & (QD.pos != 'GK') & (QD.version == 'classification_B')]
ck('NEW2 clears for DEF, MID and FWD in version B', int(out2.beats_p95.sum()), 3)
ck('NEW2 has a POSITIVE excess for DEF/MID/FWD in BOTH versions',
   int((QD[(QD.id == 'NEW2') & (QD.pos != 'GK')].excess > 0).sum()), 6)
ck('F018 reverses sign between versions',
   int((QD[QD.id == 'F018'].excess > 0).sum()), 1)
# Test EXECUTABLE lines, not prose: stable_seed's own docstring explains the bug and therefore
# contains the string `abs(hash(`, which a naive substring search flags as the bug itself.
_bad, _good = 0, 0
for _f in ['j02_incremental.py', 'j04_interactions.py', 'j05_quadratic.py']:
    for _ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), _f),
                    encoding='utf-8').read().splitlines():
        _c = _ln.split('#')[0]
        if 'hash(' in _c and ('seed' in _c or 'default_rng' in _c):
            _bad += 1
        if 'stable_seed(' in _c and 'def ' not in _c:
            _good += 1
ck('no salted hash() seeds any measurement', _bad, 0)
ck('stable_seed seeds all three measurements', _good, 3)
ck('NEW2 version-B turning points are in the mid-twenties',
   1 if (out2.vertex.min() > 25.0 and out2.vertex.max() < 27.5) else 0, 1)
ck('b2 is positive in 13 of 14 cells', int((QD.b2 > 0).sum()), 13)

# ------------------------------------------------------------------ dimensions + doc
O.head('H. DIMENSIONS AND THE DOCUMENT ITSELF')
ck('dimension rows', len(DIM), 8)
ck('foot counted as ONE column everywhere', int(DIM.foot.sum()), 8)
ck('pos_primary counted as one column for outfield only', int(DIM.pos_primary.sum()), 6)
ck('GK carries no pos_primary', int(DIM[DIM.pos == 'GK'].pos_primary.sum()), 0)
gkA = DIM[(DIM.version == 'classification_A') & (DIM.pos == 'GK')].iloc[0]
ck('GK version A rows', int(gkA.rows), 110)
ck('GK version A Superstars',
   int((load('classification_A', 'GK').final_class == 'Superstar').sum()), 7)
ck('every cell keeps all its approved metrics',
   int((DIM.metrics == [len(metrics(r.version, r.pos)) for r in DIM.itertuples()]).sum()), 8)
ck('engineered count never exceeds 43 (F044 excluded)', int(DIM.engineered.max() <= 43), 1)
for tok in ['F044', 'F074', 'NEW1', 'NEW2', 'P1', 'P2', 'EXCLUDE', 'AMEND', 'RECONSIDER']:
    ck('PROPOSAL_44.md mentions %s' % tok, 1 if tok in DOC else 0, 1)
ck('the document states no exclusion rests on incremental AUC',
   1 if 'NO CANDIDATE IS EXCLUDED' in DOC or 'nothing below is excluded for it' in DOC else 0, 1)
# the overperformance family: four candidates failing identically is a pattern, not four accidents
_ov = ESD[ESD.id.isin(['F075', 'F077', 'F056', 'F057'])]
ck('overperformance family cell-contrasts', len(_ov), 72)
ck('overperformance family established associations', int(_ov.established.sum()), 0)
ck('overperformance family powered cells', int(_ov.powered.sum()), 0)
ck('F046 by contrast IS established', int(ESD[(ESD.id == 'F046') & ESD.established].shape[0]), 3)
ck('the document names the family pattern',
   1 if 'Every overperformance construction is unmeasurable' in DOC else 0, 1)
ck('the document preserves the Club Tier limitation',
   1 if 'retrospective' in DOC.lower() else 0, 1)
ck('the document does not claim A and B are independent replications',
   1 if 'not independent replications' in DOC else 0, 1)

O.head('RESULT')
for nm, got, want, ok in CK:
    if not ok:
        O('   FAILED  %-56s got %-22s expected %s' % (nm, got, want))
O('   %d checks, %d passed, %d FAILED' % (len(CK), len(CK) - len(FAIL), len(FAIL)))
O.save()
print('   %d checks, %d passed, %d FAILED' % (len(CK), len(CK) - len(FAIL), len(FAIL)))
