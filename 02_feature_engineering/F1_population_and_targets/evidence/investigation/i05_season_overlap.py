# -*- coding: utf-8 -*-
"""INVESTIGATION 5 (brief sections 5.1 and 7) - do two spells sharing a season LABEL overlap in time?

i04 found that 3,912 of 10,433 "within-season" arrivals join two spells whose competitions use
different season calendars, and that 63.8% of within-season arrivals carry a Transfermarkt record whose
date falls outside the source season's window. Both point at the same thing: a season LABEL is not a
season. "Argentina LPF 2021" runs Feb-Dec 2021; "NB I 2021" runs Jul 2021 - Jun 2022. Two spells
labelled 2021 can therefore be disjoint in real time, consecutive in either direction, or genuinely
overlapping - and only the third is a within-season transfer.

The same question applies to cross-season arrivals: a label gap of 1 can be a real gap of anything from
a few weeks to two years once the calendars differ.

This script measures the real-time relationship of every arrival's two spells from the published season
windows, which Stage 1 already attaches to each club-season.

Writes investigation/out/i05_*.csv
"""
import os, sys, json
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
CH = []
def rec(name, got, note=''):
    CH.append({'check': name, 'observed': got, 'note': note})
    P("  %-66s %10s  %s" % (name, F(got) if isinstance(got, (int, np.integer)) else got, note))

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
for c in ('season_start_s', 'season_end_s', 'season_start_d', 'season_end_d'):
    A[c] = pd.to_datetime(A[c], errors='coerce')
rec('arrivals with both season windows attached',
    int(A[['season_start_s', 'season_end_s', 'season_start_d', 'season_end_d']]
        .notna().all(axis=1).sum()), 'of %s' % F(len(A)))

# overlap in real time
A['ovl_days'] = (A[['season_end_s', 'season_end_d']].min(axis=1)
                 - A[['season_start_s', 'season_start_d']].max(axis=1)).dt.days
A['dst_starts_after_src_ends'] = A.season_start_d >= A.season_end_s
A['dst_ends_before_src_starts'] = A.season_end_d <= A.season_start_s
A['same_calendar'] = A.fmt_s == A.fmt_d

def table(sub, lab):
    P("\n  --- %s (%s arrivals) ---" % (lab, F(len(sub))))
    rec('    same season calendar on both sides', int(sub.same_calendar.sum()),
        '%.1f%%' % (100.0 * sub.same_calendar.mean()))
    rec('    destination season STARTS after the source season ENDS',
        int(sub.dst_starts_after_src_ends.sum()),
        '%.1f%% - a clean consecutive move' % (100.0 * sub.dst_starts_after_src_ends.mean()))
    rec('    destination season ENDS before the source season STARTS',
        int(sub.dst_ends_before_src_starts.sum()),
        '%.1f%% - the "arrival" runs BACKWARDS in time'
        % (100.0 * sub.dst_ends_before_src_starts.mean()))
    rec('    the two windows overlap', int((sub.ovl_days > 0).sum()),
        '%.1f%%' % (100.0 * (sub.ovl_days > 0).mean()))
    P("      overlap in days: median %s  p25 %s  p75 %s"
      % (sub.ovl_days.median(), sub.ovl_days.quantile(.25), sub.ovl_days.quantile(.75)))

W = A[(A.gap == 0) & A.in_scope_s.astype(bool) & A.in_scope_d.astype(bool)
      & (A.minutes_d >= 900)]
table(W, 'WITHIN-SEASON arrivals (label gap 0), in scope')
X = A[(A.gap == 1) & A.in_scope_s.astype(bool) & A.in_scope_d.astype(bool)
      & (A.minutes_d >= 900)]
table(X, 'CROSS-SEASON arrivals (label gap 1), in scope')

# the within-season cases split by what the windows actually say
P("\n=== the within-season population, re-read from the real season windows ===")
def cls(r):
    if not r.same_calendar and r.dst_ends_before_src_starts:
        return 'E_reversed_in_time'
    if not r.same_calendar and r.dst_starts_after_src_ends:
        return 'D_consecutive_not_simultaneous'
    if r.ovl_days is not None and r.ovl_days > 0 and r.same_calendar:
        return 'A_same_calendar_overlapping'
    if r.ovl_days is not None and r.ovl_days > 0:
        return 'B_cross_calendar_overlapping'
    return 'C_no_overlap_same_calendar'
W = W.copy(); W['window_class'] = [cls(r) for r in W.itertuples()]
for k, v in W.window_class.value_counts().sort_index().items():
    rec('  %s' % k, int(v), '%.1f%%' % (100.0 * v / len(W)))
rec('  of these, datable under the Stage 1 matcher', int(W.within_season_datable.sum()))
ct = pd.crosstab(W.window_class, W.within_season_datable)
P("\n  datability by window class:")
P(ct.to_string())
ct.to_csv(os.path.join(OUT, 'i05_within_window_class.csv'), encoding='utf-8-sig')

P("\n  representative observations:")
for c in sorted(W.window_class.unique()):
    r = W[W.window_class == c].iloc[0]
    P("    %s" % c)
    P("      %s  %s [%s %s..%s] -> %s [%s %s..%s]"
      % (r.pid, r.club_s, r.comp_s, str(r.season_start_s)[:10], str(r.season_end_s)[:10],
         r.club_d, r.comp_d, str(r.season_start_d)[:10], str(r.season_end_d)[:10]))

# the same question for the cross-season population
P("\n=== cross-season arrivals whose label gap of 1 is not a real gap of one season ===")
X = X.copy()
X['real_gap_days'] = (X.season_start_d - X.season_end_s).dt.days
rec('cross-season arrivals whose destination season starts BEFORE the source season ends',
    int((X.real_gap_days < 0).sum()), '%.1f%%' % (100.0 * (X.real_gap_days < 0).mean()))
rec('  of those, with different calendars', int((X.real_gap_days < 0 & ~X.same_calendar).sum()))
rec('cross-season arrivals with a real gap above 400 days',
    int((X.real_gap_days > 400).sum()), '%.1f%%' % (100.0 * (X.real_gap_days > 400).mean()))
P("    real gap in days: p5 %s  median %s  p95 %s"
  % (X.real_gap_days.quantile(.05), X.real_gap_days.median(), X.real_gap_days.quantile(.95)))
X[['pid', 'season_s', 'club_s', 'comp_s', 'season_d', 'club_d', 'comp_d', 'fmt_s', 'fmt_d',
   'real_gap_days', 'transfer_evidence', 'in_primary_dataset']].to_csv(
    os.path.join(OUT, 'i05_cross_season_real_gap.csv'), index=False, encoding='utf-8-sig')
W[['pid', 'season_s', 'club_s', 'comp_s', 'season_d', 'club_d', 'comp_d', 'fmt_s', 'fmt_d',
   'ovl_days', 'window_class', 'within_season_datable', 'transfer_evidence', 'is_return',
   'src_season_eligible', 'in_primary_dataset']].to_csv(
    os.path.join(OUT, 'i05_within_season_windows.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'i05_checks.csv'), index=False, encoding='utf-8-sig')
