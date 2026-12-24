# Professional Level Index (PLI): organized project

Made on 2026-12-24. This folder collects the final and current work in one place. Everything here is a **copy**; the originals were not moved or changed.

The PLI gives a football player-season a professional level score from 0 to 100, on the same scale in all 131 leagues. The project builds it in two independent ways and compares them: a classical statistical index, and an index scored by an LLM (Claude Haiku 5.5).

## The three parts

| Folder | What it is | Status |
|---|---|---|
| [`1_CLASSICAL_PLI`](1_CLASSICAL_PLI/README.md) | The statistical index, 427,558 player-seasons | **Final.** Frozen 2026-12-23, `68bd05f4…` |
| [`2_LLM_PLI_VERSION_1`](2_LLM_PLI_VERSION_1/README.md) | First LLM index, 5,634 player-seasons, and its comparison with the classical index | **Final.** Frozen 2026-12-23, `24985fd1…` |
| [`3_LLM_PLI_VERSION_2`](3_LLM_PLI_VERSION_2/README.md) | New sample (V3), revised prompt, 112 reference players | **In progress.** Validation was running when this copy was made; results pending. The full V3 run is **not approved** |

## How they relate

1. Parts 1 and 2 use the same data, player groups and raw metrics. The LLM never sees a classical score, market value, award or player name.
2. Part 2 was compared with part 1 on the same player-seasons. The LLM scores were low and close together.
3. An audit of the version 1 prompt looked for the reasons. Part 3 is the answer: a new sample and a new prompt.
4. **Version 1 and version 2 scores cannot be compared directly**, because prompt, sample and number of calls all change.

## Where to start

- The whole story in one document: [`PLI_METHODOLOGY_AND_EXPERIMENT_HISTORY.md`](1_CLASSICAL_PLI/shared_basis/PLI_METHODOLOGY_AND_EXPERIMENT_HISTORY.md). It was written on 2026-12-24 at about 12:00, so **its section 4 is older than part 3** (prompt, references and validation design changed afterwards).
- The approved plan and the data rules, used by all parts: [`1_CLASSICAL_PLI/shared_basis`](1_CLASSICAL_PLI/shared_basis/).

## Rules for using this folder

- **To run code, use the originals in `pli/`.** The copies are for reading and handover: their imports and paths expect the original layout.
- **`PRIVATE_NAMES/` folders contain real player names or identities. Never send them to the LLM.**
- Each part has a `COPIED_FILES.csv` with the original path, size and SHA-256 of every copied file.
- Paths in the READMEs that start with `pli/` or `PL_…` are original locations in the project root.

---

# Repository integration notes

*Added when this folder was imported into `football-career-analytics-research` on 2026-12-24.
Everything above is Sagi's own documentation and has not been rewritten.*

Imported from `PLI_STEPS-20261224T130906Z-1-001.zip`: **265 of 280 files, 141.0 MB**. The
archive was already a curated copy — the originals in `pli/` were never moved or changed, and
each part carries a `COPIED_FILES.csv` recording the original path, size and SHA-256 of every
file. Those manifests are the provenance record for this folder, and the folder names above are
left exactly as Sagi wrote them so that the paths inside them keep resolving.

## What was left out, and why

| Not imported | Files | Reason |
|---|---:|---|
| `2_LLM_PLI_VERSION_1/code/evaluation/` | 10 | Byte-identical to `1_CLASSICAL_PLI/code/evaluation/` (verified with `cmp`). One copy is kept, in part 1 |
| `1_CLASSICAL_PLI/shared_basis/reference/` | 5 | Already in the repository at [`../reference/`](../reference/), where it is also a live input to the full research. Four files byte-identical; `metric_sets.md` differs only by two leading spaces on line 3 |

Nothing else was dropped. The archive contained no caches, no temporary files, no backups and
no credentials — `code/llm/api.py` reads its key from `PLI_ANTHROPIC_API_KEY` or an external
key file that was never part of the archive.

`3_LLM_PLI_VERSION_2/validation/CODE/` **is** byte-identical to `code/llm_revised/`, and was
deliberately kept: `validation/SETUP.json` attests it by `code_sha256`, so it is the hash-locked
record of what actually ran, not an incidental copy.

## Reading this alongside the rest of the repository

The reference tables this work depends on — `leagues.csv`, `season_windows.csv`,
`identity_exceptions.csv`, `metric_sets.md`, `metric_redundancy.csv` — are in
[`../reference/`](../reference/). They are **not** only handover material: the full research
reads three of them in
[`../../02_feature_engineering/F1_population_and_targets/`](../../02_feature_engineering/F1_population_and_targets/).

The raw Wyscout and Transfermarkt inputs this work was built from are **not** stored in this
repository. See [`../../00_source_data/README.md`](../../00_source_data/README.md) for the
source links and how to obtain them.

## Status at import

Parts 1 and 2 are final and frozen. **Part 3 is in progress** — its prompt validation was
running when the archive was made, so there are no version 2 scores here, and the full V3 run
is not approved. Do not read part 3 as a result.
