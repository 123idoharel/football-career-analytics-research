# -*- coding: utf-8 -*-
"""The input boundary, driven by the shared FIELD_ROLE_REGISTRY.

Two rules, from plan section 3.3:

  rule 1  what a candidate may READ while being constructed
  rule 2  what may enter the evaluation baseline or the downstream pool as a
          RAW column -- only 'predictive_input', which is exactly the registry's
          own may_be_model_input flag

The guard is derived from the registry plus two by-name lists (plan 5.2 identity
and plan 3.9 withheld), so it cannot drift from the shared specification. No role
set is hardcoded per cell.
"""
from __future__ import annotations

import functools
from typing import Dict, FrozenSet, Set

import pandas as pd

from . import paths

# ---------------------------------------------------------------------------
# Role classes, plan section 3.3
# ---------------------------------------------------------------------------
CLASS_1 = frozenset({'predictive_input'})
CLASS_2 = frozenset({
    'structured_source', 'context_reference_key', 'transfer_linkage',
    'destination_environment', 'source_environment',
})
CLASS_3 = frozenset({
    'supporting_context', 'supporting_availability',
    'structural_metadata', 'join_provenance_only',
})
CLASS_4 = frozenset({'target', 'target_availability', 'target_metadata'})
CLASS_5 = frozenset({'outcome_period', 'withheld', 'excluded'})

#: Roles a candidate may read, BEFORE the two by-name subtractions below.
#: Deliberately excludes structural_metadata and join_provenance_only from
#: class 3, and the whole of classes 4 and 5.
READABLE_ROLES = frozenset(
    CLASS_1
    | {'structured_source', 'transfer_linkage',
       'destination_environment', 'source_environment'}
    | {'supporting_context', 'supporting_availability'}
)

#: context_reference_key is class 2 but is club/competition identity, so this
#: branch does not read it. The classical branch does. Plan section 5.2.
NON_READABLE_ROLES = frozenset(
    {'context_reference_key', 'structural_metadata', 'join_provenance_only'}
    | CLASS_4 | CLASS_5
)

# ---------------------------------------------------------------------------
# By-name list 1: club and competition identity -- plan section 5.2, verbatim
# ---------------------------------------------------------------------------
IDENTITY_COLUMNS: FrozenSet[str] = frozenset(
    {'comp', 'club', 'comp_s', 'comp_d', 'comp_s_raw', 'comp_d_raw',
     'club_s', 'club_d', 'club_key_s', 'club_key_d',
     'club_family_s', 'club_family_d', 'mv_anchor_comp', 'obs_s1'}
    | {f'comp_s{k}' for k in range(1, 6)}
    | {f'club_s{k}' for k in range(1, 6)}
)

#: Named in plan 5.2 as readable because none of them NAMES a club or league.
#: Kept explicit so the distinction is testable rather than implied.
NOT_IDENTITY_BUT_CONTEXTUAL: FrozenSet[str] = frozenset({
    'tier', 'tier_s', 'tier_d', 'tier_best', 'tier_best_s', 'tier_s_raw',
    'tier_d_raw', 'level_s', 'level_d', 'club_level_s', 'club_level_d',
    'same_club_family', 'internal_club_move', 'internal_club_alias_move',
    'multi_club_season_s', 'n_comps', 'n_comps_s', 'league_scope_corrected',
})

# ---------------------------------------------------------------------------
# By-name list 2: the class-3 withheld set -- D15, plan section 3.9
# ---------------------------------------------------------------------------
WITHHELD_BY_NAME: FrozenSet[str] = frozenset({
    # destination_performance: post-cutoff on 13.6%-20.1% of rows
    'mv_source_season_end_eur', 'mv_source_season_end_date',
    # market_value: target construction and validation only
    'mv_anchor_eur', 'mv_anchor_date', 'mv_anchor_season_end',
    'mv_anchor_comp_in_scope', 'n_targets', 'mv_start_eur_anchor',
    # market_value: a competition identity filed in class 3
    'mv_anchor_comp',
})

#: Columns whose value is retrospective with respect to the prediction cutoff.
#: Approved as class-1 inputs with the limitation preserved; plan section 3.10.
#: NOT a restriction -- reading one is permitted and merely recorded.
RETROSPECTIVE_PREFIXES = ('club_tier',)


def is_retrospective(column: str) -> bool:
    return column.startswith(RETROSPECTIVE_PREFIXES)


@functools.lru_cache(maxsize=1)
def _registry() -> pd.DataFrame:
    return pd.read_csv(paths.FIELD_ROLE_REGISTRY, encoding='utf-8-sig')


@functools.lru_cache(maxsize=64)
def roles_for_cell(objective: str, position: str, setting: str) -> Dict[str, str]:
    reg = _registry()
    sub = reg[(reg.objective == objective)
              & (reg.position == position)
              & (reg.setting == setting)]
    if sub.empty:
        raise KeyError(f'no registry rows for {objective}/{position}/{setting}')
    return dict(zip(sub.column, sub.role))


class InputBoundary:
    """Rule 1 and rule 2 for one cell, answerable per column name."""

    def __init__(self, objective: str, position: str, setting: str):
        self.cell = f'{objective}/{position}/{setting}'
        self.roles = roles_for_cell(objective, position, setting)
        self._readable: Set[str] = {
            col for col, role in self.roles.items()
            if role in READABLE_ROLES
            and col not in IDENTITY_COLUMNS
            and col not in WITHHELD_BY_NAME
        }
        self._raw_eligible: Set[str] = {
            col for col, role in self.roles.items() if role in CLASS_1
        }

    # -- rule 1 -------------------------------------------------------------
    def may_read(self, column: str) -> bool:
        return column in self._readable

    def refusal_reason(self, column: str):
        """None if readable, else a short machine-stable reason code."""
        if column in self._readable:
            return None
        if column not in self.roles:
            return 'unknown_column'
        if column in IDENTITY_COLUMNS:
            return 'club_or_competition_identity'
        if column in WITHHELD_BY_NAME:
            return 'withheld_by_name_d15'
        role = self.roles[column]
        if role in CLASS_4:
            return f'target_side_information:{role}'
        if role in CLASS_5:
            return f'post_cutoff_or_excluded:{role}'
        if role == 'context_reference_key':
            return 'club_or_competition_identity'
        if role in ('structural_metadata', 'join_provenance_only'):
            return f'not_readable_class3:{role}'
        return f'not_readable:{role}'

    @property
    def readable(self) -> FrozenSet[str]:
        return frozenset(self._readable)

    # -- rule 2 -------------------------------------------------------------
    def may_enter_baseline_raw(self, column: str) -> bool:
        return column in self._raw_eligible

    @property
    def raw_eligible(self) -> FrozenSet[str]:
        return frozenset(self._raw_eligible)
