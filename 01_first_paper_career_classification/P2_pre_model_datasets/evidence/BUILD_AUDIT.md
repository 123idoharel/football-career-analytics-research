# Pre-model RAW dataset build — audit report

**SHARED PRE-MODEL DATA BUILD COMPLETE.** 16 RAW candidate datasets generated from the
frozen specification. No model trained, no feature selection run, no temporal adjustment
applied, no population or target definition altered.

| | |
|---|---|
| Build started | 2026-10-06 14:50:53 |
| Build finished | 2026-10-06 14:54:10 |
| Build script | `research/academic_research/scripts/build_pre_model_raw_datasets.py` |
| Output directory | `research/academic_research/data/pre_model_raw/` |
| Files written | 16 modelling CSVs + `FEATURE_MANIFEST.csv` + `DATASET_MANIFEST.csv` + this report |
| Determinism | no randomness, no sampling; re-running replaces the outputs in place |

---

## 1. Sources used

| Role | Path | Verification |
|---|---|---|
| Authoritative **X** specification | `research/academic_research/PRE_MODEL_RESEARCH_DESIGN.md` | frozen v4, sha1 `40fabf184500b3f3` |
| Authoritative **Y** specification | `research/academic_research/POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` | frozen `Q1`, sha1 `27f8db1457da7d1b` |
| Canonical **Q1** target artefact | `research/career_population_scope_audit/data/verify_q1_player_level.csv` | sha1 `01aa7533fad8d7d1`, 2,101 rows |
| Combined Data | `Combined Data_2026-09-01/` | 88 league-season files (8 competitions x 11 seasons) |
| Tier mapping | `tiers/league_tiers.csv` | Top Five = 1, Eredivisie/Primeira/Championship = 2 — verified |
| Reused consolidation logic | `C:\ml_work\mv_panel\s2d2_rebuild.py` lines 86–240 | Part-A/A6 families and the percentage volume-partner map, reimplemented at the player x Research-Season grain with the four corrections of spec §10.3 |

## 2. Q1 identity and count verification

| | Expected | Found | |
|---|---:|---:|---|
| N | 2101 | 2101 | OK |
| Superstar | 74 | 74 | OK |
| Elite | 374 | 374 | OK |
| Regular | 1653 | 1653 | OK |

2,101 unique `wyscout_id`, no duplicates. The build stops if these disagree.

## 3. Research-Season rebuild

| Check | Result |
|---|---|
| Universe qualifying rows for the Q1 population | 16544 |
| Players with qualifying universe rows | 2101 / 2,101 |
| Qualifying rule | >= 450 domestic league minutes inside the 8-competition universe |
| Every Q1 player has >= 6 Research Seasons | yes — asserted |
| Consolidated player x Research-Season rows | 16369 |
| Research Seasons built from >1 league-season row | 175 |
| Research Seasons spanning both tiers | 64 |

**Research time is not calendar time.** Research Seasons are consecutive *qualifying
observations*; adjacent Research Seasons need not be adjacent calendar seasons. No
development feature assumes equal calendar spacing — all use Form A
(`last - mean(earlier)`) on the Research-Season index, never a calendar slope.

## 4. Consolidation (player x Research Season)

| Family | n | Rule applied |
|---|---:|---|
| Accumulators | 17 | sum |
| Per-90 + possession-adjusted | 59 | minutes-weighted: Σ(x·min) / Σ(min where x observed) |
| Percentages | 24 | numerator/denominator reconstruction from the volume partner, then recompute |
| Volume-weighted averages | 2 | event-volume weighted — `Average long pass length, m` by **long-pass** volume (spec §10.3 correction), `Average pass length, m` by total pass volume |
| Profile attributes | — | highest-minutes context |

Percentages with a reconstructable volume partner: **24 of 24** (unpaired: none).
No percentage is averaged directly. No per-90 metric is arithmetic-averaged across rows.

**Movement/context substrate retained** per Research Season: `n_universe_leagues`,
`n_tiers`, `tier1_minutes_share`, `tier_main`, `season_minutes`, `season_avail_minutes`,
`on_loan_any`. Only the approved subset of §17 becomes a model column. No split
professional stat lines by club or tier; no transfer fee, timing or direction features.

**Structural limitation, stated precisely.** Playing in two universe competitions in the
same Research Season **is** observable (the player produces two league-season rows).
Cross-tier exposure **is** observable through actual minutes, so `tier1_minutes_share`
takes a value strictly between 0 and 1 for a split season. An **intra-league club
transfer is generally not recoverable** from the Wyscout league-season rows, because the
provider already consolidates it into a single row labelled with one club. **This build
does not claim complete club-transfer reconstruction.**

## 5. Position assignment

Computed **per horizon, at row level**: each club-league-season row contributes its own
coarsened `Primary position` and its own `Minutes played`; the position with the largest
horizon total wins. `AMF` / `RAMF` / `LAMF` -> **MID** (population-compatible map).
Career-wide position, the consolidated Research-Season attribute row, and any
post-horizon observation are **never** used.

| Horizon | Exact ties | Dominant share < 0.50 | Median dominant share | `pos_label_mismatch` vs the Q1 career-wide position |
|---|---:|---:|---:|---:|
| RS1 | 0 | 0 | 1.00 | 254 (12.1%) |
| RS1-2 | 0 | 0 | 1.00 | 210 (10.0%) |
| RS1-3 | 0 | 12 | 1.00 | 166 (7.9%) |
| RS1-5 | 0 | 15 | 1.00 | 90 (4.3%) |

The tie-break branch has never fired. The `pos_label_mismatch` column records, per player,
whether the horizon-restricted position differs from the Q1 career-wide position; it falls
from 12.1% at RS1 to 4.3% at RS1-5 as the window lengthens, exactly as spec section 9
predicts. It is **audit-only** and never a predictor.

`pos_dominant_share` is carried as audit information. `pos_label_mismatch` is
**audit-only** and is marked `MODEL_FEATURE = FALSE` in `FEATURE_MANIFEST.csv`.

## 6. The 16 generated files

| File | Horizon | Position | Rows | Model features | Audit cols | Superstar | Elite | Regular |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `GK_RS1_RAW.csv` | RS1 | GK | 135 | 21 | 7 | 10 | 37 | 88 |
| `DEF_RS1_RAW.csv` | RS1 | DEF | 795 | 30 | 7 | 23 | 116 | 656 |
| `MID_RS1_RAW.csv` | RS1 | MID | 681 | 32 | 7 | 25 | 116 | 540 |
| `FWD_RS1_RAW.csv` | RS1 | FWD | 490 | 30 | 7 | 16 | 105 | 369 |
| `GK_RS1_2_RAW.csv` | RS1-2 | GK | 135 | 29 | 8 | 10 | 37 | 88 |
| `DEF_RS1_2_RAW.csv` | RS1-2 | DEF | 804 | 39 | 8 | 21 | 111 | 672 |
| `MID_RS1_2_RAW.csv` | RS1-2 | MID | 664 | 40 | 8 | 25 | 113 | 526 |
| `FWD_RS1_2_RAW.csv` | RS1-2 | FWD | 498 | 38 | 8 | 18 | 113 | 367 |
| `GK_RS1_3_RAW.csv` | RS1-3 | GK | 135 | 30 | 9 | 10 | 37 | 88 |
| `DEF_RS1_3_RAW.csv` | RS1-3 | DEF | 801 | 40 | 9 | 22 | 109 | 670 |
| `MID_RS1_3_RAW.csv` | RS1-3 | MID | 658 | 41 | 9 | 24 | 115 | 519 |
| `FWD_RS1_3_RAW.csv` | RS1-3 | FWD | 507 | 39 | 9 | 18 | 113 | 376 |
| `GK_RS1_5_RAW.csv` | RS1-5 | GK | 135 | 30 | 11 | 10 | 37 | 88 |
| `DEF_RS1_5_RAW.csv` | RS1-5 | DEF | 812 | 40 | 11 | 22 | 110 | 680 |
| `MID_RS1_5_RAW.csv` | RS1-5 | MID | 655 | 41 | 11 | 23 | 117 | 515 |
| `FWD_RS1_5_RAW.csv` | RS1-5 | FWD | 499 | 39 | 11 | 19 | 110 | 370 |

### Row counts against the frozen specification

| Horizon | GK | DEF | MID | FWD | Total |
|---|---:|---:|---:|---:|---:|
| RS1 | 135 | 795 | 681 | 490 | **2101** |
| RS1-2 | 135 | 804 | 664 | 498 | **2101** |
| RS1-3 | 135 | 801 | 658 | 507 | **2101** |
| RS1-5 | 135 | 812 | 655 | 499 | **2101** |

All 16 row counts equal the frozen expectations of spec §25.2, asserted in code.

### Model-feature counts against the frozen specification

| Horizon | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| RS1 | 21 | 30 | 32 | 30 |
| RS1-2 | 29 | 39 | 40 | 38 |
| RS1-3 | 30 | 40 | 41 | 39 |
| RS1-5 | 30 | 40 | 41 | 39 |

Recomputed from the implemented schema, not hard-coded, then asserted equal to §25.2.

## 7. Class counts

Every horizon partitions the same 2,101 Q1 players exactly once, with class totals
**Superstar 74 / Elite 374 / Regular 1,653** — asserted for all four horizons.
Positional class counts are **not** constant across horizons, because position assignment
is itself horizon-restricted; the per-file breakdown is in the table above and in
`DATASET_MANIFEST.csv`.

## 8. One-player-one-file invariants

For every horizon, asserted as hard failure conditions:

- no duplicate `wyscout_id` inside a file;
- no player in two positional files for the same horizon;
- no Q1 player missing;
- no non-Q1 player present;
- the four files sum to exactly 2,101 rows.

All pass for all four horizons.

## 9. Leakage audit on the generated matrices

Run against the **actual final columns** of all 16 files, not against the specification.

| Check | Result |
|---|---|
| Career-wide input position | **absent** — `pos_h` is horizon-restricted; the Q1 career-wide position survives only inside the audit-only `pos_label_mismatch` |
| Post-horizon market value | **absent** — MV reads only RS <= H; no future fallback |
| Season-relative MV percentile / rank in RAW | **absent** — no percentile or rank column exists |
| Awards / target evidence | **absent** — no award, TOTS, Ballon d'Or, Yashin, FIFPRO or Golden Shoe field |
| Contract snapshot | **absent** — `Contract expires` never read |
| `sofa_id` / mapping-presence artefact | **absent** |
| Production-model predictions, PL / B-target outputs | **absent** |
| Future Research Seasons | **absent** — every horizon slice asserts `rs <= H` and `len == H` |
| Future fallback values | **absent** — MV falls back `mv_end_eur` -> `mv_start_eur` **within the same Research Season** only |
| `pos_label_mismatch` audit-only | **confirmed** — `MODEL_FEATURE = FALSE` |
| Target influence on features | **none** — the Q1 join happens after the full X matrix is built |

## 10. Duplicate / exact-copy checks

- no duplicate column names in any file;
- no byte-identical model-feature columns in any file;
- no audit field included as a feature;
- no development feature present at RS1;
- `mv_vs_prior_peak_h` correctly absent at RS1–2, where it would be element-wise
  identical to `mv_recent_change_h`.

No statistical correlation pruning was performed — these checks target implementation
mistakes and exact duplication only.

## 11. Missingness

Per-column summary across the 16 files (full detail in `MISSINGNESS_REPORT.csv`):

| Column | Files affected | Total missing | Worst file % | Interpretation |
|---|---:|---:|---:|---|
| `Accurate crosses, %` | 4 | 98 | 8.93% | expected structural gap — zero denominator for this player over the horizon |
| `mv_log_last_horizon` | 12 | 58 | 1.76% | expected source gap — no Transfermarkt valuation inside the horizon; never imputed |
| `mv_recent_change_horizon` | 9 | 52 | 2.01% | expected source gap — no Transfermarkt valuation inside the horizon; never imputed |
| `mv_vs_prior_peak_horizon` | 6 | 16 | 0.61% | expected source gap — no Transfermarkt valuation inside the horizon; never imputed |
| `Aerial duels won, %` | 2 | 3 | 1.48% | expected structural gap — zero denominator for this player over the horizon |

**No imputation was performed.** The specification defines no deterministic fill, so
missing values are left missing for the downstream stage to handle inside each experiment.

## 12. Known limitations carried forward

1. **GK sample size.** 135 rows in every GK file with a 10-player Superstar class — the
   smallest class cell in the study. The cross-validation and model-family decision for
   GK is a modelling-stage question and is not solved here.
2. **Intra-league club transfers are invisible** (§4 above). The build does not claim to
   reconstruct them.
3. **Available-minutes denominator.** `max(Matches played) x 90` per league-season is
   inflated by play-offs in the Championship and the Eredivisie, which slightly deflates
   those players' minutes shares. The frozen convention is reused deliberately for
   consistency with the population artefact; `minutes_share_h` is clipped to [0, 1.05].
4. **Injury days are a documented lower bound** — a zero means "nothing documented".
5. **`pos_label_mismatch`** is non-zero by design: the horizon-restricted position
   disagrees with the Q1 career-wide position for a measurable share of players, which is
   the methodologically correct outcome (spec §9) and is carried for reporting.
6. **Right-censoring and target-window length** are target-side confounders documented in
   spec §24.3; the `rsN_calendar_year` block is carried as audit columns so the entry-year
   distribution can be reported alongside any horizon comparison.

## 13. Revision-2 confirmation

The five revision-2 changes, confirmed against the generated files:

| Required | Confirmed |
|---|---|
| `foot_is_left` **absent** | YES — it appears in none of the 16 files, in no pool and in no audit block |
| `league_changed_in_horizon` **absent** (all variants) | YES — no column matching `league_changed*` exists anywhere |
| `prior_max_paid_transfer_fee_log_horizon` **present** | YES — present as a MODEL_FEATURE in all 16 files, at all four horizons and all four positions |
| `age_at_first_observed_rs` **consistent across horizons** | YES — identical for 2101 of 2101 players across RS1, RS1–2, RS1–3 and RS1–5 (0 inconsistent) |
| `rsN_calendar_year` **correctly reconstructed for RS1…RS5** | YES — each value is read off the actual Research-Season rows and asserted at build time; never inferred as `RS1 + k`, so non-adjacent calendar steps survive |

### The new feature: source and cutoff semantics

`prior_max_paid_transfer_fee_log_horizon` = `log1p(tm_prior_max_fee_eur)` read off the **last Research Season of the horizon** — the same row and the same point in time as `prior_paid_transfers_horizon`.

**Provider: TRANSFERMARKT**, not Wyscout. `tm_prior_max_fee_eur` is Combined Data column 137, built from the full Transfermarkt transfer history in `Values_Transfers_Injuries/transfers.csv` (including pre-2015), filtered to permanent transfers with a positive fee and dated at or before that row's `transfer_history_cutoff` = `season_start + 2 months`.

The equivalence of its cutoff with the existing count was **verified, not assumed**:

| Check | Result |
|---|---|
| Same cutoff as `tm_prior_paid_transfer_count`? | Yes — both resolve against `transfer_history_cutoff` from `_seasons_dates_mapping/map_season_windows.csv` |
| Nulls in the source | **0** of 47,572 universe rows; the field is `0`, never null, when no qualifying transfer exists |
| Zero agreement with the count | `max_fee == 0` **exactly** when `paid_count == 0` — 18,968 rows each, symmetric difference **0** |
| Cumulative? | Ordered by `transfer_history_cutoff` the value **never decreases** for any of the 14,014 players — a cumulative running maximum |
| Time-valid? | Every `tm_prior_max_fee_date` <= its row cutoff — **0 violations** in 28,604 dated rows. No post-cutoff transfer can contribute |
| Reproducible from source? | Recomputed from `transfers.csv` under the rule *permanent (not loan), `fee_eur > 0`, dated <= cutoff* — **400 / 400 sampled rows exact**, for both the max fee and the count |

**Why `log1p` and not raw euros:** the raw field spans 0 … EUR 222,000,000 with skew **5.12**; `log1p` brings that to skew **-0.33** on the universe rows. `log1p(0) = 0` exactly, so a player with no prior fee-paying transfer maps to a clean zero with no special-case encoding.

### Distribution on the generated files

| | |
|---|---|
| Rows (pooled over the 16 files) | 8404 |
| Missing | **0 (0.000%)** — none expected: the source is 0, never null |
| Exactly 0 (no prior fee-paying transfer) | 2640 (31.4%) |
| `log1p` range | 0.000 … 19.218 (implied EUR 0 … 222000012) |
| Skew of `log1p` | -0.710 |
| Correlation with `prior_paid_transfers_horizon` | **0.745** — related but not a restatement; the count cannot distinguish a EUR 60m move from a EUR 200k one |
| Zero agreement with the count on the generated files | True |

## 14. Independent verification

A separate script, `scripts/verify_pre_model_raw_datasets.py`, re-reads the 16 generated
CSVs, the frozen specification and the Q1 artefact, and re-derives every invariant from
scratch without importing or trusting this build script. It re-parses spec Table B and
section 25.2 for the pools, row counts and feature counts; re-checks every target value row
by row against the Q1 artefact; re-derives `pos_label_mismatch` from the Q1 career-wide
position; re-confirms the partition invariants; and re-runs the leakage, duplicate-column,
development-presence and value-range checks.

**Result: see the verifier log** (revision 3, extended check families).

In addition, 24 sampled player-horizons — including four multi-league Research Seasons —
were hand-recomputed directly from Combined Data for `minutes_share_horizon`,
`minutes_per_appearance_horizon`, `tier1_minutes_share_horizon`, a per-90 metric, two percentages
(exercising denominator reconstruction), `clean_sheet_rate`,
`Average long pass length, m` (exercising the long-pass weighting correction),
`minutes_share_trend_horizon`, all three market-value features, `pos_horizon` and
`pos_dominant_share`. **All matched the generated files exactly (0 mismatches).**

A degenerate-column scan found **no all-NaN and no zero-variance model-feature column** in
any of the 16 files.

## 15. Stop point

These 16 files are the **handoff point**. Nothing downstream was run: no ANOVA, no
correlation pruning, no standardisation, no temporal/era adjustment, no SMOTE, no class
weighting, no hyperparameter tuning, no LR / RF / XGBoost / MLP, no SHAP. No
"selected features" variant was created.

**16 RAW candidate datasets are ready for the RAW / TIME-ADJUSTED experimental split.**

---

## Appendix — full build log

```
PRE-MODEL RAW DATASET BUILD   started 2026-10-06 14:50:53
====================================================================================================
STEP 1  VERIFY FROZEN SOURCES
====================================================================================================
  X specification        C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\research\academic_research\PRE_MODEL_RESEARCH_DESIGN.md
                         sha1/kind=40fabf184500b3f3
  Y specification        C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\research\academic_research\POPULATION_AND_LEAGUE_SCOPE_CURRENT.md
                         sha1/kind=27f8db1457da7d1b
  Q1 target artefact     C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\research\career_population_scope_audit\data\verify_q1_player_level.csv
                         sha1/kind=01aa7533fad8d7d1
  Combined Data          C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\Combined Data_2026-09-01
                         sha1/kind=dir
  Tier mapping           C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\tiers\league_tiers.csv
                         sha1/kind=85096ee132b9c905

  Q1 totals from the authoritative artefact: {'N': 2101, 'Superstar': 74, 'Elite': 374, 'Regular': 1653}
  Expected                                 : {'N': 2101, 'Superstar': 74, 'Elite': 374, 'Regular': 1653}
  Q1 VERIFIED: totals match exactly, 2,101 unique player ids.
  TIER MAPPING VERIFIED: Top Five = 1, Eredivisie/Primeira/Championship = 2.

====================================================================================================
STEP 2  LOAD THE 8-COMPETITION UNIVERSE
====================================================================================================
  files read            : 88
  universe rows         : 47572
  distinct players      : 14014
  source columns        : 142

  column families: 17 ACC | 57 PER90 | 2 PADJ | 2 AVG | 24 PCT

====================================================================================================
STEP 4  RESEARCH-SEASON SUBSTRATE
====================================================================================================
  rows clearing the 450-minute qualifying bar : 34664
  rows for the frozen Q1 population          : 16544  (players 2101)
  rows with an unresolved coarse position    : 0
  Research Seasons per player: min 6  max 11
  every Q1 player has >= 6 Research Seasons : OK
  players with >=1 calendar gap (all RS)     : 820 (39.0%)  total gap steps 1007

====================================================================================================
STEP 5  CONSOLIDATE TO player x RESEARCH SEASON
====================================================================================================
  player x Research Season groups            : 16369
  groups built from >1 league-season row     : 175  (1.07%)
  AVG weighting: ['Average pass length, m'] by total-pass volume, ['Average long pass length, m'] by LONG-pass volume (section 10.3 correction)
  percentages reconstructed from a volume partner: 24 of 24  (unpaired [])
  profile attributes taken from the highest-minutes context: OK
  consolidated panel: 16369 rows x 176 columns
  multi-league Research Seasons              : 175
  Research Seasons spanning both tiers       : 64

====================================================================================================
STEP 6-8  HORIZONS, POSITION ASSIGNMENT, FEATURES, TARGET JOIN
====================================================================================================

  --- horizon RS1 (RS <= 1) ---
      players built                 : 2101
      exact position ties           : 0
      dominant share < 0.50         : 0
      pos_label_mismatch            : 254 (12.1%)
      GK   RS1    rows=135  features=21   S/E/R = 10/37/88
      DEF  RS1    rows=795  features=30   S/E/R = 23/116/656
      MID  RS1    rows=681  features=32   S/E/R = 25/116/540
      FWD  RS1    rows=490  features=30   S/E/R = 16/105/369
      PARTITION OK: 2,101 players exactly once; S/E/R = 74/374/1653

  --- horizon RS1_2 (RS <= 2) ---
      players built                 : 2101
      exact position ties           : 0
      dominant share < 0.50         : 0
      pos_label_mismatch            : 210 (10.0%)
      GK   RS1_2  rows=135  features=29   S/E/R = 10/37/88
      DEF  RS1_2  rows=804  features=39   S/E/R = 21/111/672
      MID  RS1_2  rows=664  features=40   S/E/R = 25/113/526
      FWD  RS1_2  rows=498  features=38   S/E/R = 18/113/367
      PARTITION OK: 2,101 players exactly once; S/E/R = 74/374/1653

  --- horizon RS1_3 (RS <= 3) ---
      players built                 : 2101
      exact position ties           : 0
      dominant share < 0.50         : 12
      pos_label_mismatch            : 166 (7.9%)
      GK   RS1_3  rows=135  features=30   S/E/R = 10/37/88
      DEF  RS1_3  rows=801  features=40   S/E/R = 22/109/670
      MID  RS1_3  rows=658  features=41   S/E/R = 24/115/519
      FWD  RS1_3  rows=507  features=39   S/E/R = 18/113/376
      PARTITION OK: 2,101 players exactly once; S/E/R = 74/374/1653

  --- horizon RS1_5 (RS <= 5) ---
      players built                 : 2101
      exact position ties           : 0
      dominant share < 0.50         : 15
      pos_label_mismatch            : 90 (4.3%)
      GK   RS1_5  rows=135  features=30   S/E/R = 10/37/88
      DEF  RS1_5  rows=812  features=40   S/E/R = 22/110/680
      MID  RS1_5  rows=655  features=41   S/E/R = 23/117/515
      FWD  RS1_5  rows=499  features=39   S/E/R = 19/110/370
      PARTITION OK: 2,101 players exactly once; S/E/R = 74/374/1653

====================================================================================================
STEP 9  LEAKAGE AUDIT ON THE GENERATED MATRICES
====================================================================================================
  no banned column, percentile/rank form, award field, contract snapshot, mapping
  artefact or model output appears as a model feature in any of the 16 files.
  pos_label_mismatch and all key/audit columns are MODEL_FEATURE = FALSE.

  duplicate / byte-identical model-feature columns: 0

====================================================================================================
STEP 10  MISSINGNESS
====================================================================================================
  columns with any missing value: 5
    Accurate crosses, %                total_missing=98     worst_file_pct=8.93%
    mv_log_last_horizon                total_missing=58     worst_file_pct=1.76%
    mv_recent_change_horizon           total_missing=52     worst_file_pct=2.01%
    mv_vs_prior_peak_horizon           total_missing=16     worst_file_pct=0.61%
    Aerial duels won, %                total_missing=3      worst_file_pct=1.48%
```
