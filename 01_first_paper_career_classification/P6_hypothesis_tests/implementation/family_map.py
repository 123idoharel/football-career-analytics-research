# -*- coding: utf-8 -*-
"""The feature-family map, PLAN 17.4, transcribed verbatim.

Created BEFORE any SHAP value existed, so no feature can be classified after its
rank is known. 6 families over exactly 65 distinct candidate features. Identical
across both representations.

TAXONOMY VERSION 2 (2026-10-11, PLAN 26). Exactly TWO professional-statistics
families: TRADITIONAL_OUTPUT, the 22 direct output / volume / count-rate
measures, and ADVANCED_PERFORMANCE, the 17 derived / quality / expected /
adjusted / success-rate / outcome-over-expectation measures. The 11 members of
the former separate EFFICIENCY_RATE family are conceptually part of the advanced
professional group and are now inside ADVANCED_PERFORMANCE; EFFICIENCY_RATE no
longer exists as a professional family. No feature was added, dropped or
re-valued: the 65 candidates and their values are bit-for-bit unchanged, and
only the family label of those 11 features moved.

Version 1, in force until 2026-10-11, had 7 families with ADVANCED_PERFORMANCE
= 6 and EFFICIENCY_RATE = 11. That partition is retained in the frozen E18
snapshot and is needed only to read pre-amendment artefacts.
"""

FAMILY_ORDER = ['ADVANCED_PERFORMANCE', 'TRADITIONAL_OUTPUT',
                'DEVELOPMENT_TREND', 'CONTEXT_EXPOSURE', 'MARKET_VALUATION',
                'PHYSICAL_DEMOGRAPHIC']

TAXONOMY_VERSION = 2

# the version-1 professional partition, for reading pre-amendment artefacts
V1_ADVANCED_CORE_6 = ['PAdj Interceptions', 'PAdj Sliding tackles', 'Prevented goals per 90', 'xA per 90', 'xG against per 90', 'xG per 90']
V1_EFFICIENCY_RATE_11 = ['Accurate crosses, %', 'Accurate long passes, %', 'Accurate passes, %', 'Accurate progressive passes, %', 'Accurate short / medium passes, %', 'Aerial duels won, %', 'Defensive duels won, %', 'Save rate, %', 'Shots on target, %', 'Successful dribbles, %', 'clean_sheet_rate']

FAMILY_DEFINITION = {
    'ADVANCED_PERFORMANCE': (
        'derived, quality, expected, adjusted, possession-adjusted, '
        'success-rate or outcome-over-expectation measures',
        'PER, WS, BPM, VORP, FG%, FT%'),
    'TRADITIONAL_OUTPUT': ('direct output, volume or count-rate statistics',
                           'PTS, FG, TRB, AST, TOV'),
    'DEVELOPMENT_TREND': ('Form-A change features', 'no analogue (C)'),
    'CONTEXT_EXPOSURE': ('participation, tier and availability context',
                         'GS, MP'),
    'MARKET_VALUATION': ('market value and transfer history',
                         'no analogue (C)'),
    'PHYSICAL_DEMOGRAPHIC': ('age and height', 'physical characteristics')}

FAMILIES = {
    'ADVANCED_PERFORMANCE': [
        'Accurate crosses, %',
        'Accurate long passes, %',
        'Accurate passes, %',
        'Accurate progressive passes, %',
        'Accurate short / medium passes, %',
        'Aerial duels won, %',
        'Defensive duels won, %',
        'PAdj Interceptions',
        'PAdj Sliding tackles',
        'Prevented goals per 90',
        'Save rate, %',
        'Shots on target, %',
        'Successful dribbles, %',
        'clean_sheet_rate',
        'xA per 90',
        'xG against per 90',
        'xG per 90',
    ],
    'TRADITIONAL_OUTPUT': [
        'Aerial duels per 90',
        'Assists per 90',
        'Average long pass length, m',
        'Conceded goals per 90',
        'Crosses per 90',
        'Defensive duels per 90',
        'Dribbles per 90',
        'Exits per 90',
        'Fouls suffered per 90',
        'Goals per 90',
        'Long passes per 90',
        'Non-penalty goals per 90',
        'Offensive duels per 90',
        'Passes per 90',
        'Passes to penalty area per 90',
        'Progressive passes per 90',
        'Progressive runs per 90',
        'Shots blocked per 90',
        'Shots per 90',
        'Smart passes per 90',
        'Touches in box per 90',
        'Yellow cards per 90',
    ],
    'DEVELOPMENT_TREND': [
        'minutes_share_trend_horizon',
        'trend_aerial_won_pct',
        'trend_avg_long_pass_length',
        'trend_clean_sheet_rate',
        'trend_defensive_duels_won_pct',
        'trend_dribbles',
        'trend_exits',
        'trend_padj_interceptions',
        'trend_progressive_passes',
        'trend_save_rate',
        'trend_touches_in_box',
        'trend_xa',
        'trend_xg',
    ],
    'CONTEXT_EXPOSURE': [
        'inj_days_out_horizon',
        'minutes_per_appearance_horizon',
        'minutes_share_horizon',
        'tier1_minutes_share_horizon',
        'tier_direction_horizon',
        'weakest_season_minutes_share_horizon',
    ],
    'MARKET_VALUATION': [
        'mv_log_last_horizon',
        'mv_recent_change_horizon',
        'mv_vs_prior_peak_horizon',
        'prior_max_paid_transfer_fee_log_horizon',
        'prior_paid_transfers_horizon',
    ],
    'PHYSICAL_DEMOGRAPHIC': [
        'age_at_first_observed_rs',
        'height_cm',
    ],
}


DECLARED_N = {'ADVANCED_PERFORMANCE': 17,
              'TRADITIONAL_OUTPUT': 22,
              'DEVELOPMENT_TREND': 13, 'CONTEXT_EXPOSURE': 6,
              'MARKET_VALUATION': 5, 'PHYSICAL_DEMOGRAPHIC': 2}

DECLARED_ELIGIBLE = {
    'GK': {'candidates': 30, 'ADVANCED_PERFORMANCE': 7,
           'TRADITIONAL_OUTPUT': 5, 'DEVELOPMENT_TREND': 5,
           'CONTEXT_EXPOSURE': 6, 'MARKET_VALUATION': 5,
           'PHYSICAL_DEMOGRAPHIC': 2},
    'DEF': {'candidates': 40, 'ADVANCED_PERFORMANCE': 10,
           'TRADITIONAL_OUTPUT': 11, 'DEVELOPMENT_TREND': 6,
           'CONTEXT_EXPOSURE': 6, 'MARKET_VALUATION': 5,
           'PHYSICAL_DEMOGRAPHIC': 2},
    'MID': {'candidates': 41, 'ADVANCED_PERFORMANCE': 9,
           'TRADITIONAL_OUTPUT': 14, 'DEVELOPMENT_TREND': 5,
           'CONTEXT_EXPOSURE': 6, 'MARKET_VALUATION': 5,
           'PHYSICAL_DEMOGRAPHIC': 2},
    'FWD': {'candidates': 39, 'ADVANCED_PERFORMANCE': 8,
           'TRADITIONAL_OUTPUT': 13, 'DEVELOPMENT_TREND': 5,
           'CONTEXT_EXPOSURE': 6, 'MARKET_VALUATION': 5,
           'PHYSICAL_DEMOGRAPHIC': 2}}

FEATURE_FAMILY = {}
for _f, _names in FAMILIES.items():
    for _n in _names:
        assert _n not in FEATURE_FAMILY, 'duplicate map entry: %s' % _n
        FEATURE_FAMILY[_n] = _f

N_MAPPED = len(FEATURE_FAMILY)
