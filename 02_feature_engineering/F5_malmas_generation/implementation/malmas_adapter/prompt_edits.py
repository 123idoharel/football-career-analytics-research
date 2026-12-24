# -*- coding: utf-8 -*-
"""Remove the mandatory per-field enumeration from the three agents that have it.

APPROVED 2026-12-20.

**Why.** Three prompts instruct the model to emit features for EVERY field:

    unaryfeature    "- For each processable field, generate 1-2 derived features."
    localpattern    "- For each field, recommend 1-2 transformed features."
    localtransform  "- For each field, recommend 1-2 transformed features."

With 85 fields that is 85-170 JSON objects in a single response. Measured in
paid run 2: `unaryfeature` returned 82 groups / **164 features** and survived
at 19,501 output tokens; `localpattern` and `localtransform` hit exactly
24,000 and truncated, **twice each**. The three group-based agents returned
14-20 groups and never came close.

This is the ROOT CAUSE of the truncation, and it is not a thinking problem:
`localpattern`'s final call produced ~16,079 tokens of TEXT and was still
incomplete, so even at zero thinking 170 features would not fit. `effort=low`
reduces thinking; only this removes the requirement that caused the overrun.

**What replaces it.** Not a cap -- a cap was explicitly ruled out, and the
instruction here deliberately sets no number. The requirement to cover every
field is replaced with a requirement that each feature be worth having. The
agent's specialisation, its output format and its access to the full field
dictionary are untouched.

**How.** Upstream's prompt files are read-only. The runner already copies all
eight into the run directory and records both the upstream and the as-sent
digest in `prompt_digests.json`; these edits apply to that copy, so the
provenance of every byte sent remains recorded and upstream stays pristine.
An edit that does not match is reported, never applied silently -- a prompt
that changes upstream must not be edited on a guess.
"""
from __future__ import annotations

from pathlib import Path

NL = chr(10)
from typing import Dict, List, Tuple

#: The replacement. It removes the per-FIELD obligation and says what to do
#: instead, in the register of the surrounding prompt. No count, no ceiling.
_MEANINGFUL = (
    '- Generate derived features only where they are genuinely informative '
    'for the stated objective. Do NOT work through the field list '
    'mechanically: a transformation applied to a field for which it carries '
    'no professional meaning is worse than no feature at all. Cover the '
    'fields where your specialisation has something to contribute, and say '
    'nothing about the rest. There is no required or maximum number of '
    'features -- report as many as are worth reporting, and no more.'
)

#: agent file -> the exact line to replace. Written with the real en-dash
#: (U+2013) that upstream uses, so a mismatch is a genuine upstream change
#: rather than a transcription slip.
MANDATES: Dict[str, str] = {
    'unaryfeature.txt':
        '- For each processable field, generate 1–2 derived features.',
    'localpattern.txt':
        '- For each field, recommend 1–2 transformed features.',
    'localtransform.txt':
        '- For each field, recommend 1–2 transformed features.',
}


#: The literal heading the budget block introduces. Startup verifies the
#: STAGED BYTES for it, so an agent prompt that lost the budget -- because
#: upstream's text changed and the edit refused, or because anything else
#: touched the staged copy -- cannot reach a paid call uncapped.
BUDGET_MARKER = '## FEATURE BUDGET AND PRIORITISATION'

#: Approved 2026-12-21. Appended to every one of the six agent prompts.
#:
#: The measured case for it: upstream persists at most `top_k` features per
#: agent per round (P1 observed a maximum of 4), so `crosscompositional`
#: generating 56 candidates in round 0 had 52 of them evaluated at full price
#: and discarded. 63% of P1's pool was normalisations and per-90 rates, and
#: 46% of it near-duplicated itself at |corr| > 0.95.
#:
#: ORDER is load-bearing. The cap keeps the agent's first ten as the agent
#: wrote them, because gain is unknown before the evaluation the cap exists to
#: avoid. In P1 -- where no agent was ever asked to prioritise -- 14 of the 45
#: locatable persisted features came after position 10, and their median gain
#: EXCEEDED the median of all persisted features. So the instruction has to
#: ask for ordering explicitly, not merely for fewer.
AGENT_PRIORITISATION = (
    NL * 2
    + BUDGET_MARKER + NL * 2
    + 'Return **at most 10** derived features. There is NO MINIMUM. If you '
      'have three ideas worth reporting, return three -- do not add '
      'transformations to fill the allowance.' + NL * 2
    + 'ORDER YOUR FEATURES BY PROMISE, strongest first. Only the first ten '
      'are evaluated, so the order you choose is the selection you are '
      'making. Put the feature you most believe in at position one.' + NL * 2
    + 'Prioritise, in your own specialisation:' + NL
    + '- features that capture something professionally meaningful about a '
      'player, not an arithmetic rearrangement of a column;' + NL
    + '- DIVERSE constructions -- a set that measures different things beats '
      'a set of variants on one thing;' + NL
    + '- information not already available in the baseline.' + NL * 2
    + 'Avoid:' + NL
    + '- mechanical variations (the same quantity normalised three ways, or '
      'the same ratio per-90 and per-appearance and per-match);' + NL
    + '- near-duplicates of each other or of an input column;' + NL
    + '- padding a family that is already well covered.' + NL * 2
    + 'A short, sharp, varied list is the goal. Quality and variety over '
      'volume.' + NL * 2
    + '## COLUMN NAMES ARE LITERAL' + NL * 2
    + 'Each concept in the schema carries "exact_columns": the real column '
      'names. Index the frame with those strings copied character for '
      'character -- spaces, commas, percent signs and capitals included.' + NL
    + 'Correct:  df["Exits per 90_s1"], df["Save rate, %_s1"]' + NL
    + 'WRONG:    df["Exits_per90_s1"], df["Save_rate_pct_s1"]' + NL * 2
    + 'A sanitised name is not a different spelling of a real column, it '
      'is a column that does not exist. If your code guards a missing '
      'column by returning NaN, the feature becomes null for every row '
      'and is rejected -- so the idea is lost to a typo. Do not '
      'normalise names, and do not invent one that no concept lists.'
)



def staged_without_budget(prompt_dir) -> list:
    """Which of the six agent prompts, as staged on disk, lack the budget.

    Static metadata cannot answer this: `describe()` reports what the module
    INTENDS, and the whole failure mode here is a staged file that does not
    match the intention. Only the bytes that will be sent can answer it, so
    this reads them.
    """
    from pathlib import Path as _P
    missing = []
    for name in AGENT_FILES:
        path = _P(prompt_dir) / name
        if not path.exists():
            missing.append(f'{name} (not staged)')
            continue
        if BUDGET_MARKER not in path.read_text(encoding='utf-8'):
            missing.append(name)
    return missing


#: the six agent prompts the budget is appended to -- every agent, so no
#: specialisation is silently exempted
AGENT_FILES = ('unaryfeature.txt', 'localpattern.txt', 'localtransform.txt',
               'crosscompositional.txt', 'aggregationconstruct.txt',
               'temporalfeature.txt')


def apply(prompt_dir: Path) -> Tuple[List[str], List[str]]:
    """Rewrite the staged prompts. Returns (edited, problems)."""
    edited: List[str] = []
    problems: List[str] = []
    for name, mandate in MANDATES.items():
        path = Path(prompt_dir) / name
        if not path.exists():
            problems.append(f'{name}: not staged')
            continue
        text = path.read_text(encoding='utf-8')
        n = text.count(mandate)
        if n != 1:
            problems.append(
                f'{name}: expected the per-field mandate exactly once, '
                f'found {n}. Upstream text has changed; the edit was NOT '
                'applied and the prompt is unmodified.')
            continue
        path.write_text(text.replace(mandate, _MEANINGFUL), encoding='utf-8')
        edited.append(name)

    # the feature budget and the prioritisation instruction, on every agent
    #
    # A prompt whose mandate edit FAILED is left completely alone, budget
    # included. If upstream's text has changed under us we do not know what we
    # are looking at, and appending to it would be editing on a guess -- the
    # same principle that makes the mandate replacement refuse rather than
    # approximate.
    failed = {n.split(':')[0] for n in problems}
    for name in AGENT_FILES:
        if name in failed:
            continue
        path = Path(prompt_dir) / name
        if not path.exists():
            problems.append(f'{name}: not staged (budget NOT applied)')
            continue
        text = path.read_text(encoding='utf-8')
        if BUDGET_MARKER in text:
            continue                      # idempotent
        path.write_text(text + AGENT_PRIORITISATION, encoding='utf-8')
        if name not in edited:
            edited.append(name)
    return edited, problems


def describe() -> dict:
    """What went into the manifest, so a run records its own prompt policy."""
    return {
        'per_field_mandate_removed_from': sorted(MANDATES),
        'replacement': _MEANINGFUL,
        'feature_count_cap': 10,
        'prioritisation_instruction_applied_to': sorted(AGENT_FILES),
        'rationale': ('measured root cause of truncation in paid run 2: '
                      '85 fields x 1-2 features = 85-170 JSON objects; '
                      'localpattern emitted ~16,079 text tokens and was '
                      'still incomplete at the 24,000 ceiling'),
    }
