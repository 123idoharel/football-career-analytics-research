# -*- coding: utf-8 -*-
"""The integration layer: six substituted functions across eight bindings.

Upstream MALMAS is imported from an out-of-tree checkout and is NEVER modified.
This module replaces six of its functions by rebinding the names in each module
that holds a copy. main_func.py declares no __all__ and both pipeline.py and
memory.py do `from .main_func import *`, so each name must be rebound in every
module that copied it -- hence eight bindings for six functions.

  1 generate_response                        main_func, pipeline, memory   (3)
  2 extract_and_execute_function             pipeline                      (1)
  3 evaluate_new_feature_gain_cv_cls         pipeline                      (1)
  4 evaluate_new_feature_gain_cv             pipeline                      (1)
  5 persist_top_features_and_update_description  pipeline                  (1)
  6 get_xgboost_feature_importance           pipeline                      (1)
  W1 run_agent_task                          pipeline  -- a WRAPPER, not a
                                             substitution: it awaits the
                                             original and catches exactly one
                                             exception class (plan 12.5)

router.py re-imports generate_response from .main_func at CALL time, so the
main_func binding covers the Router without a binding of its own.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from . import checkpoint, paths
from .evaluation import EvaluationContext, evaluate_candidates
from .llm import (AgentRoundBudgetExceeded, ClaudeAdapter,
                  PersistentApiFailure)
from .sandbox import CandidateRejected, compile_candidate

#: filled by import_upstream()
upstream: Dict[str, object] = {}

BINDINGS = [
    ('generate_response', ('main_func', 'pipeline', 'memory')),
    ('extract_and_execute_function', ('pipeline',)),
    ('evaluate_new_feature_gain_cv_cls', ('pipeline',)),
    ('evaluate_new_feature_gain_cv', ('pipeline',)),
    ('persist_top_features_and_update_description', ('pipeline',)),
    ('get_xgboost_feature_importance', ('pipeline',)),
]


#: Upstream imports these at module scope for backends this study does not use.
#: Each is replaced by a stub that RAISES if anything actually touches it, which
#: turns "we do not use it" from an assertion into a property of the run:
#:   openai   -- substitution 1 routes every call to Claude, so no OpenAI client
#:               can be constructed; if one were, substitution 1 is not bound
#:   tabpfn   -- an alternative internal model; model_name is 'xgboost'
#: Installing them instead would add an unused OpenAI dependency to the project
#: and a large unused model library, and would remove the proof.
TRIPWIRE_MODULES = {
    'openai': ('OpenAI', 'AzureOpenAI'),
    'tabpfn': ('TabPFNClassifier', 'TabPFNRegressor'),
}


def _install_dependency_tripwires() -> None:
    import types
    for mod_name, attrs in TRIPWIRE_MODULES.items():
        if mod_name in sys.modules:
            continue
        try:
            __import__(mod_name)
            continue                      # genuinely installed; leave it alone
        except ImportError:
            pass
        stub = types.ModuleType(mod_name)

        def _refuse(*_args, _m=mod_name, **_kwargs):
            raise RuntimeError(
                f'{_m} is stubbed by the MALMAS adapter and must never be '
                f'called. Reaching it means a substitution is not bound or the '
                f'configured internal model is not xgboost.')

        for attr in attrs:
            setattr(stub, attr, _refuse)
        stub.__malmas_tripwire__ = True
        sys.modules[mod_name] = stub


def import_upstream() -> Dict[str, object]:
    """Import upstream read-only. Nothing is executed beyond module import."""
    if upstream:
        return upstream
    _install_dependency_tripwires()
    root = paths.upstream_root()
    if not (root / 'main_demo' / 'pipeline.py').is_file():
        raise RuntimeError(f'upstream MALMAS not found at {root}')
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    import importlib
    gc_mod = importlib.import_module('global_config')
    main_func = importlib.import_module('main_demo.main_func')
    model_factory = importlib.import_module('main_demo.model_factory')
    memory = importlib.import_module('main_demo.memory')
    router = importlib.import_module('main_demo.router')
    pipeline = importlib.import_module('main_demo.pipeline')
    upstream.update({'global_config': gc_mod, 'main_func': main_func,
                     'model_factory': model_factory, 'memory': memory,
                     'router': router, 'pipeline': pipeline})
    return upstream


# ---------------------------------------------------------------------------
class MalmasIntegration:
    """Holds the adapter state for one run and installs the eight bindings."""

    def __init__(self, cell, config, store, llm: ClaudeAdapter,
                 ctx: EvaluationContext, generation_frame: pd.DataFrame,
                 baseline_frame: pd.DataFrame, designated_target: str):
        self.cell = cell
        self.config = config
        self.store = store
        self.llm = llm
        self.ctx = ctx
        self.generation_frame = generation_frame
        self.baseline_frame = baseline_frame
        self.designated_target = designated_target
        self.feature_metadata: Dict[str, dict] = {}
        self.compiled: List[object] = []
        self.round_idx = 0
        self.overflow_events = []
        self.installed: Dict[str, object] = {}
        self._frozen: Dict[str, object] = {}
        self._original_run_agent_task = None
        self._last_gain: Optional[pd.DataFrame] = None

    # ------------------------------------------------------------- binding
    def _substitutions(self) -> Dict[str, object]:
        """Frozen once. A bound method is a NEW object on every attribute
        access, so verify_bindings() could not compare by identity against a
        freshly taken `self.x` -- it must compare against these."""
        if not getattr(self, '_frozen', None):
            self._frozen = {
                'generate_response': self.llm.generate_response,
                'extract_and_execute_function': self.extract_and_execute_function,
                'evaluate_new_feature_gain_cv_cls': self.evaluate_gain,
                'evaluate_new_feature_gain_cv': self.evaluate_gain,
                'persist_top_features_and_update_description': self.persist_top,
                'get_xgboost_feature_importance': self.feature_importance,
            }
        return self._frozen

    def install(self) -> Dict[str, List[str]]:
        up = import_upstream()
        targets = self._substitutions()
        placed: Dict[str, List[str]] = {}
        for name, modules in BINDINGS:
            for mod_name in modules:
                mod = up[mod_name]
                if not hasattr(mod, name):
                    raise AssertionError(
                        f'upstream {mod_name} has no attribute {name}')
                setattr(mod, name, targets[name])
                placed.setdefault(name, []).append(mod_name)
        # W1 -- wrapper, not substitution
        original = up['pipeline'].run_agent_task
        self._original_run_agent_task = original
        up['pipeline'].run_agent_task = self.make_wrapper(original)
        placed['run_agent_task(wrapper)'] = ['pipeline']
        self.installed = placed
        return placed

    def verify_bindings(self) -> List[str]:
        """Assert every binding resolves to OUR object. Plan section 12.7."""
        up = import_upstream()
        problems = []
        expect = self._substitutions()
        for name, modules in BINDINGS:
            for mod_name in modules:
                got = getattr(up[mod_name], name, None)
                if got is not expect[name]:
                    problems.append(f'{mod_name}.{name} is not our object')
        if getattr(up['pipeline'], 'run_agent_task', None) is \
                self._original_run_agent_task:
            problems.append('pipeline.run_agent_task wrapper not installed')
        return problems

    # ------------------------------------------------------- substitution 2
    def extract_and_execute_function(self, code_output: str):
        """Returns (callable, source). Upstream calls the callable and nothing
        more, so the guards, provenance and the test short-circuit all live in
        the returned object."""
        try:
            cand = compile_candidate(code_output, self.cell.boundary,
                                     self.cell.predictive_inputs,
                                     timeout=self.config.candidate_timeout_s)
        except CandidateRejected as rej:
            # RECORD, then re-raise unchanged. Upstream catches this, prints
            # `[code error <agent>] <reason>` and moves on, so without this
            # the rejection existed only in a console that scrolls away: the
            # first two production cells rejected 6 candidates between them
            # and left no trace of it on disk. Nothing about WHICH candidates
            # are rejected changes -- the exception is re-raised untouched.
            try:
                self.store.record_event(
                    'candidate_rejected',
                    reason=getattr(rej, 'reason', None) or type(rej).__name__,
                    detail=str(rej)[:300],
                    agent=getattr(self.llm, 'scope', None),
                    round=self.round_idx)
            except Exception:                                  # noqa: BLE001
                pass
            raise
        self.compiled.append(cand)
        self.store.write_definition(
            f'r{self.round_idx}_{self.llm.scope}_{len(self.compiled):03d}',
            cand.source)
        return cand, cand.source

    # ------------------------------------------------- substitutions 3 and 4
    def evaluate_gain(self, base_features_df, new_features_df, target_column,
                      n_splits: int = 5, verbose: bool = False):
        """One substitution serves both upstream evaluators.

        Upstream passes the SAME df_train as base_features_df, which under
        Configuration A would make the baseline the whole input frame. M10
        replaces it with the compact Configuration B baseline held in the
        evaluation context, so the substitution point is a single line.
        The target_column argument is ignored: the real target list and the
        per-target row sets come from the context (plan 12.4).
        """
        del base_features_df, target_column, n_splits, verbose
        new_features_df = self._apply_candidate_cap(new_features_df)
        gain = evaluate_candidates(self.ctx, self.baseline_frame,
                                   new_features_df,
                                   refit=self._population_refits(
                                       new_features_df))
        gain = self._attach_metadata(gain)
        self._last_gain = gain
        for _, row in gain.iterrows():
            self.store.record_candidate(self._candidate_record(row))
        # upstream reads only 'feature' and the gain column
        return gain

    def _refit_frame(self):
        """generation_frame minus the designated target placeholder."""
        cached = getattr(self, '_refit_frame_cache', None)
        if cached is None:
            drop = [c for c in (self.designated_target,)
                    if c and c in self.generation_frame.columns]
            cached = (self.generation_frame.drop(columns=drop) if drop
                      else self.generation_frame)
            self._refit_frame_cache = cached
        return cached

    def _population_refits(self, new_features_df) -> dict:
        """Plan 10.4 -- a per-fold refit callable for each cross-row column.

        Only candidates whose execution ACTUALLY touched other rows get one;
        `population_dependent` is set by the library proxy, not by reading the
        source, so a single-row candidate takes the unchanged upstream path
        and costs nothing. A candidate that used a cross-row primitive the
        proxy does not replay is recorded in `population_uncovered` and is
        NOT silently refitted -- see the manifest's `population` block.
        """
        out = {}
        for cand in self.compiled:
            if not getattr(cand, 'population_dependent', False):
                continue
            if getattr(cand, 'population_uncovered', None):
                continue
            for col in (cand.output_columns or []):
                if col not in new_features_df.columns:
                    continue

                def _refit(mask, _c=cand, _col=col):
                    # Memoised per (candidate, mask). A candidate that
                    # returns k columns would otherwise be executed 5*k
                    # times -- once per column per fold -- when 5 executions
                    # produce every column of every fold. Found because t02's
                    # three-feature mock made the run markedly slower.
                    key = mask.tobytes()
                    cache = _c.__dict__.setdefault('_refit_cache', {})
                    frame = cache.get(key)
                    if frame is None:
                        # The SAME frame upstream hands the candidate:
                        # pipeline.py drops the target column before calling
                        # the function, so the refit must drop it too.
                        # Without this the refit offers one column -- the
                        # all-zero designated placeholder -- that generation
                        # never offered, which breaks the stated invariant
                        # that generated code never sees a target column.
                        frame = _c._execute(self._refit_frame(),
                                            fit_mask=mask)
                        if len(cache) > self.ctx.n_folds:
                            cache.clear()       # one round of folds is enough
                        cache[key] = frame
                    return frame[_col] if _col in frame.columns else None

                out[col] = _refit
        return out

    def _attach_metadata(self, gain: pd.DataFrame) -> pd.DataFrame:
        """M5 -- restore logic/type/transform/base_columns into the frame.

        Upstream's persist step reads row.get('logic') and row.get('type') from
        a frame that never carries them, so every persisted description reads
        'No description available'. Joining the generation JSON here fixes it.
        """
        if gain.empty:
            return gain
        meta = []
        for name in gain['feature']:
            m = self.feature_metadata.get(name, {})
            meta.append({'logic': m.get('logic') or '',
                         'type': m.get('type') or '',
                         'transform': m.get('transform') or '',
                         'base_columns': ','.join(m.get('base_columns') or [])})
        return pd.concat([gain.reset_index(drop=True),
                          pd.DataFrame(meta)], axis=1)

    def _candidate_record(self, row) -> dict:
        name = row['feature']
        cand = next((c for c in reversed(self.compiled)
                     if name in (c.output_columns or [])), None)
        rec = {k: (None if isinstance(v, float) and v != v else v)
               for k, v in row.to_dict().items()}
        rec.update({
            'cell': self.cell.key, 'round': self.round_idx,
            'agent_scope': self.llm.scope, 'configuration': self.config.configuration,
        })
        if cand is not None:
            rec.update({
                'columns_read': ','.join(sorted(cand.columns_read)),
                # proposal A diagnostic: a name the agent sanitised, and the
                # real column it meant. An all-null feature is now explainable
                # from its own record instead of by re-execution.
                'unknown_columns': ';'.join(
                    f'{k}->{v}' for k, v in
                    sorted((cand.unknown_columns or {}).items())),
                'min_slots_required': cand.min_slots_required,
                'cross_row_primitives': ','.join(cand.cross_row),
                'reads_retrospective_input': cand.reads_retrospective_input,
                'executions_against_test': cand.executions_against_test,
            })
        return rec

    # ------------------------------------------------------- substitution 5
    def persist_top(self, df_train, df_test, agent_gains, agent_features,
                    description, enrich_description, target_column=None,
                    top_k: int = 5):
        """Append the top features per agent-round to the working frame.

        Preserves upstream's accepted-versus-persisted distinction exactly:
        accepted = gain > 0 (returned in the pool), persisted = the top
        long_memory_feature_num per agent-round. Adds M5's real descriptions
        and extends the Configuration B baseline with each persisted feature,
        so a later candidate is scored against the features already accepted.
        """
        # EVIDENCE ONLY (approved 2026-12-20): what each round contributed,
        # so the fourth round can be judged on its own numbers rather than on
        # an impression. Nothing here changes what is accepted or persisted.
        _pre_cols = [c for c in self.ctx.baseline_columns]
        _round_t0 = getattr(self, '_round_wall_t0', None) or time.time()

        new_columns: List[str] = []
        for agent_name, gain_df in agent_gains.items():
            if gain_df is None or len(gain_df) == 0:
                continue
            top = gain_df.sort_values('gain', ascending=False).head(top_k)
            for _, row in top.iterrows():
                fname = row['feature']
                pos = agent_features[agent_name]['train_positive']
                if fname not in pos.columns or fname in df_train.columns:
                    continue
                df_train = pd.concat([df_train, pos[[fname]]], axis=1)
                df_test = pd.concat(
                    [df_test, agent_features[agent_name]['test_positive'][[fname]]],
                    axis=1)
                description[fname] = {
                    'description': row.get('logic') or 'generated feature',
                    'type': row.get('type') or 'numerical',
                    'transform': row.get('transform') or '',
                    'kind': 'generated_feature',
                    'min_slots_required': int(row.get('min_slots_required') or 1),
                }
                enrich_description[fname] = dict(description[fname])
                new_columns.append(fname)
                # M10: the baseline grows with each persisted feature
                self.baseline_frame = pd.concat(
                    [self.baseline_frame, pos[[fname]]], axis=1)
                self.ctx.baseline_columns = list(self.ctx.baseline_columns) + [fname]
                self.store.record_event('persisted', feature=fname,
                                        agent=agent_name, round=self.round_idx,
                                        gain=float(row.get('gain') or 0.0))
        try:
            self._write_round_ledger(agent_gains, new_columns, _pre_cols,
                                     _round_t0)
        except Exception as exc:                               # noqa: BLE001
            # evidence must never be able to fail a paid round
            self.store.record_event('round_ledger_failed',
                                    round=self.round_idx, error=str(exc)[:200])
        # ROUND CHECKPOINT (approved 2026-12-21). Written at the round
        # boundary, from the figures that already survive an interruption, so
        # an interrupted cell can state which rounds are paid for. Guarded the
        # same way the ledger is: a checkpoint must never fail a paid round.
        try:
            _calls, _spend = checkpoint.paid_calls_recorded(self.store.root)
            checkpoint.write_round(self.store.root, self.round_idx, {
                'persisted_this_round': list(new_columns),
                'baseline_columns_after': len(self.ctx.baseline_columns),
                'candidates_recorded_total': len(self.store.candidates),
                'paid_calls_total': _calls,
                'spend_usd_total': _spend,
                'definition_modules': len(list(
                    (self.store.root / 'definitions').glob('*.py'))
                    if (self.store.root / 'definitions').is_dir() else []),
            })
        except Exception as exc:                               # noqa: BLE001
            self.store.record_event('round_checkpoint_failed',
                                    round=self.round_idx, error=str(exc)[:200])
        self._round_wall_t0 = time.time()
        self.round_idx += 1
        return df_train, df_test, description, enrich_description

    def _write_round_ledger(self, agent_gains, new_columns, pre_cols,
                            round_t0) -> None:
        """One record per round: what it generated, kept, and what it cost.

        Answers the four-versus-three-rounds question with measurements:
        candidates generated and accepted, features persisted, how REDUNDANT
        those features are against everything already in the baseline, and the
        evaluation, API and cost split for the round.

        Redundancy is the largest absolute Pearson correlation between a newly
        persisted feature and any column that was in the baseline BEFORE this
        round. A fourth round that only persists near-duplicates of round
        three's features is paying for nothing, and this is the number that
        shows it.
        """
        rnd = self.round_idx
        generated = accepted = 0
        for _a, gdf in (agent_gains or {}).items():
            if gdf is None or len(gdf) == 0:
                continue
            generated += int(len(gdf))
            if 'gain' in gdf.columns:
                accepted += int((gdf['gain'] > 0).sum())

        suffix = f':r{rnd}'
        calls = [c for c in getattr(self.llm, 'calls', [])
                 if str(c.get('scope', '')).endswith(suffix)]
        llm_s = float(sum(c.get('latency_s') or 0.0 for c in calls))
        cost = float(sum(c.get('cost_usd') or 0.0 for c in calls))
        wall = time.time() - round_t0

        redundancy = {}
        try:
            import numpy as _np
            base = self.baseline_frame
            old_num = base[[c for c in pre_cols if c in base.columns]]
            old_num = old_num.select_dtypes(include=[_np.number])
            for col in new_columns:
                if col not in base.columns or old_num.shape[1] == 0:
                    continue
                v = _np.asarray(base[col], dtype=float)
                m = _np.isfinite(v)
                if m.sum() < 3:
                    continue
                best = 0.0
                for oc in old_num.columns:
                    w = _np.asarray(old_num[oc], dtype=float)
                    mm = m & _np.isfinite(w)
                    if mm.sum() < 3:
                        continue
                    sv, sw = v[mm].std(), w[mm].std()
                    if sv <= 0 or sw <= 0:
                        continue
                    r = abs(float(_np.corrcoef(v[mm], w[mm])[0, 1]))
                    if r == r and r > best:
                        best = r
                redundancy[col] = round(best, 4)
        except Exception:                                      # noqa: BLE001
            pass

        rec = {
            'round': rnd,
            'candidates_generated': generated,
            'candidates_accepted': accepted,
            'features_persisted': len(new_columns),
            'persisted_names': list(new_columns),
            'baseline_columns_before': len(pre_cols),
            'baseline_columns_after': len(self.ctx.baseline_columns),
            'api_calls': len(calls),
            'llm_seconds': round(llm_s, 2),
            'round_wall_seconds': round(wall, 2),
            'evaluation_seconds': round(max(0.0, wall - llm_s), 2),
            'cost_usd': round(cost, 6),
            'max_abs_corr_with_prior_baseline': redundancy,
            'median_redundancy': (round(float(sorted(redundancy.values())
                                              [len(redundancy) // 2]), 4)
                                  if redundancy else None),
        }
        path = self.store.logs / 'rounds.jsonl'
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + chr(10))

    # ------------------------------------------------------- substitution 6
    def feature_importance(self, df, target_column, top_rate=1,
                           importance_type: str = 'gain') -> str:
        """Importance over the Configuration B baseline, with NaN preserved.

        Upstream fills every numeric NaN with 0 before fitting, which would
        destroy the distinction between a structural season absence and a
        measured zero (M1).
        """
        del df, target_column, top_rate
        X = self.ctx.encoding.transform(
            self.baseline_frame[self.ctx.baseline_columns])
        t = self.ctx.targets[0]
        rows = self.ctx.rows_for_target(t)
        y = self.ctx.y[t]
        model = self.ctx.model_factory()
        if self.ctx.task == 'classification':
            classes = {c: i for i, c in enumerate(sorted(y[rows].unique()))}
            model.fit(X[rows], y[rows].map(classes).to_numpy())
        else:
            model.fit(X[rows], y[rows].to_numpy())
        try:
            score = model.get_booster().get_score(importance_type=importance_type)
        except Exception:                                   # noqa: BLE001
            return ''
        total = sum(score.values()) or 1.0
        ranked = sorted(score.items(), key=lambda kv: -kv[1])
        k = max(1, int(len(X.columns) * 0.4 + 0.5))
        return chr(10).join(
            f'{i + 1}. {name}: {100.0 * val / total:.2f}%'
            for i, (name, val) in enumerate(ranked[:k]))

    # ------------------------------------------------------------------ W1
    def make_wrapper(self, original: Callable) -> Callable:
        """Scope a budget abort to one agent-round, not the whole run."""
        store = self.store

        async def run_agent_task(prompt_path, round_idx, *args, **kwargs):
            agent = Path(str(prompt_path)).stem
            scope = f'{agent}:r{round_idx}'
            # Set INSIDE the coroutine: each gathered task owns its own
            # context, and asyncio.to_thread copies it into the worker thread.
            self.llm.set_scope(scope)
            self.llm.budget.reset_scope(scope)
            self.llm.budget.reset_scope('memory::' + scope)
            try:
                return await original(prompt_path, round_idx, *args, **kwargs)
            except AgentRoundBudgetExceeded as exc:
                store.record_event('agent_round_abandoned', agent=agent,
                                   round=round_idx, reason=str(exc),
                                   snapshot=exc.snapshot)
                return None
            except PersistentApiFailure as exc:
                # NOT scoped to the agent-round: a persistent API failure is a
                # property of the run, not of one agent, so it is recorded and
                # then allowed through to stop the whole run.
                store.record_event('persistent_api_failure', agent=agent,
                                   round=round_idx, reason=str(exc),
                                   errors=exc.errors)
                raise

        return run_agent_task

    def _apply_candidate_cap(self, frame):
        """Keep at most `max_candidates_per_agent_round` columns, in the
        agent's OWN order, and record what was set aside.

        Why the agent's own order rather than the best by gain: gain is not
        known until the evaluation we are trying to avoid, so ranking by it
        would cost exactly what the cap is meant to save. The prompt asks each
        agent to order its features by promise, so position IS its stated
        priority and the cap honours that statement.

        Why this is not arbitrary truncation: the limit is in the prompt, with
        no minimum, so a well-behaved agent never reaches it. The truncation
        is the backstop for an agent that ignores the instruction, and every
        set-aside feature is named in the record rather than vanishing.

        P1 is the reason the backstop is not trusted alone. Reconstructing the
        order agents WROTE their features, 14 of the 45 locatable persisted
        features came after position 10, and their median gain (+0.01015)
        EXCEEDED the median of all persisted (+0.00606) -- agents that were
        never asked to prioritise did not put their best first. Hence the
        instruction, and hence the overflow record: P2 will show whether
        asking changed that.
        """
        cap = getattr(self.config, 'max_candidates_per_agent_round', None)
        if not cap or frame is None or len(frame.columns) <= cap:
            return frame
        kept = list(frame.columns[:cap])
        dropped = list(frame.columns[cap:])
        self.overflow_events.append({
            'round': self.round_idx, 'agent': self.llm.scope,
            'produced': len(frame.columns), 'cap': cap,
            'kept': kept, 'set_aside': dropped})
        self.store.record_event(
            'candidate_overflow', agent=self.llm.scope, round=self.round_idx,
            produced=len(frame.columns), cap=cap,
            set_aside=','.join(dropped))
        return frame[kept]

    # ------------------------------------------------- generation metadata
    def register_generation_json(self, payload) -> None:
        """Capture base_columns / type / transform / logic for M5."""
        if not isinstance(payload, list):
            return
        for item in payload:
            base = item.get('base_columns')
            base = [base] if isinstance(base, str) else (base or [])
            for feat in item.get('derived_features', []) or []:
                name = feat.get('name')
                if name:
                    self.feature_metadata[name] = {
                        'base_columns': base, 'type': feat.get('type'),
                        'transform': feat.get('transform'),
                        'logic': feat.get('logic')}
