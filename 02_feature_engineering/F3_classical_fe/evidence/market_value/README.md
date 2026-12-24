# Stage 2 — Classical Feature Engineering — Market Value

Working directory for the classical branch of the market-value objective: predicting how a
player's market valuation changes over the following one, two and three years.

> ## ▶ START HERE
>
> 1. [`final/SPEC_FINAL.md`](final/SPEC_FINAL.md) — **THE ADOPTED SPECIFICATION AND CLOSURE
>    RECORD**. Feature engineering is closed; the eight pre-selection datasets are built and
>    validated. Everything under `eda/` is a supporting research record, and where it disagrees
>    with this document, this document governs.
> 1b. [`final/selection/METHODOLOGY.md`](final/selection/METHODOLOGY.md) — **THE ADOPTED SELECTION
>    METHODOLOGY**. Statistical feature selection is closed; the eight selected datasets are built
>    and validated. Read with
>    [`final/selection/SENSITIVITY_FULL.md`](final/selection/SENSITIVITY_FULL.md) for the complete
>    per-dataset threshold record. The two comparison documents that led here
>    (`SELECTION_COMPARISON.md`, `THRESHOLD_SENSITIVITY.md`) are supporting research records.
> 2. [`OBJECTIVE.md`](OBJECTIVE.md) — what is being predicted, from what, and on which population.
> 3. [`eda/INVENTORY_SINGLE_SEASON.md`](eda/INVENTORY_SINGLE_SEASON.md) — **the closed
>    single-season inventory**: 17 engineered definitions, GK 7 / DEF 17 / MID 17 / FWD 17, each
>    with its full research documentation.
> 4. [`eda/HISTORICAL_FINAL.md`](eda/HISTORICAL_FINAL.md) — the round-seven consolidated
>    proposal. **Superseded** by `final/SPEC_FINAL.md`: it proposed three operators, nine shared
>    metrics and five position-specific additions; the approved design is four operators, eleven
>    shared metrics and none.
> 5. [`eda/PROFESSIONAL_EVIDENCE.md`](eda/PROFESSIONAL_EVIDENCE.md) — the round-six per-construction
>    signed review. Superseded as a *proposal* by the document above, which decides at metric
>    level; still the evidence record for the peak operator and the defender direction. The
>    signed, per-horizon, per-construction evidence for the professional-development block, with a
>    retain-or-exclude recommendation for each of the 105 proposed constructions. This is the open
>    question; everything else in the historical representation is settled.
> 6. [`eda/HISTORICAL_INVENTORY.md`](eda/HISTORICAL_INVENTORY.md) — the consolidated historical
>    representation with the round-six confirmed decisions applied. Its Block B section states the
>    professional block AS PROPOSED; the document above states what is recommended for it.
> 7. [`eda/HISTORICAL_PROPOSAL.md`](eda/HISTORICAL_PROPOSAL.md) — the round-four historical
>    proposal, by block, with definitions, positions and dimensionality. **Not superseded and not
>    edited**: it carries the full entry for every construction, including the 22 the refinement
>    excluded, and it is the evidence record for the research article.
> 8. [`SELECTION_METHODOLOGY.md`](SELECTION_METHODOLOGY.md) — **awaiting review**: the statistical
>    selection methodology for a continuous target, with the round-four addendum on the
>    variance-based measures.
> 9. [`eda/COMPARISON_CLASSIFICATION.md`](eda/COMPARISON_CLASSIFICATION.md) — the comparison with
>    career classification, and the proposals it produced.
> 10. [`eda/PROPOSAL.md`](eda/PROPOSAL.md) — the consolidated proposal. Part A approved, Part B the
>    round-two candidates, Part C what was investigated and not proposed.
> 11. [`eda/REPORT_EXTENDED.md`](eda/REPORT_EXTENDED.md) — the round-two investigation and the
>    four corrections the review asked for.
> 12. [`eda/REPORT.md`](eda/REPORT.md) — the round-one single-season investigation.
> 13. [`WORKFLOW.md`](WORKFLOW.md) — the remaining stages and what each one has to settle.

**Status: FEATURE ENGINEERING AND STATISTICAL FEATURE SELECTION ARE BOTH CLOSED.** The approved
representation is implemented and validated as eight pre-selection datasets under
[`final/`](final/) — GK 40 / DEF 101 / MID 101 / FWD 98 single-season and GK 61 / DEF 160 /
MID 160 / FWD 157 multi-season candidate inputs, `f03_validate.py` passing 209 of 209 checks. The
adopted selection procedure (|Spearman| **or** bias-corrected correlation ratio ≥ **0.050** at any
horizon, then Pearson redundancy removal at **0.90**) is applied under
[`final/selection/selected/`](final/selection/selected/), retaining **452 of 878** candidate
variables → **469** model-ready columns after one-hot encoding, `g08_validate.py` passing 64 of 64
checks. No model is fitted and the test split has not been read into any statistic.

### The selected sets

| position | single-season | multi-season |
|---|---|---|
| GK | 25 of 40 | 46 of 61 |
| DEF | 41 of 101 | 83 of 160 |
| MID | 39 of 101 | 82 of 160 |
| FWD | 44 of 98 | 92 of 157 |

Seven of the eight match the approved counts exactly. Single-season GK is **25, not the approved
24**: `g01b_regroup.py` corrected a defect in how the correlation ratio grouped features with a
heavily concentrated distribution, and `Back passes received as GK per 90` (92% zeros) changed from
*undefined* to η = 0.0715, which passes. The reconciliation is recorded in
`selected/SELECTION_LOG.txt` and in `METHODOLOGY.md` §5.1; excluding that one feature returns the
total to 451.

### The adopted representation

| component | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| original raw inputs | 33 | 84 | 84 | 81 |
| single-season engineered features | 7 | 17 | 17 | 17 |
| **single-season vector** | **40** | **101** | **101** | **98** |
| economic development (A) | 5 | 5 | 5 | 5 |
| professional development (B), incl. combined peaks | 8 | 46 | 46 | 46 |
| league-level development (C) | 3 | 3 | 3 | 3 |
| playing-time development (E) | 5 | 5 | 5 | 5 |
| **historical additions** | **21** | **59** | **59** | **59** |
| **multi-season vector** | **61** | **160** | **160** | **157** |

Four historical operators (`vs_prev`, `vs_mean_prior`, `vs_peak`, `slope`) on eleven shared
outfield professional metrics and two goalkeeper metrics, plus two combined peak-relative
constructions per outfield position. Decisions are at the SOURCE-METRIC level: a metric is in
with all four operators or out. See [`final/SPEC_FINAL.md`](final/SPEC_FINAL.md).

### What the earlier rounds are

`eda/` holds eight rounds of investigation. They are **supporting research records**, not the
specification. Permutation floors, significance thresholds and model contributions appear there
and are **not inclusion criteria** in the adopted specification, whose justification for every
engineered feature is professional motivation plus two signed associations.
No feature is built as a column, no selection is performed, no model is fitted, nothing is imputed
or normalised. Development rows only; the test split is never read. The historical round reads the
multi-season panel for the first time — descriptively, to measure candidate constructions against
the development targets.

### The approved inventory

| | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| engineered definitions | **7** | **17** | **17** | **17** |

All positions: `A1` `A2` `A5` `B1` `C2` `E4` · plus `U1`. Outfield only: `D2` `D3` `D7` `R2` `R3`
`R6` `S1` `T1` `U2` `U3`. `D10` remains withdrawn; `T2`–`T5` were not approved.

### What round seven changed

Round seven simplified the professional block and gave it a common structure across positions.
The decision unit moved from the construction to the **source metric**: a metric is either in with
all three linear operators or out entirely, and no operator is selected independently. This
reverses round six's per-construction recommendations, which the review judged to be preliminary
feature selection performed during feature engineering.

| | |
|---|---|
| **three operators, not four** | `vs_prev`, `vs_mean_prior`, `slope`. The peak-relative operator is excluded everywhere — the one operator-level decision kept, because round six established it is a property of the operator and not of any metric (largest median absolute partial of the four, the only one below its own floor, 11.4% tie mass at zero). |
| **a shared structure** | nine metrics with identical definitions in all three outfield positions — four of output, two of progression, one of reliability, two of contest — plus three goalkeeper metrics and five position-specific additions in total. `Accurate passes, %` spans all four positions. |
| **the pool review changed the proposal** | the per-position pool hid a real omission: a metric proposed for one position had been measured for that position ONLY. `m39b` measured all of them everywhere (41 position–metric pairs, 369 cells, no permutation). **`Progressive runs per 90` is now a shared core metric** — the strongest omitted metric in all three outfield positions (DEF .0460, MID .0403, FWD .0358), one sign in every cell, and stronger than every metric the core already carried in DEF and MID. |
| **Group D is now exactly redundant** | with `Goals`, `Assists`, `xG` and `xA` all in the shared core under all three operators, `D2` and `T1` are exact linear combinations of carried columns in every outfield position. In round four that argument held for 2 of 12 operators; now it holds for all of them, so the aggregates are excluded as redundant rather than as weak. |
| **evidence re-derived and cross-checked** | 315 cells recomputed; 198 of them had been measured in rounds four and five and the recomputed value matches the stored one in **198 of 198**, largest deviation 9.7e-17 — two independent code paths agreeing is a consistency test of the whole evidence base. |
| **four weak cells carried, not dropped** | 4 of the 30 shared-vocabulary cells do not hold one sign (DEF goals, FWD passing accuracy, FWD progressive passes, GK passing). They are carried: dropping them is the per-cell selection round seven removed, and two of the four being forwards' PASSING while forwards' CARRYING works is the asymmetry the position predicts. |
| **final dimensions** | historical additions **GK 22 / DEF 46 / MID 43 / FWD 46**; pre-selection candidate dimension **GK 62 / DEF 147 / MID 144 / FWD 144**. A restructuring, not a reduction — the totals sit close to round five while four bespoke vocabularies become one shared one. |

### What round six changed

Round six confirmed eight decisions and put the professional block under a signed-evidence review.
**No permutation was repeated**: the signed per-horizon associations and the per-feature floors
were already measured in rounds four and five. One new measurement was run — `m36`, a context
control with no permutation — because the review's question about the defender signs could not be
answered from the existing evidence.

| | |
|---|---|
| **confirmed and applied** | `HA8` removed; `Conceded goals per 90` removed from the goalkeeper direct-output set with its four constructions; Block A retained at five; Block C and Block E approved; **Block I excluded in full**; **Block W excluded from the predictive candidate representation and preserved as structural metadata**; the single-season representation untouched. Historical additions as proposed fall to GK 25 / DEF 43 / MID 46 / FWD 43. |
| **the peak operator fails everywhere** | `vs_peak` has the LARGEST median absolute partial of the four operators (0.0279) and the only ratio below its own floor (0.54), because **11.4% of its values are ties at zero** — most players are at their own peak, so the column cannot separate them. **Not one of the 30 peak-relative constructions clears its own partial floor in more than 1 of 3 horizons.** This is a property of the operator, not of any metric, and it decides Group D entirely. |
| **the round-five team-context explanation is REFUTED** | controlling for league progression, the last league step and the minutes trajectory does not shrink the defender defensive associations — it **strengthens them by 8%–18%**, in all 18 cells, and their correlation with league progression is *positive* (+0.034 to +0.063), the wrong sign for that story. What the data support instead is role drift inside the position label: defensive volume rising correlates −0.168 with passing accuracy rising. Club strength inside a league remains uncontrolled and untested. |
| **`PAdj Interceptions` is the construction that carries team context** | it is the only defender construction that shrinks under the control (−32% to −37%) and the only one whose correlation with league progression is negative. The metric built to remove team context is the one that has it. |
| **Group D inverts round five** | the two peak aggregates are dropped (the operator), and **8 of the 10 non-recoverable linear operators are REINSTATED** — they hold one sign, clear their own floor at least twice, and are not recoverable because the components that would recover them are not themselves retained. 2 are redundant (midfielder `T1`), 2 fail the rule (defender `vs_prev`). |
| **two decisions cost measured association, and both are reported** | `Conceded goals per 90` would be RETAINED on 3 of its 4 constructions under the same rule — its removal is professional, not empirical. `HI2` clears the partial in 6 of 12 cells against `HI1`'s 0 and `HI3`'s 1, and the injury block went anyway. |
| **Group C style metrics: real association, no interpretation** | `Passes per 90` slope for defenders and `Average long pass length, m` slope for midfielders clear their own floor in **3 of 3** horizons and exceed the median retained construction. They are excluded because neither has a direction a recruitment process could act on — a decision, stated as one, with the alternative spelled out. |
| **recommended professional block** | 105 proposed → **54 retained** (GK 6, DEF 9, MID 20, FWD 19), plus 8 reinstated aggregate operators. If accepted, candidate multi-season dimensions become **GK 59 / DEF 125 / MID 136 / FWD 134**. |

### What round five changed

Round five **reduced** the round-four historical representation. The reduction is 39.3% for
goalkeepers, 31.4% for defenders and forwards and 27.1% for midfielders; candidate multi-season
dimensions become **GK 74 / DEF 149 / MID 152 / FWD 146**, against classification's 68 / 151 /
153 / 153. The round-four document is kept exactly as it was, and `m29`/`m30` are pinned to the
frozen round-four metric sets (`_hcand.PROPOSED_GROUP_*`) so it stays reproducible.

| | |
|---|---|
| **22 constructions excluded** | Block A 11 → 6, C 10 → 3 (the whole historical Club-Tier family `HK1`–`HK5` goes), E 9 → 5, I 4 → 2, W 3 → 2, X 3 → 0. 5 of the 22 clear their own marginal floor in every cell measured: these are construction-stage judgements, not failed tests, and §14 of the inventory keeps every measurement. |
| **`HA5` retained on measurement** | pooled, it reorders 9.99–10.53% of pairs against `HA3` and 7.30–8.12% against `HA1`, so it duplicates neither under the rule, and it clears the partial floor in **8 of 12** cells against `HA3`'s 7, `HA1`'s 1 and `HA4`'s 0. **At depth 2 it is exactly `HA3` and exactly `HA2`**, and `HA1 == min(0, HA5)` on 1.000000 of depth-2 rows with a largest residual of exactly zero. |
| **the defender direct-output set rebalanced** | from 3 attacking of 4 to **2 defensive and 2 attacking**: `Interceptions per 90` and `Successful defensive actions per 90` in, `PAdj Interceptions` and `Goals per 90` out. The measurement **reversed the premise**: on the cutoff level `PAdj Interceptions` ranks third of the whole defender vocabulary and `Assists per 90` last of the four incumbents; on development partial clears that ordering is almost exactly inverted (`Assists` 8 of 12, `PAdj Interceptions` 1 of 12). The defensive partials are **negative**, read as team context rather than quality, and the inventory says so. |
| **midfielders gained a fourth bounded rate** | `Accurate passes, %` clears its floor in 9 of 9 marginal and 3 of 9 partial cells for midfielders and **0 of 9 and 0 of 9** for goalkeepers. It is promoted for midfielders only; the goalkeeper rate group stays empty. The professional block is the only one that grew, and only for MID (30 → 33). |
| **the Group D redundancy justification corrected** | the blanket claim was wrong. The algebraic redundancy needs both conditions: every component must carry that operator in the proposed set, AND the aggregate and its components must be observed in the same seasons. Audited against the final sets over three linear operators it holds in **3 of 18** cells — only `T1` for midfielders. The 12 measured check-constructions clear their marginal floor in every cell, the strongest at \|partial\| 0.0500, and that cost is stated rather than assumed. |
| **`HW2` is structural data, not a candidate** | `span == depth + gaps − 1` on **1.000000** of 163,014 rows, largest residual exactly zero, so all three window columns cannot be candidates together. `HW1` and `HW2` clear **0 of 12** partial cells each; `HW1` is retained as the CONDITIONING column every depth-coupled construction is read against, which is a different argument from relevance and is labelled as one. |
| **recorded injury history is not injury history** | slot coverage 1.0000, and **51.9–59.9% of players carry a recorded window total of exactly zero**. A zero means "nothing reached the public record", and the under-recording is not random across leagues or across the value distribution. |
| **one measurement argues against the direction given** | `HI2` was excluded as zero-dominated, and it clears the partial floor in **6 of 12** cells against `HI1`'s 0 and `HI3`'s 1. The inventory follows the direction and prints the evidence against it in §8.3 rather than burying it. |
| **`PAdj Interceptions` measured twice, 6 of 12 against 4 of 12** | identical constructions, different permutation seeds. A 2-cell swing comes out of the sampling, which is itself an argument against reading a cell COUNT rather than a margin — assigned to the selection stage. |

### What round four changed

| | |
|---|---|
| **`T1` approved** | expected involvement (`xG per 90` + `xA per 90`), all outfield positions. Its case rests entirely on the partial association, which clears the permutation floor in 9 of 9 cells and grows with the horizon. |
| **`A5` is league-only** | the League-Tier fallback is removed. Where a player's own league cannot support a median before season Y, A5 is **undefined** — structural absence, never imputed. Goalkeeper coverage 0.9990 → 0.8800; on shared rows the two versions are identical and ρ moves at most +0.0116. |
| **`C2` reference made temporally valid** | the Club-Tier median now uses seasons ≤ Y. The leak was material: the reference moved a median 0.22 log units, 80% of defender rows moved by more than 0.05, and **C2's round-one claim to beat raw log MV in all twelve cells collapses to zero of twelve.** |
| **`D2`, `D3`, `D7` documented** | they were approved in round one and had four of the seven documentation items. The partial association, the exact discordant share and the whole-vocabulary nearest-input screen now exist for them, and the category summary that silently dropped all three now fails the run instead. |
| **the historical round** | the multi-season slot convention is **derived, not assumed** — 841,661 matched slot observations agree at 1.000000 that `_s1` is the cutoff. |
| **the permutation floor is per FEATURE** | the restricted block permutation matches donor players on row count, so it cannot break an association that runs through window depth. Inside one goalkeeper cell the per-feature block p95 ranges 0.0165 to 0.1854 — elevenfold. A pooled per-cell floor is driven by the worst feature in the pool and would reject every genuine performance construction. |
| **the duplicate rule gained a second condition** | the reorder share alone is not scale-free under ties: `HI3` reorders *fewer* pairs against `inj_count` than `HA2` does against `A2` at a rank correlation of 0.69 against 0.94. A construction is now a duplicate when it reorders under 5% of pairs **and** ranks with the approved column at 0.90 or above. |
| **`HA2_mv_vs_prev` withdrawn** | `mv_season_start_eur[Y]` is `mv_season_end_eur[Y−1]` to the euro on 87.5–92.0% of rows, so the approved `A2` is already a between-season change. The evidence stays measured, as `D10`'s did. |
| **goalkeepers have no Group B** | the only bounded goalkeeper rate carrying anything is `Save rate, %`, already a direct output in Group A. The slot is left empty rather than filled with a metric at 0.0180. |
| **the regression F-test cannot fill the ANOVA slot** | `F = r²(n−2)/(1−r²)` is strictly increasing in \|r\| at fixed n — rank agreement with \|Pearson r\| is 1.000000 at fixed n in all twelve cells. The continuous-target analogue that *does* work is the correlation ratio η over quantile bins of the **feature**, which invents no target categories. |

### What round three added

| | |
|---|---|
| **the comparison** | 4 of 15 classification definitions are *identical* to market-value approvals (`F009`≡`D2`, `F027`≡`S1`, `F029`≡`R6`, `F006`≡`U2`), arrived at independently. Classification represents 2 of 5 dimensions; market value represents all 5. |
| **`T3` rejected** | the smart-pass share classification approved (`F086`) is a duplicate here — ρ +0.9859 with `Smart passes per 90`, reordering 4.32% of pairs. |
| **`T5` held** | the goalkeeper forward-pass share has the strongest *marginal* association of the five transfer candidates (−0.094 to −0.124) and a partial of **+0.0012**. The clearest case in the study for carrying a partial criterion. |
| **`T1`, `T2` proposed** | expected involvement (xG+xA) and the offensive share of contests, both grade C, both for individual review. |
| **the selection rule** | two criteria — marginal and partial Spearman — joined by **union**. They disagree on real data (rank agreement 0.0345) and agree under the null (0.9430), so the union costs 12.6% more chance exposure instead of the 101% independence would imply. |
| **three transfers refused** | η² and Cliff's δ need a grouped target and have none here; the observed-to-null ratio is degenerate at this sample size; the categorical ω² ≥ 0.010 benchmark measures a different quantity once the roles swap. |

### What round two changed

| | |
|---|---|
| **`D10` withdrawn** | it is the approved input `Prevented goals per 90` (ρ 0.9997). The duplication test compared a candidate only to its own components; it now screens the whole approved vocabulary. |
| **`A5` redefined** | reference is the player's own league (`mv_anchor_comp`), seasons ≤ Y, `min_n` = 10. It does **not** beat raw `log MV` — retained on complementarity, with the negative gain on the record. |
| **`C2` flagged** | it reorders only 3.1–4.7% of pairs against the raw valuation, so `C2` and `A1` are close to collinear. Both remain approved; the fact is handed to the selection stage. |
| **three statistics corrected** | the `A2` coverage denominators, the reversion-versus-coupling reading, and `(1 − τ_b)/2`, which is not a discordant-pair proportion under ties. |
| **the headline finding** | holding age and the current valuation fixed, the professional vocabulary's association with the target is **larger** for 147 of 231 metrics, and the forward-passing family changes sign. |
| **36 new candidates** | 23 proposed (4 grade A, 11 B, 8 C), 8 held, 5 rejected as duplicates. |

## The three things to know before reading anything else

1. **The target is a change, and its baseline is an input.** y_H = log(MV[Y+H]) − log(MV[Y]), and
   MV[Y] is the candidate input `mv_season_end_eur`. Every economic input therefore correlates
   negatively with the target — but round two established that **this is not simply mean
   reversion**: the subtraction alone produces no association under a random walk, and the data
   carries the signature of both genuine reversion and transient pricing error (`REPORT.md` §3.5).
2. **The inputs explain today far better than tomorrow.** All non-economic inputs together reach a
   rank R² of 0.62–0.69 against the current valuation and 0.09–0.12 against the one-year change.
   **Age is the only information block that explains the change better than the level.**
3. **Career-classification conclusions do not transfer.** They were re-measured, not assumed, and
   several came out differently — League Tier is near-binary there and spans all eight tiers here.
   What does transfer is the *method*: understand the data, investigate the relationships, construct
   candidates with a stated mechanism, measure each against its own components, and only then
   select.

## Layout

```
market_value/
├── OBJECTIVE.md      the prediction question, targets, horizons, population, raw base
├── WORKFLOW.md       the remaining stages, and what the selection stage must settle
├── README.md         you are here
└── eda/
    ├── INVENTORY_SINGLE_SEASON.md   THE APPROVED INVENTORY: 16 definitions
    ├── COMPARISON_CLASSIFICATION.md the comparison, and the T1/T2 proposals
    ├── PROPOSAL.md            Part A approved, Part B new, Part C negative
    ├── REPORT.md              round one: the single-season investigation
    ├── REPORT_EXTENDED.md     round two: corrections, the partial-association finding, D5
    ├── PROPOSAL_ROUND1.md     the round-one proposal, preserved unchanged
    ├── VERIFICATION.txt       round one re-asserted from the evidence (m09)
    ├── VERIFICATION_ROUND2.txt  round two re-asserted from the evidence (m18)
    ├── VERIFICATION_ROUND3.txt  round three re-asserted from the evidence (m24)
    ├── scripts/   _mv loader and measures · _cand round-one definitions · _x round-two
    │              measures and the metric families · _cand2 round-two definitions
    │              _pro the proposal generator's token machinery
    │              m01 objective · m02 targets · m03 raw information · m04 marginal
    │              m05 structure · m06 shape and conditioning · m07 constructions
    │              m08 figures · m09 verify (round one) · m10 round-one proposal
    │              m11 corrections · m12 vocabulary · m13 relationships
    │              m14 round-two constructions · m15 re-screen · m16 the redefined A5
    │              m17 consolidated proposal · m18 verify (round two) · m19 figures
    │              _entries the authored text of every entry, read by BOTH m17 and m22
    │              _cand3 the classification-transfer definitions
    │              m20 transfer · m21 selection measures · m22 inventory
    │              m23 decision rules · m24 verify (round three)
    │              _hist the historical-window machinery and the four operators
    │              _hcand the historical candidate definitions
    │              _hentries the authored text of every historical entry
    │              m25 the three documentation corrections, measured
    │              m26 the multi-season window, derived · m27 historical candidates
    │              m28 the ANOVA-slot candidates · m29 historical proposal
    │              m30 verify (round four) · m31 the selection addendum
    │              m32 the duplication screen · m33 the round-five refinement
    │              m33b the exact Block-A structure at depth 2
    │              m34 the refined inventory · m35 verify (round five)
    │              _hprof the professional expectation per metric, authored
    │              _hsigned the signed evidence table and the round-six decision rule
    │              m36 the context control · m37 the professional evidence review
    │              m38 verify (round six)
    │              m39 shared signed evidence · m39b the pool review
    │              m40 the final consolidated proposal · m41 verify (round seven)
    ├── final/     THE ADOPTED SPECIFICATION
    │     SPEC_FINAL.md          the specification and closure record
    │     VALIDATION.txt         209 checks, all passing
    │     scripts/  f01 spec · f02 build · f03 validate · f04 evidence · f05 document
    │     data/     the eight datasets, registries and candidate input lists
    │     evidence/ the signed associations for the approved inventory
    │     f06_verify.py           47 checks on the document itself
    │     selection/ statistical feature selection — CLOSED
    │           METHODOLOGY.md           the adopted method and its justification
    │           SENSITIVITY_FULL.md      per-dataset retention at all four thresholds
    │           SELECTION_VALIDATION.txt 64 checks on the selection stage
    │           SELECTION_COMPARISON.md  the configuration comparison  (research record)
    │           THRESHOLD_SENSITIVITY.md the threshold comparison      (research record)
    │           selected/  data · registry · inputs · decisions · encoding + SELECTION_SUMMARY.csv
    │           scripts/ gsel REUSABLE PROCEDURE · gtax taxonomy · g00 statistics
    │                    g01 measure · g01b regrouping correction · g02 compare
    │                    g02b complementarity · g03/g04 comparison docs · g05 select
    │                    g06 sensitivity · g07 methodology · g08 validate
    ├── evidence/         one CSV per measurement, plus each script's own log
    └── figures/          twelve figures, each generated from the evidence files
```

## Reproduction

From the repository root (`Final Data`). The Hebrew path requires `-X utf8`; `-I` isolates the
interpreter, which is why each script re-inserts its own directory on `sys.path`.

```bash
V=research/academic_research/full_research/feature_engineering/stage_02_classical/market_value/eda

python -X utf8 -W ignore -I $V/scripts/m01_objective.py              # ~1 min
python -X utf8 -W ignore -I $V/scripts/m02_targets.py                # ~1 min
python -X utf8 -W ignore -I $V/scripts/m03_raw_information.py        # ~1 min
python -X utf8 -W ignore -I $V/scripts/m04_marginal.py               # ~15 min  (distance correlation)
python -X utf8 -W ignore -I $V/scripts/m05_structure.py              # ~2 min
python -X utf8 -W ignore -I $V/scripts/m06_shape_and_conditioning.py # ~4 min
python -X utf8 -W ignore -I $V/scripts/m07_constructions.py          # ~40 min  (paired bootstrap)
python -X utf8 -W ignore -I $V/scripts/m08_figures.py                # ~1 min
python -X utf8 -W ignore -I $V/scripts/m10_proposal.py               # ~1 min  -> PROPOSAL_ROUND1.md
python -X utf8 -W ignore -I $V/scripts/m09_verify.py                 # ~1 min, exits non-zero on failure

# round two
python -X utf8 -W ignore -I $V/scripts/m11_corrections.py            # ~10 min
python -X utf8 -W ignore -I $V/scripts/m12_vocabulary.py             # ~8 min
python -X utf8 -W ignore -I $V/scripts/m13_relationships.py          # ~6 min
python -X utf8 -W ignore -I $V/scripts/m14_constructions2.py         # ~60 min  (paired bootstrap)
python -X utf8 -W ignore -I $V/scripts/m15_rescreen.py               # ~4 min
python -X utf8 -W ignore -I $V/scripts/m16_a5_league.py              # ~5 min
python -X utf8 -W ignore -I $V/scripts/m17_proposal.py               # ~1 min  -> PROPOSAL.md
python -X utf8 -W ignore -I $V/scripts/m19_figures2.py               # ~1 min
python -X utf8 -W ignore -I $V/scripts/m18_verify2.py                # ~2 min, exits non-zero on failure

# round three
python -X utf8 -W ignore -I $V/scripts/m20_transfer.py               # ~12 min
python -X utf8 -W ignore -I $V/scripts/m21_selection.py              # ~35 min  (permutation floors)
python -X utf8 -W ignore -I $V/scripts/m22_inventory.py              # ~1 min  -> INVENTORY_SINGLE_SEASON.md
python -X utf8 -W ignore -I $V/scripts/m23_rules.py                  # ~15 min
python -X utf8 -W ignore -I $V/scripts/m24_verify3.py                # ~2 min, exits non-zero on failure

# round four — the historical representation
python -X utf8 -W ignore -I $V/scripts/m25_corrections.py           # ~8 min
python -X utf8 -W ignore -I $V/scripts/m26_hist_structure.py              # ~20 min  (slot convention, derived)
python -X utf8 -W ignore -I $V/scripts/m27_hist_candidates.py        # ~90 min  (per-feature permutation floors)
python -X utf8 -W ignore -I $V/scripts/m28_variance_measures.py           # ~10 min
python -X utf8 -W ignore -I $V/scripts/m32_duplication.py           # ~15 min
python -X utf8 -W ignore -I $V/scripts/m29_hist_proposal.py          # ~1 min  -> HISTORICAL_PROPOSAL.md
python -X utf8 -W ignore -I $V/scripts/m31_selection_addendum.py     # ~1 min
python -X utf8 -W ignore -I $V/scripts/m30_verify4.py                # ~3 min, exits non-zero on failure

# round five — the refinement
python -X utf8 -W ignore -I $V/scripts/m33_refinement.py             # ~45 min  (the DEF Group A candidates
                                                                     #           are the only new permutation work)
python -X utf8 -W ignore -I $V/scripts/m33b_depth2_structure.py      # ~4 min
python -X utf8 -W ignore -I $V/scripts/m34_hist_inventory.py         # ~1 min  -> HISTORICAL_INVENTORY.md
python -X utf8 -W ignore -I $V/scripts/m35_verify5.py                # ~3 min, exits non-zero on failure

# round six — the professional-development evidence review
python -X utf8 -W ignore -I $V/scripts/m36_context_probe.py          # ~12 min  (no permutation)
python -X utf8 -W ignore -I $V/scripts/m37_professional_review.py    # ~1 min  -> PROFESSIONAL_EVIDENCE.md
python -X utf8 -W ignore -I $V/scripts/m38_verify6.py                # ~3 min, exits non-zero on failure

# round seven — the final consolidated proposal
python -X utf8 -W ignore -I $V/scripts/m39_shared_evidence.py        # ~20 min  (no permutation)
python -X utf8 -W ignore -I $V/scripts/m39b_pool_review.py           # ~25 min  (no permutation)
python -X utf8 -W ignore -I $V/scripts/m40_final_proposal.py         # ~1 min  -> HISTORICAL_FINAL.md
python -X utf8 -W ignore -I $V/scripts/m41_verify7.py                # ~4 min, exits non-zero on failure
```

### The adopted specification — build, validate, document

```bash
F="research/academic_research/full_research/feature_engineering/stage_02_classical/market_value/final"
python -X utf8 -W ignore -I $F/scripts/f01_spec.py        # the specification, self-checking
python -X utf8 -W ignore -I $F/scripts/f02_build.py       # ~6 min  -> the eight datasets
python -X utf8 -W ignore -I $F/scripts/f03_validate.py    # ~8 min, exits non-zero on failure
python -X utf8 -W ignore -I $F/scripts/f04_evidence.py    # ~4 min  -> the associations
python -X utf8 -W ignore -I $F/scripts/f05_document.py    # ~1 min  -> SPEC_FINAL.md
python -X utf8 -W ignore -I $F/scripts/f06_verify.py      # ~1 min, exits non-zero on failure
```

`f03` verifies the DATASETS (209 checks); `f06` verifies the DOCUMENT against the specification
module and the delivered data (47 checks) — every association it prints, every list it claims and
the scope boundary it asserts.

### Statistical feature selection (closed)

```bash
G="$F/selection"
python -u -X utf8 -W ignore -I $G/scripts/g01_measures.py         # ~79 min -> the four statistics
python -u -X utf8 -W ignore -I $G/scripts/g01b_regroup.py         # ~2 min  -> grouping correction
python -X utf8 -W ignore -I $G/scripts/g02_compare.py             # ~1 min  -> the configurations
python -X utf8 -W ignore -I $G/scripts/g02b_complementarity.py    # ~2 min  -> the measure tests
python -X utf8 -W ignore -I $G/scripts/g03_document.py            # ~1 min  -> SELECTION_COMPARISON.md
python -X utf8 -W ignore -I $G/scripts/g04_thresholds.py          # ~1 min  -> THRESHOLD_SENSITIVITY.md
python -u -X utf8 -W ignore -I $G/scripts/g05_select.py           # ~3 min  -> the eight selected sets
python -X utf8 -W ignore -I $G/scripts/g06_sensitivity_full.py    # ~1 min  -> SENSITIVITY_FULL.md
python -X utf8 -W ignore -I $G/scripts/g07_methodology.py         # ~1 min  -> METHODOLOGY.md
python -X utf8 -W ignore -I $G/scripts/g08_validate.py            # ~2 min  -> 64 checks
```

`g01` is the only expensive step; everything after it reuses `evidence/g01_measures.csv`.
`scripts/gsel.py` is the procedure itself, written to be applied to the MALMAS and hybrid
candidate pools without modification — it takes a measurements frame, a development panel and a
candidate list, and knows nothing about market value specifically.

Round five **reuses** the round-four measurements rather than repeating them. The only new
permutation work is the six defender direct-output metrics in `m33` section 2, measured because
the rebalance proposed two constructions the round-four pool did not contain. Everything else
reads `evidence/`.

`m04` and `m07` are the slow steps and both write their full output to `evidence/`, so `m08` and
`m09` read CSVs rather than re-measuring. Every random draw is seeded
(`numpy.random.default_rng(20261222)`); no `hash()` is used anywhere, because Python salts it per
process.

## Scope boundary, enforced

`m09_verify.py` (round one, **125 checks**), `m18_verify2.py` (round two, **174 checks**),
`m24_verify3.py` (rounds three and four on the single-season work, **122 checks**),
`m30_verify4.py` (round four, the historical representation and the selection addendum,
**61 checks**), `m35_verify5.py` (round five and the round-six decisions, the inventory,
**104 checks**) `m38_verify6.py` (round six, the professional-evidence review, **50 checks**) and
`m41_verify7.py` (round seven, the final proposal, **68 checks**) each scan
every script in `eda/scripts/` for estimator, resampling, selection, imputer and scaler
identifiers and fail if any appears. They assert that the loader returns development rows only in
all eight cells, and that no script but the loader and the objective census opens a dataset
directly. Between them they re-derive every number printed in every document; a figure that
cannot be re-derived is a failure, not a rounding difference. **704 checks, all passing** — and
with `f03_validate.py` (209) and `f06_verify.py` (47) on the adopted specification and
`g08_validate.py` (64) on the selection stage, **1,024 checks across the stage, all passing** on a
clean end-to-end run. `g08` verifies the development-only restriction by recomputing recorded
statistics on both row sets rather than by reading a log.
`m38` additionally re-derives all 105 of the round-six verdicts from the three stated conditions,
independently of the code that applied them.

Each verifier exempts the others from its own string scan, because a verifier has to name the
string it searches for. Round five made that exemption a RULE about the filename (`'_verify' in
f`) rather than the hard-coded list of verifiers each one happened to be written beside — the
list silently excluded the new verifier from nothing and broke two passing suites the moment it
was added.

## Inputs consumed, none modified

`stage_01_data_construction/enriched/data/market_value/<POS>_{single,multi}.parquet` and
`enriched/INPUT_SPECIFICATION.json`. The approved datasets, targets, population, split assignment,
professional metric sets and the single/multi separation are unchanged.
