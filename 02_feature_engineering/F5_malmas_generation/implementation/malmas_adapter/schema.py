# -*- coding: utf-8 -*-
"""The prompt payload: description, enrich_description and task_description.

Plan sections 7.1-7.6. Three things this module guarantees:

  * statistics are computed on DEVELOPMENT ROWS ONLY -- the test split never
    reaches the payload, directly or through a summary statistic
  * only columns the input boundary permits as raw candidate inputs appear
  * the professional meaning of each metric is REUSED from the shared
    METRIC_UNIVERSE_INVENTORY, never authored here (plan 7.3, D12)

Concept grouping: a slotted family <concept>_s1..s5 is described ONCE, with the
slot axis declared once in _schema and only the per-slot availability repeated.
"""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from . import paths

SLOT_RE = re.compile(r'^(.*)_s([1-5])$')
METRIC_DICTIONARY = paths.BRANCH_DIR / 'inspection' / 'out' / 'x09_metric_dictionary.json'

#: plan 7.6 -- rs_s<k> is the season identifier that places slot k on the
#: calendar, so it is declared temporal. This enables the Temporal agent in the
#: 16 multi cells, where temporal structure genuinely exists.
TEMPORAL_CONCEPTS = frozenset({'rs'})

#: non-metric inputs, described from the shared layer's own vocabulary
STRUCTURAL_DESCRIPTIONS: Dict[str, str] = {
    'age': 'the player age in completed years at the prediction cutoff',
    'height': 'the player height in centimetres',
    'foot': 'the declared preferred foot',
    'minutes': 'league minutes played in the season',
    'matches': 'league appearances in the season',
    'pos_primary': 'the primary playing position recorded for the season',
    'tier': 'the league tier of the competition, 1 (strongest) to 8 (weakest)',
    'tier_d': 'the league tier of the division the player moved INTO, 1 to 8. '
              'Known on the day of the move.',
    'tier_s': 'the league tier of the division the player moved out of',
    'club_tier': "the club's competitive level within its own competition-season, "
                 '1 (strongest quartile) to 4 (weakest). An ordinal position '
                 'inside a league, not an identity.',
    'club_tier_d': "the competitive level, 1 to 4, of the destination club "
                   'within the division moved into.',
    'inj_count': 'the number of injury spells overlapping the season',
    'inj_days_out': 'total days unavailable through injury in the season',
    'inj_max_days': 'the longest single injury spell in the season, in days',
    'mv_start_eur': 'the market valuation in euro at the start of the season',
    'mv_end_eur': 'the market valuation in euro at the end of the season',
    'mv_season_start_eur': 'the market valuation in euro at the season start',
    'mv_season_end_eur': 'the market valuation in euro at the season end',
    'mv_pre_transfer_eur': 'the last market valuation in euro dated at or '
                           'before the transfer cutoff',
    'passport_country': 'the registered passport nationality',
    'pos_list': 'the list of positions recorded for the season',
    'rs': 'the research season that fills this slot, as a calendar year',
    'is_return': 'whether the move returns the player to a club previously left',
    'same_club_family': 'whether source and destination belong to one club family',
    'internal_club_move': 'whether the move is internal to one club',
    'n_comps': 'the number of distinct competitions played in the season',
    'span_years': 'calendar years between the oldest and most recent observed season',
    'slot_present': 'whether the player has a prior season in this slot at all',
    # transfer history as at the prediction cutoff -- every value is clipped to
    # the cutoff by construction in the shared layer (plan section 3.6)
    'tm_prior_move_count':
        'the number of completed club moves in the player career up to the '
        'prediction cutoff, of any kind',
    'tm_prior_paid_transfer_count':
        'how many of those prior moves involved a transfer fee rather than a '
        'free transfer, loan or youth promotion',
    'tm_prior_max_fee_eur':
        'the largest fee in euro ever paid for the player in a prior move, a '
        'market-revealed ceiling on how the player has been valued',
    'tm_prior_max_fee_date':
        'the date of that largest prior fee; its distance from the cutoff says '
        'whether the career peak valuation is recent or historical',
    'tm_prior_last_paid_fee_eur':
        'the fee in euro of the most recent prior move that carried one',
    'tm_prior_last_paid_date':
        'the date of that most recent fee-carrying move',
}


@lru_cache(maxsize=1)
def metric_dictionary() -> Dict[str, dict]:
    if METRIC_DICTIONARY.is_file():
        with open(METRIC_DICTIONARY, encoding='utf-8') as fh:
            return json.load(fh)
    return {}


def describe(concept: str) -> Dict[str, object]:
    """The professional description of one concept. Reused, not authored."""
    md = metric_dictionary()
    if concept in md:
        entry = md[concept]
        out = {'kind': 'raw_metric',
               'meaning': entry.get('meaning') or '',
               'category': entry.get('category') or ''}
        if entry.get('denominator'):
            out['denominator'] = entry['denominator']
        if entry.get('is_denominator_for'):
            out['is_denominator_for'] = entry['is_denominator_for']
        if entry.get('integrity_note'):
            out['integrity_note'] = entry['integrity_note']
        return out
    base = concept
    for suffix in ('_d', '_s'):
        if base not in STRUCTURAL_DESCRIPTIONS and base.endswith(suffix):
            base = base[: -len(suffix)]
    meaning = STRUCTURAL_DESCRIPTIONS.get(concept) or \
        STRUCTURAL_DESCRIPTIONS.get(base) or ''
    if concept.startswith('avail_'):
        meaning = ('availability flag: True exactly when the corresponding '
                   'measurement is present for that season')
    return {'kind': 'structural' if meaning else 'raw_input', 'meaning': meaning,
            'category': 'context'}


def column_statistics(s: pd.Series) -> Dict[str, object]:
    v = pd.to_numeric(s, errors='coerce')
    nn = v.dropna()
    out: Dict[str, object] = {'missing_ratio': round(float(v.isna().mean()), 6)}
    if s.dtype == object or str(s.dtype) in ('category', 'string'):
        vals = s.dropna().astype(str)
        out['type'] = 'categorical'
        out['n_distinct'] = int(vals.nunique())
        top = vals.value_counts(normalize=True).head(6)
        out['most_frequent'] = {k: round(float(x), 4) for k, x in top.items()}
        return out
    out['type'] = 'numerical'
    if len(nn) > 1:
        m, sd = float(nn.mean()), float(nn.std())
        out.update(min=round(float(nn.min()), 6), max=round(float(nn.max()), 6),
                   mean=round(m, 6), std=round(sd, 6),
                   p50=round(float(nn.median()), 6))
    return out


#: Proposal A, approved 2026-12-21. Every concept entry carries
#: `exact_columns`; this tells the agent those strings are authoritative.
COLUMN_NAME_RULE = {
    'rule': 'Every concept below carries "exact_columns": the LITERAL column '
            'names. Index the frame with those strings copied character for '
            'character, including spaces, commas, percent signs and capital '
            'letters. Never normalise, sanitise or guess a name.',
    'correct': 'df["Exits per 90_s1"], df["Save rate, %_s1"]',
    'wrong': 'df["Exits_per90_s1"], df["Save_rate_pct_s1"], '
             'df["exits_per_90_s1"] -- these columns DO NOT EXIST and a '
             'defensive fallback that returns NaN for them produces a feature '
             'that is null for every row and is rejected.',
    'if_unsure': 'A name that no concept lists under exact_columns is '
                 'not available. Build the feature from the names that are.',
}

SCHEMA_HEADER_MULTI = {
    'unit_of_observation':
        'one row is one player-season observation with up to five PRIOR seasons '
        'attached as slots.',
    'history': {
        'slots': 's1 .. s5. s1 is the season immediately BEFORE the cutoff; '
                 's5 is the oldest.',
        'column_pattern': '<concept>_s<k>',
        'three_valued_availability': [
            '1. slot_present_s<k> is null -> the player has NO k-th prior season at all.',
            '2. slot_present_s<k> exists but avail_<m>_s<k> is False -> the season '
            'EXISTS but metric m is not measurable in it. A different thing from (1).',
            '3. avail_<m>_s<k> is True <-> <m>_s<k> is non-null. This equivalence is exact.',
        ],
        'reduce_over':
            'a reduction over observed seasons for metric m must range over '
            '{k : avail_<m>_s<k> is True}, NOT over {k : slot_present_s<k> exists}.',
        'calendar':
            'rs_s<k> identifies WHICH research season fills slot k. g1..g4 are the '
            'gap in years between consecutive slots; span_years is first-to-last.',
        'depth_vs_reach':
            'a feature MAY read all slots while REQUIRING only one observed season. '
            'Prefer reductions over observed slots. State min_slots_required for each feature.',
    },
    'missing_values':
        'never impute. A structural absence and a failed measurement are both '
        'left as null; the model routes nulls natively.',
}

SCHEMA_HEADER_SINGLE = {
    'unit_of_observation': 'one row is one player-season observation, with no '
                           'historical slot axis.',
    'missing_values': SCHEMA_HEADER_MULTI['missing_values'],
}


def build_description(cell, dev: pd.DataFrame, columns: Sequence[str],
                      population_by_depth: Optional[dict] = None) -> dict:
    """The concept-grouped schema sent to the generation agents.

    `dev` must be development rows only. Asserted by the caller and re-asserted
    here through the column set, which can contain no split column.
    """
    if 'split' in columns:
        raise AssertionError('the split column must never enter the payload')
    concepts: Dict[str, dict] = {}
    for col in columns:
        m = SLOT_RE.match(col)
        base, k = (m.group(1), int(m.group(2))) if m else (col, None)
        entry = concepts.get(base)
        if entry is None:
            entry = dict(describe(base))
            entry['columns'] = f'{base}_s<k>' if k else base
            entry['season_slots'] = [] if k else 'static'
            if base in TEMPORAL_CONCEPTS:
                entry['type'] = 'temporal'
            concepts[base] = entry
        # The EXACT, literal column name, as it must be written in code.
        # Approved 2026-12-21 (proposal A). The payload used to carry only the
        # pattern `<base>_s<k>`, leaving the agent to reconstruct the name --
        # and agents sanitise: they wrote `Exits_per90_s1` for the real
        # `Exits per 90_s1` and `Save_rate_pct_s1` for `Save rate, %_s1`. The
        # reference then returned NaN through their own missing-column guard,
        # which is where 14 of 14 all-null features in P2 came from.
        entry.setdefault('exact_columns', []).append(col)
        if k is None:
            entry['statistics'] = column_statistics(dev[col])
        else:
            entry['season_slots'].append(k)
            entry.setdefault('non_null_share_by_slot', {})[f's{k}'] = round(
                float(dev[col].notna().mean()), 4)
            if k == 1:
                entry['stats_most_recent_season'] = column_statistics(dev[col])
    for entry in concepts.values():
        if isinstance(entry.get('season_slots'), list):
            entry['season_slots'] = sorted(entry['season_slots'])
        if isinstance(entry.get('exact_columns'), list):
            entry['exact_columns'] = sorted(set(entry['exact_columns']))
    header = dict(SCHEMA_HEADER_MULTI if cell.setting == 'multi'
                  else SCHEMA_HEADER_SINGLE)
    header['column_names'] = COLUMN_NAME_RULE
    if population_by_depth:
        header.setdefault('history', {})
        if isinstance(header.get('history'), dict):
            header['history']['population_by_depth'] = population_by_depth
    return {'_schema': header, **concepts}


def build_task_description(cell, n_dev: int, n_targets: int) -> str:
    """The professional framing. States the objective, never the target values."""
    objective_text = {
        'classification_A':
            'classify the eventual career level a player reaches (Regular, Elite '
            'or Superstar) from information available at the prediction cutoff.',
        'classification_B':
            'classify the eventual career level a player reaches (Regular, Elite '
            'or Superstar) from information available at the prediction cutoff, '
            'on the broader qualification window.',
        'market_value':
            'predict the log ratio of a player market valuation at one, two and '
            'three seasons ahead to the valuation at the prediction cutoff.',
        'destination_performance':
            'predict the professional performance a player will produce AT THE '
            'CLUB THEY ARE JOINING, in the season after the transfer.',
    }[cell.objective]
    lines = [
        f'Objective: {objective_text}',
        f'Population: {cell.position} players, '
        f'{"one season of information" if cell.setting == "single" else "up to five prior seasons"}.',
        f'Development observations available for evaluation: {n_dev}.',
        f'Prediction targets evaluated independently: {n_targets}.',
        '',
        'Construct features that a professional football analyst would recognise '
        'as meaningful: relative standing against the competitive level, '
        'progression and trajectory across observed seasons, workload and '
        'availability, efficiency ratios with a named denominator, and the '
        'relationship between the environment a player leaves and the one they '
        'enter where that information is given.',
        '',
        'Constraints that are part of the task, not preferences:',
        '- Club and competition NAMES and IDENTIFIERS are not available and must '
        'not be used, directly or as grouping keys. Competitive context is '
        'expressed through tier (1-8) and club_tier (1-4).',
        '- Never impute a missing value. Return null where a feature is undefined.',
        '- Never return an infinity. Guard every denominator.',
        '- Use only pandas, numpy and math.',
    ]
    return chr(10).join(lines)


def _significant(x, digits: int = 4):
    """Round a float to `digits` significant figures, leaving the rest alone.

    `mean: 0.761238` carries six digits of a descriptive aid an LLM reads as
    prose. Four is past the point where another digit changes any judgement
    the model can make, and across 85 entries x ~11 statistics the spelling
    is real input volume. Non-floats, NaN and the infinities pass through.
    """
    if not isinstance(x, float) or x != x or x in (float('inf'), float('-inf')):
        return x
    if x == 0:
        return 0.0
    p = digits - 1 - int(math.floor(math.log10(abs(x))))
    r = round(x, max(p, 0))
    return int(r) if r == int(r) and abs(r) < 1e15 else r


def compact_description(src: dict, digits: int = 4) -> dict:
    """Shrink the payload without losing anything the model needs.

    Upstream serialises with `json.dumps(des, indent=2)` (pipeline.py:203)
    and upstream is read-only, so compact separators are not available to us
    and the saving has to come from the STRUCTURE we hand over. Three
    lossless moves, measured on the real 85-entry payload:

      * drop `columns` where it merely repeats the entry's own key -- the key
        IS the column name. Entries listing SEVERAL columns keep it;
      * merge `statistics` and `distribution` up into the entry, removing two
        levels of indentation and two key lines per entry. Every value keeps
        its own self-describing name (`p05`, `skewness`, `missing_ratio`);
      * round floats to four significant figures.

    Measured: 49,675 -> 38,634 characters, 21,229 -> 16,510 tokens, **-22%**,
    with every meaning, category, denominator, availability flag, missing
    ratio, type and distribution statistic still present.

    (The -37% quoted in OPTIMISATION_PROPOSAL section 1.4 assumed compact
    separators. Under upstream's fixed `indent=2` the achievable figure is
    -22%. The proposal's number was wrong and this is the measured one.)
    """
    out = {}
    for key, val in src.items():
        if not isinstance(val, dict):
            out[key] = val
            continue
        entry = {k: v for k, v in val.items()
                 if k not in ('statistics', 'distribution')
                 and not (k == 'columns' and v == key)}
        merged = {**(val.get('statistics') or {}),
                  **(val.get('distribution') or {})}
        entry.update({k: _significant(v, digits) for k, v in merged.items()})
        out[key] = entry
    return out


def build_enrich_description(description: dict, dev: pd.DataFrame,
                             columns: Sequence[str]) -> dict:
    """The localpattern agent's richer view: distribution shape on dev rows."""
    out = json.loads(json.dumps(description))
    for col in columns:
        m = SLOT_RE.match(col)
        base, k = (m.group(1), int(m.group(2))) if m else (col, None)
        if base not in out or (k is not None and k != 1):
            continue
        v = pd.to_numeric(dev[col], errors='coerce').dropna()
        if len(v) < 20:
            continue
        q = v.quantile([0.05, 0.25, 0.75, 0.95])
        out[base]['distribution'] = {
            'p05': round(float(q.loc[0.05]), 6), 'p25': round(float(q.loc[0.25]), 6),
            'p75': round(float(q.loc[0.75]), 6), 'p95': round(float(q.loc[0.95]), 6),
            'skewness': round(float(v.skew()), 4) if len(v) > 2 else None,
        }
    return out
