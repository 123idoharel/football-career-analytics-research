# -*- coding: utf-8 -*-
"""
m35 -- round-five verification.

Re-asserts, from the evidence files and the definitions alone, every claim
`HISTORICAL_INVENTORY.md` makes.  Same contract as the four earlier verifiers: a figure that
cannot be re-derived is a failure, not a rounding difference.  The scope boundary is re-checked,
because round five added scripts and a verifier that cannot see its own round is worthless.

What this verifier does NOT do is re-check the round-four document.  `m30_verify4.py` does that,
and it is pinned to the frozen round-four metric sets so it keeps passing after this round
changed the live ones.

Exits non-zero on any failure.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _hcand as HC
import _hentries as HE

SC = os.path.dirname(os.path.abspath(__file__))
E = lambda n: pd.read_csv(os.path.join(M.EVID, n))


def read(p):
    return io.open(p, encoding='utf-8').read()


OK, BAD = [], []


def chk(label, cond, detail=''):
    (OK if cond else BAD).append(label)
    print('   %s %-80s %s' % ('PASS' if cond else 'FAIL', label, detail))


def sec(t):
    print('')
    print('=' * 108)
    print('   ' + t)
    print('=' * 108)


print('m35 -- round-five verification')
print('=' * 108)

HI_PATH = os.path.join(M.EDA, 'HISTORICAL_INVENTORY.md')
HI = read(HI_PATH) if os.path.exists(HI_PATH) else ''
HP = read(os.path.join(M.EDA, 'HISTORICAL_PROPOSAL.md'))
SPEC = read(os.path.join(os.path.dirname(M.MV),
                         'career_classification', 'historical', 'SPEC_HISTORICAL.md'))
#  the spec is hard-wrapped, so a sentence that spans two lines is not findable in the raw text;
#  prose claims are checked against the whitespace-normalised copy, table rows against the raw
SPEC1 = ' '.join(SPEC.split())

R = E('m27_hist_candidates.csv')
R['tok'] = R['id'].astype(str).str.extract(r'^(H[A-Z]+\d+)', expand=False)
HA5P = E('m33_ha5_pairwise.csv')
HA5P['pair'] = HA5P['pair'].str.replace('|', ' vs ', regex=False)
DEFG = E('m33_def_group_a.csv')
DEFS = E('m33_def_group_a_summary.csv')
DEFO = E('m33_def_defensive_overlap.csv')
REC = E('m33_aggregate_recoverability.csv')
CHKC = E('m33_check_constructions.csv')
WID = E('m33_window_identity.csv')
WREL = E('m33_window_relevance.csv')
INJC = E('m33_injury_coverage.csv')
IREL = E('m33_injury_relevance.csv')
D2S = E('m33b_depth2_structure.csv')
DUPR = E('m32_duplicate_rule.csv')
CONT = E('m32_mv_series_continuity.csv')
PRF = E('m26_metric_profile.csv')

# =============================================================================================
sec('1  THE DOCUMENT EXISTS AND SAYS WHAT IT IS')
# =============================================================================================
chk('HISTORICAL_INVENTORY.md was generated', bool(HI), '%d characters' % len(HI))
chk('   it states that nothing is implemented',
    'Nothing in this inventory is implemented' in HI)
chk('   it states that the test split was not read',
    'the test split has not been read' in HI and 'the test split is never read' in HI)
chk('   it states that the single-season component is unchanged',
    'is unchanged by anything here' in HI)
chk('   it does NOT supersede the round-four proposal, and says so',
    'is NOT superseded and is not edited' in HI and bool(HP))
chk('   every section 1-16 is present',
    all(('\n## %d. ' % i) in HI for i in range(1, 17)),
    'missing: %s' % ([i for i in range(1, 17) if ('\n## %d. ' % i) not in HI] or 'none'))
chk('   no unresolved generator token survived',
    '{{' not in HI and '%d' not in HI and '%.4f' not in HI)

# =============================================================================================
sec('2  THE RETAINED REGISTER MATCHES THE DIRECTIONS GIVEN')
# =============================================================================================
ALLOWED = {'RETAINED', 'EXCLUDED', 'WITHDRAWN'}
chk('every status is one of RETAINED / EXCLUDED / WITHDRAWN',
    all(v[0] in ALLOWED for v in HE.STATUS.values()),
    '%d constructions registered' % len(HE.STATUS))
chk('   every registered construction carries a reason',
    all(isinstance(v[1], str) and len(v[1]) > 10 for v in HE.STATUS.values()))

#  ROUND SIX: the register the review confirmed.  `HA8` removed; the injury block excluded in
#  full; the window block excluded from the PREDICTIVE representation and preserved as metadata.
EXPECTED = {
    'A': ['HA1', 'HA3', 'HA4', 'HA5', 'HA7'],
    'C': ['HC1', 'HC2', 'HC3'],
    'E': ['HE1', 'HE2', 'HE5', 'HE7', 'HE8'],
    'I': [],
    'W': [],
    'X': [],
    'K': [],
}
PREFIX = {'A': 'HA', 'C': 'HC', 'E': 'HE', 'I': 'HI', 'W': 'HW', 'X': 'HX', 'K': 'HK'}
for blk, want in EXPECTED.items():
    pre = PREFIX[blk]
    got = sorted((k for k, v in HE.STATUS.items()
                  if k.startswith(pre) and not k[len(pre):].isalpha() and v[0] == 'RETAINED'),
                 key=lambda k: (len(k), k))
    chk('Block %s retains exactly %s' % (blk, want or 'nothing'),
        got == want, 'got %s' % got)

chk('`HA2` is WITHDRAWN, not merely excluded', HE.STATUS['HA2'][0] == 'WITHDRAWN')
chk('   and the only withdrawal in the register',
    [k for k, v in HE.STATUS.items() if v[0] == 'WITHDRAWN'] == ['HA2'])
chk('the entire historical Club-Tier family is excluded',
    all(HE.STATUS['HK%d' % i][0] == 'EXCLUDED' for i in range(1, 6)))
chk('   and the inventory says the CURRENT-season club_tier stays in the base',
    'current-season `club_tier` remains part of the approved base representation here too' in HI)
chk('the cross-block constructions are excluded and their hypotheses preserved',
    all(HE.STATUS['HX%d' % i][0] == 'EXCLUDED' for i in range(1, 4))
    and 'The hypotheses are not withdrawn and are kept in the record' in HI)

# =============================================================================================
sec('3  EVIDENCE IS PRESERVED FOR EVERYTHING EXCLUDED')
# =============================================================================================
measured_toks = set(R.tok.dropna().unique())
missing = sorted(k for k, v in HE.STATUS.items()
                 if v[0] in ('EXCLUDED', 'WITHDRAWN') and k not in measured_toks)
chk('every excluded and withdrawn construction is still MEASURED in the pool',
    not missing, 'missing: %s' % (missing or 'none'))
chk('   every excluded construction still has its definition in the modules',
    all((k in HE.A) or (k[2:] in HE.C) or (k in HE.E) or (k in HE.I) or (k in HE.W)
        or (k in HE.X) or k == 'HA2'
        for k, v in HE.STATUS.items() if v[0] == 'EXCLUDED'))
chk('   and the inventory prints an exclusion register',
    '## 14. The exclusion register' in HI
    and 'Everything measured and not retained, with its evidence' in HI)

# =============================================================================================
sec('4  BLOCK A -- THE HA5 DECISION, RE-DERIVED')
# =============================================================================================
DUP_RHO, DUP_REORDER = 0.90, 0.05
pool = HA5P[HA5P.stratum == 'all depths']
dups = pool[(pool.abs_rho >= DUP_RHO) & (pool.reorder < DUP_REORDER)]
chk('pooled over depths, HA5 duplicates neither HA1 nor HA3 under the adopted rule',
    len(dups) == 0,
    'HA5 vs HA3 rho %.4f-%.4f, reorder %.4f-%.4f'
    % (pool[pool.pair == 'HA5 vs HA3'].abs_rho.min(),
       pool[pool.pair == 'HA5 vs HA3'].abs_rho.max(),
       pool[pool.pair == 'HA5 vs HA3'].reorder.min(),
       pool[pool.pair == 'HA5 vs HA3'].reorder.max()))
d3 = HA5P[HA5P.stratum == 'depth 3+']
chk('   nor at depth 3 and above',
    len(d3[(d3.abs_rho >= DUP_RHO) & (d3.reorder < DUP_REORDER)]) == 0,
    '%d cells screened' % len(d3))
d2 = HA5P[(HA5P.stratum == 'depth 2') & (HA5P.pair == 'HA5 vs HA3')]
chk('   and that at DEPTH 2 it IS HA3 exactly, which the inventory states',
    bool(np.isclose(d2.abs_rho, 1.0, atol=1e-9).all())
    and bool((d2.reorder < 1e-9).all())
    and '**At depth 2, `HA5` IS `HA3` — rank correlation 1.0000, zero reordered pairs' in HI,
    'rho %.6f on %d cells' % (d2.abs_rho.min(), len(d2)))
d2a = HA5P[(HA5P.stratum == 'depth 2') & (HA5P.pair == 'HA5 vs HA2')]
chk('   and is also exactly HA2 there, so it inherits the HA2 overlap with A2',
    bool(d2a.duplicate.all()), '%d cells' % len(d2a))

_dd2 = D2S[D2S.stratum == 'depth 2']
chk('HA1 == min(0, HA5) at depth 2, verified on the panel',
    bool(np.isclose(_dd2.share_HA1_equals_censored_HA5, 1.0, atol=1e-9).all())
    and float(_dd2.max_abs_difference.max()) == 0.0,
    'share %.6f, largest residual %.3e'
    % (_dd2.share_HA1_equals_censored_HA5.min(), _dd2.max_abs_difference.max()))
chk('   and NOT at depth 3 and above, where the identity breaks',
    bool((D2S[D2S.stratum == 'depth 3+'].share_HA1_equals_censored_HA5 < 0.5).all()),
    'share %.6f' % D2S[D2S.stratum == 'depth 3+'].share_HA1_equals_censored_HA5.max())
chk('   the inventory states the censoring identity',
    'min(0, HA5)' in HI and 'censored at zero' in HI)

_a = R[R.tok.isin(['HA1', 'HA3', 'HA4', 'HA5'])].groupby('tok').partial_clears_floor.sum()
chk('HA5 clears the partial floor in more cells than any other Block A construction',
    int(_a['HA5']) == int(_a.max()) and int(_a['HA5']) > int(_a['HA1']),
    'HA5 %d, HA3 %d, HA1 %d, HA4 %d'
    % (_a['HA5'], _a['HA3'], _a['HA1'], _a['HA4']))

chk('the HA2 overlap is documented as SUBSTANTIAL, not exact',
    'substantial, not an identity' in HI.lower().replace('—', '')
    or 'Substantial, not exact' in HI,
    'exactly equal on %.4f-%.4f of rows'
    % (CONT.exactly_equal.min(), CONT.exactly_equal.max()))
chk('   and the share that does NOT overlap is stated',
    bool(CONT.exactly_equal.max() < 1.0) and '8.0%-12.5%' in HI.replace('–', '-'),
    'non-overlapping %.4f-%.4f'
    % (1 - CONT.exactly_equal.max(), 1 - CONT.exactly_equal.min()))
_ha2 = DUPR[DUPR.id == 'HA2_mv_vs_prev']
chk('   and that it meets the duplicate rule in 3 of 4 positions, not 4',
    int(_ha2.duplicate.sum()) == 3 and 'three of the four positions' in HI,
    'GK reorder %.4f at rho %.4f'
    % (float(_ha2[_ha2['pos'] == 'GK'].discordant_vs_nearest.iloc[0]),
       float(_ha2[_ha2['pos'] == 'GK'].rho_nearest.abs().iloc[0])))

# =============================================================================================
sec('5  BLOCK B -- THE DEFENDER REBALANCE AND THE MIDFIELDER ADDITION')
# =============================================================================================
DEFENSIVE = {'Interceptions per 90', 'Successful defensive actions per 90', 'PAdj Interceptions',
             'Defensive duels won, %', 'Shots blocked per 90', 'Sliding tackles per 90'}
ATTACKING = {'xG per 90', 'xA per 90', 'Goals per 90', 'Assists per 90', 'Shots per 90',
             'Touches in box per 90', 'Key passes per 90'}
ga = HC.GROUP_A.get('DEF', [])
nd = len([m for m in ga if m in DEFENSIVE])
na = len([m for m in ga if m in ATTACKING])
chk('the defender direct-output set is two defensive and two attacking',
    (nd, na) == (2, 2) and len(ga) == 4, '%d defensive, %d attacking: %s' % (nd, na, ga))
chk('   it is not larger than the set it replaced',
    len(ga) == len(HC.PROPOSED_GROUP_A['DEF']),
    '%d then, %d now' % (len(HC.PROPOSED_GROUP_A['DEF']), len(ga)))

#  every PROPOSED metric has measured constructions -- the check that was missing in round four,
#  now looking in BOTH measurement sources
have27 = {(p, i.split(']')[0][3:]) for p, i in zip(R['pos'], R.id.astype(str))
          if i.startswith('HB[')}
have33 = {(p, m) for p, m in zip(DEFG['pos'], DEFG.metric)}
have = have27 | have33
missing_hb = []
for pos in M.POS:
    for m in (HC.GROUP_A.get(pos, []) + HC.GROUP_B.get(pos, []) + HC.GROUP_C.get(pos, [])):
        if (pos, m) not in have:
            missing_hb.append('%s/%s' % (pos, m))
chk('every PROPOSED metric has measured constructions in the pool',
    not missing_hb, 'missing: %s' % (missing_hb or 'none'))
mo_missing = [('%s/%s' % (pos, m)) for pos, g in HC.MEASURED_ONLY.items()
              for v in g.values() for m in v if (pos, m) not in have]
chk('   and every MEASURED_ONLY metric is measured too, so its exclusion is checkable',
    not mo_missing, 'missing: %s' % (mo_missing or 'none'))
mo_proposed = [('%s/%s' % (pos, m)) for pos, g in HC.MEASURED_ONLY.items()
               for letter, v in g.items() for m in v
               if m in {'A': HC.GROUP_A, 'B': HC.GROUP_B, 'C': HC.GROUP_C}[letter].get(pos, [])]
chk('   and no MEASURED_ONLY metric is also proposed',
    not mo_proposed, 'both: %s' % (mo_proposed or 'none'))
chk('   the two metrics the rebalance dropped are in MEASURED_ONLY for DEF',
    set(HC.MEASURED_ONLY.get('DEF', {}).get('A', []))
    == {'PAdj Interceptions', 'Goals per 90'},
    str(HC.MEASURED_ONLY.get('DEF', {}).get('A', [])))

#  the inversion claim, re-derived from the two tables rather than read from the document
lvl = {m: float(PRF[(PRF['pos'] == 'DEF') & (PRF.metric == m)].abs_partial_max.iloc[0])
       for m in DEFS.metric}
by_level = sorted(DEFS.metric, key=lambda m: -lvl[m])
by_dev = list(DEFS.sort_values(['partial_clears', 'max_abs_partial'],
                               ascending=False).metric)
chk('the cutoff-level ordering is NOT the development ordering',
    by_level != by_dev,
    'level %s | development %s' % (by_level[0], by_dev[0]))
_as = DEFS[DEFS.metric == 'Assists per 90']
_pa = DEFS[DEFS.metric == 'PAdj Interceptions']
chk('   Assists per 90 is LAST of the four incumbents on the cutoff level',
    lvl['Assists per 90'] == min(lvl[m] for m in HC.PROPOSED_GROUP_A['DEF']),
    '%.4f' % lvl['Assists per 90'])
chk('   and FIRST of the six on development partial clears',
    int(_as.partial_clears.iloc[0]) == int(DEFS.partial_clears.max()),
    '%d of %d cells' % (_as.partial_clears.iloc[0], _as.cells.iloc[0]))
chk('   PAdj Interceptions clears the partial in at most one cell of twelve',
    int(_pa.partial_clears.iloc[0]) <= 1,
    '%d of %d cells, max |partial| %.4f'
    % (_pa.partial_clears.iloc[0], _pa.cells.iloc[0], _pa.max_abs_partial.iloc[0]))
chk('   and the inventory says the measurement reversed the premise',
    'The measurement reversed the premise' in HI
    and 'cutoff-level ordering is almost exactly inverted' in HI)

#  the defensive associations are negative -- the inventory claims it, so check it
_neg = DEFG[(DEFG.status == 'candidate')]
chk('the defensive candidates carry a NEGATIVE partial association',
    bool((_neg[_neg.horizon == 1].partial_age_value < 0).all()),
    '+1y partial %+.4f to %+.4f'
    % (_neg[_neg.horizon == 1].partial_age_value.min(),
       _neg[_neg.horizon == 1].partial_age_value.max()))
chk('   and the inventory states the team-context reading rather than calling it development',
    'the mechanism is probably context rather than quality' in HI
    and 'imports some team context under a performance label' in HI)
chk('no pair inside the defender defensive family is a duplicate',
    not bool(DEFO.duplicate.any()),
    'closest pair rho %.4f at reorder %.4f'
    % (DEFO.abs_rho.max(),
       float(DEFO.loc[DEFO.abs_rho.idxmax(), 'reorder'])))

#  the midfielder addition
chk('midfielders carry four bounded rates, including Accurate passes, %',
    len(HC.GROUP_B['MID']) == 4 and 'Accurate passes, %' in HC.GROUP_B['MID'],
    str(HC.GROUP_B['MID']))
chk('   and it is no longer in MEASURED_ONLY for midfielders',
    'Accurate passes, %' not in HC.MEASURED_ONLY.get('MID', {}).get('B', []))
_mid = R[(R['pos'] == 'MID') & (R.id.str.startswith('HB[Accurate passes, %]'))]
_gk = R[(R['pos'] == 'GK') & (R.id.str.startswith('HB[Accurate passes, %]'))]
chk('   the midfielder evidence is 9 of 9 marginal and 3 of 9 partial',
    (int(_mid.clears_floor.sum()), int(_mid.partial_clears_floor.sum()), len(_mid))
    == (9, 3, 9),
    '%d/%d marginal, %d/%d partial'
    % (_mid.clears_floor.sum(), len(_mid), _mid.partial_clears_floor.sum(), len(_mid)))
chk('   the goalkeeper evidence is a genuine zero, and GK keeps no Group B',
    int(_gk.clears_floor.sum()) == 0 and int(_gk.partial_clears_floor.sum()) == 0
    and HC.GROUP_B['GK'] == [],
    '%d/%d marginal, %d/%d partial'
    % (_gk.clears_floor.sum(), len(_gk), _gk.partial_clears_floor.sum(), len(_gk)))

#  operator sets are unchanged from the approved structure
chk('the operator sets are the approved ones: A four, B three, C one',
    (len(HC.OPERATORS_A), len(HC.OPERATORS_B), len(HC.OPERATORS_C)) == (4, 3, 1))
chk('   and vs_prev is in Group A only',
    'vs_prev' in HC.OPERATORS_A and 'vs_prev' not in HC.OPERATORS_B
    and 'vs_prev' not in HC.OPERATORS_C)

# =============================================================================================
sec('6  THE AGGREGATE REDUNDANCY JUSTIFICATION, CORRECTED')
# =============================================================================================
carr = {pos: {'vs_prev': set(HC.GROUP_A.get(pos, [])),
              'vs_mean_prior': set(HC.GROUP_A.get(pos, [])) | set(HC.GROUP_B.get(pos, [])),
              'slope': (set(HC.GROUP_A.get(pos, [])) | set(HC.GROUP_B.get(pos, []))
                        | set(HC.GROUP_C.get(pos, [])))}
        for pos in M.OUTFIELD}
rows = []
for pos in M.OUTFIELD:
    for hid, (src, comps, scope) in HC.AGGREGATES.items():
        if pos not in scope:
            continue
        for o in ('vs_prev', 'vs_mean_prior', 'slope'):
            rows.append((pos, src, o, all(c in carr[pos][o] for c in comps)))
nrec = sum(1 for r in rows if r[3])
chk('the recoverability audit is reproducible from the metric sets alone',
    len(rows) == 18, '%d (position, aggregate, operator) cells' % len(rows))
chk('   condition (i) holds in a MINORITY of cells, so the blanket claim was wrong',
    nrec < len(rows) / 2, '%d of %d recoverable' % (nrec, len(rows)))
chk('   and the inventory prints that exact count',
    ('holds in %d of %d cells' % (nrec, len(rows))) in HI
    or ('holds in **%d of %d** cells' % (nrec, len(rows))) in HI,
    '%d of %d' % (nrec, len(rows)))
chk('   the only recoverable aggregate is T1 for midfielders',
    sorted(set((r[0], r[1]) for r in rows if r[3])) == [('MID', 'T1')],
    str(sorted(set((r[0], r[1]) for r in rows if r[3]))))
chk('condition (ii) is measured, not assumed',
    bool((REC.share_identical_season_sets > 0.99).all())
    and bool((REC.share_identical_season_sets <= 1.0).all()),
    'identical season sets %.6f-%.6f'
    % (REC.share_identical_season_sets.min(), REC.share_identical_season_sets.max()))
chk('   and the T1 identity is exact to float rounding where it applies',
    bool((REC[REC['aggregate'] == 'T1'].max_abs_difference < 1e-12).all()),
    'largest difference %.3e' % REC[REC['aggregate'] == 'T1'].max_abs_difference.max())
chk('   while D2 differs on a small share of rows, through availability',
    bool((REC[REC['aggregate'] == 'D2'].share_differing > 0).all())
    and bool((REC[REC['aggregate'] == 'D2'].share_differing < 0.0011).all()),
    'rows differing %.6f-%.6f' % (REC[REC['aggregate'] == 'D2'].share_differing.min(),
                                  REC[REC['aggregate'] == 'D2'].share_differing.max()))
chk('the excluded check-constructions are NOT weak, and the inventory says so',
    bool((CHKC.clears == CHKC.cells).all())
    and 'the honest statement is that it costs something' in HI,
    '%d of %d clear the marginal in every horizon, strongest |partial| %.4f'
    % ((CHKC.clears == CHKC.cells).sum(), len(CHKC), CHKC.max_abs_partial.max()))
chk('   Group D still carries vs_peak only',
    'vs_peak' in HC.OPERATORS_A and len(HC.AGGREGATES) == 2
    and '`vs_peak` on the two approved attacking aggregates' in HI)

# =============================================================================================
sec('7  BLOCK W -- THE IDENTITY AND THE PREDICTIVE DECISION')
# =============================================================================================
chk('span == depth + gaps - 1 holds on EVERY row, in every position',
    bool(np.isclose(WID.share_exact, 1.0, atol=1e-12).all())
    and float(WID.max_abs_residual.max()) == 0.0,
    'share %.6f over %d rows, largest residual %.1e'
    % (WID.share_exact.min(), int(WID.n.sum()), WID.max_abs_residual.max()))
chk('   so carrying all three would be a rank-deficient set, and the inventory says that',
    'rank-deficient set' in HI and 'cannot invert a singular correlation matrix' in HI)
_w1 = WREL[WREL.id.str.startswith('HW1')]
_w2 = WREL[WREL.id.str.startswith('HW2')]
chk('neither observed seasons nor calendar span clears its PARTIAL floor in any cell',
    int(_w1.partial_clears.iloc[0]) == 0 and int(_w2.partial_clears.iloc[0]) == 0,
    'HW1 %d of %d, HW2 %d of %d'
    % (_w1.partial_clears.iloc[0], _w1.cells.iloc[0],
       _w2.partial_clears.iloc[0], _w2.cells.iloc[0]))
chk('   while both carry a large MARGINAL association, which is age under another name',
    float(_w1.med_abs_rho.iloc[0]) > 0.2 and float(_w2.med_abs_rho.iloc[0]) > 0.2,
    'median |rho| %.4f and %.4f' % (_w1.med_abs_rho.iloc[0], _w2.med_abs_rho.iloc[0]))
chk('all three window columns are excluded as predictive candidates',
    all(HE.STATUS['HW%d' % i][0] == 'EXCLUDED' for i in (1, 2, 3)))
chk('   and the inventory states the cost of losing the conditioning column',
    'how long the window is' in HI
    and 'a model must average over window lengths' in HI)
chk('   and offers the one-column alternative rather than only asserting the decision',
    'The alternative, if the review would rather pay the dimension, is one column' in HI)
chk('   and all three are still preserved as structural data',
    'All three window columns are PRESERVED as structural data' in HI)
chk('   the exact linear dependence is still what rules out carrying all three',
    'span == depth + gaps - 1' in HI)

# =============================================================================================
sec('8  BLOCK I -- RECORDED AGAINST ACTUAL INJURY HISTORY')
# =============================================================================================
chk('the injury field is never missing at the slot level',
    bool(np.isclose(INJC.slot_coverage, 1.0, atol=1e-9).all()),
    'coverage %.6f' % INJC.slot_coverage.min())
chk('   and more than half of all players carry a window total of exactly zero',
    bool((INJC.share_total_zero > 0.5).all()),
    '%.4f-%.4f' % (INJC.share_total_zero.min(), INJC.share_total_zero.max()))
chk('   so the inventory states that a zero means "nothing recorded"',
    'A zero means "nothing recorded", not "never injured"' in HI
    and 'Recorded injury history is not injury history' in HI)
chk('   and that the under-recording is not random',
    'the under-recording is not random across leagues or across the value distribution' in HI)
_i1 = IREL[IREL.id.str.startswith('HI1')]
_i2 = IREL[IREL.id.str.startswith('HI2')]
_i3 = IREL[IREL.id.str.startswith('HI3')]
chk('HI2, which is excluded, clears MORE partial cells than both retained constructions',
    int(_i2.partial_clears.iloc[0])
    > int(_i1.partial_clears.iloc[0]) + int(_i3.partial_clears.iloc[0]),
    'HI2 %d, HI1 %d, HI3 %d'
    % (_i2.partial_clears.iloc[0], _i1.partial_clears.iloc[0], _i3.partial_clears.iloc[0]))
chk('   and the inventory states that cost plainly instead of burying it',
    'Excluding the block takes away the one partial-clearing construction in it' in HI
    and 'Reinstating it would need no re-measurement' in HI)
chk('HI3 is a tie artefact rather than a duplicate, under the two-condition rule',
    bool(DUPR[DUPR.id == 'HI3_inj_seasons_share'].band_only.all())
    and not bool(DUPR[DUPR.id == 'HI3_inj_seasons_share'].duplicate.any()),
    'rho %.4f at reorder %.4f'
    % (DUPR[DUPR.id == 'HI3_inj_seasons_share'].rho_nearest.abs().max(),
       DUPR[DUPR.id == 'HI3_inj_seasons_share'].discordant_vs_nearest.min()))
chk('   and the rule needed its second condition, which the inventory demonstrates',
    'A reorder share alone is not scale-free under heavy ties' in HI)

# =============================================================================================
sec('9  DIMENSIONALITY -- BEFORE AND AFTER, RE-COMPUTED')
# =============================================================================================
RA = [k for k, v in HE.STATUS.items() if k.startswith('HA') and v[0] == 'RETAINED']
RC = [k for k, v in HE.STATUS.items() if k.startswith('HC') and v[0] == 'RETAINED']
RE_ = [k for k, v in HE.STATUS.items() if k.startswith('HE') and v[0] == 'RETAINED']
RI = [k for k, v in HE.STATUS.items() if k.startswith('HI') and v[0] == 'RETAINED']
RW = [k for k, v in HE.STATUS.items() if k.startswith('HW') and v[0] == 'RETAINED']
EXPECT_TOTAL = {}
for pos in M.POS:
    nb = (len(HC.GROUP_A.get(pos, [])) * len(HC.OPERATORS_A)
          + len(HC.GROUP_B.get(pos, [])) * len(HC.OPERATORS_B)
          + len(HC.GROUP_C.get(pos, [])) * len(HC.OPERATORS_C)
          + (len(HC.AGGREGATES) if pos in M.OUTFIELD else 0))
    EXPECT_TOTAL[pos] = len(RA) + nb + len(RC) + len(RE_) + len(RI) + len(RW)
chk('the retained historical additions re-compute to the printed totals',
    all(('| retained after this reduction | %s |'
         % ' | '.join(str(EXPECT_TOTAL[p]) for p in M.POS)) in HI for _ in (0,)),
    ' / '.join('%s %d' % (p, EXPECT_TOTAL[p]) for p in M.POS))
PROP_TOTAL = {}
for pos in M.POS:
    nb = (len(HC.PROPOSED_GROUP_A.get(pos, [])) * len(HC.OPERATORS_A)
          + len(HC.PROPOSED_GROUP_B.get(pos, [])) * len(HC.OPERATORS_B)
          + len(HC.PROPOSED_GROUP_C.get(pos, [])) * len(HC.OPERATORS_C)
          + (len(HC.AGGREGATES) if pos in M.OUTFIELD else 0))
    PROP_TOTAL[pos] = 11 + nb + 10 + 9 + 4 + 3 + 3
chk('   and the round-four totals re-compute from the FROZEN sets',
    ('| proposed in round four | %s |' % ' | '.join(str(PROP_TOTAL[p]) for p in M.POS)) in HI,
    ' / '.join('%s %d' % (p, PROP_TOTAL[p]) for p in M.POS))
chk('   the round-four totals match the figures that document printed',
    [PROP_TOTAL[p] for p in M.POS] == [56, 70, 70, 70],
    str([PROP_TOTAL[p] for p in M.POS]))
chk('every position is REDUCED, and the inventory quotes the reduction',
    all(EXPECT_TOTAL[p] < PROP_TOTAL[p] for p in M.POS),
    ' / '.join('%s -%d' % (p, PROP_TOTAL[p] - EXPECT_TOTAL[p]) for p in M.POS))
RAW = {p: len(M.inputs(p, 'single')) for p in M.POS}
SS = {'GK': 7, 'DEF': 17, 'MID': 17, 'FWD': 17}
chk('the complete candidate dimension is base + retained additions',
    ('| **candidate dimension of the multi-season vector** | %s |'
     % ' | '.join('**%d**' % (RAW[p] + SS[p] + EXPECT_TOTAL[p]) for p in M.POS)) in HI,
    ' / '.join('%s %d' % (p, RAW[p] + SS[p] + EXPECT_TOTAL[p]) for p in M.POS))
chk('   and the approved single-season component is carried unchanged, at 17 definitions',
    SS['DEF'] == 17 and SS['GK'] == 7
    and 'Nothing in the single-season component is redefined' in HI)

# =============================================================================================
sec('10  THE CLASSIFICATION COMPARISON, CHECKED AGAINST ITS OWN SPECIFICATION')
# =============================================================================================
chk('the classification spec is readable and is treated as closed', bool(SPEC),
    '%d characters' % len(SPEC))
chk('   its historical additions are 32 / 56 / 58 / 58, as the inventory quotes',
    '| **total historical additions** | **32** | **56** | **58** | **58** |' in SPEC
    and '| career classification, historical additions | 32 | 56 | 58 | 58 |' in HI)
chk('   its competitive block is LEAGUE TIER ONLY, which the inventory relies on',
    'Block C — competitive-level development (3 features, League Tier only)' in SPEC
    and 'Club Tier carries **no**' in SPEC)
chk('   its playing-time block is ONE construction',
    'Block D — playing-time development (1 feature)' in SPEC
    and '1 feature (`D1_minutes_vs_prev`)' in HI)
chk('   its window block is TWO constructions',
    'Block E — historical-window information (2 features)' in SPEC)
_spec_blocks = [l for l in SPEC.splitlines() if l.startswith('## ') and ' Block ' in l]
chk('   it carries five blocks, A to E, so no availability block and no cross-block feature',
    len(_spec_blocks) == 5
    and [l.split('Block ')[1][0] for l in _spec_blocks] == ['A', 'B', 'C', 'D', 'E']
    and 'No cross-block interaction feature exists' in SPEC1,
    '; '.join(l[3:].split('(')[0].strip() for l in _spec_blocks))
chk('   its professional block is 20 / 44 / 46 / 46, which the inventory compares against',
    'GK 20; DEF 44; MID 46; FWD 46' in SPEC
    and 'GK 20, DEF 44, MID 46, FWD 46' in HI)
chk('the inventory credits what was taken and names what was not',
    'What was taken from classification and should be credited as such' in HI
    and 'What was not taken' in HI)

# =============================================================================================
sec('11  SCOPE BOUNDARY, RE-CHECKED FOR THE ROUND-FIVE SCRIPTS')
# =============================================================================================
BANNED = ['RandomForest', 'LogisticRegression', 'LinearRegression', 'GradientBoosting',
          'XGB', 'LGBM', 'CatBoost', 'SMOTE', 'StandardScaler', 'MinMaxScaler',
          'SimpleImputer', 'KNNImputer', 'SelectKBest', 'train_test_split', 'cross_val',
          'fit_transform', '.fit(']
hits = []
for f in sorted(os.listdir(SC)):
    if not f.endswith('.py'):
        continue
    #  a verifier has to NAME the identifiers it searches for, so the verifiers are excluded
    #  here exactly as each of them excludes the others
    if '_verify' in f:
        continue
    t = read(os.path.join(SC, f))
    for b in BANNED:
        if b in t:
            hits.append('%s:%s' % (f, b))
chk('no estimator, resampler, selector, imputer or scaler identifier appears',
    not hits, '%d scripts, hits: %s' % (len([f for f in os.listdir(SC) if f.endswith('.py')]),
                                        hits or 'none'))
#  the real risk is a script SELECTING a non-development split, not one that mentions the
#  word in a sentence saying it was never read -- so look for the literal, not the word
SPLIT_LITERALS = ('"test"', "'test'", '"holdout"', "'holdout'", '"validation"', "'validation'")
test_hits = []
for f in ('m33_refinement.py', 'm33b_depth2_structure.py', 'm34_hist_inventory.py'):
    #  this verifier is excluded for the reason it excludes the others from the banned-identifier
    #  scan: it has to NAME the literals it is looking for
    t = read(os.path.join(SC, f))
    for lit in SPLIT_LITERALS:
        if lit in t:
            test_hits.append('%s:%s' % (f, lit))
chk('   and no round-five script names a split other than development',
    not test_hits, 'hits: %s' % (test_hits or 'none'))
for pos in M.POS:
    d = M.load(pos, 'multi')
    ok = bool((d['split'] == 'development').all()) if 'split' in d.columns else True
    chk('   %s multi returns development rows only' % pos, ok, '%d rows' % len(d))
    M.unload(pos, 'multi')
chk('nothing in the round-five scripts writes to a dataset directory',
    not any('to_parquet' in read(os.path.join(SC, f))
            for f in ('m33_refinement.py', 'm33b_depth2_structure.py',
                      'm34_hist_inventory.py')))
chk('the inventory assigns selection to the selection stage',
    '## 16. What belongs to the selection stage' in HI
    and 'is a separate and subsequent decision and is not settled here' in HI)
chk('   and puts its open questions to the review rather than deciding them',
    'questions this document puts to the review rather than deciding' in HI)

# =============================================================================================
print('')
print('=' * 108)
print('   %d checks, %d passed, %d failed' % (len(OK) + len(BAD), len(OK), len(BAD)))
print('=' * 108)
if BAD:
    print('')
    for b in BAD:
        print('   FAILED: %s' % b)
    sys.exit(1)
