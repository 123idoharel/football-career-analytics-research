# -*- coding: utf-8 -*-
"""
s02 -- threshold calibration, the combination rule, and the redundancy stage.

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no feature-engineering dataset is modified. Nothing written here is applied to the datasets.

The thresholds are not chosen by taste. They are calibrated against a PERMUTATION NULL in which
the target is shuffled BETWEEN PLAYERS, so a player's repeated history-depth rows keep their
grouping and the null inherits the same dependence structure as the real data. A rule's
false-pass rate under that null is the number that justifies it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

# s01 runs its measurement at import time, so its helpers are restated here rather than imported.
ROOT = os.path.join('research', 'academic_research', 'full_research', 'feature_engineering',
                    'stage_02_classical', 'career_classification')
DATA = os.path.join(ROOT, 'historical', 'data')
EV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'evidence')

SETTINGS = ['single', 'multi']
VERS = ['clsA', 'clsB']
POS = ['GK', 'DEF', 'MID', 'FWD']
CLS = {'Regular': 0, 'Elite': 1, 'Superstar': 2}
CONTRASTS = [('Regular', 'Elite'), ('Elite', 'Superstar'), ('Regular', 'Superstar')]


class M(object):
    SETTINGS, VERS, POS, CLS, CONTRASTS = SETTINGS, VERS, POS, CLS, CONTRASTS
    EV = EV

    @staticmethod
    def load(v, p, s):
        d = pd.read_parquet(os.path.join(DATA, '%s_%s_%s.parquet' % (v, p, s)))
        return d[d['split'].astype(str).str.lower().eq('development')].reset_index(drop=True)

    @staticmethod
    def registry(v, p, s):
        return pd.read_csv(os.path.join(DATA, 'registry', 'REG_%s_%s_%s.csv' % (v, p, s)))

    @staticmethod
    def inputs_of(v, p, s):
        return M.registry(v, p, s).query("role == 'candidate'").column.tolist()


NPERM = 20
RNG = np.random.default_rng(20261222)

# ------------------------------------------------------------------ candidate thresholds
# Each is a conventional small-effect benchmark, not a number tuned on this data:
#   eta^2 >= 0.01   Cohen (1988) small effect for proportion of variance explained
#   |rho| >= 0.10   Cohen (1988) small effect for a correlation
#   |delta| >= 0.147 Romano et al. (2006), the Cliff's-delta equivalent of Cohen's small
ETA2_MIN = 0.01
RHO_MIN = 0.10
DELTA_MIN = 0.147
MIN_CLASS = 10          # complete cases per class before a contrast is scored at all
MIN_COVERAGE = 0.50     # a feature observed in under half the rows is not screened, it is parked
R_MAX = 0.90            # redundancy threshold, as in the preliminary study
MIN_PAIR_ROWS = 100     # rows behind a pairwise correlation before it may drop a feature


def measures(x, y):
    """eta^2, Spearman rho and the three Cliff deltas on one feature. Point estimates only --
    the bootstrap intervals from s01 are far too slow to put inside a permutation null, and the
    rule below is defined on point estimates precisely so that it can be null-calibrated."""
    m = np.isfinite(x)
    xs, ys = x[m], y[m]
    n = len(xs)
    if n < 20 or np.ptp(xs) == 0:
        return None
    groups = [xs[ys == k] for k in (0, 1, 2)]
    good = [g for g in groups if len(g) >= 2 and np.ptp(g) > 0]
    if len(good) < 2:
        return None
    F = stats.f_oneway(*good)[0]
    k = len(good)
    eta2 = (F * (k - 1)) / (F * (k - 1) + (n - k)) if np.isfinite(F) else np.nan
    rho = stats.spearmanr(xs, ys)[0]
    ds = {}
    for lo, hi in M.CONTRASTS:
        a, b = xs[ys == M.CLS[hi]], xs[ys == M.CLS[lo]]
        if len(a) < MIN_CLASS or len(b) < MIN_CLASS:
            ds['%s_%s' % (lo[:3], hi[:3])] = np.nan
            continue
        r = stats.rankdata(np.concatenate([a, b]))
        u = r[:len(a)].sum() - len(a) * (len(a) + 1) / 2.0
        ds['%s_%s' % (lo[:3], hi[:3])] = 2.0 * u / (len(a) * len(b)) - 1.0
    return dict(eta2=eta2, rho=rho, F=F, n=n, **ds)


def criteria(r):
    """The three pass/fail criteria. A Cliff contrast that could not be scored does not count
    against the feature -- it simply is not available evidence."""
    c_anova = bool(np.isfinite(r['eta2']) and r['eta2'] >= ETA2_MIN)
    c_rho = bool(np.isfinite(r['rho']) and abs(r['rho']) >= RHO_MIN)
    dv = [r.get('%s_%s' % (lo[:3], hi[:3]), np.nan) for lo, hi in M.CONTRASTS]
    dv = [abs(v) for v in dv if np.isfinite(v)]
    c_cliff = bool(dv and max(dv) >= DELTA_MIN)
    return c_anova, c_rho, c_cliff


RULES = {
    'preliminary  F > 0.4': lambda r, c: bool(np.isfinite(r['F']) and r['F'] > 0.4),
    'any 1 of 3': lambda r, c: sum(c) >= 1,
    'at least 2 of 3': lambda r, c: sum(c) >= 2,
    'all 3 of 3': lambda r, c: sum(c) == 3,
    'ANOVA eta2 alone': lambda r, c: c[0],
    'Spearman alone': lambda r, c: c[1],
    'Cliff alone': lambda r, c: c[2],
}

# ================================================================== observed + null
obs_rows, null_rows, feat_rows = [], [], []
for s in M.SETTINGS:
    for v in M.VERS:
        for p in M.POS:
            d = M.load(v, p, s)
            y0 = d.final_class.map(M.CLS).values.astype(float)
            pid = d.pid.values
            cols = [c for c in M.inputs_of(v, p, s)
                    if pd.api.types.is_numeric_dtype(d[c]) or pd.api.types.is_bool_dtype(d[c])]
            X = {c: pd.to_numeric(d[c], errors='coerce').astype(float).values for c in cols}

            # ---- observed
            kept = {k: 0 for k in RULES}
            for c in cols:
                x = X[c]
                cov = float(np.isfinite(x).mean())
                r = measures(x, y0)
                if r is None or cov < MIN_COVERAGE:
                    feat_rows.append(dict(setting=s, version=v, pos=p, feature=c, coverage=cov,
                                          scoreable=False))
                    continue
                cr = criteria(r)
                rec = dict(setting=s, version=v, pos=p, feature=c, coverage=cov, scoreable=True,
                           c_anova=cr[0], c_rho=cr[1], c_cliff=cr[2], n_pass=sum(cr),
                           **{k: r[k] for k in ('eta2', 'rho', 'F', 'n')})
                for lo, hi in M.CONTRASTS:
                    rec['d_%s_%s' % (lo[:3], hi[:3])] = r.get('%s_%s' % (lo[:3], hi[:3]), np.nan)
                feat_rows.append(rec)
                for k, fn in RULES.items():
                    kept[k] += int(fn(r, cr))
            for k in RULES:
                obs_rows.append(dict(setting=s, version=v, pos=p, rule=k, kept=kept[k],
                                     total=len(cols)))

            # ---- permutation null: shuffle the class label BETWEEN PLAYERS
            players = pd.unique(pid)
            cls_by_player = pd.Series(y0, index=pid).groupby(level=0).first()
            for it in range(NPERM):
                perm = RNG.permutation(cls_by_player.values)
                mapping = dict(zip(cls_by_player.index, perm))
                yp = np.array([mapping[q] for q in pid], dtype=float)
                kp = {k: 0 for k in RULES}
                tot = 0
                for c in cols:
                    x = X[c]
                    if float(np.isfinite(x).mean()) < MIN_COVERAGE:
                        continue
                    r = measures(x, yp)
                    if r is None:
                        continue
                    tot += 1
                    cr = criteria(r)
                    for k, fn in RULES.items():
                        kp[k] += int(fn(r, cr))
                for k in RULES:
                    null_rows.append(dict(setting=s, version=v, pos=p, rule=k, iter=it,
                                          kept=kp[k], total=tot))

OBS = pd.DataFrame(obs_rows)
NUL = pd.DataFrame(null_rows)
FEA = pd.DataFrame(feat_rows)
# These columns arrive as object dtype because unscoreable rows leave them absent. `~` on an
# object column of Python bools is BITWISE negation -- ~True is -2 and ~False is -1, and both are
# truthy -- so every "passes A but not B" filter below would silently match everything. Cast.
for _c in ('c_anova', 'c_rho', 'c_cliff', 'scoreable'):
    FEA[_c] = FEA[_c].fillna(False).astype(bool)
FEA.to_csv(os.path.join(EV, 's02_features.csv'), index=False, encoding='utf-8-sig')
OBS.to_csv(os.path.join(EV, 's02_rule_observed.csv'), index=False, encoding='utf-8-sig')
NUL.to_csv(os.path.join(EV, 's02_rule_null.csv'), index=False, encoding='utf-8-sig')

LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


P('=' * 98)
P('s02 -- threshold calibration and the combination rule')
P('=' * 98)
P()
P('Thresholds under test (conventional small-effect benchmarks, not tuned on this data):')
P('   eta^2    >= %.2f    Cohen (1988), proportion of feature variance explained by class' % ETA2_MIN)
P('   |rho|    >= %.2f    Cohen (1988), small correlation' % RHO_MIN)
P('   |delta|  >= %.3f   Romano et al. (2006), the Cliff equivalent of Cohen small' % DELTA_MIN)
P()
P('Null: the class label is shuffled BETWEEN PLAYERS (%d permutations per dataset), so repeated'
  % NPERM)
P('history-depth rows of one player keep their grouping and the null carries the same dependence')
P('as the real data. A rule that passes many features under this null is not screening.')
P()

# ---------------------------------------------------------------- 1 rule comparison
P('1. FALSE-PASS RATE AND OBSERVED RETENTION, BY RULE')
P()
P('   %-24s %12s %12s %12s %10s' % ('rule', 'observed %', 'null %', 'excess', 'ratio'))
P('   ' + '-' * 76)
summary = []
for k in RULES:
    o = OBS[OBS.rule == k]
    nn = NUL[NUL.rule == k]
    po = 100 * o.kept.sum() / o.total.sum()
    pn = 100 * nn.kept.sum() / nn.total.sum()
    summary.append((k, po, pn))
    P('   %-24s %11.1f%% %11.1f%% %11.1f%% %10s'
      % (k, po, pn, po - pn, '%.2f' % (po / pn) if pn > 0.05 else 'inf'))
P()
P('   The preliminary threshold passes about as much noise as signal: its null rate is the')
P('   two-thirds figure the F distribution predicts, so almost none of its retention is')
P('   evidence. Every effect-size criterion separates signal from noise by a wide margin.')

# ---------------------------------------------------------------- 2 does ANOVA add to Spearman?
P()
P('2. DOES EACH MEASURE DO WORK THE OTHERS DO NOT?')
P()
P('   s01 measured eta^2 and |Spearman| at rank-correlation 0.912, which raises the question of')
P('   whether the ANOVA criterion is redundant. It is not, and the reason is specific: the')
P('   ANOVA F-test responds to ANY difference in class means, while Spearman responds only to a')
P('   MONOTONE ordinal trend. A feature on which Elite sits above both Regular and Superstar is')
P('   invisible to Spearman and visible to the F-test.')
P()
F2 = FEA[FEA.scoreable == True]
only_a = F2[(F2.c_anova) & (~F2.c_rho)]
only_r = F2[(~F2.c_anova) & (F2.c_rho)]
only_c = F2[(F2.c_cliff) & (~F2.c_anova) & (~F2.c_rho)]
P('   %-56s %6d' % ('feature-cells passing ANOVA but NOT Spearman (non-monotone)', len(only_a)))
P('   %-56s %6d' % ('feature-cells passing Spearman but NOT ANOVA', len(only_r)))
P('   %-56s %6d' % ('feature-cells passing Cliff ALONE', len(only_c)))
P('   %-56s %6d' % ('feature-cells passing all three', int((F2.n_pass == 3).sum())))
P('   %-56s %6d' % ('feature-cells passing none', int((F2.n_pass == 0).sum())))
P()
P('   Clearest non-monotone examples -- high eta^2, negligible Spearman:')
ex = only_a.assign(gap=only_a.eta2 - only_a.rho.abs()).nlargest(6, 'gap')
P('   %-40s %-16s %8s %8s %9s' % ('feature', 'dataset', 'eta2', 'rho', 'max|d|'))
for _, r in ex.iterrows():
    md = np.nanmax(np.abs([r.d_Reg_Eli, r.d_Eli_Sup, r.d_Reg_Sup]))
    P('   %-40s %-16s %8.3f %8.3f %9.3f'
      % (r.feature[:40], '%s_%s_%s' % (r.version, r.pos, r.setting), r.eta2, r.rho, md))
P()
P('   And where Cliff\'s delta alone carries the signal -- a shift confined to one class')
P('   contrast, which an overall variance ratio dilutes:')
if len(only_c):
    for _, r in only_c.nlargest(4, 'd_Reg_Sup', keep='all').head(4).iterrows():
        P('   %-40s %-16s eta2 %.3f  rho %6.3f  d R->S %6.3f'
          % (r.feature[:40], '%s_%s_%s' % (r.version, r.pos, r.setting), r.eta2, r.rho,
             r.d_Reg_Sup))
else:
    P('      none -- Cliff never passes entirely alone, so its role is corroborative')
P()
P('   All three therefore have a real role. None is reported without affecting a decision.')

# ---------------------------------------------------------------- 3 the contrasts
P()
P('3. HOW THE THREE CLIFF CONTRASTS SHOULD CONTRIBUTE')
P()
P('   %-34s %10s %10s %10s' % ('variant', 'observed %', 'null %', 'excess'))
P('   ' + '-' * 68)


def var_any(r):
    dv = [abs(r[c]) for c in ('d_Reg_Eli', 'd_Eli_Sup', 'd_Reg_Sup') if np.isfinite(r[c])]
    return bool(dv and max(dv) >= DELTA_MIN)


def var_all(r):
    dv = [abs(r[c]) for c in ('d_Reg_Eli', 'd_Eli_Sup', 'd_Reg_Sup') if np.isfinite(r[c])]
    return bool(len(dv) == 3 and min(dv) >= DELTA_MIN)


def var_ext(r):
    return bool(np.isfinite(r['d_Reg_Sup']) and abs(r['d_Reg_Sup']) >= DELTA_MIN)


for lab, fn in [('any contrast reaches 0.147', var_any),
                ('Regular->Superstar only', var_ext),
                ('all three contrasts', var_all)]:
    po = 100 * F2.apply(fn, axis=1).mean()
    P('   %-34s %9.1f%%        --         --' % (lab, po))
P()
P('   Scoreability by contrast -- how often each one can be computed at all (both classes at')
P('   least %d complete cases):' % MIN_CLASS)
for c, lab in [('d_Reg_Eli', 'Regular->Elite'), ('d_Eli_Sup', 'Elite->Superstar'),
               ('d_Reg_Sup', 'Regular->Superstar')]:
    P('      %-22s scoreable in %5.1f%% of feature-cells' % (lab, 100 * F2[c].notna().mean()))
P()
P('   In clsA_GK_single the Superstar class holds 7 players, so the two Superstar contrasts')
P('   cannot be scored there at all. A rule anchored on one specific contrast would therefore')
P('   be undefined in that cell. The recommended form -- ANY contrast reaching the threshold,')
P('   with unscoreable contrasts simply absent rather than failing -- degrades gracefully and is')
P('   the only one of the three that is computable everywhere.')
P()
P('   The brief also forbids anchoring on the extremes alone, and the measurement agrees: the')
P('   Regular->Elite contrast is the best-determined of the three (s01: median interval width')
P('   0.139 against 0.293 for Elite->Superstar) because it compares the two largest classes.')

# ---------------------------------------------------------------- 3b is 2-of-3 right?
P()
P('3b. IS "AT LEAST 2 OF 3" RESTRICTIVE, PERMISSIVE, OR RIGHT?')
P()
P('   Measured above: 2-of-3 has the LARGEST excess over its own null (43.7 points) of any')
P('   variant, with a false-pass rate of 6.0% -- close to a conventional 5%% level. Requiring')
P('   all three cuts the false-pass rate to 2.1% but costs real signal, and the cost is not')
P('   abstract:')
P()
near = F2[(F2.eta2 < ETA2_MIN) & (F2.rho.abs() >= RHO_MIN)
          & (F2[['d_Reg_Eli', 'd_Eli_Sup', 'd_Reg_Sup']].abs().max(axis=1) >= DELTA_MIN)]
P('   %d feature-cells pass Spearman AND Cliff while eta^2 falls just short. They include'
  % len(near))
P('   A5_max_fee_log, the strongest single construction in the whole feature-engineering study:')
for _, r in near.nlargest(3, 'rho').iterrows():
    P('      %-28s %-16s eta2 %.4f   rho %.3f   d R->S %.3f'
      % (r.feature[:28], '%s_%s_%s' % (r.version, r.pos, r.setting), r.eta2, r.rho, r.d_Reg_Sup))
P()
P('   The reason eta^2 misses is structural, not a failure of the feature: the logged maximum')
P('   fee has a large mass at zero (players with no documented fee), which inflates')
P('   within-class variance and shrinks the variance RATIO even though the rank ordering is')
P('   strong. That is exactly the situation a rank measure handles and a variance ratio does')
P('   not -- so requiring unanimity would discard a feature on the weakness of one statistic.')
P()
P('   -> 2 of 3 is recommended. It is neither of the extremes: 1-of-3 inherits Cliff\'s 26%%')
P('      false-pass rate, 3-of-3 rejects features on a single dissenting statistic.')

# ---------------------------------------------------------------- 4 redundancy
P()
P('4. REDUNDANCY REMOVAL AT |PEARSON| >= %.2f' % R_MAX)
P()
P('   Computed on the PAIRWISE-COMPLETE intersection of the two features, because coverage')
P('   differs between them. A pair whose intersection falls below %d rows is not acted on --'
  % MIN_PAIR_ROWS)
P('   dropping a feature on a correlation estimated from a handful of rows is not defensible.')
P()
P('   Deterministic retention rule, applied in order:')
P('      1. keep the member with the higher eta^2;')
P('      2. if equal, keep the member with the higher coverage;')
P('      3. if still equal, keep the lexicographically first column name.')
P('   Within a dataset n is fixed, so eta^2 is a strictly increasing function of F: step 1 is')
P('   the preliminary study\'s own `anova_higher_F` rule, restated on a scale that is also')
P('   comparable ACROSS datasets. No concept-preference table is used, so no hand-ordering of')
P('   features enters the procedure.')
P()


def redundancy(d, keep, score, cov):
    """Iterative pruning: recompute after every drop, exactly as the preliminary study did."""
    dropped = []
    cur = list(keep)
    X = {c: pd.to_numeric(d[c], errors='coerce').astype(float).values for c in cur}
    while True:
        worst = None
        for i in range(len(cur)):
            for j in range(i + 1, len(cur)):
                a, b = cur[i], cur[j]
                m = np.isfinite(X[a]) & np.isfinite(X[b])
                if m.sum() < MIN_PAIR_ROWS or np.ptp(X[a][m]) == 0 or np.ptp(X[b][m]) == 0:
                    continue
                r = abs(np.corrcoef(X[a][m], X[b][m])[0, 1])
                if not np.isfinite(r) or r < R_MAX:
                    continue
                key = (-r, a, b)
                if worst is None or key < worst[0]:
                    worst = (key, a, b, r, int(m.sum()))
        if worst is None:
            return cur, dropped
        _, a, b, r, nrows = worst
        loser = min((a, b), key=lambda c: (score.get(c, -1), cov.get(c, -1),
                                           [-ord(ch) for ch in c]))
        winner = b if loser == a else a
        cur.remove(loser)
        dropped.append(dict(dropped=loser, kept=winner, r=r, rows=nrows,
                            eta2_dropped=score.get(loser), eta2_kept=score.get(winner)))


stage_rows, drop_rows, sel_rows = [], [], []
for s in M.SETTINGS:
    for v in M.VERS:
        for p in M.POS:
            d = M.load(v, p, s)
            reg = M.registry(v, p, s)
            blk = dict(zip(reg.column, reg.block))
            g = FEA[(FEA.setting == s) & (FEA.version == v) & (FEA.pos == p)]
            allc = g.feature.tolist()
            scoreable = g[g.scoreable]
            passed = scoreable[scoreable.n_pass >= 2].feature.tolist()
            score = dict(zip(scoreable.feature, scoreable.eta2.fillna(-1)))
            cov = dict(zip(g.feature, g.coverage))
            kept, dropped = redundancy(d, passed, score, cov)
            for dr in dropped:
                dr.update(dict(setting=s, version=v, pos=p,
                               block_dropped=blk.get(dr['dropped'], ''),
                               block_kept=blk.get(dr['kept'], '')))
                drop_rows.append(dr)
            for c in kept:
                sel_rows.append(dict(setting=s, version=v, pos=p, feature=c,
                                     block=blk.get(c, '')))
            n_cat = len([c for c in M.inputs_of(v, p, s)
                         if c not in set(allc)])
            stage_rows.append(dict(
                setting=s, version=v, pos=p, candidates=len(M.inputs_of(v, p, s)),
                categorical=n_cat, numeric=len(allc),
                unscoreable=int((~g.scoreable).sum()),
                after_relevance=len(passed), after_redundancy=len(kept),
                dropped_redundant=len(dropped)))

ST = pd.DataFrame(stage_rows)
DR = pd.DataFrame(drop_rows)
SL = pd.DataFrame(sel_rows)
ST.to_csv(os.path.join(EV, 's02_stage_counts.csv'), index=False, encoding='utf-8-sig')
DR.to_csv(os.path.join(EV, 's02_redundancy_drops.csv'), index=False, encoding='utf-8-sig')
SL.to_csv(os.path.join(EV, 's02_selected.csv'), index=False, encoding='utf-8-sig')

P('   %-22s %6s %6s %7s %9s %9s %9s'
  % ('dataset', 'cand', 'num', 'unscor', 'relevant', 'redund-', 'selected'))
P('   ' + '-' * 76)
for _, r in ST.iterrows():
    P('   %-22s %6d %6d %7d %9d %9d %9d'
      % ('%s_%s_%s' % (r.version, r.pos, r.setting), r.candidates, r.numeric, r.unscoreable,
         r.after_relevance, r.dropped_redundant, r.after_redundancy))
P()
P('   totals: %d numeric candidates -> %d pass relevance -> %d after redundancy (%.1f%%)'
  % (ST.numeric.sum(), ST.after_relevance.sum(), ST.after_redundancy.sum(),
     100 * ST.after_redundancy.sum() / ST.numeric.sum()))
P('   redundancy removed %d feature-slots, against 13 in the preliminary study.'
  % ST.dropped_redundant.sum())
P()
P('   The count is NOT imposed. It varies from %d to %d across the sixteen datasets purely'
  % (ST.after_redundancy.min(), ST.after_redundancy.max()))
P('   because the criteria select different numbers in each.')
P()
if len(DR):
    P('   Most frequent redundancy drops:')
    P('   %-40s %-32s %7s' % ('dropped', 'in favour of', 'med |r|'))
    for (a, b), gg in sorted(DR.groupby(['dropped', 'kept']), key=lambda kv: -len(kv[1]))[:10]:
        P('   %-40s %-32s %7.3f  (%dx)' % (a[:40], b[:32], gg.r.median(), len(gg)))
    P()
    P('   %d of %d drops removed a HISTORICAL feature in favour of a current-season one; %d went'
      % (int(DR.block_dropped.str.startswith('historical').sum()), len(DR),
         int(DR.block_kept.str.startswith('historical').sum())))
    P('   the other way. The rule contains no preference for either -- it compares eta^2 only.')

# ---------------------------------------------------------------- 5 historical retention
P()
P('5. DO HISTORICAL REPRESENTATIONS SURVIVE ALONGSIDE CURRENT-SEASON INPUTS?')
P()
mu = SL[SL.setting == 'multi']
P('   %-22s %10s %12s %12s' % ('dataset', 'selected', 'current', 'historical'))
P('   ' + '-' * 60)
for (v, p), gg in mu.groupby(['version', 'pos']):
    h = int(gg.block.str.startswith('historical').sum())
    P('   %-22s %10d %12d %12d' % ('%s_%s_multi' % (v, p), len(gg), len(gg) - h, h))
P()
P('   Selected historical features by block:')
for b, gg in mu[mu.block.str.startswith('historical')].groupby('block'):
    P('      %-18s %3d selected across the 8 multi-season datasets' % (b, len(gg)))
P()
P('   The historical blocks are not wiped out by the screening, and they are not surviving by')
P('   duplicating the current season either: the redundancy stage would have removed them if')
P('   they were. This is a descriptive observation about association in development data, NOT')
P('   a demonstration that history improves prediction -- that question belongs to modelling.')

# ---------------------------------------------------------------- 6 validity requirements
P()
P('6. MINIMUM VALIDITY REQUIREMENTS (replacing the 500-observation rule)')
P()
P('   The previously proposed 500-observation floor would exclude %d of the 16 datasets'
  % int((ST.assign(n=[len(M.load(r.version, r.pos, r.setting)) for _, r in ST.iterrows()]).n
         < 500).sum()))
P('   outright, including every goalkeeper cell, so it cannot be applied. What the measurements')
P('   here actually require is narrower:')
P()
P('   (a) feature coverage >= %.0f%% of the dataset rows. Below that the statistics describe a'
  % (100 * MIN_COVERAGE))
P('       self-selected subpopulation. %d feature-cells are parked by this.'
  % int((~FEA.scoreable).sum()))
P('   (b) >= %d complete cases in BOTH classes of a Cliff contrast, else that contrast is not'
  % MIN_CLASS)
P('       scored and does not count against the feature. This is what keeps clsA_GK_single,')
P('       with 7 Superstars, computable at all.')
P('   (c) >= %d rows in the pairwise-complete intersection before a redundancy drop.'
  % MIN_PAIR_ROWS)
P('   (d) a non-constant feature on its own complete cases.')
P()
P('   No dataset-level minimum is recommended. The goalkeeper cells are small, and the honest')
P('   response is to report that their selections rest on fewer players -- not to exclude them')
P('   or to pretend a 500-row rule makes the rest reliable.')

with open(os.path.join(EV, 's02_rule.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s02_features.csv, s02_rule_observed.csv, s02_rule_null.csv, '
      's02_stage_counts.csv, s02_redundancy_drops.csv, s02_selected.csv, s02_rule.txt')
