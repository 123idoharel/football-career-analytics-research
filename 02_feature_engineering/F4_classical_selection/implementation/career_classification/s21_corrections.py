# -*- coding: utf-8 -*-
"""
s21 -- measurements required by the approved documentation corrections.

CORRECTIONS ONLY. No threshold, rule or procedure changes. Nothing here alters a selection; every
figure is a measurement needed to state something in PROPOSAL.md correctly.

The nine items:
  1. eta^2 interpretation -- a share of the FEATURE's variance, not of class-membership variance,
     and the descriptive estimate is separable from the ANOVA inferential assumptions.
  2. 129 candidate-variable removals vs 133 encoded-column removals.
  3. the goalkeeper null pass rate is P(pass | uninformative), NOT the noise share of what was kept.
  4. the professional-development median max|Cliff d| = 0.097 EXCEEDS the 50% threshold 0.0735.
  5. remaining mixed-unit retention percentages (section 2.2 offered-vs-retained).
  6. the permutation-stage redundancy approximation, disclosed beside the null tables.
  7. the eta^2-vs-omega^2 bias statement for small populations (the previous claim had it backwards).
  8. the market-value temporal-validity conclusion scoped to the inputs actually verified.
  9. nothing removed.
"""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

ETA2, RHO, DELTA = 0.0085, 0.085, 0.12495
LADDER = [0, 15, 30, 50]
THR = {p: dict(eta2=round(0.01 * (1 - p / 100.0), 6), rho=round(0.1 * (1 - p / 100.0), 6),
               delta=round(0.147 * (1 - p / 100.0), 6)) for p in LADDER}
SMALL = ['clsA_GK_single', 'clsB_GK_single', 'clsA_GK_multi', 'clsB_GK_multi']
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


T18 = pd.read_csv(os.path.join(C.EV, 's18_sensitivity.csv'))
SEL = pd.read_csv(os.path.join(C.EV, 's18_selected.csv'))
DRP = pd.read_csv(os.path.join(C.EV, 's18b_drops.csv'))


def wmean(g, col):
    return (g[col] * g.used).sum() / g.used.sum()


def fdp(nullrate, obsrate):
    return nullrate * ((1 - obsrate) / (1 - nullrate)) / obsrate


P('=' * 104)
P('s21 -- measurements for the approved documentation corrections')
P('=' * 104)

# =================================================================== 2. two removal counts
P()
P('2. REDUNDANCY REMOVALS -- TWO UNITS')
P()
g = T18[T18.pct == 15]
cand_rem = int(g.cand_rel.sum() - g.cand_final.sum())
col_rem = int(g.col_rel.sum() - g.col_final.sum())
ind_rem = int(DRP.dropped_is_indicator.sum())
P('   candidate-variable removals  %d   (925 relevant -> 796 final)' % cand_rem)
P('   encoded-column removals      %d   (971 relevant -> 838 final)' % col_rem)
P('   of which indicator columns   %d   (%s)'
  % (ind_rem, ', '.join(sorted({c.split('=')[0] for c in DRP[DRP.dropped_is_indicator].dropped}))))
P('   %d - %d = %d   -- the two counts differ by exactly the pruned indicators, because dropping an'
  % (col_rem, ind_rem, col_rem - ind_rem))
P('   indicator column does not remove the categorical VARIABLE: its other levels remain encoded.')
assert col_rem == int(g.redundant.sum()) == 133
assert cand_rem == col_rem - ind_rem == 129
P('   CHECK: both counts reconcile exactly.')

# =================================================================== 3. goalkeeper FDP
P()
P('3. GOALKEEPER CELLS -- WHAT THE 32.4% IS AND IS NOT')
P()
P('   %-10s %10s %10s %10s %12s' % ('relaxation', 'GK null', 'GK obs', 'GK ratio', 'GK est. FDP'))
P('   ' + '-' * 58)
gkfdp = {}
for p in LADDER:
    gg = T18[(T18.pct == p) & (T18.dataset.isin(SMALL))]
    n, o = wmean(gg, 'null_fin'), wmean(gg, 'obs_fin')
    gkfdp[p] = 100 * fdp(n, o)
    P('   %-10s %9.1f%% %9.1f%% %10.2f %11.1f%%'
      % ('%d%%' % p, 100 * n, 100 * o, o / n, gkfdp[p]))
P()
P('   At the adopted configuration the goalkeeper null pass rate is %.1f%% and the goalkeeper'
  % (100 * wmean(T18[(T18.pct == 15) & (T18.dataset.isin(SMALL))], 'null_fin')))
P('   observed pass rate is %.1f%%. The null rate is the probability that an UNINFORMATIVE feature'
  % (100 * wmean(T18[(T18.pct == 15) & (T18.dataset.isin(SMALL))], 'obs_fin')))
P('   passes, not the share of the retained goalkeeper columns that is noise. The corresponding')
P('   estimated FDP is %.1f%%, and it rests on the section 5.2 assumptions.' % gkfdp[15])
P()
ot = T18[(T18.pct == 15) & (~T18.dataset.isin(SMALL))]
P('   For comparison, outside goalkeepers: null %.1f%%, observed %.1f%%, estimated FDP %.1f%%.'
  % (100 * wmean(ot, 'null_fin'), 100 * wmean(ot, 'obs_fin'),
     100 * fdp(wmean(ot, 'null_fin'), wmean(ot, 'obs_fin'))))

# =================================================================== 4. prof-devel medians
P()
P('4. PROFESSIONAL-DEVELOPMENT MEDIANS AGAINST EACH RUNG')
P()
rows = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            S = C.dataset_stats(v, p, s, 0, 0)
            reg = C.registry(v, p, s)
            blk = dict(zip(reg.column, reg.block.fillna('')))
            for i, c in enumerate(S['used']):
                st = S['obs'][i]
                dv = [abs(x) for x in st[2:] if np.isfinite(x)]
                rows.append(dict(dataset=key, setting=s, feature=c, block=str(blk.get(c, '')),
                                 eta2=st[0], rho=abs(st[1]) if np.isfinite(st[1]) else np.nan,
                                 delta=max(dv) if dv else np.nan))
            print('   scored %-22s %d features' % (key, len(S['used'])))
A = pd.DataFrame(rows)
A.to_csv(os.path.join(C.EV, 's21_cells.csv'), index=False, encoding='utf-8-sig')
MS = A[A.setting == 'multi']
BLK = {'professional development': 'historical B', 'raw professional': '',
       'economic development': 'historical A'}
pd_ = MS[MS.block == 'historical B']
raw = MS[MS.block == 'current']

P()
P('   Medians over the EIGHT MULTI-SEASON datasets (the only place historical features exist).')
P()
P('   %-28s %10s %10s %10s %8s' % ('', 'eta^2', '|rho|', 'max|d|', 'n cells'))
P('   ' + '-' * 70)
for lab, t in [('professional development', pd_), ('current-season candidates', raw)]:
    P('   %-28s %10.4f %10.4f %10.4f %8d'
      % (lab, t.eta2.median(), t.rho.median(), t.delta.median(), len(t)))
P()
P('   %-28s %10s %10s %10s' % ('threshold at', 'eta^2', '|rho|', 'max|d|'))
P('   ' + '-' * 62)
for p in LADDER:
    t = THR[p]
    mk = lambda v, th: '%.5f %s' % (th, 'BELOW' if v < th else 'ABOVE')
    P('   %-28s %16s %16s %16s'
      % ('%d%%' % p, mk(pd_.eta2.median(), t['eta2']), mk(pd_.rho.median(), t['rho']),
         mk(pd_.delta.median(), t['delta'])))
P()
P('   CORRECTION. The professional-development median max|d| = %.4f EXCEEDS the 50%% threshold of'
  % pd_.delta.median())
P('   %.5f. It is below the other three rungs only. The earlier claim that all three medians lie'
  % THR[50]['delta'])
P('   below EVERY threshold on the ladder is therefore wrong for Cliff`s delta at the 50% rung.')
P()
P('   Share of professional-development cells passing EACH criterion, by rung:')
P()
P('   %-10s %12s %12s %12s %14s' % ('relaxation', 'eta^2 pass', '|rho| pass', 'max|d| pass',
                                    'selected 2-of-3'))
P('   ' + '-' * 66)
for p in LADDER:
    t = THR[p]
    ce = (pd_.eta2 >= t['eta2'])
    cr = (pd_.rho >= t['rho'])
    cd = (pd_.delta >= t['delta'])
    sel = (ce.astype(int) + cr.astype(int) + cd.astype(int)) >= 2
    P('   %-10s %11.1f%% %11.1f%% %11.1f%% %13.1f%%'
      % ('%d%%' % p, 100 * ce.mean(), 100 * cr.mean(), 100 * cd.mean(), 100 * sel.mean()))
P()
P('   This is the mechanism behind the jump from 35 to 102 columns at 50%: the delta criterion')
P('   crosses the category`s own median there, so it begins to fire on more than half the cells and')
P('   carries them to a second criterion.')

# =================================================================== 5. units in category table
P()
P('5. RETENTION BY CATEGORY, EACH UNIT SEPARATELY')
P()
CAT6 = ['raw professional', 'engineered current', 'economic information',
        'other current context', 'economic development', 'professional development',
        'other historical']
# candidate-variable units: numeric selections + selected categorical VARIABLES
cv = {}
for p in LADDER:
    s = SEL[SEL.pct == p]
    num = s[~s.is_indicator].groupby('block6').size()
    nvar = s[s.is_indicator].assign(var=lambda t: t.feature.str.split('=').str[0]) \
        .groupby(['dataset', 'var']).size().shape[0]
    cv[p] = (num, nvar)
offered_cand = {b: int(T18[T18.pct == 0]['tot_' + b].sum()) for b in CAT6}
P('   CANDIDATE VARIABLES (offered 1,692 = 1,664 numeric + 28 categorical variables)')
P()
P('   %-28s %8s' % ('category', 'offered') + ''.join('%13s' % ('%d%%' % p) for p in LADDER))
P('   ' + '-' * 92)
cand_tot_check = {p: 0 for p in LADDER}
for b in CAT6:
    cells = []
    for p in LADDER:
        num, nvar = cv[p]
        n = int(num.get(b, 0)) + (nvar if b == 'other current context' else 0)
        cand_tot_check[p] += n
        cells.append('%d (%.0f%%)' % (n, 100 * n / offered_cand[b]))
    P('   %-28s %8d' % (b, offered_cand[b]) + ''.join('%13s' % c for c in cells))
P('   ' + '-' * 92)
P('   %-28s %8d' % ('TOTAL', sum(offered_cand.values()))
  + ''.join('%13s' % ('%d (%.1f%%)' % (cand_tot_check[p],
                                       100 * cand_tot_check[p] / sum(offered_cand.values())))
            for p in LADDER))
for p in LADDER:
    assert cand_tot_check[p] == int(T18[T18.pct == p].cand_final.sum()), (p, cand_tot_check[p])
P('   CHECK: every column totals the cand_final figure in s18_sensitivity.csv.')
P()
P('   FEATURE COLUMNS (counts only -- no percentage, because the denominator above is in the other')
P('   unit; the 28 categorical variables have no fixed column count until they are encoded)')
P()
P('   %-28s' % 'category' + ''.join('%13s' % ('%d%%' % p) for p in LADDER))
P('   ' + '-' * 84)
for b in CAT6:
    P('   %-28s' % b + ''.join('%13d' % int(T18[T18.pct == p]['fin_' + b].sum())
                               for p in LADDER))
P('   ' + '-' * 84)
P('   %-28s' % 'TOTAL' + ''.join('%13d' % int(T18[T18.pct == p].col_final.sum()) for p in LADDER))

# =================================================================== 6. the approximation
P()
P('6. THE PERMUTATION-STAGE APPROXIMATION -- EXTENT AT THE ADOPTED CONFIGURATION')
P()
nrows = {}
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            nrows[key] = len(C.load(v, p, s))
DRP['full_rows'] = DRP.dataset.map(nrows)
DRP['partial'] = DRP.rows < DRP.full_rows
P('   The null figures resolve retention ties on FULL-ROW statistics; the observed figures use the')
P('   approved five-step rule on each pair`s COMMON rows. The two can differ only for a pair with')
P('   incomplete overlap.')
P()
P('   decisions at the adopted configuration           %d' % len(DRP))
P('   of those, pairs with incomplete overlap          %d' % int(DRP.partial.sum()))
P('   resolved on coverage (step 3)                    %d'
  % int(DRP.reason.str.startswith('lower coverage').sum()))
P('   complete-overlap pairs, where the two rules coincide  %d' % int((~DRP.partial).sum()))
P()
by = DRP[DRP.partial].reason.str.split(' (', regex=False).str[0].value_counts()
for k, n in by.items():
    P('      %-50s %d' % (k, n))
P()
P('   No OBSERVED number in this study uses the approximation. It affects only the null columns of')
P('   the tables in sections 2.3, 2.4, 2.5, 2.6 and 3.1, and only through the %d pairs above.'
  % int(DRP.partial.sum()))

# =================================================================== 7. eta2 vs omega2
P()
P('7. eta^2 AGAINST omega^2 FOR THE NUMERIC CRITERION -- THE BIAS GROWS AS n FALLS')
P()
P('   For a one-way layout with k groups and n observations the bias-corrected estimator is')
P('   omega^2 = (SS_b - (k-1)MS_w) / (SS_t + MS_w), and eta^2 - omega^2 is approximately')
P('   (k-1)(1-eta^2)/n. With k = 3 that is about 2/n, so it GROWS as the population shrinks --')
P('   the opposite of what an earlier draft stated.')
P()
rows = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            S = C.dataset_stats(v, p, s, 0, 0)
            d, y, X = S['d'], S['y'], S['X']
            diffs, flips = [], 0
            for i, c in enumerate(S['used']):
                x = X[c]
                m = np.isfinite(x)
                xs, ys = x[m], y[m]
                groups = [xs[ys == k] for k in (0, 1, 2)]
                groups = [gg for gg in groups if len(gg) >= 2 and np.ptp(gg) > 0]
                k_, n_ = len(groups), sum(len(gg) for gg in groups)
                if k_ < 2 or n_ - k_ < 2:
                    continue
                gm = np.concatenate(groups).mean()
                ssb = sum(len(gg) * (gg.mean() - gm) ** 2 for gg in groups)
                ssw = sum(((gg - gg.mean()) ** 2).sum() for gg in groups)
                sst, msw = ssb + ssw, ssw / (n_ - k_)
                e2 = ssb / sst
                w2 = (ssb - (k_ - 1) * msw) / (sst + msw)
                diffs.append(e2 - w2)
                st = S['obs'][i]
                sel_e = C.passes(st, ETA2, RHO, DELTA)[0]
                st_w = [w2] + list(st[1:])
                sel_w = C.passes(st_w, ETA2, RHO, DELTA)[0]
                flips += int(sel_e != sel_w)
            diffs = np.array(diffs)
            rows.append(dict(dataset=key, rows=len(d), players=int(d.pid.nunique()),
                             n_cells=len(diffs), med=float(np.median(diffs)),
                             mx=float(diffs.max()), approx=2.0 / len(d), flips=flips))
            print('   measured %-22s median %.4f  max %.4f  flips %d'
                  % (key, np.median(diffs), diffs.max(), flips))
B = pd.DataFrame(rows)
B.to_csv(os.path.join(C.EV, 's21_omega_bias.csv'), index=False, encoding='utf-8-sig')
P('   %-22s %7s %9s %11s %11s %11s %8s'
  % ('dataset', 'rows', 'players', 'median gap', 'max gap', '~2/n', 'flips'))
P('   ' + '-' * 86)
for _, r in B.iterrows():
    P('   %-22s %7d %9d %11.4f %11.4f %11.4f %8d'
      % (r['dataset'], r['rows'], r['players'], r['med'], r['mx'], r['approx'], r['flips']))
P('   ' + '-' * 86)
P('   %-22s %7s %9s %11.4f %11.4f %11s %8d'
  % ('MEDIAN / MAX / TOTAL', '', '', B.med.median(), B.mx.max(), '', int(B.flips.sum())))
P()
P('   The gap is largest exactly where the populations are smallest: %.4f median in %s'
  % (B.loc[B.med.idxmax(), 'med'], B.loc[B.med.idxmax(), 'dataset']))
P('   (%d rows) against %.4f in %s (%d rows). At the adopted eta^2 threshold of %.4f the gap in the'
  % (B.loc[B.med.idxmax(), 'rows'], B.med.min(), B.loc[B.med.idxmin(), 'dataset'],
     B.loc[B.med.idxmin(), 'rows'], ETA2))
P('   smallest datasets is of the same order as the threshold itself, so eta^2 at the line there is')
P('   an optimistic estimate of the population quantity Cohen`s benchmark describes.')
P()
P('   Substituting omega^2 for eta^2 in the numeric criterion, at the same threshold, would change')
P('   %d of %d selections. The procedure is NOT changed -- eta^2 is retained as approved -- and this'
  % (int(B.flips.sum()), int(B.n_cells.sum())))
P('   is recorded as a limitation of the numeric criterion in small populations.')

# =================================================================== 8. market-value provenance
P()
P('8. MARKET-VALUE PROVENANCE -- WHAT WAS ACTUALLY VERIFIED')
P()
SLOT = re.compile(r'_s(\d+)\b')
prov, offenders = [], []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            reg = C.registry(v, p, s)
            cand = reg.query("role == 'candidate'")
            depth = 5 if s == 'multi' else 1
            for _, r in cand.iterrows():
                txt = '%s %s' % (r.get('source', ''), r.get('formula', ''))
                slots = [int(m) for m in SLOT.findall(str(txt))]
                mx = max(slots) if slots else 0
                if mx > 5:
                    offenders.append((key, r.column, txt))
                if 'mv' in str(r.column).lower() or 'mv_' in str(txt):
                    prov.append(dict(dataset=key, column=r.column, block=r.get('block', ''),
                                     source=r.get('source', ''), max_slot=mx))
PR = pd.DataFrame(prov)
PR.to_csv(os.path.join(C.EV, 's21_mv_provenance.csv'), index=False, encoding='utf-8-sig')
P('   Market-value-derived candidate cells: %d across the 16 datasets, resolving to %d distinct'
  % (len(PR), PR.column.nunique()))
P('   columns: %s' % ', '.join(sorted(PR.column.unique())))
P()
P('   %-22s %-28s %12s' % ('column', 'registry source', 'max slot'))
P('   ' + '-' * 68)
for col, gg in PR.groupby('column'):
    P('   %-22s %-28s %12d' % (col, str(gg.source.iloc[0])[:28], int(gg.max_slot.max())))
P()
P('   Every market-value input resolves to slots s1..s5 -- the INPUT panel, with _s1 the cutoff.')
ALLC = pd.concat([C.registry(v, p, s).query("role == 'candidate'")
                  for s in C.SETTINGS for v in C.VERS for p in C.POS])
ALLSLOT = [int(m) for _, r in ALLC.iterrows()
           for m in SLOT.findall('%s %s' % (r.get('source', ''), r.get('formula', '')))]
P('   Across all %d candidate cells in the 16 registries the maximum slot referenced in any source'
  % len(ALLC))
P('   or formula is s%d, and %d candidates reference a slot beyond the input panel.'
  % (max(ALLSLOT or [0]), len(offenders)))
if offenders:
    for o in offenders[:20]:
        P('      OFFENDER %s' % (o,))
P()
P('   What this verifies: the two level features mv_end_eur / mv_start_eur and the four')
P('   A-block derivatives A1_mv_vs_peak, A2_mv_log_change, A3_mv_log_slope, A4_seasons_since_peak')
P('   are all built from mv_*_s1..s5, which lie at or before the cutoff. What it does NOT verify is')
P('   anything about the upstream valuation series itself -- whether a value stamped to a season')
P('   was revised later in the provider`s history is outside this layer and was not audited.')

with open(os.path.join(C.EV, 's21_corrections.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(x for x in LINES if x is not None) + '\n')
print('\nwritten: s21_cells.csv, s21_omega_bias.csv, s21_mv_provenance.csv, s21_corrections.txt')
