# H2B FINDINGS — RAW representation

**Status: declared EXTENSION analysis (PLAN §23).** Not a primary result, not part of the NBA parallel, and folded into nothing.

## The hypothesis

**H2B — Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory.**

## The interpretation rule

H2/E15's rule, adapted only in which family is focal. One of exactly three labels, read from the published evidence, with **no counting threshold and no significance test**:

- `consistent evidence supporting H2B`
- `mixed evidence`
- `no evidence supporting H2B`

## Verdict

### `consistent evidence supporting H2B`

**Read the target-overlap limitation below before using this verdict.** The target definition itself contains market-value criteria, so there is partial construct overlap between the predictor family and the outcome.

**Why this label follows from the hypothesis.** H2B claims that market-valuation information is a *consistently prominent explanatory signal*. All five components of the prominence package are consistent: standing among the 6 families (1 pooled, never worse than 2 in any position), rank-percentile level (above the scale midpoint at every position, horizon and algorithm), Top-3 presence (47 of 48 cells), selection stability, and the focal contrast against the conventional baseline `TRADITIONAL_OUTPUT` (+0.1578, direction uniform across all three dimensions). H2B does **not** claim superiority over `ADVANCED_PERFORMANCE`, so that comparison is reported as an important secondary result and a scope qualification rather than as a necessary condition - requiring it would test a stronger hypothesis than the one stated.

**The scope qualification, stated with the verdict:** against `ADVANCED_PERFORMANCE` (now 17 members) the comparison is +0.1879 overall, positive in 40 of 48 cells, and positive in all four positions: MID +0.3240, FWD +0.2439, GK +0.1459, DEF +0.0379. Under the version-1 6-member advanced definition it was negative in GK and DEF; widening the comparator to the full advanced family removed both negatives, so this particular qualification is weaker than it was, and the change is in the comparator rather than in any market-valuation quantity. H2B claims no superiority over advanced performance indicators either way - this is an **important secondary comparison**, not a necessary condition.

## Main numerical evidence

| Evidence | Value |
|---|---|
| Family rank, pooled | **1 of 6** (mean percentile 0.6241) |
| Family rank, per position | GK **1 of 6**, DEF **1 of 6**, MID **2 of 6**, FWD **2 of 6** |
| Mean rank percentile (observation-weighted, 177 member-observations) | 0.624146 |
| Mean rank percentile (cell-weighted, 48 cells) | 0.626283 |
| Median of the member-observations | 0.7143 |
| Top-3 presence | a member in **47 of 48 cells** |
| Focal contrast vs TRADITIONAL_OUTPUT | **+0.1578**, positive at every position, algorithm and horizon; 39 of 48 cells |
| Secondary comparison vs ADVANCED_PERFORMANCE (**not** a necessary condition) | +0.1879 overall, not uniform: MID +0.3240, FWD +0.2439, GK +0.1459, DEF +0.0379; 40 of 48 cells positive |
| Prominence package | **5 of 5 components consistent** |
| Dominant member | `mv_log_last_horizon`, mean percentile **0.9820**, Top-3 in 47 of 48 cells |

## The basis, in full

- MARKET_VALUATION ranks **1 of 6** families by pooled mean rank percentile; per position its family rank is GK 1/6, DEF 1/6, MID 2/6, FWD 2/6
- the contrast against TRADITIONAL_OUTPUT is +0.1578 overall, with EVERY aggregate contrast positive - 4 of 4 positions, 4 of 4 horizons, 3 of 3 algorithms - though strict sign uniformity across every within-position subgroup is NOT achieved (see the subgroup note)
- the contrast against ADVANCED_PERFORMANCE is +0.1879 overall, but its aggregate direction is NOT uniform: negative in GK (+0.1459) and DEF (+0.0379)
- per position vs TRADITIONAL: GK +0.1526, DEF +0.1570, MID +0.1951, FWD +0.1264
- per position vs ADVANCED: GK +0.1459, DEF +0.0379, MID +0.3240, FWD +0.2439
- per algorithm vs TRADITIONAL: RF +0.1993, XGB +0.1037, MLP +0.1703
- per horizon vs TRADITIONAL: RS1 +0.1485, RS1_2 +0.0782, RS1_3 +0.1943, RS1_5 +0.2102
- cell-level sign vs TRADITIONAL is positive in 39 of 48 cells; vs ADVANCED in 40 of 48
- a MARKET_VALUATION member appears in the Top-3 of 47 of 48 cells and in the Top-5 of 47 of 48
- ALL aggregate-level contrasts vs TRADITIONAL_OUTPUT are positive, but strict sign uniformity across every within-position subgroup is FALSE: 7 of the 8 subgroup checks agree in sign and one does not - FWD x horizon (3+/1-) (FWD x RS1_2 = -0.0136). The 9 negative cells of 48 are GK 2, DEF 2, MID 2, FWD 3
- the prominence package is consistent on 5 of 5 components (see the component table)

## The prominence package

**5 of 5 components are consistent**, which is what the label rests on: standing among all 6 families; rank-percentile level; Top-3 prominence; selection frequency and stability; focal contrast vs TRADITIONAL_OUTPUT. The component-by-component construction, with the evidence behind each, is section 9 of `H2B_MARKET_VALUATION_ANALYSIS.md` and is not repeated here.

## Qualifications that weaken H2B, reported because they are true

1. **Not first in every position** — GK 1, DEF 1, MID 2, FWD 2 of 6. `PHYSICAL_DEMOGRAPHIC` leads MID and FWD. (Under the version-1 6-member advanced definition it was second in all four; widening that comparator to 17 members moved market valuation first in GK, DEF.)
2. **The family-level result is prominent, but not every member is.** The result is driven predominantly by `mv_log_last_horizon` (mean percentile 0.9820); the other four members are substantially weaker and two sit below the scale midpoint. H2B is supported at family level, and the practical signal within the family is concentrated in last-observed logged market value.
3. **The comparison against `ADVANCED_PERFORMANCE` is position-dependent** - level in GK (+0.1459) and DEF (+0.0379), clearly positive only in MID (+0.3240) and FWD (+0.2439), and positive in just 40 of 48 cells. H2B claims prominence, not superiority over that family, so this qualifies the scope of the finding rather than contradicting it - but it is a genuine limit.
4. **A quarter of member observations fall below percentile 0.3235**, so the family is not uniformly prominent at member level.
5. **Partial construct overlap with the target definition** - the Elite and Superstar tiers each contain a market-value qualification route, so part of the association is definitional rather than predictive. See the target-overlap section below; this is the limitation that most constrains how H2B may be read.

## The member-level result, at family and individual level

H2B is supported **at family level**. Within the family the signal is concentrated in one member, and both levels are reported here so neither can be read without the other.

| Member | cells | mean pct | median | Top-3 | Top-5 | above midpoint | final sets (of 16) | per-fold retention | family mean excluding it | shift |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| `mv_log_last_horizon` | 48 | **0.9820** | 1.0000 | 47 | 47 | 48 of 48 | 16 | 1.0000 | 0.4910 | **-0.1332** |
| `mv_vs_prior_peak_horizon` | 18 | **0.6335** | 0.7782 | 3 | 5 | 12 of 18 | 6 | 0.8344 | 0.6231 | **-0.0011** |
| `prior_max_paid_transfer_fee_log_horizon` | 45 | **0.5857** | 0.6364 | 4 | 8 | 31 of 45 | 15 | 0.9094 | 0.6373 | **+0.0131** |
| `mv_recent_change_horizon` | 30 | **0.4540** | 0.4773 | 0 | 2 | 13 of 30 | 10 | 0.7333 | 0.6589 | **+0.0347** |
| `prior_paid_transfers_horizon` | 36 | **0.3322** | 0.2367 | 0 | 2 | 10 of 36 | 12 | 0.7047 | 0.6987 | **+0.0745** |

| Member | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| `mv_log_last_horizon` | 0.9533 (#1/29) | 0.9883 (#1/40) | 0.9924 (#1/41) | 0.9940 (#1/39) |
| `mv_recent_change_horizon` | 0.4425 (#16/29) | 0.4378 (#25/40) | 0.5121 (#17/41) | 0.4375 (#25/39) |
| `mv_vs_prior_peak_horizon` | 0.7917 (#4/29) | 0.4939 (#18/40) | 0.5991 (#8/41) | 0.8235 (#3/39) |
| `prior_max_paid_transfer_fee_log_horizon` | 0.5556 (#12/29) | 0.6696 (#7/40) | 0.5683 (#13/41) | 0.5417 (#17/39) |
| `prior_paid_transfers_horizon` | 0.1553 (#29/29) | 0.2237 (#38/40) | 0.3949 (#29/41) | 0.4977 (#23/39) |

**The family-level prominence is driven predominantly by `mv_log_last_horizon`.** It is rank 1 of all eligible features in **all four positions**, in the Top-3 of **47 of its 48** cells, retained in all 16 final sets at a per-fold rate of 1.0, and above 0.96 in every horizon and every algorithm. Excluding it takes the family mean from 0.6241 to **0.4910**, which would rank `MARKET_VALUATION` 4 of 6 rather than 1 of 6 - marginally above `TRADITIONAL_OUTPUT`, but no longer the most prominent family. Excluding any of the other four members instead **raises** the family mean. H2B is therefore best read as a statement about **last-observed logged market value**, not about market-valuation information in general. Full member detail: section 6 of `H2B_MARKET_VALUATION_ANALYSIS.md` and `tables/TABLE_H2B3_member_drivers.csv` (all 5 members x pooled + 4 positions + 4 horizons + 3 algorithms).

## The target-overlap limitation

> **The most consequential limitation on H2B.**

The target definition itself contains market-value criteria. `PRE_MODEL_RESEARCH_DESIGN.md` defines the Elite tier with multiple qualification routes, one of which is **`MV_ELITE`**, and states that the Elite tier *"deliberately includes league-independent market standing"*. The Superstar criteria likewise *"include league-independent routes (Ballon d'Or, Yashin, FIFPRO, UCL, Golden Shoe, worldwide market value)"*. Among the 12 Elites with no qualifying Top-Five season, `MV_ELITE` accounts for 9, and eight of the twelve are goalkeepers or defenders - market standing being, in the design's own words, *"their main available route"*.

- **Not temporal leakage.** The predictor market-value features are observed only inside the input window; the outcome is defined over the future target period RS6-10. The E08 and E10 leakage assertions passed in all 608 and all 64 cells.
- **But partial construct overlap.** The predictor family and the target definition draw on the same underlying construct - market standing.
- **Therefore H2B must not be read as independent evidence** that market value predicts pure football-development ability. Part of the strong association may arise because **future market standing contributes to the career-trajectory label itself**.
- **The verdict is retained, not downgraded**, because it is a statement about SHAP prominence - how heavily the fitted models rely on these features - which remains accurate. The construct overlap governs how that prominence should be *interpreted*.

## Scope limits

- Derived **entirely** from frozen E07/E09/E14/E15 output. No model was retrained or retuned, no SHAP recomputed, no prediction regenerated, TEST never opened.
- The frozen RAW E00–E18 result set was **not modified**.
- No ablation was performed, consistent with H2.
- No inferential test was applied, consistent with H1 and H2.
- H2B does not alter the H1 or H2 verdicts and is not part of the NBA-paper parallel.

