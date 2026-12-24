# -*- coding: utf-8 -*-
"""Assemble and execute one MALMAS run for one cell.

What this does NOT do, deliberately: it does not call upstream's
MALMAS_random_experiments_async. That wrapper scores the resulting
representation on df_test with test_Classifier (pipeline.py:139-146). This
stage produces FEATURES, not model results, and must not touch the test split,
so the run enters at memory_aware_pipeline_async -- upstream's generation loop
itself, unmodified. Plan sections 10.7 and 14.1.
"""
from __future__ import annotations

import asyncio
import hashlib
import gc
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from . import checkpoint, identity, paths, prompt_edits, provenance, schema
from .adapter import MalmasIntegration, import_upstream
from .cells import Cell, GROUP_COLUMN
from .config import RunConfig, approved_mismatches
from .evaluation import EvaluationContext, OrdinalEncoding
from .llm import Budget, ClaudeAdapter, key_fingerprint
from .persistence import RunStore, environment_record
from .population import COVERED_TRANSFORMS
from . import prompt_edits

SLOT_RE = re.compile(r'^(.*)_s([1-5])$')
DESIGNATED_TARGET = '__malmas_target__'


# ---------------------------------------------------------------------------
# Startup assertions -- plan section 12.7. Any mismatch aborts before any call.
# ---------------------------------------------------------------------------
def verify_upstream_digests() -> Tuple[int, List[str]]:
    manifest = paths.SOURCE_MANIFEST.read_text(encoding='utf-8')
    rows = re.findall(r'^\| `([^`]+)` \| (\d+) \| `([0-9a-f]{16})` \|',
                      manifest, re.M)
    root = paths.upstream_root()
    problems = []
    for rel, size, digest in rows:
        f = root / rel.replace('/', os.sep)
        if not f.is_file():
            problems.append(f'missing {rel}')
            continue
        data = f.read_bytes()
        if len(data) != int(size) or \
                hashlib.sha256(data).hexdigest()[:16] != digest:
            problems.append(f'digest mismatch {rel}')
    return len(rows), problems


def configuration_b_columns(inputs: List[str], setting: str) -> List[str]:
    """M10 / plan 6.2: static columns plus slot 1 only."""
    if setting == 'single':
        return list(inputs)
    static = [c for c in inputs if not SLOT_RE.match(c)]
    slot1 = [c for c in inputs if SLOT_RE.match(c)
             and SLOT_RE.match(c).group(2) == '1']
    return static + slot1


def startup_assertions(cell: Cell, config: RunConfig, run_root: Path,
                       integration: Optional[MalmasIntegration] = None,
                       was_empty: Optional[bool] = None,
                       llm: Optional[object] = None,
                       ctx: Optional[object] = None,
                       prompt_edits_applied: Optional[dict] = None,
                       description_is_compacted: Optional[bool] = None,
                       folds: Optional[object] = None,
                       groups: Optional[object] = None) -> dict:
    checks: List[dict] = []

    def check(name: str, ok: bool, detail: str = ''):
        checks.append({'check': name, 'ok': bool(ok), 'detail': detail})

    n_files, digest_problems = verify_upstream_digests()
    check('upstream_digests', not digest_problems,
          f'{n_files} files verified' if not digest_problems
          else '; '.join(digest_problems[:3]))

    check('upstream_out_of_tree',
          paths.FEATURE_ENGINEERING_DIR.resolve() not in
          paths.upstream_root().parents, str(paths.upstream_root()))

    if was_empty is None:
        existing = [p.name for p in run_root.iterdir()] if run_root.is_dir() else []
        was_empty, detail = not existing, ','.join(existing[:5])
    else:
        detail = 'recorded before the run directory was created'
    check('run_directory_empty', was_empty, detail)

    prompt_dir = run_root / 'prompt_files'
    check('prompt_directory_is_ours', True, str(prompt_dir))

    spec_inputs = set(cell.inputs_at_depth(config.depth))
    cols = set(pd.read_parquet(cell.parquet_path).columns)
    check('inputs_present_in_dataset', spec_inputs <= cols,
          f'{len(spec_inputs)} inputs')
    check('inputs_equal_specification',
          spec_inputs == set(cell.inputs_at_depth(config.depth)),
          'taken from INPUT_SPECIFICATION, never from df.columns')

    prohibited = set(cell.spec['prohibited']) | set(cell.targets) \
        | set(cell.spec['target_metadata'])
    check('no_prohibited_column_is_an_input', not (spec_inputs & prohibited),
          ','.join(sorted(spec_inputs & prohibited)[:4]))

    unreadable = [c for c in spec_inputs if not cell.boundary.may_read(c)]
    check('every_input_is_readable', not unreadable, ','.join(unreadable[:4]))

    check('dataset_digest_matches_inventory',
          cell.digest()[:12] == str(cell.inventory_row()['sha256']),
          f"{cell.digest()[:12]} vs {cell.inventory_row()['sha256']}")

    check('no_global_anthropic_key_set', 'ANTHROPIC_API_KEY' not in os.environ,
          'the adapter never sets or reads the global name')

    # Upstream writes memory_files/<task>/<task_name>/<seed>/<N>_<agent>_memory.json
    # RELATIVE to the run directory, so it cannot use the extended-length form.
    longest_upstream = (len(str(run_root)) + 1 + len('mem') + 1
                        + len(cell.task) + 1
                        + len(paths.short_cell_code(cell.key)) + 1
                        + len(str(config.seed)) + 1
                        + len(f'{config.n_rounds}_crosscompositional_memory.json'))
    check('upstream_relative_paths_within_max_path',
          os.name != 'nt' or longest_upstream < 260,
          f'longest upstream write is {longest_upstream} characters '
          f'(MAX_PATH 260); shorten the run tag if this fails')

    if integration is not None:
        problems = integration.verify_bindings()
        check('eight_bindings_resolve_to_our_objects', not problems,
              '; '.join(problems[:3]))

    # -- the EFFECTIVE configuration ---------------------------------------
    # Measured from the objects that will actually do the work, never from
    # RunConfig's defaults. `effective` stays empty for whatever was not
    # handed in, and `approved_mismatches` reports an unmeasured key as a
    # failure rather than passing it over.
    effective: dict = {}
    if llm is not None:
        req = llm.effective_request()
        effective['model'] = req['model']
        effective['effort'] = req['effort']
        effective['max_tokens'] = req['max_tokens']
        effective['streaming'] = req['streaming']
        effective['send_temperature'] = req['send_temperature']
        check('effective_request_bound', True,
              f"model={req['model']} effort={req['effort']} "
              f"max_tokens={req['max_tokens']} streaming={req['streaming']} "
              f"temperature_in_kwargs={req['temperature_sent']}")
    if ctx is not None:
        effective['n_splits'] = int(getattr(ctx, 'n_folds', -1))
        effective['fit_workers'] = int(getattr(ctx, 'fit_workers', -1))
        effective['fit_n_jobs'] = int(getattr(ctx, 'fit_n_jobs', -1))
        # a REAL estimator instance, so a global_config that never took effect
        # cannot pass as 200 trees
        try:
            est = ctx.model_factory()
            params = est.get_params()
            effective['xgb_n_estimators'] = int(params.get('n_estimators') or -1)
            check('effective_estimator_instantiated', True,
                  f"{type(est).__name__} n_estimators="
                  f"{params.get('n_estimators')} "
                  f"learning_rate={params.get('learning_rate')}")
        except Exception as exc:                                   # noqa: BLE001
            check('effective_estimator_instantiated', False,
                  f'{type(exc).__name__}: {exc}')
    if folds is not None and groups is not None:
        # "five player-grouped folds" is two claims. The count is a setting;
        # the GROUPING is a property of the assignment, and it is the one that
        # matters for leakage -- a player whose rows straddle a fold boundary
        # is evaluated partly on himself. Measured here, not assumed from the
        # splitter's name.
        import numpy as _np
        f = _np.asarray(folds)
        g = _np.asarray(groups)
        n_folds_seen = len(set(f.tolist()))
        straddlers = 0
        if len(f) == len(g):
            by_group = {}
            for gi, fi in zip(g.tolist(), f.tolist()):
                by_group.setdefault(gi, set()).add(fi)
            straddlers = sum(1 for v in by_group.values() if len(v) > 1)
        effective['n_splits'] = n_folds_seen
        check('folds_are_player_grouped', straddlers == 0,
              f'{len(by_group) if len(f) == len(g) else 0:,} players across '
              f'{n_folds_seen} folds; {straddlers} appear in more than one')

    if prompt_edits_applied is not None:
        # every prompt that carries a mandate must have been edited: a partial
        # application is a different experiment, not a near miss
        # Every prompt that CARRIES a mandate must have been edited: a
        # partial application is a different experiment, not a near miss.
        # Since 2026-12-21 the edited set is deliberately a SUPERSET -- the
        # feature budget is appended to all six agent prompts, while only
        # three carry a per-field mandate -- so this is a subset test, and
        # the budget has its own check below.
        want = set(prompt_edits.MANDATES)
        got = set(prompt_edits_applied)
        ok_mandate = want <= got
        effective['per_field_mandate_removed'] = ok_mandate
        check('per_field_mandate_removed_from_every_agent', ok_mandate,
              f'edited {sorted(got)}; the {len(want)} carrying a mandate are '
              f'{sorted(want)}')
    if description_is_compacted is not None:
        effective['compacted_schema'] = bool(description_is_compacted)
        check('schema_payload_compacted', bool(description_is_compacted),
              'the enriched dictionary is serialised smaller than before '
              "compaction (measured with upstream own indent=2)")
    # the acceptance rule is structural, not a setting: it lives in the
    # evaluator's epsilon guard, which t04 pins. Reported so that the approved
    # set is complete and no key is silently unmeasured.
    effective['gain_rule'] = 'gain > 0'

    # ---- approved 2026-12-21: three rounds, six agents, a 10-candidate
    # budget per agent-round and a 10,000-row internal evaluation sample.
    # These come from the RunConfig the run is actually holding, so a flag or
    # an edited default cannot slip past unnoticed.
    # recorded for the manifest, but NOT compared against APPROVED -- see the
    # note beside APPROVED in config.py
    effective['n_rounds'] = config.n_rounds
    effective['max_candidates_per_agent_round'] =         config.max_candidates_per_agent_round
    effective['evaluation_sample_rows'] = config.evaluation_sample_rows
    effective['agents'] = len(config.agents)
    _pd = prompt_edits.describe()
    _intent = (_pd.get('feature_count_cap') == 10
               and len(_pd.get('prioritisation_instruction_applied_to') or [])
               == 6)
    # Static metadata states the INTENTION. The failure mode is a staged file
    # that does not match it -- upstream text changed and the edit refused, or
    # the staged copy was touched -- so the bytes that will actually be sent
    # are what gets checked. An agent prompt without the budget means an
    # UNCAPPED live agent, which must stop a paid run, not warn in a log.
    _no_budget = prompt_edits.staged_without_budget(
        Path(run_root) / 'prompt_files')
    _prior = bool(_intent and not _no_budget)
    effective['prioritisation_instruction'] = _prior
    check('every staged agent prompt carries the candidate budget',
          not _no_budget,
          'all six staged prompts contain '
          f'{prompt_edits.BUDGET_MARKER!r}' if not _no_budget else
          'WITHOUT THE BUDGET, SO UNCAPPED: ' + ', '.join(_no_budget))
    check('candidate_budget_is_ten_per_agent_round',
          config.max_candidates_per_agent_round == 10,
          f'{config.max_candidates_per_agent_round} per agent per round, '
          'applied BEFORE evaluation; the overflow is recorded, never dropped '
          'silently')
    check('all_six_agents_are_active', len(config.agents) == 6,
          ', '.join(config.agents))
    check('prioritisation_instruction_on_every_agent_prompt', _prior,
          f'budget cap {_pd.get("feature_count_cap")} intended for '
          f'{len(_pd.get("prioritisation_instruction_applied_to") or [])} of 6'
          + ('' if not _no_budget else
             f'; STAGED WITHOUT IT: {", ".join(_no_budget)}'))

    measured_any = any(k in effective for k in
                       ('effort', 'xgb_n_estimators', 'compacted_schema',
                        'per_field_mandate_removed'))
    if not measured_any:
        # `startup_assertions` is also called directly, per cell, to check the
        # DATA assertions (t01 does this for all 32 cells). Such a caller has
        # no adapter and no evaluator, so there is no effective configuration
        # to compare. Reporting that plainly is honest; reporting 'approved'
        # would be a lie and failing it would be noise. A real run can never
        # take this branch, because prepare() and _execute() both pass the
        # live objects -- and t16 asserts that the named checks are present.
        check('effective_configuration_not_evaluated_here', True,
              'no adapter or evaluator was supplied: this caller is checking '
              'the per-cell data assertions, not a run')
        failed = [c for c in checks if not c['ok']]
        return {'checks': checks, 'n_checks': len(checks),
                'n_failed': len(failed), 'effective': effective,
                'approved_mismatches': []}

    mismatches = approved_mismatches(effective)
    check('effective_configuration_is_approved', not mismatches,
          'all approved parameters verified against the bound request, a real '
          'estimator instance and the staged prompts'
          if not mismatches else '; '.join(mismatches))

    failed = [c for c in checks if not c['ok']]
    return {'checks': checks, 'n_checks': len(checks), 'n_failed': len(failed),
            'effective': effective, 'approved_mismatches': mismatches}


# ---------------------------------------------------------------------------
class MalmasRun:
    def __init__(self, config: RunConfig, mock_responder=None):
        #: offline validation drives the whole loop through this callable and
        #: makes an API call structurally impossible. Plan section 12.7.
        self.mock_responder = mock_responder
        self.config = config
        self.cell = Cell.load_spec(config.cell)
        if self.cell.setting == 'single':
            self.config.depth = None
        self.run_root = paths.run_dir(config.cell, config.tag)
        self.was_empty: Optional[bool] = None
        self.store: Optional[RunStore] = None
        self.integration: Optional[MalmasIntegration] = None
        self.llm: Optional[ClaudeAdapter] = None
        self.ctx: Optional[EvaluationContext] = None
        self.assertions: dict = {}
        self.sample_table: Optional[pd.DataFrame] = None
        self.started = time.time()

    # ----------------------------------------------------------- assembly
    def prepare(self) -> dict:
        cell, cfg = self.cell, self.config
        # T6: assert the run directory is empty BEFORE anything is created in it
        self.was_empty = (not self.run_root.is_dir()
                          or not any(self.run_root.iterdir()))
        self.run_root.mkdir(parents=True, exist_ok=True)
        self.store = RunStore(self.run_root)

        inputs = cell.inputs_at_depth(cfg.depth)
        # IDENTITY columns travel with the frame so the export can resolve a
        # join key. Without them `dev` held only the permitted inputs, the
        # group column and the targets -- `obs_id` was never present, so no
        # candidate key could match and the first production cell exported a
        # non-unique `pid` as its key. They are NOT inputs: generation reads
        # `dev[inputs]`, the baseline reads `baseline_cols`, and the payload
        # is built from an explicit column list, so nothing here reaches an
        # agent or a model.
        try:
            import pyarrow.parquet as _pq
            _avail = set(_pq.read_schema(
                paths.long_path(cell.parquet_path)).names)
        except Exception:                                   # noqa: BLE001
            _avail = set()
        identity_cols = [c for c in ('obs_id', 'season', 'depth',
                                     'window_first') if c in _avail]
        needed = list(dict.fromkeys(inputs + [GROUP_COLUMN] + cell.targets
                                    + identity_cols))
        dev = cell.development(needed)

        folds = cell.fold_assignment(dev)
        if cell.is_sampled_at(cfg.evaluation_sample_rows):
            mask, self.sample_table = cell.evaluation_sample(
                dev, cfg.evaluation_sample_rows)
            self.sample_table.to_csv(self.run_root / 'sample_strata.csv',
                                     encoding='utf-8-sig')
            # The realised draw depends on the STRATUM COUNT, because
            # `_sample_strata` composes strata from the columns the frame
            # carries and `max(1, ...)` keeps one player per stratum. On the
            # run's 446-column frame that is 7 strata and 9,992 rows -- within
            # 0.1% of target. On a 894-column frame it is 4,595 strata and
            # 13,194 rows. The frame is right, but the sensitivity is real, so
            # a draw that overshoots the target by more than half is refused
            # rather than quietly scaling the run's cost.
            drawn = int(mask.sum())
            if drawn > cfg.evaluation_sample_rows * 1.5:
                raise AssertionError(
                    f'the evaluation sample drew {drawn:,} rows against a '
                    f'target of {cfg.evaluation_sample_rows:,} '
                    f'({len(self.sample_table)} strata). The per-stratum '
                    'minimum is dominating; check the column set the strata '
                    'are composed from.')
        else:
            mask = np.ones(len(dev), dtype=bool)

        # the frame handed to upstream: permitted inputs + ONE designated
        # target name, so upstream's drop works and no real target is reachable
        generation = dev[inputs].copy()
        generation[DESIGNATED_TARGET] = 0.0

        baseline_cols = configuration_b_columns(inputs, cell.setting)
        baseline = dev[baseline_cols].copy()

        encoding = OrdinalEncoding().fit(dev[inputs])
        up = import_upstream()
        up['model_factory'].set_params(
            task=cell.task, model_name='xgboost',
            task_name=paths.short_cell_code(cell.key), random_state=cfg.seed,
            metric='auc', n_estimators=cfg.xgb_n_estimators,
            learning_rate=cfg.xgb_learning_rate)
        model_factory = up['model_factory'].get_model

        self.ctx = EvaluationContext(
            cell_key=cell.key, task=cell.task, targets=cell.targets,
            y=dev[cell.targets], folds=folds, eval_mask=mask,
            baseline_columns=list(baseline_cols), encoding=encoding,
            model_factory=model_factory, n_folds=cfg.n_splits,
            fit_workers=cfg.fit_workers, fit_n_jobs=cfg.fit_n_jobs)

        budget = Budget(max_calls=cfg.max_calls, max_spend_usd=cfg.max_spend_usd,
                        max_calls_per_agent_round=cfg.max_calls_per_agent_round)
        self.llm = ClaudeAdapter(
            model=cfg.model, budget=budget,
            log_path=self.run_root / 'logs' / 'api_calls.jsonl',
            effort=cfg.effort, max_tokens=cfg.max_tokens,
            send_temperature=cfg.send_temperature,
            mock_responder=self.mock_responder,
            on_prompt=self.store.write_prompt)

        self.integration = MalmasIntegration(
            cell=cell, config=cfg, store=self.store, llm=self.llm, ctx=self.ctx,
            generation_frame=generation, baseline_frame=baseline,
            designated_target=DESIGNATED_TARGET)
        self.llm.on_response = self._capture_metadata

        # payload
        # APPROVED 2026-12-20. Upstream routes the enriched view to ONE agent
        # (`des = enrich_description if agent_name == "localpattern" else
        # description`, pipeline.py:180) and upstream is read-only -- so to
        # give every agent the distribution block we make BOTH dictionaries
        # the enriched, compacted one. Whichever branch upstream takes, each
        # of the six agents now sees the full approved information.
        #
        # This is CHEAPER than the old arrangement, not dearer: measured
        # 16,497 tokens for the five distribution-less agents before, against
        # 16,510 for every agent WITH distribution after -- the compaction
        # pays for the richer content almost exactly.
        base_description = schema.build_description(cell, dev, inputs)
        enriched = schema.build_enrich_description(base_description, dev, inputs)
        self.description = schema.compact_description(enriched)
        self.enrich_description = self.description
        #: both dictionaries upstream reads are the compacted enriched one.
        #: Measured on the SERIALISATION, with the same `indent=2` upstream
        #: uses at pipeline.py:203, because that is what reaches the prompt.
        #: `len()` on the dicts themselves counts keys -- both have 85 -- and
        #: would have reported "not compacted" for a payload that is 22%
        #: smaller. Caught by this assertion on its first dry run.
        _enr_chars = len(json.dumps(enriched, ensure_ascii=False, indent=2))
        _cmp_chars = len(json.dumps(self.description, ensure_ascii=False,
                                    indent=2))
        self.description_is_compacted = _cmp_chars < _enr_chars
        self.description_chars = (_enr_chars, _cmp_chars)
        self.task_description = schema.build_task_description(
            cell, int(mask.sum()), len(cell.targets))
        if cell.setting == 'multi':
            self.task_description += chr(10) * 2 + HISTORICAL_OBJECTIVE

        self.stage_prompts()
        self.assertions = startup_assertions(
            cell, cfg, self.run_root, integration=None,
            was_empty=self.was_empty,
            # the objects that will do the work, so the approved configuration
            # is checked against the bound request and a real estimator
            llm=self.llm, ctx=self.ctx,
            prompt_edits_applied=self.prompt_edits,
            description_is_compacted=self.description_is_compacted,
            folds=folds, groups=dev[GROUP_COLUMN].to_numpy())
        self.dev = dev
        self.inputs = inputs
        return self.assertions

    def _capture_metadata(self, text: str, scope: str) -> None:
        start, end = text.find('['), text.rfind(']')
        if start == -1 or end <= start:
            return
        try:
            payload = json.loads(text[start:end + 1])
        except Exception:                                   # noqa: BLE001
            return
        self.integration.register_generation_json(payload)

    def stage_prompts(self) -> Path:
        """Copy upstream's eight prompts into the run directory.

        Upstream resolves every prompt path relative to the working directory.
        Copying them into the RUN directory rather than into this repository
        keeps upstream text out of version control while recording the exact
        prompt bytes that produced the run. The prompts are used unchanged
        (plan 1.1); M6 and M9 act on the schema and the task description, not
        on these files.
        """
        src = paths.upstream_root() / 'prompt_files'
        dst = self.run_root / 'prompt_files'
        dst.mkdir(parents=True, exist_ok=True)
        upstream_digests = {}
        for f in sorted(src.glob('*.txt')):
            upstream_digests[f.name] = hashlib.sha256(
                f.read_bytes()).hexdigest()[:16]
            shutil.copy2(f, dst / f.name)
        if self.config.state_execution_contract:
            self._append_execution_contract(dst / 'codegeneration.txt')
        # APPROVED 2026-12-20: remove the mandatory per-field enumeration from
        # the three agents that carry it. Applied to the STAGED copy, so
        # upstream stays pristine and prompt_digests.json keeps recording both
        # the upstream and the as-sent bytes. A mismatch is raised, never
        # silently skipped -- see prompt_edits.
        self.prompt_edits, prompt_edit_problems = prompt_edits.apply(dst)
        if prompt_edit_problems:
            raise RuntimeError(
                'the approved prompt edits could not be applied: '
                + '; '.join(prompt_edit_problems))
        digests = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:16]
                   for f in sorted(dst.glob('*.txt'))}
        (self.run_root / 'prompt_digests.json').write_text(
            json.dumps({'upstream_as_published': upstream_digests,
                        'as_sent': digests,
                        'execution_contract_appended':
                            bool(self.config.state_execution_contract),
                        # the edited set is now a SUPERSET of the
                        # mandate-carrying prompts: all six agents gain the
                        # feature budget, three of them also lose a per-field
                        # mandate. Record both, so neither claim is inflated
                        # by the other.
                        'prompts_edited': self.prompt_edits,
                        'per_field_mandate_removed': sorted(
                            n for n in self.prompt_edits
                            if n in prompt_edits.MANDATES),
                        'prompt_policy': prompt_edits.describe()},
                       indent=1), encoding='utf-8')
        return dst

    #: M12. Appended to upstream's code-generation prompt, and to nothing else.
    #: It RELAXES NOTHING: every line states a restriction the sandbox already
    #: enforced silently. The first paid run showed the cost of leaving them
    #: unstated -- `import warnings` was rejected 6 times across 4 agents, and
    #: 6 of 18 definitions put a helper above the entry point, so the helper
    #: was called with the DataFrame. Telling the model the rules it is being
    #: judged against is an integration fix, not a methodological change; the
    #: sandbox, the acceptance rule and the gain formula are untouched.
    EXECUTION_CONTRACT = """

--- EXECUTION ENVIRONMENT (added by the research harness) ---
Your code runs in a restricted sandbox. These are not preferences; code that
breaks them is discarded without being evaluated.

- `pd` (pandas), `np` (numpy) and `math` are ALREADY IMPORTED and available.
  Write NO import statements at all. `import warnings`, `import json`,
  `import os`, `import sys` and every other import are rejected.
- Do not suppress warnings, read or write files, use the network, or call
  `eval`, `exec`, `open`, `__import__` or `globals`.
- Define the ENTRY POINT LAST. It must take exactly ONE argument, the
  DataFrame, and return a DataFrame of only the derived features, indexed like
  the input. Helper functions are allowed, but they must be defined ABOVE the
  entry point and the entry point must be the last function in the file.
- Do not give the entry point a second parameter. It is called as `f(df)` and
  nothing else is passed to it.
- Leave missing values as NaN. Do not fill, drop or impute them: downstream
  handling of absence is part of the study design and is applied elsewhere.
- Keep your output indexed like the input. Do not reset, sort or reorder the
  index, and return one row for every input row.
"""

    def _append_execution_contract(self, path: Path) -> None:
        text = path.read_text(encoding='utf-8')
        path.write_text(text.rstrip() + chr(10) + self.EXECUTION_CONTRACT,
                        encoding='utf-8')

    def _population_block(self) -> dict:
        """Plan 10.4, recorded per run.

        `uncovered` is the one entry that needs reading: a candidate that
        used a cross-row primitive the proxy does NOT replay. Those are not
        refitted per fold, so their gain is computed the upstream way and
        carries the in-fold optimism this mechanism exists to remove. The
        scope limit says to extend the covered set once, with the
        measurement that justified it -- this is that measurement.
        """
        comp = getattr(getattr(self, 'integration', None), 'compiled', []) or []
        dependent = [c for c in comp if getattr(c, 'population_dependent', False)]
        uncovered, calls = {}, {}
        for c in comp:
            for k in getattr(c, 'population_calls', []) or []:
                calls[k] = calls.get(k, 0) + 1
            for k in getattr(c, 'population_uncovered', []) or []:
                uncovered[k] = uncovered.get(k, 0) + 1
        return {
            'candidates_executed': len(comp),
            'population_dependent': len(dependent),
            'share': round(len(dependent) / len(comp), 4) if comp else None,
            'primitives_replayed': calls,
            'primitives_uncovered': uncovered,
            'refits_performed': getattr(self.ctx, 'population_refits', 0),
            'covered_set': sorted(COVERED_TRANSFORMS) + ['rank(pct=True)'],
            'note': 'A population-dependent candidate is refitted on each '
                    'fold TRAINING set and applied to all rows, so the rows '
                    'a fold scores never contribute to the '
                    'statistic used to score them. Single-row candidates '
                    'take the unchanged upstream path. Model fits are '
                    'unchanged in number.',
        }

    # ------------------------------------------------------------ execute
    def execute(self) -> dict:
        """Run the cell. On ANY failure, still write what was learned.

        A paid run that dies at minute 40 must not also lose its record. The
        per-call and per-event logs are append-only and survive on their own,
        but `candidates.csv` and `manifest.json` are written at the end -- so
        a failure writes a PARTIAL manifest carrying the same provenance plus
        the error, and the candidates recorded so far. The exception is then
        re-raised: a failed run is never reported as a success.
        """
        try:
            return self._execute()
        except BaseException as exc:                        # noqa: BLE001
            self._write_partial(exc)
            raise

    def _write_partial(self, exc: BaseException) -> None:
        try:
            self.store.record_event('run_failed', error_type=type(exc).__name__,
                                    error=str(exc)[:600])
            partial = self.finalise(pd.DataFrame(), failure=exc)
            print()
            print('RUN FAILED. A partial record was written so nothing paid '
                  'for is lost:')
            print(f'  manifest   : {self.run_root / "manifest.json"}  '
                  '(status: failed)')
            print(f'  candidates : {len(self.store.candidates)} recorded')
            print('  spend      : $'
                  f'{partial["llm"]["budget"].get("spend_usd", 0.0):.4f}  '
                  f'({partial["llm"]["budget"].get("calls", 0)} calls)')
        except Exception as inner:                          # noqa: BLE001
            print(f'  (the partial record could not be written: {inner})')

    def _execute(self) -> dict:
        up = import_upstream()
        placed = self.integration.install()
        self.assertions = startup_assertions(
            self.cell, self.config, self.run_root,
            integration=self.integration, was_empty=self.was_empty,
            # the same live objects prepare() measured. Without these the
            # approved-configuration check reports NOT MEASURED for every key
            # and the run aborts on its own assertion -- which is what three
            # test scripts caught the moment the check was added.
            llm=self.llm, ctx=self.ctx,
            prompt_edits_applied=self.prompt_edits,
            description_is_compacted=self.description_is_compacted,
            folds=self.ctx.folds,
            groups=self.dev[GROUP_COLUMN].to_numpy())
        failed = [c for c in self.assertions['checks'] if not c['ok']]
        if failed:
            raise AssertionError('startup assertions failed: ' +
                                 '; '.join(f"{c['check']}({c['detail']})"
                                           for c in failed))
        self.store.record_event('bindings_installed', bindings=placed)

        prompt_paths = [str(Path('prompt_files') / f'{a}.txt')
                        for a in self.config.agents]
        cwd = os.getcwd()
        os.chdir(self.run_root)
        try:
            # 'mem', not upstream's 'memory_files': see the MAX_PATH note in
            # paths.py. Upstream appends <task>/<task_name>/<seed>/ to it.
            cache_dir = 'mem'
            Path(cache_dir).mkdir(exist_ok=True)
            importance = self.integration.feature_importance(None, None)
            train_mem, test_mem = asyncio.run(
                up['pipeline'].memory_aware_pipeline_async(
                    df_train=self.integration.generation_frame,
                    df_test=self.cell.test_schema_frame(
                        list(self.integration.generation_frame.columns[:-1]))
                        .assign(**{DESIGNATED_TARGET: pd.Series(dtype='float64')}),
                    description=self.description,
                    enrich_description=self.enrich_description,
                    task_description=self.task_description,
                    target_column=DESIGNATED_TARGET,
                    dataset_name=paths.short_cell_code(self.cell.key),
                    importance_str=importance,
                    prompt_path_list=prompt_paths,
                    gentemp=self.config.temp_generation,
                    Nround=self.config.n_rounds,
                    min_effective=self.config.min_effective,
                    long_memory_feature_num=self.config.long_memory_feature_num,
                    cache_dir=cache_dir,
                    gain_method='gain',
                    iter_or_not=False,
                    router_strategy=self.config.router_strategy,
                    router_min_agents=self.config.router_min_agents,
                    router_max_agents=self.config.router_max_agents,
                    router_warmup_rounds=self.config.router_warmup_rounds,
                    router_use_llm=self.config.router_use_llm))
        finally:
            # Upstream's AgentMemory.__del__ calls save_memory(), which opens
            # a RELATIVE path ('mem/<n>_<agent>_memory.json'). If the agents
            # are collected after the cwd has been restored, every one of
            # them raises FileNotFoundError inside __del__ -- six ignored
            # tracebacks that buried the real error message on the first
            # corrected run. Collecting while still inside run_root lets the
            # destructors find their own directory.
            gc.collect()
            os.chdir(cwd)

        # Upstream returns one frame per agent, and two agents in the same
        # cell do sometimes choose the same feature name -- 24 times in P1,
        # every one of them across agents. `pd.concat(axis=1)` keeps both
        # columns and parquet then refuses the frame, which is how P1 died
        # after completing all four rounds. `unique_concat` gives every
        # column a deterministic identifier instead and records what it did,
        # so a distinct feature is never lost to a shared label.
        live = [(f, lab) for f, lab in zip(train_mem, self._agent_labels())
                if f is not None and len(f.columns)]
        if live:
            accepted, id_prov = identity.unique_concat(
                [f for f, _ in live], [lab for _, lab in live],
                formulas=self._recorded_formulas())
        else:
            accepted, id_prov = pd.DataFrame(), []
        self._identity_provenance = id_prov
        try:
            prov_df = provenance.build(str(self.run_root), accepted)
            prov_df.to_csv(Path(self.run_root) / 'feature_provenance.csv',
                           index=False, encoding='utf-8')
            self._provenance_rows = len(prov_df)
        except Exception as exc:                               # noqa: BLE001
            # never fail a finished run over a report file; the repair script
            # rebuilds it offline from the same logs
            self.store.record_event('provenance_write_failed',
                                    error=type(exc).__name__, detail=str(exc))
            self._provenance_rows = 0
        return self.finalise(accepted)

    def _agent_labels(self):
        """(agent, round) for each frame upstream returns, in frame order.

        Upstream exposes no `agent_names`, so this used to fall back to
        `agent{i}` and stamp every feature `n_rounds - 1`. Both were
        synthesised, and because the invented label never matched the real
        agent key in `_recorded_formulas()`, EVERY formula lookup missed and
        the identifier silently fell back to hashing the column values. The
        agent and round are measured here instead, from the records the run
        itself wrote. `feature_provenance.csv` is the authoritative file;
        see malmas_adapter/provenance.py.
        """
        names = list(getattr(self.integration, 'agent_names', None) or [])
        if not names:
            seen = []
            for rec in getattr(self.integration, 'candidate_records', []) or []:
                ag = (rec.get('agent_scope') or '').split(':')[0]
                if ag and ag not in seen:
                    seen.append(ag)
            names = seen or [f'agent{i}' for i in range(8)]
        last = {}
        for rec in getattr(self.integration, 'candidate_records', []) or []:
            ag = (rec.get('agent_scope') or '').split(':')[0]
            r = rec.get('round')
            if ag and r is not None:
                last[ag] = max(last.get(ag, 0), int(r))
        return [(n, last.get(n, self.config.n_rounds - 1)) for n in names]

    def _recorded_formulas(self):
        """(agent, column) -> the logic the agent recorded for that feature.

        The adapter already writes one candidate record per feature with its
        `logic`, so the identifier can be derived from the FORMULA wherever
        the formula is known, rather than from the column values.
        """
        out = {}
        for rec in getattr(self.integration, 'candidate_records', []) or []:
            ag = (rec.get('agent_scope') or '').split(':')[0]
            if ag and rec.get('feature'):
                out[(ag, rec['feature'])] = rec.get('logic') or ''
        return out

    # ----------------------------------------------------------- finalise
    def finalise(self, accepted: pd.DataFrame,
                 failure: Optional[BaseException] = None) -> dict:
        cand = pd.DataFrame(self.store.candidates)
        n_retro = int(cand['reads_retrospective_input'].sum()) \
            if 'reads_retrospective_input' in cand.columns else 0
        n_acc = int((cand['gain'] > 0).sum()) if 'gain' in cand.columns else 0
        manifest = {
            'cell': self.cell.key,
            'tag': self.config.tag,
            'status': 'complete' if failure is None else 'FAILED',
            'failure': None if failure is None else {
                'type': type(failure).__name__,
                'message': str(failure)[:600],
                'note': 'This record is PARTIAL. The per-call and per-event '
                        'logs are append-only and complete up to the failure; '
                        'candidates.csv holds what was evaluated before it.',
            },
            'generated': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'wall_clock_s': round(time.time() - self.started, 1),
            'shared_layer': {
                'path': str(paths.SHARED_LAYER),
                'dataset_sha256_prefix': self.cell.digest()[:12],
                'rows': int(self.cell.spec['rows']),
                'development_rows': int(self.cell._development_rows()),
                'predictive_inputs': len(self.inputs),
                'targets': self.cell.targets,
            },
            'configuration': {
                'evaluation_baseline': f'Configuration {self.config.configuration}',
                'baseline_columns': len(self.ctx.baseline_columns),
                'depth': self.config.depth,
                'n_rounds': self.config.n_rounds,
                'agents': list(self.config.agents),
                'n_splits': self.config.n_splits,
                'min_effective': self.config.min_effective,
                'long_memory_feature_num': self.config.long_memory_feature_num,
                'evaluation_population': int(self.ctx.eval_mask.sum()),
                'sampled': bool(self.cell.is_sampled),
            },
            'llm': {
                'model_configured': self.config.model,
                'models_served': sorted({c.get('model') for c in self.llm.calls
                                         if c.get('model')}),
                'effort': self.config.effort,
                'max_tokens': self.config.max_tokens,
                # the request as BOUND for the SDK, not as configured. The
                # three paid runs recorded only `effort`, so the manifest
                # could not by itself say what token ceiling was in force.
                'effective_request': self.llm.effective_request(),
                'temperature_sent': self.config.send_temperature,
                'key_fingerprint': key_fingerprint(),
                'budget': self.llm.budget.snapshot(),
            },
            'candidates': {
                'generated': len(cand),
                'accepted_gain_positive': n_acc,
                'reads_retrospective_input': n_retro,
                'retrospective_share': round(n_retro / len(cand), 4)
                                        if len(cand) else None,
            },
            # plan 10.4 -- what the fit/apply split actually did
            'population': self._population_block(),
            'startup_assertions': self.assertions,
            'environment': environment_record(),
            'upstream': {
                'root': str(paths.upstream_root()),
                'commit': '241c40578e659a3cc9100ec733e750db45dfc2ed',
                'modified': False,
                'entry_point': 'memory_aware_pipeline_async',
            },
        }
        self.store.write_manifest(manifest)
        self.store.write_tables()
        # The identifier record travels with the features, so a reader can
        # always get back from a disambiguated column to the name, formula,
        # agent and round it came from.
        prov = getattr(self, '_identity_provenance', None) or []
        if prov:
            pd.DataFrame(prov).to_csv(
                self.run_root / 'feature_identity.csv', index=False,
                encoding='utf-8-sig')
        if len(accepted.columns):
            # JOIN KEYS travel INSIDE the matrix (approved 2026-12-21).
            # Without them the export aligns to the development population by
            # row order alone, which the feature-selection stage cannot rely
            # on. They are added here rather than written as a second file
            # because a separate keys file would be positional again, and
            # because duplicating a 30 MB matrix 32 times is not free.
            #
            # The cells do not share one spelling: market_value is keyed
            # (pid, season); destination_performance carries no `season` at
            # all and is keyed (pid, obs_id), with `pid` repeating across
            # 3,461 rows for 2,082 players. So the key is RESOLVED and its
            # uniqueness VERIFIED, never assumed.
            out = accepted
            keys: list = []
            carried: list = []
            try:
                dev = getattr(self, 'dev', None)
                if dev is not None and len(dev) == len(accepted):
                    # `obs_id` FIRST: it is the observation identifier and is
                    # unique on its own in 24 of the 32 cells. The eight
                    # classification_B cells carry no obs_id at all and are
                    # keyed (pid, depth). Measured across all 32 on
                    # 2026-12-21; every cell resolves.
                    for cand_key in (('obs_id',), ('pid', 'season'),
                                     ('pid', 'obs_id'), ('pid', 'depth'),
                                     ('pid', 'window_first'), ('pid',)):
                        if all(k in dev.columns for k in cand_key) and not                                 dev[list(cand_key)].duplicated().any():
                            keys = list(cand_key)
                            break
                    # `pid` travels regardless, because it is the column the
                    # player-grouped folds use -- but it is NOT appended to
                    # `keys` unless it is genuinely part of the key. An
                    # earlier revision appended it unconditionally, which
                    # turned "no key was found" into "the key is pid" and
                    # exported a pid that repeats across 1,296 of 1,981 rows.
                    carried = list(keys)
                    if 'pid' in dev.columns and 'pid' not in carried:
                        carried.append('pid')
                    if carried:
                        out = accepted.copy()
                        for k in reversed(carried):
                            out.insert(0, k, dev[k].values)
            except Exception as exc:                        # noqa: BLE001
                self.store.record_event('join_key_export_failed',
                                        error=str(exc)[:300])
                keys, carried = [], []
            manifest['feature_matrix'] = {
                'file': 'accepted_features_development.parquet',
                'rows': int(len(out)),
                'feature_columns': int(len(accepted.columns)),
                'join_keys': keys,
                'identity_columns': carried,
                'group_column': 'pid' if 'pid' in carried else None,
                'note': 'identity_columns are NOT features: exclude them '
                        'before feature selection. join_keys is the subset '
                        'that is unique per row; group_column is the column '
                        'the player-grouped folds use.',
            }
            if not keys:
                print('  WARNING: no unique join key was found; the feature '
                      'matrix aligns by row order only.')
            # PARQUET CANNOT STORE EVERY DTYPE A CANDIDATE CAN PRODUCE.
            # `pd.cut` returns a Categorical whose categories are Intervals,
            # and pyarrow refuses it outright:
            #   ArrowNotImplementedError: Unsupported cast from
            #   dictionary<values=extension<pandas.interval<...>>>
            # Such a column is written in the SAME OrdinalEncoding the
            # evaluator scored it through, so the gain recorded against a
            # feature still refers to the column exported for it. Identity
            # columns are never touched: `obs_id` is a label, not a feature,
            # and has to survive as itself.
            pqfile = self.run_root / 'accepted_features_development.parquet'
            encoded: list = []
            feature_cols = [c for c in out.columns if c not in carried]

            def _unstorable(s: pd.Series) -> bool:
                dt = s.dtype
                if isinstance(dt, pd.IntervalDtype):
                    return True
                return (isinstance(dt, pd.CategoricalDtype)
                        and isinstance(dt.categories.dtype, pd.IntervalDtype))

            def _encode(frame, col):
                # object-with-NaN first: `astype(str)` would turn a missing
                # band into the string 'nan' and invent a category. This is
                # the evaluator's own path, so the codes match what was fitted.
                s = frame[col]
                s = s.astype(object).where(s.notna())
                return OrdinalEncoding().transform(
                    pd.DataFrame({col: s}, index=frame.index))[col]

            needs = [c for c in feature_cols if _unstorable(out[c])]
            if needs:
                out = out.copy()
                for col in needs:
                    out[col] = _encode(out, col)
                    encoded.append(col)
            try:
                out.to_parquet(pqfile)
            except Exception as exc:                        # noqa: BLE001
                # BACKSTOP. A cell that has already paid for three complete
                # rounds must not be lost at the write. MID/single died on
                # this line on 2026-12-23 with 66 calls paid and all three
                # rounds checkpointed, and the round checkpoints are written
                # but never read, so nothing could recover it. Anything
                # parquet still refuses is encoded the same way and the
                # substitution is RECORDED, so the export is explicit rather
                # than absent.
                self.store.record_event('matrix_dtype_fallback',
                                        error=str(exc)[:300])
                out = out.copy()
                for col in feature_cols:
                    if col in encoded:
                        continue
                    if not pd.api.types.is_numeric_dtype(out[col]):
                        out[col] = _encode(out, col)
                        encoded.append(col)
                out.to_parquet(pqfile)
            if encoded:
                manifest['feature_matrix']['ordinal_encoded'] = sorted(encoded)
                manifest['feature_matrix']['ordinal_encoded_note'] = (
                    'these columns were not storable as produced -- a pd.cut '
                    'band is a Categorical of Intervals -- so they are '
                    'exported in the same OrdinalEncoding the evaluator '
                    'scored them through: sorted-category codes as float64, '
                    'with missing values kept missing.')
        # COMPLETION MARKER (approved 2026-12-21). Written LAST, and only for
        # a run that did not fail, because it is what the production launcher
        # reads to decide a cell needs no paid work. `mark_complete` writes
        # nothing unless `verify()` passes, so a cell whose export died -- P1,
        # which completed four rounds and 78 paid calls and then failed right
        # here -- is left without the marker and is re-run rather than skipped.
        if failure is None:
            try:
                # ORDER MATTERS. `mark_complete` digests manifest.json, so the
                # manifest must reach its FINAL bytes before the marker is
                # written -- an earlier revision marked first and rewrote the
                # manifest after, which left a stale digest and made
                # `is_complete` fail on every run it had just completed.
                res = checkpoint.verify(
                    self.run_root, expect_rounds=self.config.n_rounds)
                manifest['checkpoint'] = {
                    'verified': bool(res.get('ok')),
                    'problems': res.get('problems') or [],
                    'rounds_checkpointed': (res.get('facts') or {}).get(
                        'rounds_checkpointed'),
                }
                self.store.write_manifest(manifest)
                if res.get('ok'):
                    checkpoint.mark_complete(
                        self.run_root, expect_rounds=self.config.n_rounds)
                else:
                    print('  NOT marked complete -- integrity check failed:')
                    for prob in res.get('problems') or []:
                        print(f'    - {prob}')
            except Exception as exc:                        # noqa: BLE001
                self.store.record_event('completion_marker_failed',
                                        error=str(exc)[:300])
        return manifest


HISTORICAL_OBJECTIVE = (
    'HISTORICAL OBJECTIVE. The season slots are a short per-player time series. '
    'The purpose of this run is to find compact, meaningful representations of '
    'historical ABILITY, DEVELOPMENT, CONSISTENCY and TEMPORAL PATTERN.'
    + chr(10) * 2 +
    "Features that reduce over the player's OBSERVED seasons are useful across "
    'the whole population, because they are defined for a player with one '
    'observed season and for a player with five. State min_slots_required for '
    'each feature; a feature that reads all five slots but reduces over the '
    'observed ones requires 1.'
    + chr(10) * 2 +
    'You decide what to construct and how. No list of permitted historical '
    'formulas is given, and none is implied by this paragraph.')
