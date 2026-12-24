# Handoff to the LLM SELECT session

Written 2026-12-22, while MALMAS is still running `destination_performance`.
The session split is: **MALMAS session** owns `runs/` and this `outputs/malmas/`
tree; the **LLM SELECT session** owns `outputs/selection/`. Neither writes
into the other's tree.

## What is ready now

24 of 32 cells, complete and integrity-verified. Start at `REGISTRY.csv`.

| objective | code | cells | features |
|---|---|---|---|
| classification_A | `cA` | 8 of 8 | 427 |
| classification_B | `cB` | 8 of 8 | 432 |
| market_value | `mv` | 8 of 8 | 530 |
| destination_performance | `dp` | **0 of 8 — still running** | — |

Per cell, in `malmas/<obj>/<POS>_<set>/`: `features.parquet` (every row of the
complete development population), `provenance.csv` (one row per materialised
feature: meaning, formula, agent, round, gain, source columns, history depth),
`defs/*.py` (the code as it ran), `manifest.json`, `candidates.csv`,
`feature_identity.csv`, `COMPLETE.json`.

Verified for all 24: feature counts match the registry, provenance covers every
materialised feature, the join key is present and unique, `pid` is available,
no feature is all-null or constant, and every `implementation` file exists.

## Three things that will bite you

**1. Identity columns are not features.** They differ per cell, which is why
`REGISTRY.csv` records them in `identity_columns` and `join_keys` rather than
leaving them to be guessed:

| cells | join key |
|---|---|
| most | `obs_id` |
| all 8 `cB` | `pid` + `depth` — these carry **no `obs_id` at all** |
| `cA/DEF_s` | `pid` — single-season, so `pid` is unique there |

Read them from the registry. Do not hardcode `obs_id`.

**2. `pid` travels in every export even when it is not part of the key**,
because it is the column the player-grouped folds group on. Any selection step
that resamples, cross-validates or computes a null **must group by `pid`**, or
it will leak the same player across folds. The statistical proposal already
depends on this: its null shuffles **between players, not within**.

**3. `provenance_source` is not decoration.** The runs' own
`feature_provenance.csv` covered only 1,005 of the 1,389 materialised features;
this tree's `provenance.csv` closes that gap and records how each row was
recovered (`run_provenance` 1,005 / `candidate_record` 341 /
`disambiguated_duplicate` 43, 0 unresolved). If you regenerate provenance from
the run directories yourself, you will silently lose 384 features' metadata.
Use `provenance.csv` from this tree.

## Where selection results go

    outputs/selection/<method>/<obj>/     llm_select | statistical | hybrid
                                          cA | cB | mv | dp

These directories exist and are empty. Keep the short codes: MAX_PATH is a live
constraint here (the project sits 174 characters deep, leaving 86), and the
first export attempt failed outright at 263 characters.

## State of each methodology

This session is named for the first of the three, because it is the only one
that can start now; it owns all three as they unblock.

- **LLM SELECT** — not designed. Nothing exists but the output directories.
  Needs a design approved before any paid call, under the same key discipline
  as MALMAS: process-scoped `MALMAS_ANTHROPIC_API_KEY` (or its own variable)
  via a hidden prompt, passed explicitly to the client, never written to
  source, config, logs, manifests or artefacts; never alter Claude Code's own
  auth or set `ANTHROPIC_API_KEY` globally; explicit spend and call ceilings.
- **Statistical** — methodology proposed, not implemented, and **waiting on the
  classical session**. The proposal replaces `F > 0.4` (which passes 71.3% of
  pure noise) with `eta^2 >= 0.01` + `|rho| >= 0.10` + `|Cliff d| >= 0.147`,
  passing 2-of-3. See the `classification-feature-selection-proposal` memory.
- **Hybrid** — depends on both of the above.

## The one coupling point between the sessions

When a `dp` cell finishes and verifies, the MALMAS session re-runs
`implementation/export_for_selection.py`. It overwrites only the cells it
exports and leaves the rest alone, so it is safe to run while selection work is
in progress — but a selection run that has already consumed `cA`/`cB`/`mv` will
not see `dp` until it is re-run. Design for all four objectives; execute on the
three that are ready.

## Standing constraints that carry over

- **Nothing modifies `runs/`.** It is the original MALMAS output and all 24
  cells still pass their per-artefact SHA-256 check. Preserve every pilot
  artefact too.
- Do not change the approved MALMAS methodology (3 rounds, 6 agents, 10
  candidates per agent-round, 200 trees, 5 player-grouped folds, low effort).
- No noise-based candidate rejection. No generated-feature dependencies.
- Club Tier stays a documented retrospective limitation; no independent
  club-ranking methodology.
- Shared raw datasets are not modified.
- No paid execution without explicit approval, and not launched by Claude.
