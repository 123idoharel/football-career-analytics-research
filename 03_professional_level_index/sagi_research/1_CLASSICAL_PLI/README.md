# Part 1: classical PLI

**Status: final.** Active version v1 with four position groups (GK, DEF, MID, FWD), frozen 2026-12-23.
`classical_sha256 = 68bd05f42e02ee12ccb562137fbb11ce5294191e27f7e5f51f420b3c9705525d` ([`FREEZE.json`](model_files/FREEZE.json))

## How the score is made

| Step | What happens | Code in `code/classical/` |
|---|---|---|
| 2.1 | Transform the raw metrics and set their direction | `step2_1_indicators.py` |
| 2.2 | Standardise within league, season and position; combine into ability blocks (3 for GK, 8 for the others) | `step2_2_blocks.py`, `step2_2_blocks_draft.py`, `step2_2_diag_volume_vs_efficiency.py` |
| 2.3 | Pull scores based on few minutes towards the average | `step2_3_reliability.py` |
| 2.4 | Add league strength, estimated from players who change league | `step2_4_context.py` |
| 2.5 | Weight the blocks and select the configuration | `step2_5_weights.py`, `composite.py` |
| 2.6 | Map to 0-100 with a 90% interval | `step2_6_mapping.py` |
| 2.7 | Freeze and score everyone | `step2_7_freeze_score.py` |

`build_population.py`, `config.py` and `phase1.py` (in `code/`) build the data, player groups and samples. `code/evaluation/` evaluates both indices; its outputs are in [part 2](../2_LLM_PLI_VERSION_1/README.md).

## Final decisions

Full log: [`CLASSICAL_DECISIONS.md`](CLASSICAL_DECISIONS.md).

- **Four groups.** An eight-group version (v2) was built and archived on 2026-12-20 (A1).
- **League strength:** league × period offsets (C3) for DEF, MID and FWD; tier offsets (C1) for goalkeepers (D17), because goalkeeper league offsets rested on too few league changers.
- **Weights:** football prior (W2), chosen by a rule fixed in advance (D15).
- **0-100 scale:** four anchor points per position (D16), for example 52.5 for the median regular and 67.5 for the median tier 1 regular.

[`PHASE2_SUMMARY.md`](PHASE2_SUMMARY.md) describes the first freeze below its update box; its goalkeeper numbers are superseded.

## Data and player groups

- 427,558 player-seasons, 111,935 players, 131 leagues, seasons 2015-2025.
- Each player belongs to one group: development 67,073 players (fitting), calibration 22,324 (0-100 mapping), evaluation 22,538 (testing only).
- Source: [`PHASE1_REPORT.md`](shared_basis/data/PHASE1_REPORT.md).

## Main results

| Median score by tier | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| DEF | 64.9 | 57.6 | 54.7 | 50.9 | 48.5 | 46.1 | 43.6 | 40.6 |
| MID | 64.3 | 56.1 | 54.0 | 50.5 | 48.0 | 45.7 | 43.0 | 41.0 |
| FWD | 62.1 | 54.4 | 51.7 | 49.7 | 47.8 | 45.4 | 42.7 | 40.7 |
| GK | 53.5 | 47.2 | 50.5 | 46.2 | 39.6 | 40.1 | 37.9 | 35.8 |

Development and calibration players, from [`STEP_2_7_REPORT.md`](model_files/2.7/STEP_2_7_REPORT.md). 52 player-seasons have no score.

**Weak point:** goalkeeper scores are imprecise (median 90% interval 46 points in the evaluation), so report them separately.

## Folders and original paths

| Here | Content | Original |
|---|---|---|
| `CLASSICAL_DECISIONS.md`, `PHASE2_SUMMARY.md` | Decisions and summary | `PL_CLASSICAL_DEVELOPMENT_STEP/` |
| `model_files/2.1` to `2.7`, `FREEZE.json` | Frozen parameters, step reports; **final scores: `2.7/PLI_CLASSICAL.parquet`** | `PL_CLASSICAL_DEVELOPMENT_STEP/` |
| `code/` | Code | `pli/`, `pli/classical/`, `pli/evaluation/` |
| `shared_basis/` | Plan, data rules, history, article flaws register | project root (the root `README.md` is renamed `ORIGINAL_HANDOVER_README.md`) |
| `../../reference/` | Leagues, tiers, metric sets, identity rules. **Not duplicated here** — the repository already carries this set at `03_professional_level_index/reference/`, where it is also a live input to the full research | `reference/` |
| `shared_basis/data/` | Player groups, data reports and hashes | `pli/data/` |
| `PRIVATE_NAMES/` | Scores with player names | `PLAYER_SCORES/` |

Every single file: [`COPIED_FILES.csv`](COPIED_FILES.csv).

`PLI_FLAWS_REGISTER.md` lists the article flaws as they were at the 2026-12-23 baseline. Its "OPEN" labels were not updated after the article was rewritten.

## Not copied

| File | Size | Why |
|---|---|---|
| `PL_CLASSICAL_DEVELOPMENT_STEP/2.1/INDICATORS_T.parquet` | 98 MB | Intermediate, rebuilt by the code |
| `PL_CLASSICAL_DEVELOPMENT_STEP/2.2/BLOCK_SCORES.parquet` | 40 MB | Intermediate |
| `PL_CLASSICAL_DEVELOPMENT_STEP/2.3/SHRUNK_BLOCKS.parquet` | 28 MB | Intermediate |
| `pli/data/POPULATION.parquet` | 86 MB | Input data for all parts, contains names |
| `pli/data/PERCENTILES.parquet` | 63 MB | Only used by an LLM test in version 1 |
| `_v2_archive/`, `_v1_archive*/`, `GK_FIX_candidate/` | | Archived or superseded |
| `awards/` | 0.3 MB | Input for the awards check, contains names |
