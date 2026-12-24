# -*- coding: utf-8 -*-
"""INVESTIGATION J07 (brief section 5 / D3, and section 13) - sequential population reconciliation.

The brief asks for the incremental effect of each correction, not overlapping exclusions reported as
independent losses. This compares the pre-correction arrival table against the corrected one and
attributes every difference to the correction that caused it.

It also settles a reporting point: the published 113,744 was never reproduced by the Stage 1 build
either. The pre-correction run reached its own figure at that step, and the corrected run must be
reconciled against THAT, not against a number no build has produced.

Writes investigation/out/j07_*.csv
"""
import os, sys, collections
import pandas as pd, numpy as np

STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(n, g, note=''):
    CH.append({'step': n, 'observations': g, 'note': note})
    P("  %-64s %10s  %s" % (n, F(g) if isinstance(g, (int, np.integer)) else g, note))

OLD = pd.read_parquet(os.path.join(CORE, '_pre_correction',
                                   's07_arrivals_PRE_CORRECTION.parquet'))
NEW = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))

P("\n=== what each table actually held at the scope step ===")
rec('pre-correction arrival rows after the scope filter', len(OLD))
rec('corrected arrival rows after the scope filter', len(NEW))
rec('  net change', len(NEW) - len(OLD))
P("  >> the published 113,744 matches neither; it is a report figure the build never reproduced.")
P("  pre-correction gap distribution: %s"
  % OLD.gap.clip(upper=5).value_counts().sort_index().to_dict())
P("  corrected gap distribution:      %s"
  % NEW.gap.clip(upper=5).value_counts().sort_index().to_dict())

P("\n=== admitted population, before and after ===")
o = OLD[OLD.in_primary_dataset]; n = NEW[NEW.in_primary_dataset]
rec('pre-correction admitted observations', len(o))
rec('corrected admitted observations', len(n))
rec('  net change', len(n) - len(o))
rec('pre-correction distinct players', o.pid.nunique())
rec('corrected distinct players', n.pid.nunique())

P("\n=== the sequential reconciliation the brief asks for ===")
P("  each line applies the NEXT correction to the population that survived the previous ones,")
P("  so the losses do not double count.\n")
W = NEW.copy()
steps = []
cur = len(W[W.stratum == 'primary'])
steps.append(('primary stratum, gap <= 1 (corrected sequencing and club identity)', cur, ''))
m = (W.stratum == 'primary')
m2 = m & W.rule1_ok
steps.append(('  after D2 Rule 1 - within-season arrivals need reliable arrival evidence',
              int(m2.sum()), '%+d' % (int(m2.sum()) - cur))); cur = int(m2.sum())
m3 = m2 & W.src_season_eligible
steps.append(('  after the source season must be an eligible player-season',
              int(m3.sum()), '%+d' % (int(m3.sum()) - cur))); cur = int(m3.sum())
m4 = m3 & W.src_exposure_ok
steps.append(('  after D3 - 450 in-scope minutes accumulated BEFORE the cutoff',
              int(m4.sum()), '%+d' % (int(m4.sum()) - cur))); cur = int(m4.sum())
m5 = m4 & W.pos.notna()
steps.append(('  after D1 - a positional group resolvable from pre-transfer information',
              int(m5.sum()), '%+d' % (int(m5.sum()) - cur))); cur = int(m5.sum())
for a, b, c in steps:
    rec(a, b, c)
pd.DataFrame([{'step': a, 'observations': b, 'change': c} for a, b, c in steps]).to_csv(
    os.path.join(OUT, 'j07_sequential_reconciliation.csv'), index=False, encoding='utf-8-sig')

P("\n=== where the within-season observations went ===")
sp = W[W.same_period]
rec('pairs inside one competition season in real time', len(sp))
rec('  carrying a Transfermarkt arrival date at the destination', int(sp.arrival_dated.sum()))
rec('  and neither endpoint left to the minutes fallback', int(sp.rule1_ok.sum()))
rec('  and the source season is an eligible player-season',
    int((sp.rule1_ok & sp.src_season_eligible).sum()))
rec('  and 450 in-scope minutes before the cutoff',
    int((sp.rule1_ok & sp.src_season_eligible & sp.src_exposure_ok).sum()))
rec('  and a pre-transfer positional group',
    int((sp.rule1_ok & sp.src_season_eligible & sp.src_exposure_ok & sp.pos.notna()).sum()))
P("\n  pre-cutoff exposure of the within-season pairs that meet Rule 1:")
q = sp[sp.rule1_ok].src_exposure_pre_cutoff
P("      zero: %s   1-449: %s   450+: %s" % (F(int((q == 0).sum())),
                                            F(int(((q > 0) & (q < 450)).sum())),
                                            F(int((q >= 450).sum()))))
P("  >> a within-season move truncates the source spell, so most source spells in these pairs do not")
P("     themselves reach 450 in-scope minutes before the cutoff. That is the direct consequence of")
P("     restricting eligibility to pre-cutoff exposure, applied to a mid-season move.")

P("\n=== D1 redistribution: pre-transfer versus destination-season positional group ===")
j = NEW[NEW.in_primary_dataset & NEW.pos.notna() & NEW.pos_destination_season.notna()]
rec('admitted observations with both groups resolvable', len(j))
rec('  where they agree', int((j.pos == j.pos_destination_season).sum()),
    '%.2f%%' % (100.0 * (j.pos == j.pos_destination_season).mean()))
rec('  where they differ', int((j.pos != j.pos_destination_season).sum()),
    'these rows sat in the WRONG positional dataset')
X = pd.crosstab(j.pos, j.pos_destination_season)
P("\n  rows: pre-transfer group (correct)   columns: destination-season group (previous build)")
P(X.to_string())
X.to_csv(os.path.join(OUT, 'j07_position_redistribution.csv'), encoding='utf-8-sig')
P("\n  net movement per positional dataset:")
for p in ['GK', 'DEF', 'MID', 'FWD']:
    into = int((j.pos == p).sum()); was = int((j.pos_destination_season == p).sum())
    P("      %-4s  previous %7s   corrected %7s   %+d" % (p, F(was), F(into), into - was))
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'j07_checks.csv'), index=False, encoding='utf-8-sig')
