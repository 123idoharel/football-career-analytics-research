# Path configuration

**Read this before running any script in this repository.**

## The scripts will not run from a clone unchanged

Every implementation script in both studies resolves its inputs from an **absolute path
constant** pointing at the original local workspace, declared near the top of the file:

```python
ROOT = r"C:\Users\<user>\OneDrive\...\Full Project\Final Data"
```

or, in the first paper's scripts:

```python
BASE = r"C:\Users\<user>\OneDrive\...\Full Project\Final Data"
```

These constants are **preserved exactly as approved**. They were not rewritten when the
repository was staged, because the implementations are frozen research artefacts and
editing them would break the correspondence between the code here and the code that
produced the recorded results.

To run a script, set that one constant to your own checkout, or to a workspace laid out as
described below. Nothing else needs to change.

## What the constant must point at

The scripts expect a workspace root containing:

| expected under `ROOT` | provided in this repository at |
|---|---|
| `Combined Data_2026-09-01/` | **not in this repository** — obtain from the professional match-performance source in [`00_source_data/README.md`](00_source_data/README.md) |
| `Values_Transfers_Injuries/transfers.csv` | **not in this repository** — obtain from the market value and transfer history source in [`00_source_data/README.md`](00_source_data/README.md) |
| `Values_Transfers_Injuries/injuries.csv` | **not in this repository** — same source as above |
| `tiers/league_tiers.csv`, `tiers/youth_tiers.csv` | `00_source_data/reference/` |
| `_seasons_dates_mapping/map_season_windows.csv` | `00_source_data/reference/` |
| `research/career_population_scope_audit/data/verify_q1_player_level.csv` | `00_source_data/reference/` |
| `research/academic_research/full_research/professional_level/HANDOVER_SAGI/reference/` | `03_professional_level_index/reference/` |

The simplest approach is a thin shim directory that mirrors those expected names as
symbolic links or junctions into this repository, then pointing `ROOT` at the shim.

> Note the last row: Stage 1 of the full research reads `leagues.csv`, `season_windows.csv`
> and `identity_exceptions.csv` from the professional-level index reference directory. That
> directory is a **live dependency of the full research**, not only handover material.

## Interpreter invocation

Scripts are run with an isolated interpreter:

```
python -X utf8 -I -W ignore <script.py>
```

`-I` isolates `sys.path`, so an entry-point script must insert its own directory before
importing a sibling module. The staged scripts already do this where required; if you add
one, it needs the same.

`-X utf8` matters: several evidence tables and feature names contain non-ASCII characters
(metric names with `%`, accented player names), and the default Windows code page will
mangle them.

## Git LFS

Large research data is stored in Git LFS. Install it before the first clone or pull:

```
git lfs install
```

Without it, `*.parquet`, `*.joblib`, `*.npz` and the two large source CSVs will appear as
small text pointer files rather than data, and every script reading them will fail with a
parse error rather than a missing-file error. If a dataset looks like a ~130-byte text file
beginning `version https://git-lfs.github.com/spec/v1`, LFS has not fetched it.

Selective fetching, to avoid pulling all of it:

```
GIT_LFS_SKIP_SMUDGE=1 git clone <url>
cd football-career-analytics-research
git lfs pull --include="02_feature_engineering/F9_final_vectors_and_comparison/**"
```

## Long paths on Windows

Some staged paths are deep. If you check out on Windows, enable long-path support once:

```
git config --global core.longpaths true
```

Without it, checkout can fail on the deeper evidence directories with a "Filename too long"
error.

## Do not run git inside a cloud-synced folder

The original workspace sits inside OneDrive. Cloning this repository into a synced folder
risks the sync client corrupting `.git` mid-operation. Clone to a local path outside any
sync root.
