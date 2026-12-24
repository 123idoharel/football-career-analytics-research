# Checkpointing and resume — the 32-cell production contract

Approved 2026-12-21, before production. The approved methodology is unchanged
by anything here: 3 rounds, 6 agents, at most 10 candidates per agent-round
with no minimum, 200 trees, 5 player-grouped folds, low effort,
`claude-haiku-5-5`, no temperature sent on any call.

## Why this exists

P1 completed four rounds and 78 paid calls, then died at the parquet export.
The directory existed, the logs were intact, and every derived output was
missing. A launcher that reads "done" from a directory's existence would have
skipped it; the $0.2040 would have bought nothing. **Completion is therefore a
verified claim, not an observation that a folder is present.**

## What is written, and when

| when | what | by |
|---|---|---|
| as each call is billed | `logs/api_calls.jsonl` — the spend record | append-only |
| as each candidate is evaluated | `logs/candidates.jsonl` | append-only |
| as each candidate compiles | `definitions/*.py` — executable source | per candidate |
| continuously | `logs/events.jsonl`, `logs/exchanges.jsonl` | append-only |
| **at each round boundary** | `checkpoints/round_<k>.json` | `adapter.py` |
| at the end | `manifest.json`, `candidates.csv`, `feature_provenance.csv`, `accepted_features_development.parquet` | `finalise()` |
| **last, only if verified** | `COMPLETE.json` | `checkpoint.mark_complete` |

Round checkpoints record what the round persisted, the baseline size after it,
candidates recorded so far, definition modules written, and **the paid calls
and spend to that point** — read from the append-only log, so the figure
survives an interruption that never reaches a manifest.

Both the round checkpoint and the completion marker are wrapped so they can
never fail a paid round; a failure is recorded as an event instead.

## The integrity check

`checkpoint.verify()` must pass before `COMPLETE.json` is written. It checks:

* every required artefact is present and non-empty;
* `manifest.json` parses and its status is a success, with no recorded error;
* **`logs/api_calls.jsonl` parses line by line** — a torn line in the spend
  record is the one corruption that must not pass;
* **provenance and the parquet describe the same features** — a parquet that
  opens but holds none of the features the provenance names is a failed export
  wearing a successful one's clothes;
* **the join key the manifest claims is present and unique per row**;
* a cell that persisted features also kept the definition modules that
  reproduce them.

`COMPLETE.json` then stores a SHA-256 and a byte count for every artefact,
including each definition module. `is_complete()` recomputes them, so a file
truncated or rewritten after completion fails the recheck instead of being
inherited as finished.

## Resume

`production_plan.py` is the single authority on what remains; the launcher
hard-codes no cell. A cell is skipped **only** when `is_complete` returns
true, and completion is re-checked immediately before the cell is paid for,
because an earlier interrupted attempt in the same session may have finished
it. Spend is read from the append-only record rather than the launcher's own
arithmetic, so an interrupted cell still contributes its real cost to the
running total.

A cell that did not complete is re-run from the start. Its previous
checkpoints, logs and definitions are preserved and are **not** deleted — the
launcher reports what the earlier attempt cost before starting again. Resuming
*within* a cell is not offered: upstream owns the round loop and its agent
memory, and restarting mid-cell from a round checkpoint would require
reconstructing that state, which is a methodological change rather than a
checkpoint.

## Verified

| scenario | behaviour |
|---|---|
| a genuine completed cell | verifies; marker written; `is_complete` true |
| truncated parquet afterwards | `is_complete` false — "changed size since completion" |
| same-size rewrite of provenance | `is_complete` false — caught by the digest, not the size |
| deleted artefact the marker names | `is_complete` false |
| **the P1 failure mode** | does not verify; **no marker written**; re-run; spend still recoverable (78 calls, $0.2040) |
| provenance naming a feature the parquet lacks | does not verify |
| torn line in the spend record | does not verify |
| 32 production cells | none started, none paid, longest path 229 of 260 characters |

Covered by `tests/t22_checkpoint_and_resume.py` (38 assertions) and, at the
real round boundary, by `tests/t02_offline_end_to_end.py`.

## Storage

Join keys travel **inside** `accepted_features_development.parquet` rather
than in a second file: a separate keys file would be positionally aligned
again, and duplicating a 30 MB matrix across 32 cells is not free. The
manifest's `feature_matrix.join_keys` names them and states that they are
identity columns to exclude before feature selection.
