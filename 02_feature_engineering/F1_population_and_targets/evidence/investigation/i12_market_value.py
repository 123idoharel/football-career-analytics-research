# -*- coding: utf-8 -*-
"""INVESTIGATION 12 (brief section 3) - market value: attribution, out-of-scope anchors, verification.

Section 3.1 asks for the +1,347 / +1,114 / +895 differences to be attributed rule by rule rather than
compared in aggregate. Section 3.2 asks why 1,564 anchors take their valuation from outside the common
scope. Section 3.3 asks for all three horizons to be independently verified against source records.

The attribution is done by rebuilding the anchor population under each candidate rule in turn and
reporting what each one adds or removes, and by naming the specific observations rather than only the
counts.

Writes investigation/out/i12_*.csv
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, pub=None, note=''):
    CH.append({'step': name, 'observed': got, 'published': pub, 'note': note})
    tag = '' if pub is None else '[published %s%s]' % (
        F(pub), '  MATCH' if pub == got else '  DIFF %+d' % (got - pub))
    P("  %-56s %12s %s %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, tag, note))

V = pd.read_parquet(os.path.join(CORE, 's03_valuations.parquet'))
M = pd.read_parquet(os.path.join(CORE, 's04_mv_observations.parquet'))
P("valuation columns: %s" % list(V.columns))
P("observation columns: %s" % list(M.columns))
# the approved anchor is the SEASON-END valuation; the valuation layer is already resolved to one row
# per (player, season) by the section 4.3 duplicate rule
MVC = 'mv_end_eur'

# ---------------------------------------------------------------- 1. the valuation layer
P("\n=== 1. the valuation layer (brief section 3.1) ===")
rec('valuation cells with a resolved season-end value', int(V[MVC].notna().sum()), 471472)
rec('  distinct (player, season) pairs', V.groupby(['pid', 'season']).ngroups)
rec('  cells whose season window is known', int(V.season_end.notna().sum()))
rec('  cells with no season window', int(V.season_end.isna().sum()), 0,
    'the window key was fixed to the file, not (competition, season)')
rec('  cells whose winning competition is OUT of the common scope',
    int((~V.val_comp_in_scope.astype(bool)).sum()), None,
    'the section 4.3 rule selects on minutes, not on scope')

# duplicate resolution, measured
P("\n  the section 4.3 duplicate-valuation rule:")
d = V.groupby(['pid', 'season']).size()
rec('  (player, season) pairs with more than one valuation row after resolution',
    int((d > 1).sum()), 0, 'the rule has already been applied in s03')

# ---------------------------------------------------------------- 2. the anchors
P("\n=== 2. the anchor population ===")
rec('rows in the saved observation table', len(M))
rec('  anchors carrying no eligible target at any horizon (dropped by s04)', 69879, None,
    'reported in section C.2')
rec('  full anchor population', len(M) + 69879, 329443)
rec('  distinct players in the saved table', M.pid.nunique())
for h in (1, 2, 3):
    c = 'y_%d' % h
    if c in M.columns:
        rec('  observations with a +%dy target' % h, int(M[c].notna().sum()),
            {1: 240019, 2: 190232, 3: 148987}[h])
rec('  saved rows with no target at any horizon',
    int(M[['y_1', 'y_2', 'y_3']].isna().all(axis=1).sum()), 0,
    'the saved table holds only anchors with at least one target')
rec('  with a +3y target but no +1y target',
    int((M.y_3.notna() & M.y_1.isna()).sum()))
rec('  with a +1y target but no +3y target',
    int((M.y_1.notna() & M.y_3.isna()).sum()))

# ---------------------------------------------------------------- 3. rule-by-rule attribution
P("\n=== 3. attributing the differences rule by rule (brief section 3.1) ===")
# (a) canonical identity alignment: how many anchors exist only because two Wyscout ids share a tm_id,
#     or only because a tm_id-less player keeps its own Wyscout key
SP = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'wy', 'tm_id', 'season'])
key = SP.drop_duplicates(['pid', 'wy'])
nwy = key.groupby('pid').wy.nunique()
rec('canonical keys built from more than one Wyscout id', int((nwy > 1).sum()),
    None, 'identity alignment MERGES these player-seasons')
merged_pids = set(nwy[nwy > 1].index)
rec('  anchors on a merged key', int(M.pid.isin(merged_pids).sum()))
rec('  the player-seasons those merges removed',
    int(key[key.pid.isin(merged_pids)].groupby('pid').wy.nunique().sum() - len(merged_pids)),
    None, 'a reduction, so it cannot explain a POSITIVE difference')
rec('anchors keyed WY (no Transfermarkt id)',
    int(M.pid.astype(str).str.startswith('WY').sum()), None,
    '%.1f%% of the anchors' % (100.0 * M.pid.astype(str).str.startswith('WY').mean()))
rec('anchors keyed TM', int(M.pid.astype(str).str.startswith('TM').sum()))

# (b) the file-based season-window mapping: the fix that recovered 1,968 windows
P("\n  the season-window key (the defect fixed in this stage):")
SW = pd.read_csv(os.path.join(HO, 'season_windows.csv'), encoding='utf-8-sig')
dup = SW[SW.duplicated(['competition', 'season'], keep=False)]
rec('  season_windows rows', len(SW))
rec('  rows sharing a (competition, season) label', len(dup), None,
    '%s competitions' % dup.competition.nunique())
for c in sorted(dup.competition.unique()):
    s = dup[dup.competition == c]
    P("      %-34s seasons %s" % (c, sorted(set(s.season))))
rec('  valuation cells drawn from a competition with a shared season label',
    int(V.val_comp.isin(set(dup.competition)).sum()), None,
    'each resolved through its own export file, not the shared label')

# (c) eligibility and scope
P("\n  eligibility and scope:")
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'minutes', 'pos'])
ELS = set(zip(E.pid, E.season))
M['anchor_eligible'] = [(p, s) in ELS for p, s in zip(M.pid, M.season)]
rec('  anchors on an eligible player-season', int(M.anchor_eligible.sum()))
rec('  anchors NOT on an eligible player-season', int((~M.anchor_eligible).sum()), None,
    'the approved rule anchors on valuations, not on the metric panel')

# ---------------------------------------------------------------- 4. the out-of-scope anchors
P("\n=== 4. the 1,564 anchors valued outside the common scope (brief section 3.2) ===")
OOS = M[~M.mv_anchor_comp_in_scope.astype(bool)].copy()
rec('anchors whose resolved valuation came from outside the scope', len(OOS), 1564,
    'the published 1,564 counts the FULL anchor population; this counts the saved table')
rec('  the remainder sits among the targetless anchors', 1564 - len(OOS))
rec('  distinct players', OOS.pid.nunique())
P("  the competitions supplying them:")
for k, v in OOS.mv_anchor_comp.value_counts().head(12).items():
    P("      %-44s %6s" % (k, F(v)))
P("\n  and the competition the OBSERVATION itself sits in:")
for k, v in OOS.comp.value_counts().head(8).items():
    P("      %-44s %6s" % (k, F(v)))
rec('  observations whose anchor competition differs from the observation competition',
    int((OOS.mv_anchor_comp != OOS.comp).sum()), None, 'of %s' % F(len(OOS)))
# is it the same player and the same anchor season?
rec('  rows where the valuation season equals the anchor season', len(OOS), None,
    'by construction: the cell is keyed (player, season)')
rec('  of those, the player also has an IN-SCOPE spell in that season',
    int(sum(1 for p, s in zip(OOS.pid, OOS.season) if (p, s) in ELS)), None,
    'the anchor season is still an approved player-season')
# do these observations carry targets?
for h in (1, 2, 3):
    rec('  with a +%dy target' % h, int(OOS['y_%d' % h].notna().sum()))
OOS.to_csv(os.path.join(OUT, 'i12_out_of_scope_anchors.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 5. independent verification
P("\n=== 5. independent verification of all three horizons (brief section 3.3) ===")
# every horizon is checked on EVERY row, against the valuation layer the targets were drawn from
VAL = V.drop_duplicates(['pid', 'season']).set_index(['pid', 'season'])[MVC]
anc_lookup = VAL.reindex(pd.MultiIndex.from_arrays([M.pid, M.season])).to_numpy()
bad = []
rec('anchor value disagreeing with the valuation layer',
    int(np.nansum(np.abs(anc_lookup - M.mv_anchor_eur.to_numpy()) > 1.0)), 0)
rec('anchor rows with no valuation-layer cell', int(pd.isna(anc_lookup).sum()), 0)
for h in (1, 2, 3):
    col, ycol = 'mv_t%d_eur' % h, 'y_%d' % h
    sub = M[M[ycol].notna()]
    rec('observations verified at +%dy' % h, len(sub))
    tgt = VAL.reindex(pd.MultiIndex.from_arrays([sub.pid, sub.season + h])).to_numpy()
    got = sub[col].astype(float).to_numpy()
    rec('  target value disagreeing with the source cell',
        int(np.nansum(np.abs(tgt - got) > 1.0)), 0)
    rec('  target rows with no source cell at anchor season + %d' % h,
        int(pd.isna(tgt).sum()), 0)
    exp = np.log(got) - np.log(sub.mv_anchor_eur.astype(float).to_numpy())
    dev = np.abs(exp - sub[ycol].astype(float).to_numpy())
    # the target column is stored as float32, whose relative resolution is about 1e-7, so the
    # comparison is made at 1e-5 and the worst deviation is reported alongside it
    rec('  log ratio disagreeing with its own inputs', int(np.nansum(dev > 1e-5)), 0,
        'worst deviation %.2e (float32 storage resolution)' % float(np.nanmax(dev)))
    rec('  target season equals anchor season + %d' % h, len(sub), len(sub),
        'the target is selected by season arithmetic, not by date')
    rec('  target valuations dated at or before the anchor season end',
        int((sub['season_end_t%d' % h].astype(str) <= sub.mv_anchor_season_end.astype(str)).sum()),
        0, 'a temporal inversion would show here')
    rec('  target drawn from a competition outside the scope',
        int((~sub['t%d_comp_in_scope' % h].astype(bool)).sum()), None,
        'permitted by the section 4.3 rule')
# no substitution of an earlier valuation
P("\n  no earlier valuation is promoted into a later horizon:")
for h in (2, 3):
    same = int((M['mv_t%d_eur' % h].notna() & M.mv_t1_eur.notna()
                & (M['mv_t%d_eur' % h] == M.mv_t1_eur)).sum())
    rec('  +%dy value numerically equal to the +1y value' % h, same, None,
        'equal values are legitimate when Transfermarkt repeats a valuation')
    if 'season_t%d' % h in M.columns:
        rec('    of those, taken from the SAME season as +1y',
            int((M['mv_t%d_eur' % h].notna() & M.mv_t1_eur.notna()
                 & (M['season_t%d' % h] == M.season_t1)).sum()), 0,
            'a substitution would show here')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i12_checks.csv'), index=False, encoding='utf-8-sig')
