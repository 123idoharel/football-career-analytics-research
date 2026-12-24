# -*- coding: utf-8 -*-
"""INVESTIGATION M04 (brief section 6) - what the destination population WOULD have been at 720 minutes.

Descriptive only. The approved threshold remains 900 minutes, the official datasets are untouched, and
no experimental configuration is added to the construction chain.

The counterfactual must come from the PRE-THRESHOLD population, so it cannot be read off the final
datasets - s07 drops sub-900 arrivals before any later rule is applied. Rather than reimplement two
hundred lines of admission logic and risk a rule drifting, this script runs the REAL s07 source with
exactly two substitutions - the threshold literal, and the output filenames - into a scratch artefact
that nothing else reads. Every other eligibility, identification, chronology, competition, position and
ordering rule is therefore the approved one by construction, not by my assertion.

Produces:
  the additional observations and players, and the percentage increase
  the additional observations by position and history setting
  within-season against cross-season
  source-tier and destination-tier distributions of the additional observations
  availability of the 36 approved targets among the additional observations
  whether the additions reach the currently sparse cells

Writes investigation/out/m04_* only. Nothing is written under data/, scripts/ or logs/.
The official datasets, manifests and logs are NOT modified.
"""
import os, sys, glob, json, runpy, shutil
import pandas as pd, numpy as np

STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR  = os.path.join(STG, 'scripts'); CORE = os.path.join(STG, 'data', '_core')
DATA = os.path.join(STG, 'data'); OUT = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %12s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

CF = os.path.join(OUT, 'm04_arrivals_720.parquet')
FORCE = '--rebuild' in sys.argv

# ---------------------------------------------------------------- 1. build the 720 counterfactual
P("=== 1. the counterfactual frame, built from the REAL s07 with the threshold literal changed ===")
if FORCE or not os.path.exists(CF):
    src = open(os.path.join(SCR, 's07_destination.py'), encoding='utf-8').read()
    # every substitution is asserted to appear exactly once before it is applied, so a change to s07
    # breaks this counterfactual loudly instead of silently measuring something else
    subs = [("A = A[A.minutes_scope_d >= 900].copy()", "A = A[A.minutes_scope_d >= 720].copy()"),
            ("os.path.join(CORE, 's07_arrivals.parquet')",
             "os.path.join(STG, 'investigation', 'out', 'm04_arrivals_720.parquet')"),
            ("os.path.join(LOGS, 's07_destination.json')",
             "os.path.join(STG, 'investigation', 'out', 'm04_s07_720.json')")]
    for a, b in subs:
        n = src.count(a)
        if n != 1:
            raise SystemExit("substitution %r appears %d times in s07_destination.py, expected 1 - "
                             "the script changed and this counterfactual must be re-checked" % (a, n))
        src = src.replace(a, b)
    # the patched copy must sit beside the original: s07 resolves every path, and clublib, from its
    # OWN __file__, so running it from anywhere else would point it at the wrong tree
    tmp = os.path.join(SCR, '_m04_s07_720.py')
    open(tmp, 'w', encoding='utf-8').write(src)
    shutil.copy(os.path.join(SCR, '_m04_s07_720.py'), os.path.join(OUT, '_m04_s07_720.py.txt'))
    P("  running the patched s07 (threshold 720) - this writes only m04_* artefacts")
    _o = sys.stdout
    sys.stdout = open(os.path.join(OUT, 'm04_s07_720_run.txt'), 'w', encoding='utf-8')
    try:
        runpy.run_path(tmp, run_name='__m04__')
    finally:
        sys.stdout.close(); sys.stdout = _o
        os.remove(tmp)                       # scripts/ holds the approved chain and nothing else
    P("  done - see investigation/out/m04_s07_720_run.txt; the patched copy is kept, as a .txt, at")
    P("  investigation/out/_m04_s07_720.py.txt so the two substitutions remain auditable")
else:
    P("  reusing the existing counterfactual frame (pass --rebuild to regenerate)")

C7 = pd.read_parquet(CF)
A9 = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
D9 = A9[A9.in_primary_dataset].copy()
D7 = C7[C7.in_primary_dataset].copy()
rec('official 900-minute admitted arrivals (before the U9 target rule)', len(D9))
rec('counterfactual 720-minute admitted arrivals', len(D7))

# the U9 rule lives in s10, so apply the same test to both frames here, from the spell panel
SP = pd.read_parquet(os.path.join(CORE, 's09_spell_panel.parquet'))
# the approved target sets, read off the saved manifest so they are exactly what was built
M = pd.read_csv(os.path.join(STG, 'manifests', 'datasets.csv'), encoding='utf-8-sig')
M = M[M.objective == 'destination_performance']
TGT = {r.position: r.targets.split('|') for r in M.itertuples() if isinstance(r.targets, str)}
rec('approved target sets recovered', len(TGT),
    ' '.join('%s=%d' % (k, len(v)) for k, v in sorted(TGT.items())))

SPd = SP.set_index(['pid', 'season', 'club'])
def measurable(fr):
    idx = pd.MultiIndex.from_arrays([fr.pid, fr.season_d, fr.club_d])
    d = SPd.reindex(idx)
    out = pd.Series(False, index=fr.index)
    for pos, ts in TGT.items():
        m = (fr.pos == pos).values
        have = [t for t in ts if t in d.columns]
        n = d[have].notna().sum(axis=1).values if have else np.zeros(len(fr))
        out[m & (n > 0)] = True
    return out, d

m9, _ = measurable(D9); m7, d7 = measurable(D7)
rec('official population after the U9 target rule', int(m9.sum()),
    'the final destination population')
rec('counterfactual population after the same rule', int(m7.sum()))
D9 = D9[m9]; D7f = D7[m7]

# ---------------------------------------------------------------- 2. the additional observations
P("\n=== 2. what 720 minutes would add ===")
k9 = set(D9.obs_id) if 'obs_id' in D9.columns else set(
    zip(D9.pid, D9.season_s, D9.club_s, D9.season_d, D9.club_d))
if 'obs_id' in D7f.columns:
    NEW = D7f[~D7f.obs_id.isin(k9)].copy()
    LOST = D9[~D9.obs_id.isin(set(D7f.obs_id))].copy()
else:
    kk = list(zip(D7f.pid, D7f.season_s, D7f.club_s, D7f.season_d, D7f.club_d))
    NEW = D7f[[x not in k9 for x in kk]].copy(); LOST = D9.iloc[:0].copy()
rec('additional observations at 720 minutes', len(NEW),
    '+%.2f%% on the approved population' % (100.0 * len(NEW) / len(D9)))
rec('  additional distinct players', NEW.pid.nunique())
rec('  players who are NEW to the population entirely',
    int(NEW[~NEW.pid.isin(set(D9.pid))].pid.nunique()))
rec('total population at 720 minutes', len(D7f),
    '%s players' % F(D7f.pid.nunique()))
rec('observations the approved population holds that 720 would NOT', len(LOST),
    'must be 0 - a lower threshold can only add')
rec('their destination minutes, minimum', float(NEW.minutes_scope_d.min()) if len(NEW) else 0)
rec('their destination minutes, median', float(NEW.minutes_scope_d.median()) if len(NEW) else 0)

# ---------------------------------------------------------------- 3. position and setting
P("\n=== 3. the additional observations by position and history setting ===")
T = pd.crosstab(NEW.pos, NEW.setting)
T['total'] = T.sum(axis=1)
base = pd.crosstab(D9.pos, D9.setting); base['total'] = base.sum(axis=1)
G = pd.concat({'approved_900': base, 'additional_720': T,
               'increase_pct': (100.0 * T / base).round(1)}, axis=1)
P(G.to_string())
G.to_csv(os.path.join(OUT, 'm04_by_position_setting.csv'), encoding='utf-8-sig')
P("\n  unique players added per cell:")
PL = NEW.groupby(['pos', 'setting']).pid.nunique().unstack(fill_value=0)
P(PL.to_string())

# ---------------------------------------------------------------- 4. transfer type
P("\n=== 4. within-season against cross-season ===")
for lab, fr in (('approved 900', D9), ('additional 720', NEW)):
    rec('%s - within-season' % lab, int(fr.same_period.sum()),
        '%.2f%%' % (100.0 * fr.same_period.mean()) if len(fr) else '')
    rec('%s - cross-season' % lab, int((~fr.same_period).sum()))
rec('additional observations that are cross-calendar', int(NEW.cross_calendar.sum()))
rec('additional observations that are a return to a previous club', int(NEW.is_return.sum()))
P("\n  additional observations by transfer evidence: %s"
  % NEW.transfer_evidence.value_counts().to_dict())
P("  approved population by transfer evidence:     %s"
  % D9.transfer_evidence.value_counts().to_dict())

# ---------------------------------------------------------------- 5. tiers
P("\n=== 5. source-tier and destination-tier distribution of the additional observations ===")
# the tier must be the CLUB-LEVEL one that s10 assigns - the approved competition the club fielded the
# most minutes in across its whole squad - not s06's representative tier, which is a property of the
# individual's own minute distribution and may name an excluded competition
sys.path.insert(0, os.path.join(STG, 'scripts'))
import clublib
_S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                      columns=['season', 'club', 'comp', 'tier', 'minutes'])
_S1['club_key'] = _S1.club.map(clublib.club_key)
_CC = (_S1.groupby(['season', 'club_key', 'comp'], as_index=False)
       .agg(mn=('minutes', 'sum'), tier=('tier', 'first')))
CLUBTIER = (_CC.sort_values('mn').groupby(['season', 'club_key']).tail(1)
            .set_index(['season', 'club_key']).tier)
def club_tier(fr, scol, kcol):
    return pd.to_numeric(
        CLUBTIER.reindex(pd.MultiIndex.from_arrays([fr[scol], fr[kcol]])).values, errors='coerce')
for fr in (D9, NEW, D7f):
    fr['ts'] = club_tier(fr, 'season_s', 'club_key_s')
    fr['td'] = club_tier(fr, 'season_d', 'club_key_d')
P("\n  additional observations, source tier x destination tier:")
MX = pd.crosstab(NEW.ts.astype('Int64'), NEW.td.astype('Int64')).reindex(
    index=range(1, 9), columns=range(1, 9), fill_value=0)
P(MX.to_string())
MX.to_csv(os.path.join(OUT, 'm04_tier_matrix_additional.csv'), encoding='utf-8-sig')
for fr, lab in ((D9, 'approved 900'), (NEW, 'additional 720')):
    d = fr.td - fr.ts
    tot = int(d.notna().sum())
    if not tot: continue
    P("\n  %s: upward %s (%.1f%%)  same %s (%.1f%%)  downward %s (%.1f%%)  of %s with both tiers"
      % (lab, F(int((d < 0).sum())), 100.0 * (d < 0).sum() / tot,
         F(int((d == 0).sum())), 100.0 * (d == 0).sum() / tot,
         F(int((d > 0).sum())), 100.0 * (d > 0).sum() / tot, F(tot)))
P("\n  destination tier of the additional observations:")
P(NEW.td.value_counts().sort_index().rename('observations').to_string())
P("\n  destination tier of the approved population, for comparison:")
P(D9.td.value_counts().sort_index().rename('observations').to_string())

# ---------------------------------------------------------------- 6. target availability
P("\n=== 6. availability of the approved targets among the additional observations ===")
rows = []
for pos, ts in sorted(TGT.items()):
    for lab, fr in (('approved_900', D9), ('additional_720', NEW)):
        s = fr[fr.pos == pos]
        if not len(s): continue
        idx = pd.MultiIndex.from_arrays([s.pid, s.season_d, s.club_d])
        dd = SPd.reindex(idx)
        have = [t for t in ts if t in dd.columns]
        n = dd[have].notna().sum(axis=1)
        rows.append({'pos': pos, 'frame': lab, 'observations': len(s), 'targets': len(ts),
                     'mean_targets_present': round(float(n.mean()), 3),
                     'rows_with_every_target': int((n == len(have)).sum()),
                     'pct_with_every_target': round(100.0 * (n == len(have)).mean(), 2),
                     'rows_with_no_target': int((n == 0).sum()),
                     'median_dst_minutes': float(s.minutes_scope_d.median())})
TA = pd.DataFrame(rows)
P(TA.to_string(index=False))
TA.to_csv(os.path.join(OUT, 'm04_target_availability.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 7. the sparse cells
P("\n=== 7. do the additions reach the cells that are currently sparse? ===")
def cells(fr):
    d = fr.td - fr.ts
    direction = np.where(d < 0, 'upward', np.where(d > 0, 'downward', 'same_tier'))
    g = pd.DataFrame({'pos': fr.pos.values, 'setting': fr.setting.values,
                      'direction': direction})
    return g.groupby(['pos', 'setting', 'direction']).size()
c9 = cells(D9); cn = cells(NEW)
CC = pd.DataFrame({'approved_900': c9, 'additional_720': cn}).fillna(0).astype(int)
CC['at_720'] = CC.approved_900 + CC.additional_720
CC['increase_pct'] = (100.0 * CC.additional_720 / CC.approved_900.clip(lower=1)).round(1)
P(CC.to_string())
CC.to_csv(os.path.join(OUT, 'm04_sparse_cells.csv'), encoding='utf-8-sig')
rec('cells below 500 observations at 900 minutes', int((CC.approved_900 < 500).sum()),
    'out of %d' % len(CC))
rec('  of those, still below 500 at 720 minutes', int(((CC.approved_900 < 500)
                                                       & (CC.at_720 < 500)).sum()))
rec('cells below 1,000 observations at 900 minutes', int((CC.approved_900 < 1000).sum()))
rec('  of those, still below 1,000 at 720 minutes', int(((CC.approved_900 < 1000)
                                                         & (CC.at_720 < 1000)).sum()))
P("\n  the tier-pair grid:")
f9 = pd.crosstab(D9.ts.astype('Int64'), D9.td.astype('Int64')).reindex(
    index=range(1, 9), columns=range(1, 9), fill_value=0)
rec('tier-pair cells empty at 900 minutes', int((f9.values == 0).sum()))
rec('  of those, still empty at 720 minutes', int(((f9.values == 0)
                                                   & (f9.values + MX.values == 0)).sum()))
rec('tier-pair cells below 30 observations at 900', int(((f9.values > 0)
                                                         & (f9.values < 30)).sum()))
rec('  of those, reaching 30 at 720', int(((f9.values > 0) & (f9.values < 30)
                                           & (f9.values + MX.values >= 30)).sum()))

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'm04_checks.csv'), index=False, encoding='utf-8-sig')
NEW.to_parquet(os.path.join(OUT, 'm04_additional_observations.parquet'), index=False)
P("\nwrote m04_checks.csv, m04_additional_observations.parquet and the supporting tables")
P("The approved threshold is unchanged at 900 minutes. Nothing official was rebuilt.")
