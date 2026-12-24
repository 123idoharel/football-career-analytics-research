# -*- coding: utf-8 -*-
"""INVESTIGATION K05 (brief sections 6 and 7) - transfer-time economics, and the context fields.

Section 6 asks for the economic coverage of the ACTUAL FINAL ADMITTED population rather than of the
136,039 candidate arrivals the earlier figure described, and for a check that no other post-transfer
valuation field is still reachable through the predictive allow-list.

Section 7 asks that every admitted contextual field be verified as information available at or before
the transfer, "in particular fields whose meaning could depend on multiple competitions, complete
destination-season records or subsequent playing activity" - which is exactly the class s10 has just
been corrected for.

Writes investigation/out/k05_*.csv
READ-ONLY on every source.
"""
import os, sys, json, glob
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); DATA = os.path.join(STG, 'data')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
AD = A[A.in_primary_dataset].copy()
rec('FINAL admitted destination-performance observations', len(AD))
rec('  distinct players', AD.pid.nunique())
rec('candidate arrivals the earlier 124,695 figure described', len(A),
    'that figure was measured on this wider frame, not on the admitted population')

# ---------------------------------------------------------------- section 6. economic coverage
P("\n=== section 6. pre-transfer valuation coverage on the FINAL population ===")
has = AD.mv_pre_transfer_eur.notna()
rec('observations with a valid pre-transfer valuation', int(has.sum()),
    '%.2f%%' % (100.0 * has.mean()))
rec('observations without one - preserved as missing', int((~has).sum()),
    '%.2f%%' % (100.0 * (~has).mean()))
rec('  distinct players with at least one valuation', AD[has].pid.nunique())
rec('on the wider candidate frame, for comparison', int(A.mv_pre_transfer_eur.notna().sum()),
    'the previously reported 124,695')

P("\n  coverage by position and history setting:")
tab = (AD.assign(has=has).groupby(['pos', 'setting'])
       .agg(observations=('obs_id', 'size'), with_valuation=('has', 'sum')))
tab['coverage_pct'] = (100.0 * tab.with_valuation / tab.observations).round(2)
P(tab.to_string())
tab.reset_index().to_csv(os.path.join(OUT, 'k05_coverage_by_cell.csv'), index=False,
                         encoding='utf-8-sig')

P("\n  coverage by transfer type:")
tt = (AD.assign(has=has, kind=np.where(AD.same_period, 'within-season', 'cross-season'))
      .groupby('kind').agg(observations=('obs_id', 'size'), with_valuation=('has', 'sum')))
tt['coverage_pct'] = (100.0 * tt.with_valuation / tt.observations).round(2)
P(tt.to_string())
for k, r in tt.iterrows():
    rec('  %s observations' % k, int(r.observations),
        '%s with a valuation (%.2f%%)' % (F(int(r.with_valuation)), r.coverage_pct))
P("\n  coverage by cross-calendar status:")
cc = (AD.assign(has=has).groupby('cross_calendar')
      .agg(observations=('obs_id', 'size'), with_valuation=('has', 'sum')))
cc['coverage_pct'] = (100.0 * cc.with_valuation / cc.observations).round(2)
P(cc.to_string())

P("\n  the valuation-to-transfer gap, in days:")
lag = AD.loc[has, 'mv_pre_transfer_lag_days'].astype('float')
q = lag.describe(percentiles=[.05, .25, .5, .75, .95]).round(1)
P(q.to_string())
for k in ('min', '5%', '25%', '50%', '75%', '95%', 'max'):
    rec('  lag %s' % k, float(q[k]), 'days')
bins = [-1, 0, 30, 90, 182, 365, 730, 10 ** 6]
lab = ['same day', '1-30 d', '31-90 d', '91-182 d', '183-365 d', '1-2 years', 'over 2 years']
dist = pd.cut(lag, bins=bins, labels=lab).value_counts().reindex(lab)
P("\n  distribution:")
for k, v in dist.items():
    P("      %-14s %8s  %5.1f%%" % (k, F(int(v)), 100.0 * v / has.sum()))
    CH.append({'check': '  lag bucket %s' % k, 'observed': int(v),
               'note': '%.1f%%' % (100.0 * v / has.sum())})
rec('observations whose pre-transfer valuation is dated AFTER the transfer', int((lag < 0).sum()),
    'must be 0 - the merge is backward-looking by construction')

P("\n  what the correction replaced:")
post = AD.mv_source_season_end_date.notna() & AD.transfer_cutoff.notna() & \
       (AD.mv_source_season_end_date > AD.transfer_cutoff)
rec('observations whose SOURCE SEASON-END valuation post-dates the transfer', int(post.sum()),
    '%.2f%% of the admitted population' % (100.0 * post.mean()))
rec('  replaced by a genuine pre-transfer valuation', int((post & has).sum()))
rec('  not recoverable - the economic information is left MISSING', int((post & ~has).sum()))
rec('observations whose season-end valuation was already at or before the transfer',
    int((AD.mv_source_season_end_date.notna() & ~post).sum()), 'no replacement needed')
AD.assign(post_transfer_season_end=post, has_pre=has)[
    ['obs_id', 'pid', 'season_s', 'season_d', 'transfer_cutoff', 'mv_pre_transfer_eur',
     'mv_pre_transfer_date', 'mv_pre_transfer_lag_days', 'mv_source_season_end_eur',
     'mv_source_season_end_date', 'post_transfer_season_end', 'has_pre', 'pos', 'setting',
     'same_period']].to_csv(os.path.join(OUT, 'k05_economic_provenance.csv'), index=False,
                            encoding='utf-8-sig')

# ---------------------------------------------------------------- the allow-list, at dataset level
P("\n=== section 6/7. the predictive allow-list, read back off the saved datasets ===")
REG = pd.read_csv(os.path.join(STG, 'STAGE_01_COLUMN_REGISTRY.csv'), encoding='utf-8-sig')
D = REG[REG.family == 'destination_performance']
allow = D[D.in_predictive_allow_list] if 'in_predictive_allow_list' in D.columns \
    else D[D.role == 'predictive_input']
econ = sorted(set(allow[allow.column.str.contains('mv_', regex=False)].column))
rec('economic columns inside the destination allow-list', len(econ), str(econ))
bad = [c for c in econ if not (c.startswith('ctx_mv_pre_transfer')
                               or c.startswith('mv_pre_transfer')
                               or (c.startswith('mv_start_eur'))
                               or (c.startswith('mv_end_eur_s') and c[-1] in '2345'))]
rec('  of those, capable of post-dating the transfer', len(bad), str(bad) if bad else 'none')
dside = sorted(set(allow[allow.column.str.endswith('_d')
                         | allow.column.str.startswith('dst_')].column))
rec('destination-side columns inside the allow-list', len(dside), str(dside) if dside else 'none')
tgt = sorted(set(allow[allow.column.str.startswith('y_')].column))
rec('outcome columns inside the allow-list', len(tgt), str(tgt) if tgt else 'none')

# ---------------------------------------------------------------- section 7. ctx field provenance
P("\n=== section 7. every ctx_ field, and what establishes it before the transfer ===")
f = os.path.join(DATA, 'destination_performance', 'MID_multi.parquet')
cols = list(pd.read_parquet(f, columns=None).columns)
CTXC = [c for c in cols if c.startswith('ctx_')]
PROVEN = {
 'ctx_dst_club': ('the destination club itself',
                  'named by the transfer; the observation is defined by it'),
 'ctx_dst_club_level': ('the club label',
                        'first team / reserve side, read from the label by clublib'),
 'ctx_dst_competition': ('the CLUB-season, squad-wide',
                         'the approved competition the destination club fielded most minutes in; a '
                         'property of the club fixture list, not of the player'),
 'ctx_dst_tier': ('leagues.csv', 'the approved tier of that club-level competition'),
 'ctx_dst_tier_best': ('the CLUB-season, squad-wide',
                       'best approved tier the destination club competed in'),
 'ctx_dst_season_format': ('season_windows.csv', 'European or calendar, a property of the league'),
 'ctx_src_competition': ('the CLUB-season, squad-wide', 'the same, on the source side'),
 'ctx_src_tier': ('leagues.csv', 'the approved tier of the source club-level competition'),
 'ctx_tier_change': ('the two club-level tiers', 'derived; no new information'),
 'ctx_cross_calendar': ('the two club-level season formats', 'derived; no new information'),
 'ctx_same_club_family': ('the two club labels', 'derived from clublib'),
 'ctx_within_season': ('the two competition season windows',
                       'whether the move sits inside one season in real time'),
 'ctx_is_return': ('the club history BEFORE this spell',
                   'only positions strictly earlier than the destination are consulted'),
 'ctx_transfer_evidence': ('Transfermarkt records',
                           'grades OUR RECORDS, not the football - provenance, never an input'),
 'ctx_mv_pre_transfer_eur': ('market_values.csv',
                             'last valuation dated at or before the transfer cutoff'),
 'ctx_mv_pre_transfer_date': ('market_values.csv', 'the date that valuation carries'),
 'ctx_mv_pre_transfer_lag_days': ('derived', 'cutoff minus valuation date; non-negative by design'),
 'ctx_age_at_transfer': ('the SOURCE spell in the approved-scope panel',
                         'the player\'s age before the cutoff'),
}
rec('ctx_ columns present in a destination dataset', len(CTXC))
miss = [c for c in CTXC if c not in PROVEN]
rec('  without a documented provenance', len(miss), str(miss) if miss else 'none')
P("  %-30s %-8s %-36s %s" % ('column', 'role', 'established by', 'why it is prediction-time valid'))
RM = dict(zip(D.column, D.role))
for c in CTXC:
    src, why = PROVEN.get(c, ('?', '?'))
    P("  %-30s %-8s %-36s %s"
      % (c, 'INPUT' if RM.get(c) == 'predictive_input' else
         ('context' if RM.get(c) == 'known_destination_context' else RM.get(c, '?')),
         src[:36], why[:70]))
pd.DataFrame([{'column': c, 'role': RM.get(c), 'established_by': PROVEN.get(c, ('', ''))[0],
               'prediction_time_justification': PROVEN.get(c, ('', ''))[1]} for c in CTXC]).to_csv(
    os.path.join(OUT, 'k05_ctx_provenance.csv'), index=False, encoding='utf-8-sig')

# and the empirical check that the corrected fields really are in scope now
P("\n  the corrected competition labels, checked against the approved scope:")
HO = os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                  'professional_level', 'HANDOVER_SAGI', 'reference')
SCOPE = set(pd.read_csv(os.path.join(HO, 'leagues.csv'), encoding='utf-8-sig').competition)
nd = ns = nt = 0
for fam_f in sorted(glob.glob(os.path.join(DATA, 'destination_performance', '*.parquet'))):
    d = pd.read_parquet(fam_f, columns=['ctx_dst_competition', 'ctx_src_competition',
                                        'ctx_dst_tier', 'ctx_src_tier'])
    nd += int((~d.ctx_dst_competition.isin(SCOPE) & d.ctx_dst_competition.notna()).sum())
    ns += int((~d.ctx_src_competition.isin(SCOPE) & d.ctx_src_competition.notna()).sum())
    nt += int(d.ctx_dst_tier.isna().sum())
rec('dataset rows whose ctx_dst_competition is outside the approved scope', nd, 'must be 0')
rec('dataset rows whose ctx_src_competition is outside the approved scope', ns, 'must be 0')
rec('dataset rows with no destination tier', nt)

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'k05_checks.csv'), index=False, encoding='utf-8-sig')
P("\nwrote k05_checks.csv and the supporting tables")
