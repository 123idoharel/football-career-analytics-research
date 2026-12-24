# -*- coding: utf-8 -*-
"""
test_pre_agg_mutability.py
==========================

The normalization-interface test. Proves that a PRE file is a genuine transformation
substrate: that every football-statistical value a researcher may edit is actually consumed
by the fixed aggregation, and that nothing structural moves.

Six throwaway cases on ONE multi-season PRE file, each editing exactly one column:

    1. a PER90 metric                      -> its level feature and its trend
    2. a percentage metric                 -> its level feature
    3. a PARTNER-ONLY statistic            -> only the percentage it is the denominator of
                                              (it is not itself a final feature)
    4. a DUAL-ROLE statistic               -> its own feature, the percentage it denominates
                                              and the average it weights
    5. clean_sheet_rate                    -> its level feature and its trend
    6. a market-value observation          -> the three market-value features

Case 3 is the decisive one: if the converter kept a hidden immutable copy of a football
statistic, perturbing the partner would change nothing.

Every case also asserts that rows, columns, cohort, position, target and the non-normalized
common features are untouched.

The canonical PRE files are never modified.

Usage:
    python test_pre_agg_mutability.py <IDENTITY_POOL_DIR> <WORK_DIR> [PRE_DIR] [CONVERTER]
"""

import os
import sys
import io
import shutil
import subprocess

import numpy as np
import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
WS = os.path.join(BASE, 'research', 'academic_research')

IDENT = sys.argv[1]
WORK = sys.argv[2]
PRE_DIR = sys.argv[3] if len(sys.argv) > 3 else os.path.join(WS, 'data', 'pre_agg')
CONVERTER = sys.argv[4] if len(sys.argv) > 4 else os.path.join(WS, 'scripts',
                                                               'build_pool_from_pre_agg.py')

PRE_NAME = 'RS1_5_GK_PRE.csv'
POOL_NAME = 'GK_RS1_5_RAW.csv'

#  (tag, column edited, factor, scope, expected-to-change features, why)
#
#  scope 'all'  -> every row of the sampled players
#  scope 'odd'  -> only rows with an odd research_season_index
#
#  WHY SCOPE MATTERS. A percentage aggregates as sum(pct*den)/sum(den) -- a den-weighted mean --
#  and an event-weighted average as sum(v*w)/sum(w). Multiplying EVERY denominator or weight by
#  the same constant cancels exactly, so a uniform edit to a partner statistic provably cannot
#  move the result. Partner cases therefore use a row-varying edit, which changes the relative
#  weights and must move the result if (and only if) the converter really reads the partner.
CASES = [
    ('per90', 'Exits per 90', 1.30, 'all',
     ['Exits per 90', 'trend_exits'],
     'a PER90 metric: its level feature and its Form-A trend'),
    ('pct', 'Accurate long passes, %', 0.90, 'all',
     ['Accurate long passes, %'],
     'a percentage metric: its level feature'),
    ('partner_only', 'Short / medium passes per 90', 1.40, 'odd',
     ['Accurate short / medium passes, %'],
     'a PARTNER-ONLY statistic, not itself a POOL feature: only the percentage it denominates. '
     'Row-varying edit, because a uniform one cancels in the weighted mean'),
    ('dual_role', 'Long passes per 90', 1.20, 'odd',
     ['Long passes per 90', 'Accurate long passes, %', 'Average long pass length, m'],
     'a statistic that is simultaneously a feature, a percentage denominator and an AVG weight. '
     'Its TREND does not move: every GK Research Season has exactly one PRE row, so the '
     'per-Research-Season weighted average equals that row value whatever its weight'),
    ('avg_metric', 'Average long pass length, m', 1.15, 'all',
     ['Average long pass length, m', 'trend_avg_long_pass_length'],
     'the event-weighted average itself: its level feature and its Form-A trend'),
    ('clean_sheet_rate', 'clean_sheet_rate', 0.80, 'all',
     ['clean_sheet_rate', 'trend_clean_sheet_rate'],
     'the GK rate: its level feature and its trend'),
    ('market_value', 'mv_end_eur', 2.00, 'all',
     ['mv_log_last_horizon', 'mv_recent_change_horizon', 'mv_vs_prior_peak_horizon'],
     'a market-value observation: the three market-value features'),
]

#  features that must never move, whatever is perturbed
STRUCTURAL = ['age_at_first_observed_rs', 'height_cm', 'minutes_share_horizon',
              'minutes_per_appearance_horizon', 'weakest_season_minutes_share_horizon',
              'prior_paid_transfers_horizon', 'prior_max_paid_transfer_fee_log_horizon',
              'inj_days_out_horizon', 'tier1_minutes_share_horizon', 'tier_direction_horizon',
              'minutes_share_trend_horizon', 'pos_dominant_share', 'pos_label_mismatch',
              'mv_observed_horizon']

ok, fail = [], []


def chk(c, g, b):
    (ok if c else fail).append(g if c else b)


def main():
    if os.path.isdir(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK)
    print('=' * 104)
    print('PRE NORMALIZATION-INTERFACE TEST   (throwaway copies; canonical PRE untouched)')
    print('=' * 104)
    print('  PRE file under test : %s' % PRE_NAME)
    print('  POOL it produces    : %s' % POOL_NAME)
    print('  converter           : %s' % CONVERTER)
    print('  PRE source          : %s' % PRE_DIR)

    base = pd.read_csv(os.path.join(IDENT, POOL_NAME), encoding='utf-8-sig')
    sample = sorted(base['wyscout_id'].astype(int).tolist())[:40]
    allfeat = [c for c in base.columns
               if c not in (['wyscout_id', 'player', 'pos_horizon', 'final_class'] +
                            ['rs%d_calendar_year' % k for k in range(1, 6)])]

    for tag, col, factor, scope, expect, why in CASES:
        pre_t = os.path.join(WORK, 'pre_' + tag)
        pool_t = os.path.join(WORK, 'pool_' + tag)
        os.makedirs(pre_t)
        os.makedirs(pool_t)
        d = pd.read_csv(os.path.join(PRE_DIR, PRE_NAME), encoding='utf-8-sig',
                        float_precision='round_trip')
        chk(col in d.columns, '(N0/%s) the edited column `%s` exists in PRE' % (tag, col),
            '(N0/%s) the edited column `%s` is ABSENT from PRE' % (tag, col))
        if col not in d.columns:
            continue
        ncols_before, nrows_before = d.shape[1], len(d)
        m = d['wyscout_id'].isin(sample)
        if scope == 'odd':
            m = m & (d['research_season_index'] % 2 == 1)
        nedit = int(d.loc[m, col].notna().sum())
        d.loc[m, col] = d.loc[m, col] * factor
        d.to_csv(os.path.join(pre_t, PRE_NAME), index=False, encoding='utf-8-sig',
                 lineterminator='\n')
        # the researcher must return the identical schema
        back = pd.read_csv(os.path.join(pre_t, PRE_NAME), encoding='utf-8-sig')
        chk(back.shape[1] == ncols_before and len(back) == nrows_before,
            '(N1/%s) normalized PRE keeps %d rows x %d columns' % (tag, nrows_before, ncols_before),
            '(N1/%s) normalized PRE changed shape' % tag)

        r = subprocess.run([sys.executable, CONVERTER, PRE_NAME, pool_t, pre_t],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode != 0:
            print(r.stdout[-1500:])
            print(r.stderr[-1500:])
            raise SystemExit('FATAL: converter failed on the perturbed PRE (%s)' % tag)

        b = pd.read_csv(os.path.join(pool_t, POOL_NAME), encoding='utf-8-sig')
        chk(len(b) == len(base), '(N2/%s) POOL row count unchanged' % tag,
            '(N2/%s) POOL ROW COUNT CHANGED' % tag)
        chk(b['wyscout_id'].tolist() == base['wyscout_id'].tolist(),
            '(N3/%s) cohort and row order unchanged' % tag, '(N3/%s) COHORT CHANGED' % tag)
        chk(list(b.columns) == list(base.columns), '(N4/%s) POOL schema unchanged' % tag,
            '(N4/%s) POOL SCHEMA CHANGED' % tag)
        chk(b['pos_horizon'].tolist() == base['pos_horizon'].tolist(),
            '(N5/%s) position unchanged' % tag, '(N5/%s) POSITION CHANGED' % tag)
        chk(b['final_class'].tolist() == base['final_class'].tolist(),
            '(N6/%s) target unchanged' % tag, '(N6/%s) TARGET CHANGED' % tag)

        sel = base['wyscout_id'].isin(sample)
        moved = []
        for c in allfeat:
            if not pd.api.types.is_numeric_dtype(base[c]):
                continue
            diff = ~((base[c].isna() & b[c].isna()) | ((base[c] - b[c]).abs() <= 1e-12))
            n = int(diff.sum())
            if n:
                moved.append(c)
                chk(int((diff & ~sel).sum()) == 0,
                    '(N7/%s) %s moved only for perturbed players' % (tag, c),
                    '(N7/%s) %s moved for %d players outside the perturbed sample'
                    % (tag, c, int((diff & ~sel).sum())))
        for c in expect:
            chk(c in moved, '(N8/%s) `%s` responded to the edit' % (tag, c),
                '(N8/%s) `%s` DID NOT respond -- the converter is not using the '
                'normalized value' % (tag, c))
        unexpected = [c for c in moved if c not in expect]
        chk(not unexpected, '(N9/%s) nothing moved beyond the expected %d features'
            % (tag, len(expect)),
            '(N9/%s) unexpected features moved: %s' % (tag, unexpected))
        for c in STRUCTURAL:
            if c in base.columns and c not in expect:
                diff = ~((base[c].isna() & b[c].isna()) | ((base[c] - b[c]).abs() <= 1e-12))
                chk(int(diff.sum()) == 0,
                    '(N10/%s) non-normalized common feature %s unchanged' % (tag, c),
                    '(N10/%s) %s CHANGED on %d rows' % (tag, c, int(diff.sum())))
        print('')
        print('  case %-17s %-36s x%.2f  scope=%-4s (%d values edited)'
              % (tag, col, factor, scope, nedit))
        print('    why      : %s' % why)
        print('    expected : %s' % ', '.join(expect))
        print('    moved    : %s' % (', '.join(moved) if moved else 'NOTHING'))

    print('')
    print('=' * 104)
    print('NORMALIZATION-INTERFACE TEST')
    print('=' * 104)
    print('PASSED : %d checks' % len(ok))
    print('FAILED : %d checks' % len(fail))
    if fail:
        for f in fail[:40]:
            print('  FAIL  %s' % f)
        sys.exit(1)
    print('')
    print('  *** ALL %d CHECKS PASS ***' % len(ok))
    print('  Every edited football statistic propagated into exactly the features that depend')
    print('  on it -- including a partner-only statistic and a statistic that simultaneously')
    print('  serves as a feature, a percentage denominator and an event weight. The converter')
    print('  therefore holds no immutable copy of any football value.')
    print('  Rows, columns, cohort, position, target and non-normalized common features were')
    print('  unchanged in every case. Canonical PRE was NOT modified.')


if __name__ == '__main__':
    main()
