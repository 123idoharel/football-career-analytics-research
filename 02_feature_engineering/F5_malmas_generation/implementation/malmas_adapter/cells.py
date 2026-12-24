# -*- coding: utf-8 -*-
"""The 32 cells of the shared layer, loaded read-only.

One Cell object per planned MALMAS run. The datasets are never modified,
duplicated or re-enriched: this module opens the authoritative parquet, reads
the split column that is already in it, and takes its column roles from the
shared specification. It never selects inputs with df.columns.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from . import paths
from .roles import InputBoundary

OBJECTIVES = ('classification_A', 'classification_B',
              'market_value', 'destination_performance')
POSITIONS = ('GK', 'DEF', 'MID', 'FWD')
SETTINGS = ('single', 'multi')

#: plan section 9.3 -- market-value cells above this run on a player-grouped
#: sample of approximately this size; every other cell runs complete.
#: Default target rows for the internal evaluation sample. The run passes its
#: own value (RunConfig.evaluation_sample_rows, approved 2026-12-21 at 10,000);
#: this constant is only the fallback for callers that do not.
SAMPLE_TARGET_ROWS = 10_000
N_FOLDS = 5
FOLD_SEED = 42
SAMPLE_SEED = 20261219

GROUP_COLUMN = 'pid'
SPLIT_COLUMN = 'split'


def cell_keys() -> List[str]:
    spec = paths.load_specification()
    return list(spec['cells'].keys())


@dataclass
class Cell:
    """One cell = one dataset = one planned MALMAS run."""

    key: str
    objective: str
    position: str
    setting: str
    spec: dict
    boundary: InputBoundary = field(repr=False)

    # ---------------------------------------------------------------- build
    @classmethod
    def load_spec(cls, key: str) -> 'Cell':
        spec = paths.load_specification()
        if key not in spec['cells']:
            raise KeyError(f'unknown cell {key!r}')
        objective, position, setting = key.split('/')
        return cls(key=key, objective=objective, position=position,
                   setting=setting, spec=spec['cells'][key],
                   boundary=InputBoundary(objective, position, setting))

    # ----------------------------------------------------------- properties
    @property
    def task(self) -> str:
        """Upstream's task string: drives which gain evaluator is bound."""
        return 'classification' if self.objective.startswith('classification') \
            else 'regression'

    @property
    def targets(self) -> List[str]:
        return list(self.spec['targets'])

    @property
    def predictive_inputs(self) -> List[str]:
        return list(self.spec['predictive_inputs'])

    def inputs_at_depth(self, depth: Optional[int]) -> List[str]:
        if self.setting == 'single' or depth is None:
            return self.predictive_inputs
        by_depth = self.spec['predictive_inputs_by_depth']
        return list(by_depth[str(depth)])

    @property
    def parquet_path(self):
        return paths.cell_parquet(self.spec['path'])

    def digest(self) -> str:
        h = hashlib.sha256()
        with open(self.parquet_path, 'rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''):
                h.update(chunk)
        return h.hexdigest()

    # ----------------------------------------------------------------- data
    def read(self, columns: Optional[Sequence[str]] = None) -> pd.DataFrame:
        """Read the authoritative parquet. Read-only; never written back."""
        return pd.read_parquet(self.parquet_path,
                               columns=list(columns) if columns else None)

    def development(self, columns: Optional[Sequence[str]] = None) -> pd.DataFrame:
        """The complete development population.

        The split column already in the dataset is authoritative and is never
        re-derived. Test rows are dropped here and nowhere else, so a single
        code path controls the separation.
        """
        need = None
        if columns is not None:
            need = list(dict.fromkeys(list(columns) + [SPLIT_COLUMN]))
        df = self.read(need)
        out = df[df[SPLIT_COLUMN] == 'development'].reset_index(drop=True)
        return out.drop(columns=[SPLIT_COLUMN]) if columns is not None and \
            SPLIT_COLUMN not in columns else out

    def test_schema_frame(self, columns: Sequence[str]) -> pd.DataFrame:
        """A ZERO-ROW frame carrying the exact cell schema and dtypes.

        This is what is handed to upstream as df_test. It contains no test
        observation at all -- plan section 12.2. The dtypes are taken from the
        parquet metadata, not from reading rows.
        """
        head = self.read(list(columns)).head(0)
        return head.reset_index(drop=True)

    # ---------------------------------------------------------------- folds
    def _stratum(self, df: pd.DataFrame) -> pd.Series:
        """The stratification variable, plan section 8.5.

        classification -- the class.
        everything else -- the joint target-availability pattern, so a thin
        horizon is carried into every fold in proportion.
        """
        if self.objective.startswith('classification'):
            return df[self.targets[0]].astype(str)
        pattern = pd.Series('', index=df.index)
        for t in self.targets:
            pattern = pattern + df[t].notna().map({True: '1', False: '0'})
        return pattern

    def fold_assignment(self, df: pd.DataFrame) -> np.ndarray:
        """Fold id per row, computed ONCE per cell on the full development set.

        Never recomputed per target: section 8.5 requires fold membership to be
        stable across targets and rounds. Per-target row sets are obtained by
        RESTRICTING this assignment, never by re-splitting.
        """
        strata = self._stratum(df)
        groups = df[GROUP_COLUMN].to_numpy()
        folds = np.full(len(df), -1, dtype=np.int8)
        splitter = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True,
                                        random_state=FOLD_SEED)
        for i, (_, val_idx) in enumerate(splitter.split(df, strata, groups)):
            folds[val_idx] = i
        if (folds < 0).any():
            raise AssertionError('fold assignment left rows unassigned')
        return folds

    # -------------------------------------------------------------- sampling
    @property
    def is_sampled(self) -> bool:
        return self.is_sampled_at(SAMPLE_TARGET_ROWS)

    def is_sampled_at(self, target: int) -> bool:
        """Is this cell large enough to be sampled at `target` rows?

        NOTE the objective/setting restriction: only `market_value/*/multi`
        cells are sampled at all. That is the approved scope and this change
        does NOT widen it. It matters for the grid projection: the most
        expensive cells in the study are `destination_performance/*/multi`
        (21,763 rows x TEN targets), and they are NOT sampled, so the
        -60% grid figure in EFFICIENT_CONFIGURATION_PROPOSAL.md assumed a cap
        that is not in force for them. Widening the scope is a separate
        decision, not part of the P2/P3 approval.
        """
        return (self.objective == 'market_value'
                and self.setting == 'multi'
                and int(self.spec['rows']) > 0
                and self._development_rows() > target)

    def _development_rows(self) -> int:
        inv = pd.read_csv(paths.DATASET_INVENTORY, encoding='utf-8-sig')
        row = inv[(inv.objective == self.objective)
                  & (inv.position == self.position)
                  & (inv.setting == self.setting)]
        if not row.empty and 'development' in inv.columns:
            return int(row.iloc[0]['development'])
        return int(self.read([SPLIT_COLUMN])[SPLIT_COLUMN]
                   .eq('development').sum())

    def inventory_row(self) -> pd.Series:
        inv = pd.read_csv(paths.DATASET_INVENTORY, encoding='utf-8-sig')
        row = inv[(inv.objective == self.objective)
                  & (inv.position == self.position)
                  & (inv.setting == self.setting)]
        if row.empty:
            raise KeyError(f'no inventory row for {self.key}')
        return row.iloc[0]

    def evaluation_sample(self, dev: pd.DataFrame, target: int = None
                          ) -> Tuple[np.ndarray, pd.DataFrame]:
        """A player-grouped, stratified evaluation sample. Plan section 9.4.

        Returns a boolean mask over `dev` and the realised stratum table.
        Whole players are drawn, never rows, so the internal folds stay
        group-clean. Built once per run and used unchanged throughout.
        """
        strata = self._sample_strata(dev)
        players = (pd.DataFrame({'pid': dev[GROUP_COLUMN].to_numpy(),
                                 'stratum': strata.to_numpy()})
                   .groupby('pid', sort=True)
                   .agg(stratum=('stratum', 'first'), n=('stratum', 'size')))
        rng = np.random.default_rng(SAMPLE_SEED)
        frac = (target or SAMPLE_TARGET_ROWS) / len(dev)
        chosen: List[str] = []
        for stratum, grp in players.groupby('stratum', sort=True):
            ids = grp.index.to_numpy()
            rng.shuffle(ids)
            # a minimum per stratum so none is emptied (plan 9.4 step 3)
            k = max(1, min(len(ids), int(round(len(ids) * frac))))
            chosen.extend(ids[:k].tolist())
        mask = dev[GROUP_COLUMN].isin(set(chosen)).to_numpy()
        realised = self._stratum_shares(dev, strata, mask)
        return mask, realised

    def _sample_strata(self, dev: pd.DataFrame) -> pd.Series:
        """The composite stratum of plan section 9.4 step 2."""
        parts = []
        if 'age' in dev.columns:
            parts.append(pd.cut(dev['age'].astype('float'),
                                bins=[0, 20, 23, 26, 29, 32, 99],
                                labels=['<=20', '21-23', '24-26', '27-29',
                                        '30-32', '33+']).astype(str))
        if 'tier' in dev.columns:
            parts.append(dev['tier'].astype('float').fillna(-1)
                         .astype(int).astype(str).radd('tier'))
        if 'season' in dev.columns:
            parts.append(dev['season'].astype(str))
        if 'n_obs_seasons' in dev.columns:
            parts.append(dev['n_obs_seasons'].astype(str).radd('d'))
        parts.append(self._stratum(dev).radd('avail'))
        out = parts[0].astype(str)
        for p in parts[1:]:
            out = out + '|' + p.astype(str)
        return out

    @staticmethod
    def _stratum_shares(dev: pd.DataFrame, strata: pd.Series,
                        mask: np.ndarray) -> pd.DataFrame:
        full = strata.value_counts(normalize=True).rename('population_share')
        samp = strata[mask].value_counts(normalize=True).rename('sample_share')
        out = pd.concat([full, samp], axis=1).fillna(0.0)
        out['difference'] = out['sample_share'] - out['population_share']
        return out.sort_values('population_share', ascending=False)
