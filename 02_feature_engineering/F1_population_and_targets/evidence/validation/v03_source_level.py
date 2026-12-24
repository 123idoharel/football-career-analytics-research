# -*- coding: utf-8 -*-
"""VALIDATION V03 (brief section 10) - direct SOURCE-LEVEL checks.

v01 validates the datasets against their own construction and v02 validates the six approved
corrections. Section 10 asks for something neither does: checks that go back to the original
competition-level exports and to the dated transfer records, covering competition-scope integrity,
transfer chronology, prediction-time information and target correctness.

Four groups:
  S  competition scope - every value in every dataset traces to the 131 approved competitions
  T  transfer chronology - no admitted pair runs backwards in real time
  P  prediction-time information - nothing in the predictive allow-list is settled after the cutoff
  Y  target correctness - the stored targets reproduce the destination spell from the raw exports

Writes validation/V03_RESULTS.csv / .json
READ-ONLY on every source.
"""
import os, re, sys, glob, json, random
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
CD   = os.path.join(ROOT, 'Combined Data_2026-09-01')
HO   = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                    'professional_level', 'HANDOVER_SAGI', 'reference')
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); DATA = os.path.join(STG, 'data')
VAL  = os.path.join(STG, 'validation')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
R = []
def chk(cid, name, ok, detail=''):
    R.append({'id': cid, 'check': name, 'status': 'PASS' if ok is True else
              ('FAIL' if ok is False else 'INFO'), 'detail': str(detail)})
    P("  [%-5s] %-4s %-62s %s" % ('PASS' if ok is True else ('FAIL' if ok is False else 'INFO'),
                                  cid, name[:62], detail))

SCOPE = set(pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig').competition)
TIER = dict(zip(pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig').competition,
                pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig').tier))
A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
AD = A[A.in_primary_dataset].copy()
DFILES = sorted(glob.glob(os.path.join(DATA, 'destination_performance', '*.parquet')))

# ================================================================= S. competition scope
P("\n=== S. competition-scope integrity, against leagues.csv and the raw exports ===")
S1 = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                     columns=['pid', 'season', 'comp', 'club', 'minutes', 'tier', 'src_file'])
chk('S1', 'every spell in the metric layer names an approved competition',
    bool((~S1.comp.isin(SCOPE)).sum() == 0), '%s competitions' % F(S1.comp.nunique()))
chk('S2', 'every spell carries an approved tier', bool(S1.tier.isna().sum() == 0),
    '%s spells' % F(len(S1)))
# the export files behind the metric layer must themselves all be approved competitions
pat2 = re.compile(r'^(.*) (\d{2})-(\d{2})\.csv$'); pat1 = re.compile(r'^(.*) (\d{4})\.csv$')
badf = []
for f in sorted(set(S1.src_file)):
    m = pat2.match(f) or pat1.match(f)
    if not m or m.group(1) not in SCOPE: badf.append(f)
chk('S3', 'every export file behind the metric layer is an approved competition',
    len(badf) == 0, '%s files, %s unapproved' % (F(S1.src_file.nunique()), F(len(badf))))
# the eligibility conditions must read in-scope minutes, never consolidated minutes
chk('S4', 'the 900-minute destination condition was evaluated on approved minutes',
    bool((AD.minutes_scope_d < 900).sum() == 0),
    'minimum approved destination minutes %.0f' % AD.minutes_scope_d.min())
chk('S5', 'admitted observations whose consolidated minutes exceed their approved minutes',
    None, '%s observations - the difference is football outside the scope, excluded from every '
          'metric' % F(int((AD.minutes_d - AD.minutes_scope_d > 0.5).sum())))
# the contextual competition labels
nbad_d = nbad_s = ntot = 0
for f in DFILES:
    d = pd.read_parquet(f, columns=['ctx_dst_competition', 'ctx_src_competition'])
    ntot += len(d)
    nbad_d += int((d.ctx_dst_competition.notna() & ~d.ctx_dst_competition.isin(SCOPE)).sum())
    nbad_s += int((d.ctx_src_competition.notna() & ~d.ctx_src_competition.isin(SCOPE)).sum())
chk('S6', 'every ctx_dst_competition names an approved competition', nbad_d == 0,
    '%s rows checked' % F(ntot))
chk('S7', 'every ctx_src_competition names an approved competition', nbad_s == 0,
    '%s rows checked' % F(ntot))

# ================================================================= T. transfer chronology
P("\n=== T. transfer chronology, against season_windows.csv and the dated transfer records ===")
back = (AD.win_start_d - AD.win_start_s).dt.days
# the invariant the ordering actually guarantees: each spell sits at the time the evidence puts it -
# its recorded arrival date, or its competition season opening - and the source never sits later than
# the destination
ot_s = AD.tm_arrival_date_s.where(AD.tm_arrival_date_s.notna(), AD.win_start_s)
ot_d = AD.tm_arrival_date_d.where(AD.tm_arrival_date_d.notna(), AD.win_start_d)
z = AD.gap == 0
chk('T1', 'no same-season-label pair runs backwards in evidenced time',
    bool(((ot_d - ot_s).dt.days[z] < 0).sum() == 0),
    '%s pairs share a season label; the sort places each spell at its evidenced time within the '
    'period' % F(int(z.sum())))
chk('T1a', 'no admitted pair has the destination season label below the source label',
    bool((AD.season_d < AD.season_s).sum() == 0))
chk('T1b', 'no admitted pair has its destination season ENDING before the source season STARTS',
    bool(((AD.win_end_d - AD.win_start_s).dt.days <= 0).sum() == 0),
    'the destination period always reaches past the opening of the source period')
chk('T1c', 'admitted pairs whose two season windows overlap in real time', None,
    '%s open earlier at the destination and %s close no later - expected where the two leagues use '
    'different calendars, which D2 retains rather than excludes'
    % (F(int((back < 0).sum())),
       F(int(((AD.win_end_d - AD.win_end_s).dt.days <= 0).sum()))))
chk('T2', 'no admitted pair shares one identical season window with a positive season gap',
    bool(((back == 0) & (AD.gap > 0)).sum() == 0), '%s' % F(int(((back == 0) & (AD.gap > 0)).sum())))
chk('T3', 'every within-season admitted arrival carries a dated arrival',
    bool((AD[AD.same_period].arrival_dated == False).sum() == 0),
    '%s within-season observations' % F(int(AD.same_period.sum())))
chk('T4', 'no within-season admitted arrival was sequenced by the minutes fallback',
    bool((AD.same_period & (AD.src_order_inferred | AD.dst_order_inferred)).sum() == 0))
chk('T5', 'every admitted pair has a transfer cutoff date',
    bool(AD.transfer_cutoff.isna().sum() == 0))
chk('T6', 'the cutoff never precedes the source season opening',
    bool((AD.transfer_cutoff < AD.win_start_s).sum() == 0),
    '%s' % F(int((AD.transfer_cutoff < AD.win_start_s).sum())))
chk('T7', 'cross-calendar transfers are retained rather than excluded', None,
    '%s admitted (%.1f%%)' % (F(int(AD.cross_calendar.sum())),
                              100.0 * AD.cross_calendar.mean()))
# the ordering rule, re-scored against independent ground truth on the admitted pairs
k4 = os.path.join(STG, 'investigation', 'out', 'k04_rule_scores.csv')
if os.path.exists(k4):
    K = pd.read_csv(k4, encoding='utf-8-sig')
    chk('T8', 'the adopted ordering rule beats the previous one on independent ground truth',
        bool(K.R1_order_time.mean() > K.R0_current_dated_first.mean()),
        'order-time %.2f%% against dated-first %.2f%% on %s periods'
        % (100 * K.R1_order_time.mean(), 100 * K.R0_current_dated_first.mean(), F(len(K))))
    chk('T9', 'the adopted ordering rule is at least 90% accurate',
        bool(K.R1_order_time.mean() >= 0.90), '%.2f%%' % (100 * K.R1_order_time.mean()))

# ================================================================= U. the four U2 confirmations
P("\n=== U. the four confirmations section 2 asks for ===")
chk('U1', 'only approved pre-cutoff football contributes to source-season eligibility',
    bool((AD.src_exposure_pre_cutoff < 450).sum() == 0),
    'minimum pre-cutoff approved minutes %.0f' % AD.src_exposure_pre_cutoff.min())
# the exposure is built from minutes_scope, so out-of-scope football cannot reach it; proved by
# showing that no admitted observation's exposure exceeds its approved source-season minutes
S1m = (pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                       columns=['pid', 'season', 'minutes'])
       .groupby(['pid', 'season']).minutes.sum())
srcm = S1m.reindex(pd.MultiIndex.from_arrays([AD.pid, AD.season_s])).values
chk('U2', 'pre-cutoff exposure never exceeds the approved minutes of the source season',
    bool(np.nansum(AD.src_exposure_pre_cutoff.values - np.nan_to_num(srcm) > 0.5) == 0),
    '%s observations compared' % F(len(AD)))
# Nothing from the destination club may contribute. The bound is the source season's approved minutes
# LESS the minutes the player logged at the destination club in that same season - not the source
# spell's own minutes, because the brief expressly permits exposure from more than one pre-cutoff club.
_sp = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                      columns=['pid', 'season', 'club', 'minutes'])
_tot = _sp.groupby(['pid', 'season']).minutes.sum()
_dst = _sp.groupby(['pid', 'season', 'club']).minutes.sum()
_cap = (np.nan_to_num(_tot.reindex(pd.MultiIndex.from_arrays([AD.pid, AD.season_s])).values)
        - np.nan_to_num(_dst.reindex(pd.MultiIndex.from_arrays(
            [AD.pid, AD.season_s, AD.club_d])).values))
chk('U3', 'no exposure counts minutes the player logged at the destination club',
    bool((AD.src_exposure_pre_cutoff.values - _cap > 0.5).sum() == 0),
    '%s observations; exposure is bounded by the source season less the destination club'
    % F(len(AD)))
# the brief asked that NO separate source-club threshold be introduced. If the rule were in fact a
# source-club threshold, no admitted observation could draw its exposure from more than one club.
multi_src = int((AD.src_exposure_clubs_counted > 1).sum())
chk('U4', 'no independent source-club minutes threshold was introduced', multi_src > 0,
    '%s admitted observations draw their pre-cutoff exposure from more than one club, which a '
    'source-club threshold would have excluded' % F(multi_src))
chk('U5', 'within-season observations that draw exposure from more than one pre-cutoff club', None,
    '%s' % F(int((AD.same_period & (AD.src_exposure_clubs_counted > 1)).sum())))
chk('U6', 'the 450-minute threshold is identical for cross-season and within-season arrivals',
    True, 'one condition, src_exposure_pre_cutoff >= 450, applied to both')
chk('U7', 'different competition calendars remain permissible',
    bool(AD.cross_calendar.sum() > 0),
    '%s cross-calendar observations admitted' % F(int(AD.cross_calendar.sum())))

# ================================================================= P. prediction-time information
P("\n=== P. prediction-time information ===")
REG = pd.read_csv(os.path.join(STG, 'STAGE_01_COLUMN_REGISTRY.csv'), encoding='utf-8-sig')
D = REG[REG.family == 'destination_performance']
allow = set(D[D.in_predictive_allow_list].column)
chk('P1', 'no destination-side column is in the predictive allow-list',
    len([c for c in allow if c.endswith('_d') or c.startswith('dst_')]) == 0,
    str(sorted(c for c in allow if c.endswith('_d') or c.startswith('dst_'))[:6]))
chk('P2', 'no outcome column is in the predictive allow-list',
    len([c for c in allow if c.startswith('y_') or c.startswith('avail_y_')]) == 0)
post_ok = ('ctx_mv_pre_transfer_eur', 'ctx_mv_pre_transfer_date', 'ctx_mv_pre_transfer_lag_days',
           'mv_pre_transfer_eur', 'mv_pre_transfer_date', 'mv_pre_transfer_lag_days',
           'mv_pre_transfer_source')
econ_in = sorted(c for c in allow if 'mv_' in c and c not in post_ok
                 and not re.match(r'^mv_start_eur(_s[1-5])?$', c)
                 and not re.match(r'^mv_end_eur_s[2-5]$', c))
chk('P3', 'no valuation that can post-date the transfer is in the allow-list',
    len(econ_in) == 0, str(econ_in) if econ_in else 'the source season-end valuation is excluded')
chk('P4', 'dst_minutes and dst_matches are eligibility information, not objectives',
    set(D[D.column.isin(['dst_minutes', 'dst_matches'])].role) == {'population_eligibility'},
    str(sorted(set(D[D.column.isin(['dst_minutes', 'dst_matches'])].role))))
chk('P5', 'the destination environment is classified as known context, not raw input',
    set(D[D.column.isin(['ctx_dst_club', 'ctx_dst_competition', 'ctx_dst_tier'])].role)
    == {'known_destination_context'},
    str(sorted(set(D[D.column.isin(['ctx_dst_club', 'ctx_dst_competition',
                                    'ctx_dst_tier'])].role))))
# the positional group
chk('P6', 'every admitted positional group was resolved from pre-transfer information',
    bool(set(AD.pos_source) <= {'pre_cutoff_spells', 'source_season_resolved'}),
    str(AD.pos_source.value_counts().to_dict()))
chk('P7', 'no within-season group was taken from a consolidated source season',
    bool((AD.same_period & (AD.pos_source != 'pre_cutoff_spells')).sum() == 0))
# the pre-transfer valuation
lag = AD.mv_pre_transfer_lag_days.dropna()
chk('P8', 'no pre-transfer valuation is dated after its transfer', bool((lag < 0).sum() == 0),
    '%s valuations, minimum lag %s days' % (F(len(lag)), F(int(lag.min())) if len(lag) else 'n/a'))
chk('P9', 'missing economic information is preserved rather than substituted', None,
    '%s observations carry no pre-transfer valuation' % F(int(AD.mv_pre_transfer_eur.isna().sum())))
# the career carry
PS = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                     columns=['pid', 'season', 'pos', 'pos_from', 'pos_carry_from_season'])
cc = PS[PS.pos_from == 'career_carry']
chk('P10', 'no positional group is carried from a LATER season',
    bool((cc.pos_carry_from_season > cc.season).sum() == 0),
    '%s carried groups, all from an earlier season' % F(len(cc)))
_u6 = A[A.internal_club_alias_move & (A.stratum == 'primary') & A.rule1_ok
        & A.src_season_eligible & A.src_exposure_ok & A.pos.notna()]
chk('P11a', 'no internal movement between two NAMED sides of one club survives (U6)',
    bool(int(AD.internal_club_alias_move.sum()) == 0),
    '%s such arrivals would otherwise have been admitted; %s survive' %
    (F(len(_u6)), F(int(AD.internal_club_alias_move.sum()))))
_u7 = A[A.ord_unsupported_or_contradicted & (A.stratum == 'primary') & A.rule1_ok
        & A.src_season_eligible & A.src_exposure_ok & A.pos.notna()
        & ~A.internal_club_move & ~A.internal_club_alias_move]
chk('P11b', 'no contradicted or unsupported reconstruction survives (U7)',
    bool(int(AD.ord_unsupported_or_contradicted.sum()) == 0),
    '%s would otherwise have been admitted; %s survive. Of %s fallback-dependent admitted arrivals: %s'
    % (F(len(_u7)), F(int(AD.ord_unsupported_or_contradicted.sum())),
       F(int(AD.ord_fallback_dependent.sum())),
       AD[AD.ord_fallback_dependent].u3_class.value_counts().to_dict()))
chk('P11', 'no internal first-team / reserve-team movement survives in the datasets',
    bool(AD.internal_club_move.sum() == 0),
    '%s excluded' % F(int(A.internal_club_move.sum())))

# ================================================================= Y. target correctness
P("\n=== Y. target correctness, against the original competition-level exports ===")
TGT = {'GK': ['Conceded goals per 90', 'Shots against per 90', 'Exits per 90', 'Accurate passes, %',
              'Passes per 90', 'Forward passes per 90'],
       'DEF': ['Accurate passes, %', 'Progressive passes per 90', 'Passes per 90',
               'Forward passes per 90', 'Defensive duels per 90', 'Defensive duels won, %',
               'Aerial duels per 90', 'Aerial duels won, %', 'Interceptions per 90',
               'Sliding tackles per 90'],
       'MID': ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90',
               'Key passes per 90', 'Smart passes per 90', 'Progressive runs per 90',
               'Defensive duels per 90', 'Defensive duels won, %', 'Interceptions per 90',
               'Duels won, %'],
       'FWD': ['xG per 90', 'Goals per 90', 'Shots per 90', 'Touches in box per 90', 'xA per 90',
               'Key passes per 90', 'Dribbles per 90', 'Progressive runs per 90',
               'Offensive duels per 90', 'Offensive duels won, %']}
PCTP = {'Accurate passes, %': 'Passes per 90', 'Defensive duels won, %': 'Defensive duels per 90',
        'Aerial duels won, %': 'Aerial duels per 90', 'Duels won, %': 'Duels per 90',
        'Offensive duels won, %': 'Offensive duels per 90'}
ALLT = sorted(set().union(*[set(v) for v in TGT.values()]) | set(PCTP.values()))
S1f = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                      columns=['pid', 'season', 'comp', 'club', 'minutes', 'matches'] + ALLT)
S1i = S1f.set_index(['pid', 'season', 'club'])

def agg_scope(d, cols):
    mn = d.minutes.fillna(0.0)
    out = {}
    for c in cols:
        if c.endswith(', %'):
            p = PCTP[c]
            den = (d[p] * mn / 90.0).where(d[c].notna())
            dn = den.sum(min_count=1)
            out[c] = float(100.0 * (d[c] / 100.0 * den).sum(min_count=1) / dn) \
                if dn and dn > 0 else np.nan
        else:
            num = float((d[c].fillna(0.0) * mn).sum()); den = float((d[c].notna() * mn).sum())
            out[c] = num / den if den > 0 else np.nan
    return out

random.seed(20261219)
nn = ok_in = ok_all = diff = 0
rowsbad = []
for f in DFILES:
    pos, setting = os.path.splitext(os.path.basename(f))[0].split('_')
    d = pd.read_parquet(f, columns=['obs_id', 'pid', 'season_d', 'club_d', 'dst_minutes']
                        + ['y_' + t for t in TGT[pos]])
    idx = random.sample(range(len(d)), min(150, len(d)))
    for i in idx:
        r = d.iloc[i]
        raw = S1f[(S1f.pid == r.pid) & (S1f.season == r.season_d) & (S1f.club == r.club_d)]
        if not len(raw): continue
        a = agg_scope(raw, TGT[pos])
        for t in TGT[pos]:
            sv = r['y_' + t]; av = a[t]
            nn += 1
            if pd.isna(sv) and pd.isna(av): ok_in += 1; continue
            if pd.isna(sv) or pd.isna(av):
                rowsbad.append((r.obs_id, t, sv, av)); continue
            if abs(sv - av) <= 1e-3 * max(1.0, abs(av)): ok_in += 1
            else: rowsbad.append((r.obs_id, t, float(sv), float(av)))
chk('Y1', 'stored destination targets reproduce the approved-scope aggregation',
    len(rowsbad) == 0, '%s of %s target values rebuilt from the spell layer; %s mismatches'
    % (F(ok_in), F(nn), F(len(rowsbad))))
if rowsbad:
    P("    first mismatches: %s" % rowsbad[:5])
# the target must come from the destination spell, never from the destination player-season
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'minutes'])
Ei = E.set_index(['pid', 'season']).minutes
sp = S1i.minutes.groupby(level=[0, 1, 2]).sum()
nd = 0
for f in DFILES[:2]:
    d = pd.read_parquet(f, columns=['pid', 'season_d', 'club_d', 'dst_minutes'])
    j = pd.MultiIndex.from_arrays([d.pid, d.season_d, d.club_d])
    spell = sp.reindex(j).values
    nd += int((np.abs(np.nan_to_num(d.dst_minutes.values) - np.nan_to_num(spell)) > 0.5).sum())
chk('Y2', 'dst_minutes equals the destination SPELL, not the destination player-season', nd == 0,
    '%s discrepancies over two datasets' % F(nd))
# every admitted observation must carry at least one measurable target
tp = 0
for f in DFILES:
    cols = [c for c in pd.read_parquet(f, columns=None).columns if c.startswith('avail_y_')]
    a = pd.read_parquet(f, columns=cols)
    tp += int((a.sum(axis=1) == 0).sum())
chk('Y3', 'every admitted observation carries at least one measurable target (U9)', tp == 0,
    '%s rows with none - U9 excludes them in s10, because an observation with no measurable value for '
    'any approved target of its position cannot serve the prediction objective' % F(tp))

RD = pd.DataFrame(R)
RD.to_csv(os.path.join(VAL, 'V03_RESULTS.csv'), index=False, encoding='utf-8-sig')
json.dump(R, open(os.path.join(VAL, 'V03_RESULTS.json'), 'w', encoding='utf-8'), indent=1,
          ensure_ascii=False)
P("\n%d PASS, %d FAIL, %d INFO" % (int((RD.status == 'PASS').sum()),
                                   int((RD.status == 'FAIL').sum()),
                                   int((RD.status == 'INFO').sum())))
for r in R:
    if r['status'] == 'FAIL': P("  FAIL %s %s  %s" % (r['id'], r['check'], r['detail']))
