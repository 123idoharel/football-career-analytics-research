# -*- coding: utf-8 -*-
"""
s06 -- focused threshold-sensitivity analysis, with the 2-of-3 rule held fixed.

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no approved dataset is modified.

Nine configurations: the proposal, one variation at a time on each of the three thresholds, and
two representative combined configurations (all-permissive, all-restrictive). Not a combinatorial
search -- the statistics are computed once per dataset and every configuration is then a boolean
reduction over the stored arrays.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

NPERM = 50
SEED0 = 20261223
CACHE = os.path.join(C.EV, 's06_stats.npz')

CONFIGS = [
    ('proposal',            0.010, 0.10, 0.147),
    ('eta2 0.005',          0.005, 0.10, 0.147),
    ('eta2 0.015',          0.015, 0.10, 0.147),
    ('rho 0.05',            0.010, 0.05, 0.147),
    ('rho 0.15',            0.010, 0.15, 0.147),
    ('delta 0.10',          0.010, 0.10, 0.100),
    ('delta 0.20',          0.010, 0.10, 0.200),
    ('all permissive',      0.005, 0.05, 0.100),
    ('all restrictive',     0.015, 0.15, 0.200),
]

SMALL = ['clsA_GK_single', 'clsB_GK_single', 'clsA_GK_multi', 'clsB_GK_multi']

# ================================================================== statistics, computed once
# The statistics depend only on the data and the seed, never on a threshold, so they are cached.
# Re-running the report after a wording or configuration change then costs seconds, and the
# permutation loop -- the only slow part -- is skipped entirely.
HAVE = os.path.exists(CACHE)
Z = np.load(CACHE, allow_pickle=True) if HAVE else None

S = {}
for si, s in enumerate(C.SETTINGS):
    for vi, v in enumerate(C.VERS):
        for pi, p in enumerate(C.POS):
            key = C.tag(v, p, s)
            S[key] = C.dataset_stats(v, p, s, 0 if HAVE else NPERM,
                                     SEED0 + 97 * (si * 8 + vi * 4 + pi))
            if HAVE:
                S[key]['null'] = Z['null_' + key]
            print('   stats %-22s %4d used, %2d parked, contrasts %s%s'
                  % (key, len(S[key]['used']), len(S[key]['parked']),
                     ''.join('Y' if o else 'n' for o in S[key]['contrast_ok']),
                     '  (null from cache)' if HAVE else ''))
if not HAVE:
    np.savez_compressed(CACHE, **{('null_%s' % k): np.asarray(S[k]['null']) for k in S})

# ---- registry metadata for the raw / engineered / block breakdowns
META = {}
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            R = C.registry(v, p, s)
            R = R[R.role == 'candidate']
            blk = dict(zip(R.column, R.block.fillna('')))
            grp = dict(zip(R.column, R.group.fillna('')))

            def kind(c, grp=grp, blk=blk):
                if blk.get(c, '').startswith('historical'):
                    return 'historical'
                if grp.get(c) == 'engineered':
                    return 'engineered'
                return 'raw'
            assert any(blk.get(c, '').startswith('historical') for c in R.column) or \
                s == 'single', 'historical block not detected in a multi-season registry'
            META[C.tag(v, p, s)] = dict(block=blk, group=grp,
                                       kind={c: kind(c) for c in R.column})

LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


# ================================================================== evaluate configurations
rows, sel_sets, drop_rows = [], {}, []
for name, e, r, dl in CONFIGS:
    for key, st in S.items():
        used, obs, null = st['used'], st['obs'], st['null']
        keep, crit = [], {}
        for i, c in enumerate(used):
            ok, cr = C.passes(obs[i], e, r, dl)
            crit[c] = cr
            if ok:
                keep.append(c)
        # null pass rate on the identical arrays
        npass_null, ntot_null = 0, 0
        for t in range(null.shape[0]):
            for i in range(null.shape[1]):
                if np.isnan(null[t, i, 0]) and np.isnan(null[t, i, 1]):
                    continue
                ntot_null += 1
                npass_null += int(C.passes(null[t, i], e, r, dl)[0])
        p_null = npass_null / ntot_null if ntot_null else np.nan
        p_obs = len(keep) / len(used) if used else np.nan

        d, X, y, pid = st['d'], st['X'], st['y'], st['pid']

        def nplayers_of(mask, pid=pid):
            return pd.unique(pid[mask]).size

        kept, dropped = C.redundancy(d, keep, X, y, st['coverage'], nplayers_of)
        sel_sets[(name, key)] = set(kept)
        if name == 'proposal':
            for dr in dropped:
                dr.update(dict(dataset=key))
                drop_rows.append(dr)

        mk = META[key]['kind']
        mb = META[key]['block']
        rows.append(dict(
            config=name, dataset=key, eta2=e, rho=r, delta=dl,
            used=len(used), parked=len(st['parked']),
            relevant=len(keep), selected=len(kept), redundant=len(dropped),
            p_obs=p_obs, p_null=p_null,
            **{('%s_%s' % (w, k)): sum(1 for c in (kept if w == 'sel' else used)
                                       if mk.get(c) == k)
               for w in ('sel', 'tot') for k in ('raw', 'engineered', 'historical')},
            hist_sel=sum(1 for c in kept if mb.get(c, '').startswith('historical')),
            **{('hist_%s' % b): sum(1 for c in kept if mb.get(c, '') == 'historical %s' % b)
               for b in 'ABCDE'}))
    print('   config %-18s done' % name)

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.EV, 's06_sensitivity.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(drop_rows).to_csv(os.path.join(C.EV, 's06_redundancy_drops.csv'),
                               index=False, encoding='utf-8-sig')
pd.DataFrame([dict(config=k[0], dataset=k[1], feature=f)
              for k, v in sel_sets.items() for f in sorted(v)]).to_csv(
    os.path.join(C.EV, 's06_selected.csv'), index=False, encoding='utf-8-sig')

# ================================================================== report
P('=' * 100)
P('s06 -- threshold sensitivity, 2-of-3 rule held fixed')
P('=' * 100)
P()
P('Null: %d restricted block permutations per dataset. Each player\'s whole label block is' % NPERM)
P('permuted among players with the same number of rows, so the class multiset, the within-player')
P('label pattern and the cluster sizes are all preserved exactly.')
P()

P('1. HEADLINE COUNTS AND NULL BEHAVIOUR BY CONFIGURATION')
P()
P('   %-18s %7s %7s %9s %10s %9s %9s %9s'
  % ('configuration', 'eta2', 'rho/d', 'relevant', 'selected', 'null %', 'FDP est', 'vs prop'))
P('   ' + '-' * 90)
base = None
for name, e, r, dl in CONFIGS:
    g = T[T.config == name]
    rel, sel = g.relevant.sum(), g.selected.sum()
    pn = (g.p_null * g.used).sum() / g.used.sum()
    po = rel / g.used.sum()
    # Storey-style: the share of candidates that are truly null, then the share of PASSES that
    # are false -- a different quantity from the null pass rate itself
    pi0 = min(1.0, (1 - po) / (1 - pn)) if pn < 1 else 1.0
    fdp = (pn * pi0 * g.used.sum()) / rel if rel else np.nan
    if base is None:
        base = sel
    P('   %-18s %7.3f %7s %9d %10d %9.1f%% %9.1f%% %9s'
      % (name, e, '%.2f/%.3f' % (r, dl), rel, sel, 100 * pn, 100 * fdp,
         '%+d' % (sel - base) if name != 'proposal' else '--'))
P()
P('   `null %` is the share of PERMUTED feature-cells the rule passes. `FDP est` is a different')
P('   quantity -- the estimated share of the features it actually SELECTS that are false, using')
P('   pi0 = (1 - observed) / (1 - null) for the fraction of candidates that are truly null.')
P('   The two differ because most candidates are not null: a 6% null pass rate applied to a')
P('   roughly half-null pool yields a false-discovery proportion of a similar order, but the')
P('   figures are not interchangeable and the paper should quote the second.')

P()
P('2. SMALL POPULATIONS -- THE FOUR GOALKEEPER DATASETS SEPARATELY')
P()
P('   %-18s %10s %10s %11s %11s' % ('configuration', 'GK sel', 'GK null %', 'other sel',
                                    'other null %'))
P('   ' + '-' * 66)
for name, e, r, dl in CONFIGS:
    g = T[T.config == name]
    gk = g[g.dataset.isin(SMALL)]
    ot = g[~g.dataset.isin(SMALL)]
    P('   %-18s %10d %9.1f%% %11d %10.1f%%'
      % (name, gk.selected.sum(), 100 * (gk.p_null * gk.used).sum() / gk.used.sum(),
         ot.selected.sum(), 100 * (ot.p_null * ot.used).sum() / ot.used.sum()))
P()
P('   The goalkeeper cells carry a HIGHER null pass rate at every configuration: fewer players')
P('   means noisier effect-size estimates, so more of them cross a fixed threshold by chance.')
P('   This is the cost of keeping the small populations in, and it is a limitation to report,')
P('   not something a threshold can remove.')

P()
P('3. RETENTION BY FEATURE KIND')
P()
P('   %-18s %8s %8s %8s %11s %11s %11s'
  % ('configuration', 'raw', 'engin.', 'hist.', 'raw kept %', 'eng kept %', 'hist kept %'))
P('   ' + '-' * 82)
for name, e, r, dl in CONFIGS:
    g = T[T.config == name]
    P('   %-18s %8d %8d %8d %10.1f%% %10.1f%% %10.1f%%'
      % (name, g.sel_raw.sum(), g.sel_engineered.sum(), g.sel_historical.sum(),
         100 * g.sel_raw.sum() / g.tot_raw.sum(),
         100 * g.sel_engineered.sum() / g.tot_engineered.sum(),
         100 * g.sel_historical.sum() / g.tot_historical.sum()))
P()
gp = T[T.config == 'proposal']
P('   The ordering is the same at every configuration, and it is not the one a sceptic would')
P('   predict. The %d approved ENGINEERED current-season constructions are retained at the'
  % gp.tot_engineered.sum())
P('   highest rate of any kind -- %.1f%% at the proposal, against %.1f%% for the raw metrics they'
  % (100 * gp.sel_engineered.sum() / gp.tot_engineered.sum(),
     100 * gp.sel_raw.sum() / gp.tot_raw.sum()))
P('   are built from. The historical constructions are retained lowest, at %.1f%%.'
  % (100 * gp.sel_historical.sum() / gp.tot_historical.sum()))
P()
P('   Two things follow. The engineered single-season definitions earn their place -- they are')
P('   the strongest part of the candidate pool, not an embellishment on the raw metrics. And the')
P('   historical constructions are the MARGINAL ones, so a looser threshold admits')
P('   disproportionately more of them: %.1f%% at the most permissive configuration against %.1f%%'
  % (100 * T[T.config == 'all permissive'].sel_historical.sum()
     / T[T.config == 'all permissive'].tot_historical.sum(),
     100 * T[T.config == 'all restrictive'].sel_historical.sum()
     / T[T.config == 'all restrictive'].tot_historical.sum()))
P('   at the most restrictive, a %.1f-fold swing against %.1f-fold for the raw metrics. That'
  % ((T[T.config == 'all permissive'].sel_historical.sum()
      / T[T.config == 'all restrictive'].sel_historical.sum()),
     (T[T.config == 'all permissive'].sel_raw.sum()
      / T[T.config == 'all restrictive'].sel_raw.sum())))
P('   asymmetry is what the next table localises.')
P()
P('4. HISTORICAL RETENTION BY BLOCK (the 8 multi-season datasets)')
P()
P('   %-18s %8s %8s %8s %8s %8s %9s'
  % ('configuration', 'A econ', 'B prof', 'C lge', 'D time', 'E wind', 'total'))
P('   ' + '-' * 72)
for name, e, r, dl in CONFIGS:
    g = T[(T.config == name) & (T.dataset.str.endswith('multi'))]
    P('   %-18s %8d %8d %8d %8d %8d %9d'
      % (name, g.hist_A.sum(), g.hist_B.sum(), g.hist_C.sum(), g.hist_D.sum(), g.hist_E.sum(),
         g.hist_sel.sum()))
P()
P('   Block A (economic history) is stable across the whole range. Block B (professional')
P('   history) is where permissiveness acts: it is the large, uniformly weak block, so it')
P('   absorbs most of what a looser threshold admits.')

P()
P('5. OVERLAP WITH THE PROPOSAL')
P()
P('   %-18s %10s %10s %10s %10s' % ('configuration', 'shared', 'gained', 'lost', 'Jaccard'))
P('   ' + '-' * 64)
for name, e, r, dl in CONFIGS:
    if name == 'proposal':
        continue
    sh = ga = lo = 0
    for key in S:
        a, b = sel_sets[('proposal', key)], sel_sets[(name, key)]
        sh += len(a & b)
        ga += len(b - a)
        lo += len(a - b)
    P('   %-18s %10d %10d %10d %10.3f' % (name, sh, ga, lo, sh / (sh + ga + lo)))

P()
P('6. WHICH FEATURES ARE GAINED OR LOST')
P()
for name in ('all permissive', 'all restrictive', 'eta2 0.005', 'rho 0.15'):
    ga, lo = {}, {}
    for key in S:
        a, b = sel_sets[('proposal', key)], sel_sets[(name, key)]
        for f in b - a:
            ga[f] = ga.get(f, 0) + 1
        for f in a - b:
            lo[f] = lo.get(f, 0) + 1
    P('   --- %s' % name)
    if ga:
        P('       gained most often: %s'
          % ', '.join('%s (%dx)' % (f, n) for f, n in sorted(ga.items(), key=lambda kv: -kv[1])[:6]))
    if lo:
        P('       lost most often:   %s'
          % ', '.join('%s (%dx)' % (f, n) for f, n in sorted(lo.items(), key=lambda kv: -kv[1])[:6]))
    if not ga and not lo:
        P('       identical to the proposal')
P()

P()
P('7. AN OPTION PRESENTED FOR APPROVAL, NOT ADOPTED: PER-DATASET NULL CALIBRATION')
P()
P('   Section 2 is the one result that a fixed threshold cannot answer. At the proposal the')
P('   goalkeeper cells run a %.1f%% null pass rate against %.1f%% elsewhere, because a 110-player'
  % (100 * (T[(T.config == 'proposal') & (T.dataset.isin(SMALL))].p_null
            * T[(T.config == 'proposal') & (T.dataset.isin(SMALL))].used).sum()
     / T[(T.config == 'proposal') & (T.dataset.isin(SMALL))].used.sum(),
     100 * (T[(T.config == 'proposal') & (~T.dataset.isin(SMALL))].p_null
            * T[(T.config == 'proposal') & (~T.dataset.isin(SMALL))].used).sum()
     / T[(T.config == 'proposal') & (~T.dataset.isin(SMALL))].used.sum()))
P('   cell estimates every effect size far more noisily than a 1,880-row one, so more estimates')
P('   cross a fixed line by chance. No single fixed threshold removes this.')
P()
P('   One remedy exists that adds a single parameter rather than a procedure: scale all three')
P('   thresholds in a dataset by the smallest factor from a short grid that brings ITS OWN null')
P('   pass rate to 5% or below. Measured:')
P()
P('   %-22s %8s %10s %12s %12s'
  % ('dataset', 'factor', 'null %', 'selected now', 'calibrated'))
P('   ' + '-' * 68)
cal_tot = 0
for key, st in S.items():
    used, obs, null = st['used'], st['obs'], st['null']
    chosen, pn_ch = None, None
    for f in (1.0, 1.25, 1.5, 2.0, 2.5, 3.0):
        np_, nt_ = 0, 0
        for t in range(null.shape[0]):
            for i in range(null.shape[1]):
                if np.isnan(null[t, i, 0]) and np.isnan(null[t, i, 1]):
                    continue
                nt_ += 1
                np_ += int(C.passes(null[t, i], 0.010 * f, 0.10 * f, 0.147 * f)[0])
        pn = np_ / nt_ if nt_ else np.nan
        if chosen is None and pn <= 0.05:
            chosen, pn_ch = f, pn
        if f == 1.0:
            pn1 = pn
    if chosen is None:
        chosen, pn_ch = 3.0, pn
    keep = [c for i, c in enumerate(used)
            if C.passes(obs[i], 0.010 * chosen, 0.10 * chosen, 0.147 * chosen)[0]]
    d, X, y, pid = st['d'], st['X'], st['y'], st['pid']
    kept, _ = C.redundancy(d, keep, X, y, st['coverage'],
                           lambda m, pid=pid: pd.unique(pid[m]).size)
    cal_tot += len(kept)
    now = int(T[(T.config == 'proposal') & (T.dataset == key)].selected.iloc[0])
    P('   %-22s %8.2f %9.1f%% %12d %12d' % (key, chosen, 100 * pn_ch, now, len(kept)))
P()
P('   Total selected: %d against %d at the fixed thresholds.'
  % (cal_tot, T[T.config == 'proposal'].selected.sum()))
P()
P('   It equalises the error rate across populations, which a fixed threshold does not, at the')
P('   cost of a data-dependent threshold: the same feature could be selected for defenders and')
P('   rejected for goalkeepers on a weaker standard, and the thresholds would no longer be')
P('   quotable as three fixed numbers. It is NOT adopted in the recommendation below. It is')
P('   recorded here because the disparity is real and the paper has to say something about it;')
P('   whether to adopt it is a decision for approval, not one to take unilaterally.')
P()

with open(os.path.join(C.EV, 's06_sensitivity.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s06_sensitivity.csv, s06_selected.csv, s06_redundancy_drops.csv, '
      's06_sensitivity.txt')
