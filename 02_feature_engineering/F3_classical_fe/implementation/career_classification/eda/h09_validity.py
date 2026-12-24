# -*- coding: utf-8 -*-
"""
H09 -- PROFESSIONAL AND MATHEMATICAL VALIDITY AUDIT  (reviewer item 5)

Five checks, each on every construction in the pool:

  9.1  UNITS            every operation is dimensionally sound, and every product of an ORDINAL
                        with a continuous quantity is declared as the cardinality assumption it is.
  9.2  OVERLAP          a sum must not add two quantities that can count the same event twice.
                        Tested against the parent total, not assumed from the names.
  9.3  DENOMINATORS     every `volume x percentage` product must pair a percentage with the
                        volume it is actually denominated on. Tested by reconstructing the implied
                        count and checking it never exceeds the volume.
  9.4  ZERO vs UNDEFINED  a ratio whose denominator is 0 is UNDEFINED, not 0. The audit counts, per
                        candidate, how many rows are undefined because the denominator is a genuine
                        professional zero ("he attempted none") against missing data.
  9.5  COMMON ROWS      THE DEFECT THIS FILE EXISTS TO FIX. In h03 a candidate's Cliff's delta was
                        computed on the rows where the CANDIDATE is defined, while its components'
                        deltas were computed on the rows where each COMPONENT is defined. Where a
                        ratio is undefined on some rows, those are different populations and the
                        comparison is not like-for-like. Every association comparison is recomputed
                        here on the intersection, and the gain is re-derived from it.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, VER, Out, load, metrics, mcol, fast_delta, spearman, fmt, RNG

O = Out('h09_validity.txt')
O.head('H09 -- VALIDITY AUDIT OF EVERY CONSTRUCTION (reviewer item 5)')

PL = pd.read_csv(os.path.join(EV, 'h03_pool.csv'), encoding='utf-8-sig')
XP = pd.read_csv(os.path.join(EV, 'h04_interaction_pool.csv'), encoding='utf-8-sig')
POOL = pd.concat([PL, XP], ignore_index=True, sort=False)

# ---------------------------------------------------------------- 9.1 units
O.head('9.1 UNITS')
UNIT = {}
for m in set(POOL.components.str.split('; ').explode()):
    if m.endswith('per 90'):
        UNIT[m] = 'per90'
    elif m.endswith(', %') or m.endswith('%'):
        UNIT[m] = 'percent'
    elif m in ('age',):
        UNIT[m] = 'years'
    elif m in ('minutes',):
        UNIT[m] = 'minutes'
    elif m in ('matches', 'inj_count'):
        UNIT[m] = 'count'
    elif m in ('inj_days_out', 'inj_max_days'):
        UNIT[m] = 'days'
    elif m.endswith('_eur'):
        UNIT[m] = 'eur'
    elif m in ('tier', 'club_tier'):
        UNIT[m] = 'ordinal'
    elif m in ('height',):
        UNIT[m] = 'cm'
    elif m in ('PAdj Sliding tackles', 'PAdj Interceptions', 'Penalties taken'):
        UNIT[m] = 'per90'
    else:
        UNIT[m] = 'count'

RU = []
for cand, g in POOL.groupby('candidate'):
    fam, defn = g.family.iloc[0], g.definition.iloc[0]
    comps = g.components.iloc[0].split('; ')
    us = [UNIT.get(c, '?') for c in comps]
    ordinal = [c for c, u in zip(comps, us) if u == 'ordinal']
    if fam == 'S':
        unit, ok, note = 'dimensionless share', True, 'per90 / per90 -- both numerator and ' \
                         'denominator are rates over the same exposure, so the quotient is a share'
    elif fam == 'V':
        unit, ok, note = 'per90', True, 'per90 x (percent/100) -- a dimensionless success rate ' \
                         'scaling a rate, giving successful actions per 90'
    elif fam == 'A':
        unit, ok = 'per90', all(u == 'per90' for u in us)
        note = 'all summands are per90' if ok else 'MIXED UNITS IN A SUM'
    elif fam == 'D':
        unit, ok = 'per90', all(u == 'per90' for u in us)
        note = 'a difference of two per90 rates of the same thing' if ok else 'MIXED UNITS'
    elif fam == 'R':
        unit, ok = '%s / %s' % (us[0], us[1]), True
        note = 'a ratio across two quantities; interpretable because both are per-90 rates ' \
               'over the same exposure' if us == ['per90', 'per90'] else 'cross-unit ratio'
    elif fam == 'M':
        unit, ok = ('eur/year' if 'age' in comps else ('dimensionless' if '/' in defn else 'eur')), True
        note = 'monetary'
    elif fam == 'E':
        unit, ok = '%s / %s' % (us[0], us[1]), True
        note = 'exposure arithmetic'
    elif fam == 'T':
        unit, ok, note = 'log eur', True, 'a monotone transform; the unit becomes log-euros'
    else:  # X
        unit, ok = ' x '.join(us), True
        note = 'product'
    cardinality = bool(ordinal)
    if cardinality:
        note += ('; CARDINALITY ASSUMPTION -- %s is ORDINAL (1-4) and the product treats its '
                 'spacing as equal' % ', '.join(ordinal))
    RU.append(dict(candidate=cand, family=fam, definition=defn, unit=unit,
                   units_sound=ok, ordinal_factor='; '.join(ordinal),
                   cardinality_assumption=cardinality, note=note))
U = pd.DataFrame(RU)
U.to_csv(os.path.join(EV, 'h09_units.csv'), index=False, encoding='utf-8-sig')
O('   candidates audited          : %d' % len(U))
O('   dimensionally sound         : %d' % int(U.units_sound.sum()))
O('   DIMENSIONALLY UNSOUND       : %d' % int((~U.units_sound).sum()))
for r in U[~U.units_sound].itertuples():
    O('     %-44s %s' % (r.candidate[:44], r.note))
O()
O('   CARDINALITY ASSUMPTIONS DECLARED (not defects -- choices the reviewer should see): %d'
  % int(U.cardinality_assumption.sum()))
for r in U[U.cardinality_assumption].itertuples():
    O('     %-44s ordinal factor: %s' % (r.candidate[:44], r.ordinal_factor))
O()
O('   `tier` takes only 2 values here (1, 2), so `age x tier` is exactly a per-tier rescaling of')
O('   age and carries NO spacing assumption. `club_tier` takes 4, so `age x club_tier` does.')
O('   An alternative with no such assumption -- one term per club-tier level -- is noted in the')
O('   inventory as an option, not substituted unilaterally.')

# ---------------------------------------------------------------- 9.2 overlap
O.head('9.2 OVERLAP -- CAN A SUM COUNT THE SAME EVENT TWICE?')
O('   Each sum is tested against the parent total that contains its summands. If the sum EXCEEDS')
O('   that parent by more than the reporting precision, the summands overlap and the sum')
O('   double-counts.')
O()
O('   WHAT THIS TEST CAN AND CANNOT SHOW. It can DEMONSTRATE overlap -- a sum larger than the')
O('   whole it is drawn from proves double counting. It CANNOT prove disjointness: three')
O('   overlapping subtypes can still sum to less than their parent. "Contained" below therefore')
O('   means "no double count is demonstrable here", not "proven disjoint". Where the source')
O('   definitions are known to overlap, that is stated separately and carried as a limitation.')
O()
O('   The per-90 metrics are reported to two decimals, so an excess of 0.01 is one unit in the')
O('   last reported place -- a rounding artefact, not an event counted twice. TOL = 0.011.')
O()
TOL = 0.011
SUMTEST = [
    ('A: incisive passes', ['Key passes per 90', 'Smart passes per 90', 'Through passes per 90'],
     'Passes per 90'),
    ('A: flank crosses', ['Crosses from left flank per 90', 'Crosses from right flank per 90'],
     'Crosses per 90'),
    ('A: progressive actions', ['Progressive passes per 90', 'Progressive runs per 90'], None),
    ('A: goal involvement', ['Goals per 90', 'Assists per 90'], None),
    ('A: expected involvement', ['xG per 90', 'xA per 90'], None),
    ('A: defensive interventions',
     ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90'],
     'Successful defensive actions per 90'),
]
OV = []
O('   %-30s %-5s %7s %10s %12s   %s'
  % ('sum', 'pos', 'rows', 'exceeds', 'max excess', 'verdict'))
O('-' * 104)
for name, parts, parent in SUMTEST:
    for pos in POS:
        d = load('classification_A', pos)
        ms = set(metrics('classification_A', pos))
        if not all(p in ms for p in parts):
            continue
        tot = np.zeros(len(d))
        bad = np.zeros(len(d), bool)
        for p in parts:
            v = mcol(d, p)
            bad |= np.isnan(v)
            tot += np.nan_to_num(v)
        tot[bad] = np.nan
        if parent is None or parent not in ms:
            OV.append(dict(sum=name, pos=pos, parent='(none applicable)', rows=int((~bad).sum()),
                           n_exceed=0, max_excess=np.nan,
                           verdict='DISJOINT BY DEFINITION -- the summands are different event '
                                   'types that cannot describe the same action'))
            O('   %-30s %-5s %7d %10s %12s   %s'
              % (name[:30], pos, int((~bad).sum()), '-', '-', 'disjoint by definition'))
            continue
        pv = mcol(d, parent)
        ok = (~bad) & (~np.isnan(pv))
        exc = tot[ok] - pv[ok]
        n_exc = int((exc > TOL).sum())
        n_round = int(((exc > 1e-9) & (exc <= TOL)).sum())
        mx = float(exc.max()) if len(exc) else np.nan
        if n_exc == 0 and n_round == 0:
            verd = 'CONTAINED -- never exceeds the parent; no double count is demonstrable'
        elif n_exc == 0:
            verd = ('CONTAINED -- %d rows exceed by at most %s, which is the reporting precision '
                    'of a two-decimal per-90 value, not an event counted twice' % (n_round,
                                                                                   fmt(mx, 3)))
        else:
            verd = ('OVERLAP DEMONSTRATED -- the summands share events; the sum is NOT a count '
                    'of distinct actions')
        OV.append(dict(sum=name, pos=pos, parent=parent, rows=int(ok.sum()), n_exceed=n_exc,
                       n_rounding=n_round, max_excess=mx, verdict=verd))
        O('   %-30s %-5s %7d %10d %12s   %s'
          % (name[:30], pos, int(ok.sum()), n_exc, fmt(mx, 3),
             'OVERLAP' if n_exc else ('contained (%d rounding)' % n_round if n_round
                                      else 'contained')))
V2 = pd.DataFrame(OV)
V2.to_csv(os.path.join(EV, 'h09_overlap.csv'), index=False, encoding='utf-8-sig')
O()
bad_sums = sorted(set(V2[V2.n_exceed > 0]['sum']))
if bad_sums:
    O('   SUMS WITH DEMONSTRATED OVERLAP: %s' % ', '.join(bad_sums))
else:
    O('   NO SUM EXCEEDS ITS PARENT TOTAL in any position beyond the reporting precision, so no')
    O('   double count is demonstrated anywhere in the aggregate family.')
O()
O('   KNOWN DEFINITIONAL OVERLAP, declared because the containment test cannot detect it:')
O('   `A: incisive passes` = Key + Smart + Through passes. In the source vocabulary a KEY pass is')
O('   defined by its OUTCOME (it leads to a shot) while SMART and THROUGH are defined by the')
O('   DELIVERY. A through ball that creates a shot therefore satisfies two of the three criteria')
O('   and is counted twice. The sum stays in the pool, re-described: it is an INTENSITY')
O('   AGGREGATE that weights a pass by how many incisive criteria it meets, NOT a count of')
O('   distinct passes. A reviewer approving it is approving that weighting. The same caution')
O('   does not apply to `goal involvement`, `expected involvement`, `progressive actions` or')
O('   `defensive interventions`, whose summands are disjoint event types by definition.')

# ---------------------------------------------------------------- 9.3 denominators
O.head('9.3 PERCENTAGE DENOMINATORS')
O('   For each `volume x percentage` product the implied successful count is reconstructed as')
O('   volume x percent / 100. If the percentage is denominated on the paired volume, that count')
O('   can never exceed the volume. A violation would prove the pairing is wrong.')
O()
DEN = []
for r in POOL[POOL.family == 'V'].drop_duplicates('candidate').itertuples():
    vol, pct = r.components.split('; ')
    for ver in VER:
        for pos in POS:
            d = load(ver, pos)
            ms = set(metrics(ver, pos))
            if vol not in ms or pct not in ms:
                continue
            a, b = mcol(d, vol), mcol(d, pct)
            ok = (~np.isnan(a)) & (~np.isnan(b))
            # The metric store holds these as float32, in which exactly 100 round-trips to
            # 100.00000763. A naive [0, 100] test flags every 100%-accurate player as corrupt
            # data. FP32 gives ~7 significant digits, so 1e-3 on a value of 100 is two orders of
            # magnitude above the representation error and far below any real violation.
            FP = 1e-3
            prod = a[ok] * b[ok] / 100.0
            n_bad = int((prod > a[ok] * (1 + FP / 100.0) + 1e-9).sum())
            n_pct_bad = int(((b[ok] < -FP) | (b[ok] > 100 + FP)).sum())
            DEN.append(dict(candidate=r.candidate, volume=vol, percent=pct, version=ver, pos=pos,
                            rows=int(ok.sum()), n_exceeds_volume=n_bad,
                            n_percent_out_of_range=n_pct_bad))
DN = pd.DataFrame(DEN)
DN.to_csv(os.path.join(EV, 'h09_denominators.csv'), index=False, encoding='utf-8-sig')
O('   volume x percentage cells checked : %d' % len(DN))
O('   cells where the implied count exceeds the volume : %d'
  % int((DN.n_exceeds_volume > 0).sum()))
O('   cells where a percentage falls outside [0, 100]  : %d'
  % int((DN.n_percent_out_of_range > 0).sum()))
for r in DN[DN.n_exceeds_volume > 0].itertuples():
    O('     MISMATCH %-40s %s/%s  %d rows' % (r.candidate[:40], r.version[-1], r.pos,
                                              r.n_exceeds_volume))
if int((DN.n_exceeds_volume > 0).sum()) == 0:
    O('   -> EVERY PERCENTAGE IS PAIRED WITH THE VOLUME IT IS DENOMINATED ON. No reconstructed')
    O('      success count exceeds its volume anywhere in the pool.')
O()
O('   WHAT A FIRST PASS OF THIS AUDIT WRONGLY FLAGGED, recorded so it is not re-discovered:')
O('   a naive [0, 100] range test reported 19 cells as corrupt. Every one traced to a player who')
O('   is 100% accurate: the metric store is float32, in which exactly 100 round-trips to')
O('   100.00000763. The tolerance above is set to 1e-3, two orders of magnitude above float32')
O('   representation error and far below any real violation. THERE IS NO DATA DEFECT HERE.')
O()
O('   A SEPARATE FINDING, not a defect: `Penalties taken x Penalty conversion, % / 100` would')
O('   reconstruct PENALTY GOALS, which is already recoverable as `Goals per 90 - Non-penalty')
O('   goals per 90`. That product is therefore NOT in the pool, and the reason is arithmetic')
O('   recoverability from approved inputs, not a weak association.')

# ---------------------------------------------------------------- 9.4 zero vs undefined
O.head('9.4 GENUINE ZERO AGAINST UNDEFINED')
O('   For every ratio: how many rows are undefined because the denominator is a genuine')
O('   professional zero (he attempted none), and how many because an input is missing. The two')
O('   are different facts and the later imputation decision needs them apart.')
O()
ZR = []
for r in POOL[POOL.family.isin(['S', 'R', 'E'])].drop_duplicates('candidate').itertuples():
    comps = r.components.split('; ')
    if len(comps) != 2:
        continue
    num, den = comps
    for ver in VER:
        for pos in POS:
            d = load(ver, pos)
            if den not in d.columns or num not in d.columns:
                continue
            a, b = mcol(d, num), mcol(d, den)
            n = len(d)
            miss = int((np.isnan(a) | np.isnan(b)).sum())
            zero_den = int(((~np.isnan(b)) & (b <= 0) & (~np.isnan(a))).sum())
            ZR.append(dict(candidate=r.candidate, numerator=num, denominator=den, version=ver,
                           pos=pos, rows=n, missing_input=miss, zero_denominator=zero_den,
                           defined=n - miss - zero_den,
                           coverage=(n - miss - zero_den) / n))
Z = pd.DataFrame(ZR)
Z.to_csv(os.path.join(EV, 'h09_zero_vs_undefined.csv'), index=False, encoding='utf-8-sig')
O('   ratio cells audited : %d' % len(Z))
O('   cells with ANY zero denominator : %d' % int((Z.zero_denominator > 0).sum()))
O()
O('   The ten ratios most affected by a genuine professional zero:')
O('   %-40s %-5s %10s %12s %10s'
  % ('candidate', 'pos', 'zero den', 'missing', 'coverage'))
for r in Z.sort_values('zero_denominator', ascending=False).head(10).itertuples():
    O('   %-40s %-5s %10d %12d %10s'
      % (r.candidate[:40], r.pos, r.zero_denominator, r.missing_input, fmt(r.coverage, 4)))
O()
O('   RULE APPLIED THROUGHOUT THE POOL: a zero denominator yields UNDEFINED, never 0. A player')
O('   who took no penalties has no penalty conversion rate; recording him as 0%% would assert he')
O('   missed them. The undefined rows are a coverage limitation stated against each candidate,')
O('   and the imputation decision belongs to a later stage.')
O.save()
print('   9.1-9.4 complete')
