# -*- coding: utf-8 -*-
"""Run configuration. Every value here is an approved plan parameter."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class RunConfig:
    cell: str
    tag: str = 'pilot'

    # -- upstream parameters, plan section 1.4, unchanged ------------------
    n_rounds: int = 3
    #: Approved 2026-12-21. At most this many candidate features from one
    #: agent in one round reach EVALUATION. There is no minimum -- an agent
    #: with three good ideas returns three. P1 measured the reason: upstream
    #: persists at most `top_k` per agent-round (observed 4), so
    #: `crosscompositional` generated 56 in round 0 to have 4 kept, and 46% of
    #: the pool near-duplicated itself at |corr| > 0.95.
    max_candidates_per_agent_round: int = 10
    #: Target rows for the internal evaluation sample on cells large enough to
    #: be sampled. Approved 2026-12-21: 10,000 (was 20,000). Measured cost of
    #: the change on market_value/DEF/multi: -20%.
    evaluation_sample_rows: int = 10_000
    min_effective: int = 2
    long_memory_feature_num: int = 4
    n_splits: int = 5
    router_strategy: str = 'hybrid'
    router_use_llm: bool = False
    router_warmup_rounds: int = 1
    router_min_agents: Optional[int] = None
    router_max_agents: Optional[int] = None
    #: APPROVED 2026-12-20, down from upstream's 500. This is a
    #: METHODOLOGICAL change, not a free optimisation, and the documentation
    #: says so: replaying 30 real candidates from paid run 1, 200 trees
    #: preserved 25 of 30 accept/reject decisions (83%, gain correlation
    #: 0.776) and FLIPPED 5. Features moved from +0.00450 to -0.00015.
    #: Measured runtime gain 1.84x-2.47x per candidate across four real
    #: cells. The research position is that ~2.2x is worth 83% concordance;
    #: it is a position, openly taken, not a neutral tuning.
    #: 3 folds was tested and REJECTED: gain correlation -0.744, i.e. the
    #: signal inverts on 553 rows. n_splits stays at 5.
    xgb_n_estimators: int = 200
    xgb_learning_rate: float = 0.02
    xgb_max_depth: int = 6

    # -- temperatures: upstream's values, sent only if the model accepts them
    temp_generation: float = 1.0
    temp_code: float = 0.2
    temp_conceptual: float = 0.6
    send_temperature: bool = False

    # -- this branch's adaptations ----------------------------------------
    configuration: str = 'B'          # M10, plan section 6.3
    depth: Optional[int] = 5          # multi cells; None in single
    agents: tuple = ('unaryfeature', 'crosscompositional', 'aggregationconstruct',
                     'temporalfeature', 'localtransform', 'localpattern')

    # -- LLM and budget ----------------------------------------------------
    model: str = 'claude-haiku-5-5'
    #: APPROVED 2026-12-20, down from 'medium'. Thinking was measured at
    #: 38-61% of all output tokens in paid run 2 (48% at 3.0 chars/token),
    #: and output is 81% of spend, so this is the largest single cost lever.
    #: It is NOT a truncation fix: localpattern's final call emitted ~16,079
    #: tokens of TEXT and was still incomplete, so even zero thinking would
    #: not have fitted 170 features into 24,000. The truncation fix is the
    #: removal of the per-field mandate. Its effect on feature quality is
    #: UNMEASURED and is the revised pilot's primary open question.
    effort: str = 'low'
    #: Shared between THINKING and text on this model, which is the single
    #: thing the first paid run got wrong. At 8000, adaptive thinking at
    #: effort=medium consumed 78% of the output budget: 22 of 53 responses were
    #: truncated mid-JSON and 8 returned no text at all. The longest TEXT
    #: actually emitted was ~4,100 tokens and the largest thinking burst filled
    #: the whole 8,000, so 24,000 leaves room for both with margin. The model
    #: supports 128K output, and unused budget is not billed -- only tokens
    #: actually generated are.
    #:
    #: This value REQUIRES streaming. The SDK refuses a non-streaming request
    #: above max_tokens = 21,333 (3600 * max_tokens / 128_000 > 600 s), and
    #: run 2 died on its first call because of it -- client-side, $0.0000
    #: billed. llm.py streams; t12 asserts that the request we build still
    #: reaches the wire, so changing either without the other is caught.
    #:
    #: HELD AT 24,000 for the revised pilot by explicit instruction
    #: (2026-12-20), rather than cut to the 16,000 that was proposed. The
    #: point is to MEASURE actual consumption under the revised prompts and
    #: effort=low before narrowing the budget. Unused budget is not billed,
    #: so the only cost of the wider ceiling is the size of a truncation if
    #: one still occurs -- and an identical request is now refused for free
    #: rather than re-billed, which bounds that exposure to one occurrence.
    max_tokens: int = 24000

    #: Parallel fold fitting (approved 2026-12-20). Measured on 12 cores,
    #: PER CANDIDATE with the baseline cached -- the cost that repeats:
    #: classification_A/MID/single 8.7s -> 4.8s (1.81x), market_value/DEF/multi
    #: 33.8s -> 22.5s (1.50x), destination_performance/DEF/multi 225.2s ->
    #: 87.4s (2.58x) -- the grid's most expensive cell gets the BEST gain.
    #: BIT-IDENTICAL to sequential in every case (t14, atol=0).
    #: The gain does not track row count; it tracks how expensive one fit is
    #: (4.505 / 2.253 / 1.740 s per fit sequential), as fixed per-fit overhead
    #: setting the ceiling on parallel efficiency would predict.
    #: Bounded at 5 on purpose: each worker holds its own design matrix, and
    #: the measured peak process working set is 994 MB at this setting (the
    #: 2-115 MB tracemalloc figures could not see XGBoost's native C++).
    #: Set fit_workers=1 to restore exactly sequential behaviour.
    fit_workers: int = 5
    fit_n_jobs: int = 2
    #: M12: append the execution contract to upstream's code prompt. It states
    #: restrictions the sandbox already enforced; it relaxes nothing. Set False
    #: to reproduce the first paid run's behaviour exactly.
    state_execution_contract: bool = True
    max_calls: int = 200
    max_spend_usd: float = 2.00
    max_calls_per_agent_round: int = 12

    # -- execution ---------------------------------------------------------
    candidate_timeout_s: int = 120
    seed: int = 42
    dry_run: bool = False


#: The approved configuration, as the user approved it on 2026-12-20.
#:
#: This exists because `RunConfig`'s defaults were NOT the single authority
#: they looked like: `run_malmas.py` declared `--effort` with its own default
#: of 'medium', which silently overrode `RunConfig.effort='low'` on every run
#: that did not pass the flag -- which is every run, because the launcher
#: never passed it. The first p1c pilot therefore ran, and was billed, at
#: medium effort while the launcher's banner read 'low', because the banner
#: read RunConfig and the run read argparse. Two sources of truth that
#: disagreed, and nothing compared them.
#:
#: `verify_effective()` compares this to what the ADAPTER and the EVALUATOR
#: actually hold -- the kwargs bound for the SDK and the parameters on a real
#: estimator instance -- not to these defaults. A live run whose effective
#: configuration differs is refused.
APPROVED = {
    'model': 'claude-haiku-5-5',
    'effort': 'low',
    'max_tokens': 24000,
    'streaming': True,
    'xgb_n_estimators': 200,
    'n_splits': 5,
    'fit_workers': 5,
    'fit_n_jobs': 2,
    'per_field_mandate_removed': True,
    'compacted_schema': True,
    'gain_rule': 'gain > 0',
    'send_temperature': False,
    # NOTE: `n_rounds` is deliberately NOT here. APPROVED holds settings that
    # must be identical on EVERY run; the round count is a per-stage
    # parameter that the launcher sets (3 for both remaining stages) and that
    # offline tests legitimately set to 1 or 2. Putting it here made every
    # short test run report an approval violation, which is noise, not
    # safety. Its authority is `run_pilot.ps1`, asserted by t13.
    'max_candidates_per_agent_round': 10,
    'evaluation_sample_rows': 10_000,
    'agents': 6,
    'prioritisation_instruction': True,
}


def approved_mismatches(effective: dict) -> list:
    """Return one line per approved key whose effective value differs.

    Keys absent from `effective` are reported as missing rather than passed:
    an assertion that silently skips what it cannot see is the defect this
    whole mechanism exists to prevent.
    """
    out = []
    for key, want in sorted(APPROVED.items()):
        if key not in effective:
            out.append(f'{key}: NOT MEASURED (expected {want!r})')
        elif effective[key] != want:
            out.append(f'{key}: effective {effective[key]!r} != approved {want!r}')
    return out
