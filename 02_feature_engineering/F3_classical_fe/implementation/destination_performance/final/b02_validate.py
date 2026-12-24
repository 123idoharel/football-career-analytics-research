# -*- coding: utf-8 -*-
"""
b02 -- validate the built single-season representation.

Checks are grouped A-H.  The ones that matter most are D (development-only derivation) and E
(temporal validity), which are verified EMPIRICALLY -- by rebuilding an estimator under a
deliberately wrong rule and requiring the result to differ -- rather than by inspecting prose.
A check that cannot fail is not a check.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    'eda', 'scripts'))

import numpy as np
import pandas as pd

import _dp as D
import _feat as F

FINAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, NFAIL = [], 0


def L(s=''):
    OUT.append(s)


def chk(tag, ok, detail=''):
    global NFAIL
    if not ok:
        NFAIL += 1
    L('   [%s] %-6s %s' % ('PASS' if ok else 'FAIL', tag, detail))
    return ok


def read_full(objective, pos):
    return pd.read_parquet(os.path.join(D.ENR, 'data', objective, '%s_single.parquet' % pos))


def built(pos):
    return pd.read_parquet(os.path.join(FINAL, 'data', 'DP_%s_single.parquet' % pos))


L('b02 -- validation of the approved single-season representation')
L('=' * 112)
L('')

est = F.fit(read_full)
REG = pd.read_csv(os.path.join(FINAL, 'registry', 'FEATURE_REGISTRY.csv'))

#  ---------------------------------------------------------------------------------- A
L('A. PRESERVATION -- the stage adds and never removes or alters')
L('')
for pos in D.POS:
    src, out = read_full('destination_performance', pos), built(pos)
    chk('A1.' + pos, all(c in out.columns for c in src.columns),
        'every one of the %d source columns is present' % src.shape[1])
    chk('A2.' + pos, len(src) == len(out), 'row count preserved (%d)' % len(out))
    same = True
    for c in list(D.inputs(pos)) + list(D.targets(pos)) + list(D.prohibited(pos)):
        a, b = src[c], out[c]
        if a.dtype.kind in 'ifb' and b.dtype.kind in 'ifb':
            if not np.allclose(pd.to_numeric(a, errors='coerce'),
                               pd.to_numeric(b, errors='coerce'), equal_nan=True):
                same = False
                break
        elif not a.astype(str).equals(b.astype(str)):
            same = False
            break
    chk('A3.' + pos, same, 'all %d raw inputs, %d targets and %d prohibited columns bit-identical'
        % (len(D.inputs(pos)), len(D.targets(pos)), len(D.prohibited(pos))))
    chk('A4.' + pos, src['split'].value_counts().to_dict() == out['split'].value_counts().to_dict(),
        'split distribution unchanged')
    chk('A5.' + pos, out['pid'].equals(src['pid']) and out['obs_id'].equals(src['obs_id']),
        'identifiers `pid` and `obs_id` preserved in order')
    added = [c for c in out.columns if c not in src.columns]
    exp = len([c for c, _, _, _, _, _ in F.engineered(pos, src, est)])
    chk('A6.' + pos, len(added) == exp, 'exactly %d columns added, nothing else' % len(added))
    del src, out
L('')

#  ---------------------------------------------------------------------------------- B
L('B. DIMENSIONS -- against the approved counts')
L('')
tot = {}
for pos in D.POS:
    out = built(pos)
    cand = [c for c in out.columns
            if c.startswith(F.PREFIX) and not c.startswith(F.PROV)]
    prov = [c for c in out.columns if c.startswith(F.PROV)]
    raw = D.inputs(pos)
    chk('B1.' + pos, len(raw) == F.RAW[pos], '%d raw candidate inputs' % len(raw))
    chk('B2.' + pos, len(cand) == F.EXPECTED[pos],
        '%d engineered candidates (approved %d)' % (len(cand), F.EXPECTED[pos]))
    lines = io.open(os.path.join(FINAL, 'inputs', '%s_single_inputs.txt' % pos),
                    encoding='utf-8').read().splitlines()
    lines = [x for x in lines if x.strip()]
    chk('B3.' + pos, len(lines) == len(raw) + len(cand) and set(lines) == set(raw) | set(cand),
        'input list holds exactly the %d candidate columns' % len(lines))
    chk('B4.' + pos, not (set(cand) & (set(raw) | set(D.targets(pos)) | set(D.prohibited(pos)))),
        'no engineered name collides with a raw input, target or prohibited column')
    chk('B5.' + pos, len(prov) == len(D.targets(pos)),
        '%d provenance columns, one per target' % len(prov))
    tot[pos] = len(raw) + len(cand)
    del out
chk('B6', tot == {'GK': 46, 'DEF': 109, 'MID': 112, 'FWD': 107},
    'candidate vector GK %d, DEF %d, MID %d, FWD %d' % tuple(tot[p] for p in D.POS))
L('')

#  ---------------------------------------------------------------------------------- C
L('C. DEFINITIONS -- each construction recomputed independently from its sources')
L('')
for pos in D.POS:
    out = built(pos)
    n = D.num
    ref = {}
    if pos in ('GK', 'DEF', 'MID', 'FWD'):
        ref['fe_league_tier_change'] = n(out['tier_d']) - n(out['tier'])
        ref['fe_club_tier_change'] = n(out['club_tier_d']) - n(out['club_tier'])
        with np.errstate(invalid='ignore', divide='ignore'):
            m, mt = n(out['minutes']), n(out['matches'])
            ref['fe_minutes_per_match'] = np.where(mt > 0, m / mt, np.nan)
    if pos in D.OUTFIELD:
        ref['fe_possession_involvement'] = (n(out['Received passes per 90'])
                                            + n(out['Passes per 90']))
        ref['fe_expected_involvement'] = n(out['xG per 90']) + n(out['xA per 90'])
        ref['fe_aerial_duels_won'] = (n(out['Aerial duels per 90'])
                                      * n(out['Aerial duels won, %']) * 0.01)
    if pos in ('MID', 'FWD'):
        ref['fe_goals_assists'] = n(out['Goals per 90']) + n(out['Assists per 90'])
        ref['fe_successful_dribbles'] = (n(out['Dribbles per 90'])
                                         * n(out['Successful dribbles, %']) * 0.01)
        ref['fe_offensive_duels_won'] = (n(out['Offensive duels per 90'])
                                         * n(out['Offensive duels won, %']) * 0.01)
    if pos in ('DEF', 'MID'):
        ref['fe_defensive_action_volume'] = (n(out['Interceptions per 90'])
                                             + n(out['Sliding tackles per 90'])
                                             + n(out['Shots blocked per 90']))
    bad = [k for k, v in ref.items()
           if not np.allclose(n(out[k]), v, equal_nan=True, rtol=1e-9, atol=1e-12)]
    chk('C1.' + pos, not bad, '%d constructions reproduce exactly%s'
        % (len(ref), '' if not bad else '; MISMATCH %s' % bad))
    #  shares must lie in [0, 1]
    sh = [c for c in ('fe_progressive_pass_share', 'fe_progressive_run_share',
                      'fe_defensive_action_share') if c in out.columns]
    okr = all(np.nanmin(n(out[c])) >= -1e-12 and np.nanmax(n(out[c])) <= 1 + 1e-12 for c in sh)
    chk('C2.' + pos, okr, '%d share constructions lie within [0, 1]' % len(sh))
    #  a successful-action volume can never exceed its volume component
    pairs = [('fe_aerial_duels_won', 'Aerial duels per 90'),
             ('fe_successful_dribbles', 'Dribbles per 90'),
             ('fe_offensive_duels_won', 'Offensive duels per 90')]
    pairs = [(a, b) for a, b in pairs if a in out.columns]
    #  The raw layer stores metrics as float32, so a stored 100% reads back as 100.00000762939453
    #  (the float32 round-trip of 100.0) and the product then exceeds its volume component by
    #  volume * 7.6e-8.  The tolerance is therefore RELATIVE at float32 precision; an absolute
    #  1e-9 flags arithmetic that is in fact exact.
    okv, exc = True, 0.0
    for a, b_ in pairs:
        va, vb = n(out[a]), n(out[b_])
        m = np.isfinite(va) & np.isfinite(vb)
        over = va[m] - vb[m]
        if over.size:
            exc = max(exc, float(np.max(over)))
        if np.any(over > 1e-6 * np.maximum(np.abs(vb[m]), 1.0)):
            okv = False
    chk('C3.' + pos, okv, '%d successful-action volumes never exceed their volume component '
        '(largest excess %.2e, float32 representation)' % (len(pairs), exc))
    fe = [c for c in out.columns if c.startswith(F.PREFIX)]
    chk('C4.' + pos, not any(np.isinf(n(out[c])).any() for c in fe),
        'no infinity in any of the %d engineered columns' % len(fe))
    del out
L('')

#  ---------------------------------------------------------------------------------- D
L('D. DEVELOPMENT-ONLY DERIVATION -- verified by rebuilding under the wrong rule')
L('')


def fit_all_rows(objective_filter=None):
    """The same estimator fitted on ALL rows, development and test. Used only to prove that the
    production estimator is NOT this -- its output is never written anywhere."""
    def rf(objective, pos):
        d = read_full(objective, pos)
        d = d.copy()
        d['split'] = 'development'          # defeat the restriction inside F.fit
        return d
    return F.fit(rf)


est_all = fit_all_rows()
diff_any = False
for pos in D.POS:
    out = built(pos)
    nb_dev = F.norm_block(pos, out, est)
    nb_all = F.norm_block(pos, out, est_all)
    for base in nb_dev:
        a, b = nb_dev[base][0], nb_all[base][0]
        both = np.isfinite(a) & np.isfinite(b)
        if both.any() and not np.allclose(a[both], b[both]):
            diff_any = True
        #  what was WRITTEN must equal the development-only estimate
        col = F.PREFIX + 'norm__' + base
        if not np.allclose(D.num(out[col]), a, equal_nan=True):
            chk('D1.' + pos, False, 'written norm for `%s` is not the development-only estimate'
                % base)
            break
    else:
        chk('D1.' + pos, True, 'every written proposal 5 norm equals the development-only estimate')
    del out
chk('D2', diff_any,
    'fitting on all rows gives DIFFERENT norms, so the restriction is active and not vacuous')
chk('D3', est['n_panel'] == 46477 and est['n_trans'] == 16010,
    'estimators used %d panel and %d transfer development rows'
    % (est['n_panel'], est['n_trans']))
L('')

#  ---------------------------------------------------------------------------------- E
L('E. TEMPORAL VALIDITY -- no contemporaneous or later information')
L('')
metrics = est['metrics']


def norm_relaxed(pos, d, base):
    """The same tier-1 estimate but allowing the DESTINATION season itself -- the rule the
    production code must not be using."""
    tb = est['panel_pos'].xs(pos, level='pos')
    idx = {}
    for (c, s), v in tb[base].items():
        if np.isfinite(v) and tb.n.get((c, s), 0) >= F.GATE_POS:
            idx.setdefault(c, []).append((s, v))
    for c in idx:
        idx[c].sort()
    comps = d['comp_d'].astype(str).to_numpy()
    seasons = D.num(d['season_d'])
    o = np.full(len(d), np.nan)
    for i, (c, s) in enumerate(zip(comps, seasons)):
        lst = idx.get(c)
        if lst and np.isfinite(s):
            pr = [v for ssn, v in lst if ssn <= s]     # <= instead of <
            if pr:
                o[i] = pr[-1]
    return o


relaxed_differs = False
for pos in D.POS:
    out = built(pos)
    for t, base in D.pairs(pos)[:3]:
        a = D.num(out[F.PREFIX + 'norm__' + base])
        b = norm_relaxed(pos, out, base)
        both = np.isfinite(a) & np.isfinite(b)
        if both.any() and not np.allclose(a[both], b[both]):
            relaxed_differs = True
    del out
chk('E1', relaxed_differs,
    'relaxing `season < season_d` to `<=` changes the values, so strict priority is binding')
src_fields = set()
for _, r in REG[REG.candidate_input].iterrows():
    src_fields |= {x.strip() for x in str(r.source_fields).split('|')}
pro_all = set()
for pos in D.POS:
    pro_all |= set(D.prohibited(pos))
chk('E2', not (src_fields & pro_all),
    'no construction draws on any of the %d prohibited destination-outcome columns' % len(pro_all))
chk('E3', 'mv_end_eur' not in src_fields and 'mv_source_season_end_eur' not in src_fields,
    'the post-cutoff valuation columns are not used by any construction')
L('')

#  ---------------------------------------------------------------------------------- F
L('F. ASSOCIATION -- the built features reproduce what was measured and approved')
L('')
EV = {}
for fn, col in [('d04_constructions.csv', 'construction'), ('d05_context.csv', 'construction'),
                ('d06_outfield.csv', 'predictor'), ('d08_round2.csv', 'construction')]:
    f = pd.read_csv(os.path.join(os.path.dirname(FINAL), 'eda', 'out', fn))
    for _, r in f.rename(columns={col: 'c'}).iterrows():
        EV[(r.c, r['pos'], r.target)] = r.rho
MAP = {'fe_league_tier_change': 'E2 league tier change',
       'fe_club_tier_change': 'E3 club tier change',
       'fe_minutes_per_match': 'R1 minutes per match',
       'fe_valuation_vs_dest_league': 'M2 valuation vs destination league',
       'fe_mv_within_season_change': 'EC1 within-season valuation change',
       'fe_possession_involvement': 'B3 possession involvement',
       'fe_defensive_action_volume': 'B2 defensive action volume',
       'fe_xg_per_shot': 'PR12 shot quality (xG per shot)',
       'fe_progressive_pass_share': 'PR18 progressive share of passing',
       'fe_progressive_run_share': 'PR15 progressive-run share of progression',
       'fe_expected_involvement': 'PR11 expected involvement per 90',
       'fe_goals_assists': 'PR10 goals and assists per 90',
       'fe_aerial_duels_won': 'PR2 aerial duels won per 90',
       'fe_successful_dribbles': 'PR5 successful dribbles per 90',
       'fe_offensive_duels_won': 'PR4 offensive duels won per 90',
       'fe_defensive_action_share': 'PR20 defensive share of actions'}
worst, ncmp = 0.0, 0
for pos in D.POS:
    out = built(pos)
    dev = out[out['split'] == 'development']
    bad = []
    for col, key in MAP.items():
        if col not in out.columns:
            continue
        for t, base in D.pairs(pos):
            if (key, pos, base) not in EV:
                continue
            r = D.spearman(D.num(dev[col]), D.num(dev[t]))[0]
            e = EV[(key, pos, base)]
            if np.isfinite(r) and np.isfinite(e):
                ncmp += 1
                worst = max(worst, abs(r - e))
                if abs(r - e) > 1e-6:
                    bad.append('%s/%s %.6f vs %.6f' % (col, base, r, e))
    chk('F1.' + pos, not bad, 'measured associations reproduce%s'
        % ('' if not bad else '; %d MISMATCH e.g. %s' % (len(bad), bad[:2])))
    del out, dev
chk('F2', worst <= 1e-6,
    '%d signed Spearman values reproduced, worst absolute difference %.2e' % (ncmp, worst))
L('')

#  ---------------------------------------------------------------------------------- G
L('G. PROPOSAL 5 -- the approved variant D')
L('')
NB = pd.read_csv(os.path.join(os.path.dirname(FINAL), 'eda', 'out', 'd12b_norm_combined.csv'))
nb = NB.set_index(['pos', 'target'])
worst5, allpos = 0.0, True
for pos in D.POS:
    out = built(pos)
    dev = out[out['split'] == 'development']
    for t, base in D.pairs(pos):
        r = D.spearman(D.num(dev[F.PREFIX + 'norm__' + base]), D.num(dev[t]))[0]
        worst5 = max(worst5, abs(r - nb.loc[(pos, base), 'rho']))
        if r <= 0:
            allpos = False
    del out, dev
chk('G1', worst5 <= 1e-6,
    'all 36 norm associations match the approved variant D, worst difference %.2e' % worst5)
chk('G2', allpos, 'all 36 signed associations are positive, as approved')
T = pd.read_csv(os.path.join(FINAL, 'evidence', 'norm_tier_provenance.csv'))
chk('G3', np.allclose((T.tier1 + T.tier2 + T.tier3 + T.tier4 + T.none), 1.0, atol=1e-9),
    'tier provenance shares sum to 1 for every (position, metric)')
chk('G4', (T.tier1 + T.tier2).median() > 0.94,
    'position-specific tiers serve %.1f%% of development rows'
    % (100 * (T.tier1 + T.tier2).median()))
L('')

#  ---------------------------------------------------------------------------------- H
L('H. REGISTRY')
L('')
chk('H1', len(REG) == sum(F.EXPECTED[p] + len(D.targets(p)) for p in D.POS),
    '%d registry rows = engineered candidates plus provenance columns' % len(REG))
chk('H2', REG[REG.candidate_input].groupby('pos').size().to_dict()
    == {p: F.EXPECTED[p] for p in D.POS}, 'registry candidate counts match the approved totals')
chk('H3', REG.formula.notna().all() and (REG.formula.astype(str).str.len() > 5).all(),
    'every registry row carries a formula')
chk('H4', REG.source_fields.notna().all(), 'every registry row names its source fields')
chk('H5', set(REG.proposal.unique()) == {p for p, _, _, _, _, _ in F.PLAN},
    'the registry covers exactly the %d approved proposals' % len(F.PLAN))
L('')

L('=' * 112)
L('%d checks, %d passed, %d failed'
  % (len([x for x in OUT if x.lstrip().startswith('[')]),
     len([x for x in OUT if x.lstrip().startswith('[PASS]')]), NFAIL))
L('=' * 112)

io.open(os.path.join(FINAL, 'VALIDATION.txt'), 'w', encoding='utf-8').write('\n'.join(OUT) + '\n')
print('\n'.join(OUT[-6:]))
print('')
print('wrote final/VALIDATION.txt')
sys.exit(1 if NFAIL else 0)
