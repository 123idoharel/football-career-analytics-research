# H2 FINDINGS — RAW representation

# 1. THE CORRECTED H2, AND ITS PROVENANCE

## 1.0 The authoritative H2, as amended 2026-10-11

> **H2 — Advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics.**

The reading is **comparative**, in the spirit of the NBA study: how substantial and prominent are the explanatory signals carried by advanced indicators and by developmental information, **relative to the basic professional baseline**. It is **not an incremental-value or ablation hypothesis** - no ablation is performed anywhere in this study, and no claim is made that any family "adds" predictive performance.

Two components, evidenced separately in parts 2-4, then together:

```
Component A   advanced professional information
              ADVANCED_PERFORMANCE (17), against
              TRADITIONAL_OUTPUT (22) as the basic baseline
Component D   development across the observed window
              16 features in 4 sub-domains (PRE_MODEL §18-§21)
```

## 1.0b The final professional taxonomy (version 2, 2026-10-11)

Exactly **two** professional-statistics families, development as the separate temporal component, and three non-professional information families:

| Family | n | What it is |
|---|---:|---|
| `TRADITIONAL_OUTPUT` - basic | **22** | direct output, volume or count-rate statistics |
| `ADVANCED_PERFORMANCE` | **17** | derived, quality, expected, adjusted, possession-adjusted, success-rate or outcome-over-expectation measures |
| `DEVELOPMENT_TREND` | 13 | Form-A change features - the professional and role half of Component D |
| `CONTEXT_EXPOSURE` | 6 | participation, tier and availability |
| `MARKET_VALUATION` | 5 | market value and transfer history - H2B |
| `PHYSICAL_DEMOGRAPHIC` | 2 | age and height |

**There is no longer a separate `EFFICIENCY_RATE` professional family.** Its 11 success-rate members are advanced professional information and now sit inside `ADVANCED_PERFORMANCE`, which moves from 6 members to 17. **No feature was added, dropped or re-valued** - the 65 candidates and every SHAP value are bit-for-bit unchanged; only the family label of those 11 features moved. The version-1 6/11 partition is retained in `family_map.py` as `V1_ADVANCED_CORE_6` / `V1_EFFICIENCY_RATE_11`, needed only to read pre-amendment artefacts.

**This is a restoration, not a new hypothesis.** The wording above is the one frozen upstream before any model was fitted; the amendment of 2026-10-11 (PLAN §26) repairs a narrowing that happened downstream and was never recorded as an intentional scope change. The two formulations are both quoted below so the historical record cannot be confused with the current rule.

## 1.1 The original, broad formulation — now restored

`PRE_MODEL_RESEARCH_DESIGN.md` §6, under the heading **"H2 — Advanced and developmental information"** (v1 2026-10-05 through v7 2026-10-06, the frozen golden reference for the input side):

> Advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value alongside traditional football statistics.

That section states the candidate pool spans **six information domains** — traditional professional statistics, advanced professional statistics, participation/role, market-value information, competition-level context, and development across the window — and that **"Development is represented in four domains, all retained"**: professional development (§18), role development (§19), market-value development (§20) and competition-tier development (§21). It also states: **"H2 is not implemented as an ablation experiment … all approved candidate information enters the pool and the downstream feature selection plus model importance / SHAP answers which domains matter."**

**So yes — H2 was originally intended to cover both advanced current-performance information *and* developmental information across the observed window.**

## 1.2 The narrow formulation in force until 2026-10-11 — **superseded**

`COMPLETE_RESEARCH_PLAN.md` §15 and `00_protocol_and_config/PROTOCOL.md` §13, identical wording:

> **H2 — advanced professional indicators carry substantial explanatory value relative to traditional output statistics.** Evaluated **through SHAP only**, paralleling the paper's treatment of PER and WS. **There is no advanced-feature ablation experiment.** Feature families are frozen **before any SHAP value is computed**.

`EXECUTION_FROM_POOLS.md` carried the same narrow wording and routed it to E15. PLAN §17.5 summary 3 operationalised it as a single quantity — the `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` rank-percentile contrast — and §17.6 wrote the verdict rule in terms of that contrast alone. **All three documents were amended on 2026-10-11.** That narrow contrast survives intact as Component A, in parts 2 and 3; what changed is that it is no longer the whole of H2.

## 1.3 Where and how the formulation narrowed

The narrowing happened **at the downstream planning stage**, when `COMPLETE_RESEARCH_PLAN.md` and `PROTOCOL.md` were written over the already-frozen input-side design. Two documented decisions produced it jointly:

1. **H2 was bound to the NBA paper's own H2** — "paralleling the paper's treatment of PER and WS". The NBA study contrasts advanced composite metrics against traditional box-score statistics and has **no developmental analogue**; the family map duly labels `DEVELOPMENT_TREND` "no analogue (**C**)". The NBA-parallel register records H2 as provenance **A** — taken from the paper.
2. **H2 was operationalised as one family contrast**, in §17.5 summary 3 and §17.6, which admits exactly two of the seven families.

**Was the narrowing explicitly justified as a decision? No.** Searched across both downstream documents: `DEVELOPMENT_TREND` appears only as a family-map row, there is no sentence tying it to H2 or explaining its exclusion from the H2 test, the superseded-items register records no H2 scope change, and the §26 amendment log has no entry for it. The only restatement note in either document concerns **directionality** ("H1/H2/H3 restated directionally where the paper is directional"), not scope.

So the developmental half of H2 was **not deleted from the study** — those features were built, selected, SHAP-ranked, and are reported in §17.5 summary 2 and in parts 4 and 5 below — but it **ceased to be part of the H2 *test***, as an implicit consequence of adopting the NBA parallel rather than as a recorded methodological choice.

## 1.4 Where the original developmental concept now lives

The original four development domains are **16 features spread across three families**, only one of which is a professional family:

| Original domain (PRE_MODEL §6) | features | current family |
|---|---:|---|
| professional development (§18, `trend_*`) | 12 | `DEVELOPMENT_TREND` |
| role development (§19, `minutes_share_trend_horizon`) | 1 | `DEVELOPMENT_TREND` |
| market-value development (§20, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`) | 2 | `MARKET_VALUATION` |
| competition-tier development (§21, `tier_direction_horizon`) | 1 | `CONTEXT_EXPOSURE` |

Success-rate ratios were never a separate domain in the original §6 list either - they sit inside "professional statistics" there - which is consistent with the version-2 decision to carry them inside `ADVANCED_PERFORMANCE` rather than as a family of their own.

## 1.5 Why the restored wording is the authoritative one

**Since 2026-10-11 the restored full wording is authoritative, and PLAN §15 / PROTOCOL §13 / `EXECUTION_FROM_POOLS.md` now carry it.** Before the amendment the narrow downstream wording governed the test, on the following reasoning, which is preserved here because it explains how the narrowing survived as long as it did. The document hierarchy says: `COMPLETE_RESEARCH_PLAN.md` is marked **FROZEN**, with scope "from the 16 canonical POOL files through to the representation comparison", while `PRE_MODEL_RESEARCH_DESIGN.md` declares that it **"does not cover … feature selection, imbalance handling, hyperparameter tuning, model training, evaluation, SHAP"**. H2 is evaluated entirely inside that downstream scope, so the downstream document governs how it is tested.

That reasoning is sound about *where* H2 is tested, but it does not license *changing what H2 claims*. The input-side document is the authority for the research question itself, and it had already frozen the two-part question before any model existed. The amendment therefore aligns the test with the question rather than the reverse.

## 1.6 What the amendment changed, and what it did not

| | |
|---|---|
| **Changed** | the H2 wording in PLAN §15, PROTOCOL §13 and `EXECUTION_FROM_POOLS.md`; the §17.6 interpretation rule; the E15 evidence package; this document, `E15_REPORT.md` and `RAW_EXECUTION_REPORT.md` |
| **Not changed** | the frozen family map §17.4 — no family identity, no membership, no count; `PRE_MODEL_RESEARCH_DESIGN.md`, which already carried the correct wording and is left as provenance; every model, fold, tuning result, prediction and SHAP value; the sealed TEST set |
| **Re-run** | **E15 only.** Component membership is an E15-level interpretation construct over already-frozen E14 output. E08, E09, E10 and E14 were not re-executed. |
| **The E18 freeze** | re-frozen in place after both amendments, taxonomy version 2, 249 artefacts, 27 of 27 E18 assertions passed. The pre-amendment root was `6e6dd9e2…41a485`; the current root and the full superseded chain live in `e18_freeze/results/FROZEN.txt`, which this document does not duplicate because it is itself inside the frozen set. One permanent result tree; no duplicate. |

---

# 2. COMPONENT A — ADVANCED-CURRENT, AT FAMILY LEVEL

The pre-existing narrow analysis, **unchanged and re-used in full**. Its scope was never wrong; it was narrower than H2. Under the amendment it is Component A of two.

## The pre-specified interpretation rule (PLAN §17.6)

H2 is evaluated **through SHAP only**. There is no advanced-feature ablation experiment, and none was added. The verdict is one of exactly three labels:

- `consistent evidence supporting H2`
- `mixed evidence`
- `no evidence supporting H2`

## Verdict

### `mixed evidence`

## The evidence this verdict rests on

- the overall ADVANCED - TRADITIONAL mean rank-percentile contrast is -0.0301
- per position: GK +0.0067, DEF +0.1192, MID -0.1289, FWD -0.1175
- per algorithm: RF -0.0344, XGB -0.0066, MLP -0.0494
- per horizon: RS1 -0.0699, RS1_2 -0.0127, RS1_3 -0.0384, RS1_5 +0.0004
- cell-level sign is positive in 20 of 48 cells
- direction is uniform across positions: False; across algorithms: True; across horizons: False

### The ADVANCED vs TRADITIONAL contrast, per position

| Position | eligible ADV | eligible TRAD | mean Δ percentile | median Δ | sign |
|---|---:|---:|---:|---:|---|
| GK | 7 | 5 | +0.0067 | +0.0855 | + |
| DEF | 10 | 11 | +0.1192 | +0.1905 | + |
| MID | 9 | 14 | -0.1289 | -0.1802 | - |
| FWD | 8 | 13 | -0.1175 | -0.1760 | - |

**Why this is a per-member comparison.** `TRADITIONAL_OUTPUT` has 2–4× as many eligible members as `ADVANCED_PERFORMANCE` in every position, so any raw count of Top-k appearances would favour the larger family by construction. Every statistic above is a mean or median rank percentile, or a rate per eligible member.

### Family rank-percentile summary, pooled over positions

| Family | eligible members | mean percentile | median | IQR |
|---|---:|---:|---:|---|
| `ADVANCED_PERFORMANCE` | 16 | 0.4442 | 0.4583 | 0.2133–0.6601 |
| `TRADITIONAL_OUTPUT` | 22 | 0.4785 | 0.4706 | 0.2500–0.7230 |
| `DEVELOPMENT_TREND` | 13 | 0.4527 | 0.4350 | 0.2394–0.6535 |
| `CONTEXT_EXPOSURE` | 6 | 0.5326 | 0.5676 | 0.2764–0.8256 |
| `MARKET_VALUATION` | 5 | 0.6241 | 0.7143 | 0.3235–0.9545 |
| `PHYSICAL_DEMOGRAPHIC` | 2 | 0.5902 | 0.7273 | 0.2248–0.9451 |

## Why this label, and not another

PLAN §17.6 reserves `consistent evidence supporting H2` for a contrast that favours `ADVANCED_PERFORMANCE` **and holds in direction across positions, algorithms and horizons**. Here it does not:

- **The direction flips by position, with large magnitudes.** DEF +0.1192 and GK +0.0067 favour ADVANCED; MID -0.1289 and FWD -0.1175 favour TRADITIONAL. These are not marginal wobbles — they are among the largest effects in the table, and they point opposite ways.

- **The direction also flips by horizon**: RS1 -0.0699, RS1_2 -0.0127, RS1_3 -0.0384, RS1_5 +0.0004.

- **The algorithm dimension is uniform but tiny**: RF -0.0344, XGB -0.0066, MLP -0.0494. Consistency across algorithms with near-zero magnitude is not evidence of prominence.

- **At cell level the split is almost even**: 20 of 48 positive, 28 negative.

The overall mean of -0.0301 is therefore an average over position-level effects that genuinely disagree, not a small consistent effect. `mixed evidence` is the label the frozen rule assigns to exactly this pattern. Equally, `no evidence supporting H2` would be wrong: ADVANCED indicators are clearly prominent in DEF and GK.

## A cross-family observation, reported because the family map makes it available

Ranked by pooled mean rank percentile, `MARKET_VALUATION` (0.6241 over 5 eligible members) sits above every other family, including both `ADVANCED_PERFORMANCE` (0.4442) and `TRADITIONAL_OUTPUT` (0.4785). `MARKET_VALUATION` is a **category-C football addition with no NBA analogue**, so this is not part of the NBA parallel and is not evidence for or against H2 — it is a descriptive observation the frozen family map permits, recorded here rather than discarded.


---

# 3. COMPONENT A — ADVANCED-CURRENT, AT INDIVIDUAL LEVEL

This is the second of the three analytical levels. A family average can conceal a very strong individual advanced indicator, and it can equally be propped up by one. This second lens asks the per-feature question **alongside** the family question above, using the same frozen E14/E15 rank rows and the same eligibility-aware rules. **The family-level analysis above is unchanged.**

## Every individual ADVANCED_PERFORMANCE indicator

| Indicator | eligible in | cells | mean pct | median | best rank seen | Top-3 | Top-5 | cells above midpoint |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `xG against per 90` | GK | 3 | **0.7292** | 0.6875 | 4 | 0 | 1 | 3 of 3 |
| `Accurate progressive passes, %` | DEF | 12 | **0.6930** | 0.6565 | 3 | 1 | 2 | 11 of 12 |
| `Prevented goals per 90` | GK | 9 | **0.5752** | 0.6667 | 6 | 0 | 0 | 7 of 9 |
| `Aerial duels won, %` | DEF, FWD, GK, MID | 39 | **0.4667** | 0.5000 | 4 | 0 | 4 | 19 of 39 |
| `xG per 90` | DEF, FWD, MID | 30 | **0.4663** | 0.5282 | 3 | 1 | 2 | 16 of 30 |
| `Defensive duels won, %` | DEF, FWD, MID | 27 | **0.4649** | 0.4118 | 5 | 0 | 1 | 12 of 27 |
| `Accurate long passes, %` | DEF, GK, MID | 36 | **0.4618** | 0.4846 | 3 | 1 | 3 | 15 of 36 |
| `PAdj Sliding tackles` | DEF, MID | 24 | **0.4564** | 0.5071 | 7 | 0 | 0 | 12 of 24 |
| `PAdj Interceptions` | DEF, FWD, MID | 33 | **0.4555** | 0.4828 | 3 | 1 | 3 | 15 of 33 |
| `xA per 90` | DEF, FWD, MID | 36 | **0.4415** | 0.4650 | 3 | 2 | 3 | 15 of 36 |
| `Accurate passes, %` | DEF, FWD, MID | 36 | **0.4341** | 0.3938 | 4 | 0 | 1 | 15 of 36 |
| `Save rate, %` | GK | 12 | **0.3620** | 0.2708 | 6 | 0 | 0 | 4 of 12 |
| `Accurate crosses, %` | DEF | 9 | **0.3274** | 0.2286 | 11 | 0 | 0 | 2 of 9 |
| `Shots on target, %` | FWD | 12 | **0.3083** | 0.3778 | 17 | 0 | 0 | 1 of 12 |
| `Successful dribbles, %` | FWD, MID | 18 | **0.3071** | 0.2656 | 5 | 0 | 1 | 4 of 18 |
| `clean_sheet_rate` | GK | 12 | **0.2929** | 0.3019 | 5 | 0 | 1 | 1 of 12 |

**All 17 advanced indicators are published - the weak ones and the one eligible nowhere included.** Three structural facts precede any comparison:

1. **3 of the 16 eligible members clear the 0.5 scale midpoint**, and the family spans 0.7292 down to 0.2929. It is genuinely heterogeneous, so a single family mean cannot represent it and H2 must be read at both levels.
2. **1 of the 17 are candidates in all four positions** (`Aerial duels won, %`); the rest are position-specific by construction, so "the `ADVANCED_PERFORMANCE` family" is not one construct measured everywhere.
3. **One member, `Accurate short / medium passes, %`, reached no final set in any of the 16 datasets** and is published as eligible-nowhere rather than dropped (E09 per-fold retention 0.2812).

## The strongest individual TRADITIONAL_OUTPUT competitors

| Indicator | eligible in | cells | mean pct | best rank seen | Top-3 |
|---|---|---:|---:|---:|---:|
| `Conceded goals per 90` | GK | 12 | **0.8061** | 1 | 5 |
| `Shots per 90` | FWD, MID | 24 | **0.6961** | 2 | 4 |
| `Non-penalty goals per 90` | FWD, MID | 24 | **0.6231** | 4 | 0 |
| `Offensive duels per 90` | FWD | 12 | **0.6030** | 4 | 0 |
| `Assists per 90` | FWD, MID | 24 | **0.5825** | 4 | 0 |
| `Progressive passes per 90` | DEF, MID | 21 | **0.5760** | 3 | 2 |
| `Passes per 90` | DEF, FWD, GK, MID | 39 | **0.5549** | 2 | 9 |
| `Passes to penalty area per 90` | FWD, MID | 24 | **0.5242** | 3 | 1 |
| ... 13 more | | | | | |
| `Fouls suffered per 90` (weakest of 22) | FWD | 12 | 0.2162 | 9 | 0 |

All 22 traditional indicators are in `individual_feature_stats.csv`. **The single strongest individual feature in either family is `Conceded goals per 90` at 0.8061 - a traditional metric.**

## Where advanced indicators rank among ALL individual features

Rankings are computed **within each position**, where the candidate pool is fixed. Following the E15 rule that no column-level quantity is aggregated across positions, **no cross-position individual-feature ranking is produced**; per-position values are shown side by side rather than averaged.

| Position | features | best ADVANCED | its rank | best TRADITIONAL | its rank | ADV ahead? | ADV at rank 1 | ADV in Top-3 |
|---|---:|---|---:|---|---:|---|---:|---:|
| GK | 29 | `xG against per 90` | **#8** | `Conceded goals per 90` | #2 | no | 0 of 12 | 1 of 12 |
| DEF | 40 | `Accurate progressive passes, %` | **#4** | `Progressive passes per 90` | #8 | **yes** | 0 of 12 | 3 of 12 |
| MID | 41 | `Defensive duels won, %` | **#9** | `Shots per 90` | #6 | no | 0 of 12 | 0 of 12 |
| FWD | 39 | `Aerial duels won, %` | **#10** | `Shots per 90` | #5 | no | 0 of 12 | 2 of 12 |

**Advanced indicators do not occupy the very top of the SHAP rankings.** An advanced feature is the single most important feature of its cell in **0 of the 48 cells**. The best advanced indicator outranks the best traditional indicator in **1 of 4 positions** (DEF). In MID the best advanced indicator is only **#9 of 41**.

## Is the family signal broad-based or concentrated?

| Position | ADV members | family mean | strongest | weakest | spread | above midpoint | mean excl. strongest | shift |
|---|---:|---:|---|---|---:|---|---:|---:|
| GK | 6 | 0.4551 | `xG against per 90` 0.7292 | `clean_sheet_rate` 0.2929 | 0.4363 | **3 of 6** | 0.4399 | -0.0152 |
| DEF | 10 | 0.5444 | `Accurate progressive passes, %` 0.6930 | `Accurate crosses, %` 0.3274 | 0.3655 | **5 of 10** | 0.5269 | -0.0175 |
| MID | 9 | 0.3558 | `Defensive duels won, %` 0.5809 | `xA per 90` 0.2302 | 0.3507 | **2 of 9** | 0.3403 | -0.0155 |
| FWD | 8 | 0.3986 | `Aerial duels won, %` 0.6031 | `Defensive duels won, %` 0.2829 | 0.3201 | **2 of 8** | 0.3741 | -0.0245 |

The last two columns are an **arithmetic leave-one-out of the published percentile average** - what the same average would be with the strongest member rows excluded from the mean. It is **not a model ablation**: nothing was refitted and no feature was removed from any model.

**The family signal is broad-based rather than concentrated, but broad-based at a modest level.** Excluding the strongest member shifts the family average by only -0.0152 to -0.0245, so no single advanced indicator is carrying the family and the family average is an honest summary of its members. The corollary is the uncomfortable one: in MID **0 of 4** advanced members are individually above the midpoint, so that position weak family result reflects genuinely weak members throughout rather than one outlier dragging a strong family down.



---

# 4. COMPONENT D — DEVELOPMENT ACROSS THE OBSERVED WINDOW

The half of H2 that the narrow formulation had dropped, restored by the amendment of 2026-10-11. **Membership was fixed from the upstream design before any value was read** — the 16 development features of `PRE_MODEL_RESEARCH_DESIGN.md` §18-§21 — and it deliberately excludes level market value, transfer history, age, height, current minutes share, current tier-1 exposure and injury burden. Those are useful predictors but they are not development across the window; they stay in part 5 and in H2B.

**Component D verdict: `mixed evidence`**

| Evidence dimension | Value |
|---|---|
| members, pooled mean percentile | 16 eligible of 16 declared, mean **0.4303**, median 0.4305 |
| breadth | 6 of 16 members above the scale midpoint; Top-3 in 11 member-cells, Top-5 in 22 |
| concentration | strongest `trend_clean_sheet_rate` 0.7857; excluding it the component mean moves only **-0.0091** — broad-based, not carried by one member |
| persistence | **19 PERSISTENT, 13 BROAD, 1 LIMITED** across the (position × feature) pairs where it is a candidate |
| algorithm consistency | RF 0.4310, XGB 0.4398, MLP 0.4202 — a spread of 0.0196 |
| by position | GK 0.4740, DEF 0.3749, MID 0.4904, FWD 0.3925 |
| by horizon | RS1 NA (not a candidate horizon), RS1_2 0.3854, RS1_3 0.4359, RS1_5 0.4588 — **strengthening monotonically as the window lengthens** |
| selection stability (E09) | mean per-fold retention 0.8339 over 95 fold observations |
| vs `TRADITIONAL_OUTPUT` | pooled 0.4303 against 0.4785, a difference of **-0.0482**. Reported for comparability only: a change feature and a level feature do not measure the same thing, so this is secondary evidence, not the focal contrast |

## 4.1 The four development sub-domains

| Sub-domain | members | pooled mean | median | above midpoint | strongest | weakest |
|---|---:|---:|---:|---|---|---|
| D.1 Professional-performance development | 12 | **0.4743** | 0.4447 | 5 of 12 | `trend_clean_sheet_rate` 0.7857 | `trend_touches_in_box` 0.2692 |
| D.2 Role development | 1 | **0.3575** | 0.3780 | 0 of 1 | `minutes_share_trend_horizon` 0.3575 | `minutes_share_trend_horizon` 0.3575 |
| D.3 Market-value development | 2 | **0.5213** | 0.5350 | 1 of 2 | `mv_vs_prior_peak_horizon` 0.6335 | `mv_recent_change_horizon` 0.4540 |
| D.4 Competition-tier development | 1 | **0.1640** | 0.0274 | 0 of 1 | `tier_direction_horizon` 0.1640 | `tier_direction_horizon` 0.1640 |

**The developmental signal is concentrated in professional-performance development and market-value development.** Role development (`minutes_share_trend_horizon` 0.3575) and competition-tier development (`tier_direction_horizon` 0.1640, the weakest of the 64 features eligible anywhere) contribute almost nothing, and both are published here precisely because they are contrary evidence inside the component.

## 4.2 Every one of the 16 development features

| Sub-domain | Feature | eligible in | cells | mean pct | median | Top-3 | Top-5 | above midpoint | best rank | E09 retention |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| D.1 | `trend_clean_sheet_rate` | GK | 6 | **0.7857** | 0.8604 | 2 | 4 | 5 of 6 | 2 | 0.666 |
| D.3 | `mv_vs_prior_peak_horizon` | DEF, FWD, GK, MID | 18 | **0.6335** | 0.7782 | 3 | 5 | 12 of 18 | 3 | 0.834 |
| D.1 | `trend_save_rate` | GK | 6 | **0.6032** | 0.5923 | 1 | 1 | 3 of 6 | 3 | 0.708 |
| D.1 | `trend_dribbles` | FWD | 9 | **0.5533** | 0.4375 | 0 | 0 | 4 of 9 | 7 | 1 |
| D.1 | `trend_xg` | FWD, MID | 15 | **0.5515** | 0.5294 | 2 | 2 | 8 of 15 | 2 | 0.833 |
| D.1 | `trend_padj_interceptions` | DEF, MID | 15 | **0.5473** | 0.5714 | 1 | 3 | 8 of 15 | 3 | 0.833 |
| D.1 | `trend_avg_long_pass_length` | GK | 9 | **0.4784** | 0.4583 | 1 | 2 | 3 of 9 | 2 | 0.958 |
| D.1 | `trend_aerial_won_pct` | DEF | 6 | **0.4687** | 0.5005 | 0 | 0 | 3 of 6 | 11 | 0.733 |
| D.1 | `trend_exits` | GK | 6 | **0.4628** | 0.3920 | 0 | 0 | 2 of 6 | 8 | 0.791 |
| D.3 | `mv_recent_change_horizon` | DEF, FWD, GK, MID | 30 | **0.4540** | 0.4773 | 0 | 2 | 13 of 30 | 5 | 0.733 |
| D.1 | `trend_progressive_passes` | DEF, MID | 18 | **0.4252** | 0.4035 | 1 | 3 | 6 of 18 | 3 | 0.933 |
| D.1 | `trend_xa` | DEF, FWD, MID | 24 | **0.3991** | 0.4267 | 0 | 0 | 9 of 24 | 8 | 0.888 |
| D.1 | `trend_defensive_duels_won_pct` | DEF | 9 | **0.3629** | 0.4138 | 0 | 0 | 2 of 9 | 10 | 0.933 |
| D.2 | `minutes_share_trend_horizon` | DEF, FWD, GK, MID | 30 | **0.3575** | 0.3780 | 0 | 0 | 6 of 30 | 11 | 0.858 |
| D.1 | `trend_touches_in_box` | FWD | 9 | **0.2692** | 0.2500 | 0 | 0 | 1 of 9 | 17 | 0.966 |
| D.4 | `tier_direction_horizon` | DEF, FWD, GK, MID | 30 | **0.1640** | 0.0274 | 0 | 0 | 5 of 30 | 6 | 0.797 |

## 4.3 Where development matters most, by position

The strongest development feature of each position, with its rank among **all** eligible features there and its horizon coverage:

| Position | strongest development feature | sub-domain | coverage | mean pct | rank of all | professional-only rank |
|---|---|---|---|---:|---:|---:|
| GK | `mv_vs_prior_peak_horizon` | D.3 | BROAD 1/2 | **0.7917** | #4 of 29 | #NA of 16 |
| DEF | `minutes_share_trend_horizon` | D.2 | BROAD 2/3 | **0.5322** | #13 of 40 | #8 of 27 |
| MID | `trend_padj_interceptions` | D.1 | BROAD 2/3 | **0.8153** | #4 of 41 | #1 of 28 |
| FWD | `mv_vs_prior_peak_horizon` | D.3 | BROAD 1/2 | **0.8235** | #3 of 39 | #NA of 26 |

**In midfielders a development feature is the single strongest football-content signal of the position** — `trend_padj_interceptions` is #1 of the 28 professional-only MID features — and in goalkeepers `trend_clean_sheet_rate` is #2 of 16. That is the clearest evidence that restoring Component D was not a formality: at the individual level the developmental half of H2 outperforms the advanced-current half in two of the four positions.


---

# 5. THE COMPLETE SEVEN-FAMILY FEATURE LANDSCAPE

**Scope of this level, stated before any number.** The two levels above are the H2 evidence. This level interprets the frozen SHAP output *as a whole*, over every one of the 65 candidates in the PLAN §17.4 family map. `CONTEXT_EXPOSURE`, `MARKET_VALUATION` and `PHYSICAL_DEMOGRAPHIC` are **not part of H2** - they are non-professional information families - and nothing said about them here is evidence for or against H2. `MARKET_VALUATION` is the subject of H2B. This section is a broader SHAP finding, reported because the family map makes it available.

**Coverage.** All 65 frozen candidates are reported individually: 64 were eligible in at least one cell, and 1 reached no final set in any of the 16 datasets and is published as such rather than dropped (`Accurate short / medium passes, %`, per-fold retention 0.28125). Every value below is the eligibility-aware percentile over the cells where the feature was actually in the model.

## The strongest individual features overall

Pooled over each feature's own eligible cells. `reached final set` counts the datasets whose E07 final set contains it, out of the datasets where it is a candidate at all.

| Family | Indicator | eligible in | cells | mean pct | median | Top-3 | Top-5 | above midpoint | best rank | reached final set |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---|
| Market | `mv_log_last_horizon` | DEF, FWD, GK, MID | 48 | **0.9820** | 1.0000 | 47 | 47 | 48 of 48 | 1 | 16 of 16 |
| Physical | `age_at_first_observed_rs` | DEF, FWD, GK, MID | 48 | **0.8539** | 0.9282 | 25 | 35 | 44 of 48 | 1 | 16 of 16 |
| Traditional | `Conceded goals per 90` | GK | 12 | **0.8061** | 0.8258 | 5 | 9 | 11 of 12 | 1 | 4 of 4 |
| Context | `tier1_minutes_share_horizon` | DEF, FWD, GK, MID | 48 | **0.7981** | 0.8750 | 19 | 30 | 43 of 48 | 1 | 16 of 16 |
| Trend | `trend_clean_sheet_rate` | GK | 6 | **0.7857** | 0.8604 | 2 | 4 | 5 of 6 | 2 | 2 of 4 |
| Advanced | `xG against per 90` | GK | 3 | **0.7292** | 0.6875 | 0 | 1 | 3 of 3 | 4 | 1 of 4 |
| Traditional | `Shots per 90` | FWD, MID | 24 | **0.6961** | 0.8307 | 4 | 9 | 19 of 24 | 2 | 8 of 8 |
| Advanced | `Accurate progressive passes, %` | DEF | 12 | **0.6930** | 0.6565 | 1 | 2 | 11 of 12 | 3 | 4 of 4 |
| Market | `mv_vs_prior_peak_horizon` | DEF, FWD, GK, MID | 18 | **0.6335** | 0.7782 | 3 | 5 | 12 of 18 | 3 | 6 of 16 |
| Traditional | `Non-penalty goals per 90` | FWD, MID | 24 | **0.6231** | 0.6503 | 0 | 3 | 18 of 24 | 4 | 8 of 8 |
| Trend | `trend_save_rate` | GK | 6 | **0.6032** | 0.5923 | 1 | 1 | 3 of 6 | 3 | 2 of 4 |
| Traditional | `Offensive duels per 90` | FWD | 12 | **0.6030** | 0.5460 | 0 | 3 | 7 of 12 | 4 | 4 of 4 |
| Market | `prior_max_paid_transfer_fee_log_horizon` | DEF, FWD, GK, MID | 45 | **0.5857** | 0.6364 | 4 | 8 | 31 of 45 | 2 | 15 of 16 |
| Traditional | `Assists per 90` | FWD, MID | 24 | **0.5825** | 0.6270 | 0 | 2 | 18 of 24 | 4 | 8 of 8 |
| Traditional | `Progressive passes per 90` | DEF, MID | 21 | **0.5760** | 0.5676 | 2 | 4 | 11 of 21 | 3 | 7 of 8 |

**And the weakest five, published for the same reason:**

| Family | Indicator | eligible in | cells | mean pct | median | Top-3 | Top-5 | above midpoint | best rank | reached final set |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---|
| Trend | `trend_touches_in_box` | FWD | 9 | **0.2692** | 0.2500 | 0 | 0 | 1 of 9 | 17 | 3 of 4 |
| Physical | `height_cm` | DEF, FWD, GK, MID | 39 | **0.2655** | 0.2143 | 0 | 0 | 6 of 39 | 6 | 13 of 16 |
| Traditional | `Exits per 90` | GK | 12 | **0.2603** | 0.2292 | 0 | 0 | 1 of 12 | 8 | 4 of 4 |
| Traditional | `Fouls suffered per 90` | FWD | 12 | **0.2162** | 0.1507 | 0 | 0 | 1 of 12 | 9 | 4 of 4 |
| Context | `tier_direction_horizon` | DEF, FWD, GK, MID | 30 | **0.1640** | 0.0274 | 0 | 0 | 5 of 30 | 6 | 10 of 16 |

The complete 65-row table, with quartiles, worst rank seen and the per-fold retention rate, is `individual_feature_stats.csv`; the same file carries every feature broken down by position, by horizon and by algorithm.

## The strongest individual features within each position

Rankings are formed **within a position**, where the candidate pool is fixed. No cross-position raw-rank ordering is produced and no raw rank is averaged across positions.

**GK** — top 8 of 29 eligible features, ranked conditional-on-selection

| # | Family | Indicator | cells | mean pct | best rank | Top-3 | horizon coverage |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | Market | `mv_log_last_horizon` | 12 | **0.9533** | 1 | 11 | PERSISTENT 4/4 |
| 2 | Traditional | `Conceded goals per 90` | 12 | **0.8061** | 1 | 5 | PERSISTENT 4/4 |
| 3 | Context | `tier1_minutes_share_horizon` | 12 | **0.8014** | 1 | 7 | PERSISTENT 4/4 |
| 4 | Market | `mv_vs_prior_peak_horizon` | 3 | **0.7917** | 3 | 1 | BROAD 1/2 |
| 5 | Trend | `trend_clean_sheet_rate` | 6 | **0.7857** | 2 | 2 | BROAD 2/3 |
| 6 | Physical | `age_at_first_observed_rs` | 12 | **0.7836** | 1 | 4 | PERSISTENT 4/4 |
| 7 | Context | `minutes_per_appearance_horizon` | 12 | **0.7394** | 3 | 1 | PERSISTENT 4/4 |
| 8 | Advanced | `xG against per 90` | 3 | **0.7292** | 4 | 0 | **LIMITED 1/4** ⚠ |

**DEF** — top 8 of 40 eligible features, ranked conditional-on-selection

| # | Family | Indicator | cells | mean pct | best rank | Top-3 | horizon coverage |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | Market | `mv_log_last_horizon` | 12 | **0.9883** | 1 | 12 | PERSISTENT 4/4 |
| 2 | Physical | `age_at_first_observed_rs` | 12 | **0.9551** | 1 | 10 | PERSISTENT 4/4 |
| 3 | Context | `tier1_minutes_share_horizon` | 12 | **0.8057** | 4 | 0 | PERSISTENT 4/4 |
| 4 | Advanced | `Accurate progressive passes, %` | 12 | **0.6930** | 3 | 1 | PERSISTENT 4/4 |
| 5 | Context | `minutes_share_horizon` | 12 | **0.6912** | 1 | 3 | PERSISTENT 4/4 |
| 6 | Advanced | `PAdj Interceptions` | 12 | **0.6746** | 4 | 0 | PERSISTENT 4/4 |
| 7 | Market | `prior_max_paid_transfer_fee_log_horizon` | 12 | **0.6696** | 3 | 2 | PERSISTENT 4/4 |
| 8 | Traditional | `Progressive passes per 90` | 12 | **0.6605** | 3 | 2 | PERSISTENT 4/4 |

**MID** — top 8 of 41 eligible features, ranked conditional-on-selection

| # | Family | Indicator | cells | mean pct | best rank | Top-3 | horizon coverage |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | Market | `mv_log_last_horizon` | 12 | **0.9924** | 1 | 12 | PERSISTENT 4/4 |
| 2 | Physical | `age_at_first_observed_rs` | 12 | **0.9412** | 1 | 7 | PERSISTENT 4/4 |
| 3 | Context | `tier1_minutes_share_horizon` | 12 | **0.9192** | 2 | 9 | PERSISTENT 4/4 |
| 4 | Trend | `trend_padj_interceptions` | 6 | **0.8153** | 3 | 1 | BROAD 2/3 |
| 5 | Context | `minutes_share_horizon` | 9 | **0.7482** | 4 | 0 | BROAD 3/4 |
| 6 | Traditional | `Shots per 90` | 12 | **0.6589** | 3 | 1 | PERSISTENT 4/4 |
| 7 | Traditional | `Non-penalty goals per 90` | 12 | **0.6331** | 5 | 0 | PERSISTENT 4/4 |
| 8 | Market | `mv_vs_prior_peak_horizon` | 6 | **0.5991** | 3 | 2 | PERSISTENT 2/2 |

**FWD** — top 8 of 39 eligible features, ranked conditional-on-selection

| # | Family | Indicator | cells | mean pct | best rank | Top-3 | horizon coverage |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | Market | `mv_log_last_horizon` | 12 | **0.9940** | 1 | 12 | PERSISTENT 4/4 |
| 2 | Context | `inj_days_out_horizon` | 3 | **0.8333** | 3 | 1 | **LIMITED 1/4** ⚠ |
| 3 | Market | `mv_vs_prior_peak_horizon` | 3 | **0.8235** | 4 | 0 | BROAD 1/2 |
| 4 | Physical | `age_at_first_observed_rs` | 12 | **0.7358** | 1 | 4 | PERSISTENT 4/4 |
| 5 | Traditional | `Shots per 90` | 12 | **0.7333** | 2 | 3 | PERSISTENT 4/4 |
| 6 | Traditional | `Passes per 90` | 12 | **0.6907** | 2 | 5 | PERSISTENT 4/4 |
| 7 | Context | `tier1_minutes_share_horizon` | 12 | **0.6662** | 2 | 3 | PERSISTENT 4/4 |
| 8 | Traditional | `Passes to penalty area per 90` | 12 | **0.6630** | 3 | 1 | PERSISTENT 4/4 |

**The `horizon coverage` column is not decoration.** Every rank in these tables is *conditional on the feature having been selected*, so a feature that survived selection in one horizon only is averaged over that horizon alone and can appear very high. Two `LIMITED` features sit in the top 8 of their position, and one of them in the top 3: **FWD `inj_days_out_horizon` (#2, present in RS1 only)** and **GK `xG against per 90` (#8, RS1 only)** — the latter being the strongest `ADVANCED_PERFORMANCE` member in the whole study. **Part 5 separates importance-when-selected from persistence across horizons, and should be read before any per-position rank here is quoted as a general statement about that position.**

`mv_log_last_horizon` is **rank 1 in all four positions**. `age_at_first_observed_rs` and `tier1_minutes_share_horizon` are in the top 7 of every position. Beyond those three the ordering is position-specific, as the differing candidate pools require.

## Is each family broad-based, or carried by one member?

The last two columns are an **arithmetic leave-one-out** of the published percentile average — what the same average would be with the strongest member's rows excluded. **It is not a model ablation**: nothing was refitted and no feature was removed from any model.

| Family | pooled rank | members | mean pct | strongest member | its mean | weakest member | its mean | above midpoint | excl. strongest | shift |
|---|---:|---:|---:|---|---:|---|---:|---|---:|---:|
| `MARKET_VALUATION` | 1 | 5 | 0.6241 | `mv_log_last_horizon` | 0.9820 | `prior_paid_transfers_horizon` | 0.3322 | **3 of 5** | 0.4910 | **-0.1332** |
| `PHYSICAL_DEMOGRAPHIC` | 2 | 2 | 0.5902 | `age_at_first_observed_rs` | 0.8539 | `height_cm` | 0.2655 | **1 of 2** | 0.2655 | **-0.3246** |
| `CONTEXT_EXPOSURE` | 3 | 6 | 0.5326 | `tier1_minutes_share_horizon` | 0.7981 | `tier_direction_horizon` | 0.1640 | **3 of 6** | 0.4580 | **-0.0745** |
| `TRADITIONAL_OUTPUT` | 4 | 22 | 0.4785 | `Conceded goals per 90` | 0.8061 | `Fouls suffered per 90` | 0.2162 | **8 of 22** | 0.4697 | **-0.0088** |
| `DEVELOPMENT_TREND` | 5 | 13 | 0.4527 | `trend_clean_sheet_rate` | 0.7857 | `trend_touches_in_box` | 0.2692 | **5 of 13** | 0.4399 | **-0.0128** |
| `ADVANCED_PERFORMANCE` | 6 | 16 | 0.4442 | `xG against per 90` | 0.7292 | `clean_sheet_rate` | 0.2929 | **3 of 16** | 0.4417 | **-0.0025** |

**The two highest-ranked families are the two most concentrated.** Removing the strongest member moves `PHYSICAL_DEMOGRAPHIC` by **-0.3246** and `MARKET_VALUATION` by **-0.1332**. Four families — `DEVELOPMENT_TREND`, `TRADITIONAL_OUTPUT`, `ADVANCED_PERFORMANCE` — move by only **-0.0025 to -0.0128**: no single member carries them, and they are simply broad-based at a modest level. `CONTEXT_EXPOSURE` sits between the two groups at **-0.0745**.

### `PHYSICAL_DEMOGRAPHIC` — age, height, or both?

**Age, essentially alone.** The family holds exactly two members and they sit at opposite ends of the whole 65-feature landscape.

| Member | pooled | GK | DEF | MID | FWD |
|---|---:|---|---|---|---|
| `age_at_first_observed_rs` | **0.8539** | 0.7836 (#6/29) | 0.9551 (#2/40) | 0.9412 (#2/41) | 0.7358 (#4/39) |
| `height_cm` | **0.2655** | 0.2810 (#26/29) | 0.0988 (#40/40) | 0.4058 (#28/41) | 0.3095 (#30/39) |

`age_at_first_observed_rs` is the **2nd strongest individual feature of all 65**, eligible in all 48 cells, above the midpoint in 44 of them and in the Top-3 of 25. `height_cm` is the **5th weakest of all 65**: above the midpoint in only 6 of 39 cells, in the Top-3 of none, and **last of all 40 DEF features**. The family average of 0.5901 is therefore an artefact of pairing one very strong feature with one very weak one — and it is the only family where the leave-one-out result *is* the other member, because there are just two. **The strong `PHYSICAL_DEMOGRAPHIC` result is an age effect, not a physique effect.** Height is reported here precisely because it is contrary evidence against the family-level reading.

### `MARKET_VALUATION` — one member or several?

**Predominantly one.** Full member detail is in section 6 of the H2B analysis; the summary at this level:

| Member | pooled | cells | Top-3 | GK | DEF | MID | FWD |
|---|---:|---:|---:|---|---|---|---|
| `mv_log_last_horizon` | **0.9820** | 48 | 47 | 0.953 (#1) | 0.988 (#1) | 0.992 (#1) | 0.994 (#1) |
| `mv_vs_prior_peak_horizon` | **0.6335** | 18 | 3 | 0.792 (#4) | 0.494 (#18) | 0.599 (#8) | 0.824 (#3) |
| `prior_max_paid_transfer_fee_log_horizon` | **0.5857** | 45 | 4 | 0.556 (#12) | 0.670 (#7) | 0.568 (#13) | 0.542 (#17) |
| `mv_recent_change_horizon` | **0.4540** | 30 | 0 | 0.443 (#16) | 0.438 (#25) | 0.512 (#17) | 0.438 (#25) |
| `prior_paid_transfers_horizon` | **0.3322** | 36 | 0 | 0.155 (#29) | 0.224 (#38) | 0.395 (#29) | 0.498 (#23) |

`mv_log_last_horizon` is rank 1 in **all four** positions and in the Top-3 of 47 of its 48 cells. Excluding it drops the family average from 0.6241 to **0.4910**, which would place `MARKET_VALUATION` **4 of 7 instead of 1 of 7** — still marginally above `TRADITIONAL_OUTPUT` at 0.4785, but no longer the most prominent family. The remaining four members span 0.3321 to 0.6335, and `prior_paid_transfers_horizon` is **last of all 29 GK features**.

### `CONTEXT_EXPOSURE`

| Indicator | eligible in | cells | mean pct | median | Top-3 | Top-5 | above midpoint | best rank | retention |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| `tier1_minutes_share_horizon` | DEF, FWD, GK, MID | 48 | **0.7981** | 0.8750 | 19 | 30 | 43 of 48 | 1 | 1 |
| `minutes_share_horizon` | DEF, FWD, GK, MID | 42 | **0.5753** | 0.6761 | 6 | 10 | 26 of 42 | 1 | 0.8968 |
| `minutes_per_appearance_horizon` | DEF, FWD, GK, MID | 39 | **0.5689** | 0.6250 | 2 | 7 | 24 of 39 | 3 | 0.7921 |
| `inj_days_out_horizon` | DEF, FWD, GK, MID | 33 | **0.4651** | 0.4706 | 1 | 3 | 12 of 33 | 3 | 0.7187 |
| `weakest_season_minutes_share_horizon` | DEF, FWD, GK, MID | 27 | **0.4335** | 0.4167 | 0 | 2 | 11 of 27 | 4 | 0.7125 |
| `tier_direction_horizon` | DEF, FWD, GK, MID | 30 | **0.1640** | 0.0274 | 0 | 0 | 5 of 30 | 6 | 0.7979 |

Playing-time share at the top tier is the one that matters, and the direction of tier movement is close to worthless: `tier_direction_horizon` is the **weakest of the 64 features that were eligible anywhere** despite being retained by selection at a 0.80 per-fold rate, which is exactly the kind of divergence between selection and attribution this level exists to expose.

### `MARKET_VALUATION`

| Indicator | eligible in | cells | mean pct | median | Top-3 | Top-5 | above midpoint | best rank | retention |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| `mv_log_last_horizon` | DEF, FWD, GK, MID | 48 | **0.9820** | 1.0000 | 47 | 47 | 48 of 48 | 1 | 1 |
| `mv_vs_prior_peak_horizon` | DEF, FWD, GK, MID | 18 | **0.6335** | 0.7782 | 3 | 5 | 12 of 18 | 3 | 0.8343 |
| `prior_max_paid_transfer_fee_log_horizon` | DEF, FWD, GK, MID | 45 | **0.5857** | 0.6364 | 4 | 8 | 31 of 45 | 2 | 0.9093 |
| `mv_recent_change_horizon` | DEF, FWD, GK, MID | 30 | **0.4540** | 0.4773 | 0 | 2 | 13 of 30 | 5 | 0.7333 |
| `prior_paid_transfers_horizon` | DEF, FWD, GK, MID | 36 | **0.3322** | 0.2367 | 0 | 2 | 10 of 36 | 4 | 0.7046 |

Reported here as a broader SHAP finding and treated in full by H2B. `mv_log_last_horizon` carries the family almost alone; two of the five members sit below the scale midpoint. Its two development members, `mv_recent_change_horizon` and `mv_vs_prior_peak_horizon`, belong to H2 Component D and are analysed individually in part 4.

### `PHYSICAL_DEMOGRAPHIC`

| Indicator | eligible in | cells | mean pct | median | Top-3 | Top-5 | above midpoint | best rank | retention |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| `age_at_first_observed_rs` | DEF, FWD, GK, MID | 48 | **0.8539** | 0.9282 | 25 | 35 | 44 of 48 | 1 | 1 |
| `height_cm` | DEF, FWD, GK, MID | 39 | **0.2655** | 0.2143 | 0 | 0 | 6 of 39 | 6 | 0.7437 |

Two members at opposite ends of the whole landscape: age is among the strongest individual features of the study and height among the weakest. The family average is an artefact of pairing them, and the detail is in §5.4 below.

## Do weaker families hold very strong individual features?

**Yes — 5 of the 20 Top-5 slots across the four positions are held by a family ranked 4th or lower overall.** The Top-5 cut is the pre-specified one used throughout E15.

| Position | # | Feature | Family | its family pooled rank | family pooled mean |
|---|---:|---|---|---:|---:|
| GK | **#2** | `Conceded goals per 90` | `TRADITIONAL_OUTPUT` | 4 of 7 | 0.4785 |
| GK | **#5** | `trend_clean_sheet_rate` | `DEVELOPMENT_TREND` | 5 of 7 | 0.4527 |
| DEF | **#4** | `Accurate progressive passes, %` | `ADVANCED_PERFORMANCE` | 6 of 7 | 0.4442 |
| MID | **#4** | `trend_padj_interceptions` | `DEVELOPMENT_TREND` | 5 of 7 | 0.4527 |
| FWD | **#5** | `Shots per 90` | `TRADITIONAL_OUTPUT` | 4 of 7 | 0.4785 |

A family average is not a safe proxy for its members in either direction. That is the central methodological point of this level, and the reason the family-level H2 result is reported *with* every one of its members rather than on its own. The sharpest illustration is `Accurate progressive passes, %`: pooled over its eligible cells it sits mid-table in the advanced family, yet in defenders it is **#4 of 40 all features and #1 of the 27 professional features** - a position-specific strength any family mean would erase.


---

# 6. POSITION-SPECIFIC INTERPRETATION ACROSS THE HORIZONS

**This is the primary football reading of the SHAP evidence**, because the study fits a separate model per position. The pooled landscape of part 4 is a secondary overview.

## 6.0 Why this view exists and what it adds

Parts 3 and 4 summarise each feature over the cells where it **was selected**. That is a valid conditional-on-selection SHAP summary and it is unchanged. It cannot, however, answer the question a football reader actually asks - *which indicators are consistently important for this position across the observation horizons?* - because a feature selected in one horizon only is averaged over that horizon alone.

This part answers that question and keeps the two quantities apart:

| Quantity | What it means | Where it comes from |
|---|---|---|
| **Importance when selected** | how heavily the model leaned on the feature, *given that selection kept it* | the conditional mean percentile and within-position rank of parts 3 and 4 |
| **Persistence across horizons** | in how many of its candidate horizons the feature survived selection at all | the coverage class below |

**Non-selection is never reinterpreted as low importance.** A horizon in which a feature was not selected is recorded as `NA`, never as a percentile of zero, so no average is contaminated by an imputed value.

**Method.** For each (position, feature): *Step A* - within each horizon, the mean rank percentile over the RF/XGB/MLP cells in which the feature was selected, with the count of selecting algorithms (0/3 to 3/3), or `NA` if none. *Step B* - across horizons, an **equal-horizon-weighted** mean over the horizons where it is present, plus the median and the minimum and maximum horizon value.

**Coverage classes.** The denominator is the feature own candidate-horizon count, not a flat 4: a Form-A `trend_*` feature is a candidate only at the three multi-season horizons, so "4 of 4" is impossible for it by construction and judging it against 4 would penalise it for a horizon in which it cannot exist.

```
PERSISTENT   present in every candidate horizon
BROAD        present in all but one candidate horizon
LIMITED      present in a minority of its candidate horizons
ABSENT       selected in no cell of this position
```

**The interpretation below prioritises `PERSISTENT` and `BROAD` signals.** A feature that is strong in one horizon only is reported with an explicit `LIMITED` warning and is never described as generally important for the position.

Coverage across the four positions:

| Position | candidates | PERSISTENT | BROAD | LIMITED | ABSENT |
|---|---:|---:|---:|---:|---:|
| GK | 30 | 17 | 8 | 4 | 1 |
| DEF | 40 | 26 | 10 | 4 | 0 |
| MID | 41 | 26 | 10 | 5 | 0 |
| FWD | 39 | 29 | 8 | 2 | 0 |

---

## 6.1 GK

### A. Broad / persistent leaders

The 25 of 30 candidate features that survive selection in every candidate horizon, or all but one, ranked by the equal-horizon mean. **These are the defensible "most important for this position" statements.**

| # | Family | Feature | coverage | equal-horizon mean | median | min-max across horizons | conditional mean | conditional rank |
|---:|---|---|---|---:|---:|---|---:|---:|
| 1 | Market | `mv_log_last_horizon` | PERSISTENT 4/4 | **0.9533** | 0.9612 | 0.9048-0.9861 | 0.9533 | #1 of 29 |
| 2 | Traditional | `Conceded goals per 90` | PERSISTENT 4/4 | **0.8061** | 0.8244 | 0.6667-0.9091 | 0.8061 | #2 of 29 |
| 3 | Context | `tier1_minutes_share_horizon` | PERSISTENT 4/4 | **0.8014** | 0.8911 | 0.4792-0.9444 | 0.8014 | #3 of 29 |
| 4 | Physical | `age_at_first_observed_rs` | PERSISTENT 4/4 | **0.7836** | 0.7998 | 0.5556-0.9792 | 0.7836 | #6 of 29 |
| 5 | Context | `minutes_per_appearance_horizon` | PERSISTENT 4/4 | **0.7394** | 0.7983 | 0.5417-0.8194 | 0.7394 | #7 of 29 |
| 6 | Trend | `trend_avg_long_pass_length` | PERSISTENT 3/3 | **0.4784** | 0.4444 | 0.1270-0.8636 | 0.4784 | #13 of 29 |
| 7 | Advanced | `Accurate long passes, %` | PERSISTENT 4/4 | **0.4585** | 0.4517 | 0.2639-0.6667 | 0.4585 | #15 of 29 |
| 8 | Market | `mv_recent_change_horizon` | PERSISTENT 3/3 | **0.4425** | 0.3889 | 0.3175-0.6212 | 0.4425 | #16 of 29 |
| 9 | Trend | `minutes_share_trend_horizon` | PERSISTENT 3/3 | **0.4149** | 0.4127 | 0.3472-0.4848 | 0.4149 | #19 of 29 |
| 10 | Context | `inj_days_out_horizon` | PERSISTENT 4/4 | **0.3786** | 0.3598 | 0.2708-0.5238 | 0.3786 | #20 of 29 |
| 11 | Advanced | `Save rate, %` | PERSISTENT 4/4 | **0.3620** | 0.3788 | 0.1667-0.5238 | 0.3620 | #21 of 29 |
| 12 | Context | `weakest_season_minutes_share_horizon` | PERSISTENT 3/3 | **0.3068** | 0.2639 | 0.2121-0.4444 | 0.3068 | #23 of 29 |
| … and 13 further persistent/broad features, all in section B | | | | | | | | |

### B. Every candidate feature of this position

All 30 candidates, ordered by coverage class then by the equal-horizon mean. `NA` means the feature was a candidate at that horizon but survived selection in no algorithm; `-` means it is not a candidate at that horizon at all.

| Family | Feature | coverage | n/N | RS1 | RS1_2 | RS1_3 | RS1_5 | algs per horizon | eq-H mean | eq-H median | cond mean | cond rank | E09 retention |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Market | `mv_log_last_horizon` | PERSISTENT | 4/4 | 0.9375 | 0.9048 | 0.9848 | 0.9861 | 3/3 3/3 3/3 3/3 | **0.9533** | 0.9612 | 0.9533 | #1 | 1.000 |
| Traditional | `Conceded goals per 90` | PERSISTENT | 4/4 | 0.6667 | 0.7460 | 0.9091 | 0.9028 | 3/3 3/3 3/3 3/3 | **0.8061** | 0.8244 | 0.8061 | #2 | 0.844 |
| Context | `tier1_minutes_share_horizon` | PERSISTENT | 4/4 | 0.4792 | 0.8730 | 0.9091 | 0.9444 | 3/3 3/3 3/3 3/3 | **0.8014** | 0.8911 | 0.8014 | #3 | 1.000 |
| Physical | `age_at_first_observed_rs` | PERSISTENT | 4/4 | 0.9792 | 0.8571 | 0.7424 | 0.5556 | 3/3 3/3 3/3 3/3 | **0.7836** | 0.7998 | 0.7836 | #6 | 1.000 |
| Context | `minutes_per_appearance_horizon` | PERSISTENT | 4/4 | 0.5417 | 0.7937 | 0.8030 | 0.8194 | 3/3 3/3 3/3 3/3 | **0.7394** | 0.7983 | 0.7394 | #7 | 0.969 |
| Trend | `trend_avg_long_pass_length` | PERSISTENT | 3/3 | - | 0.1270 | 0.8636 | 0.4444 | - 3/3 3/3 3/3 | **0.4784** | 0.4444 | 0.4784 | #13 | 0.958 |
| Advanced | `Accurate long passes, %` | PERSISTENT | 4/4 | 0.3125 | 0.6667 | 0.5909 | 0.2639 | 3/3 3/3 3/3 3/3 | **0.4585** | 0.4517 | 0.4585 | #15 | 1.000 |
| Market | `mv_recent_change_horizon` | PERSISTENT | 3/3 | - | 0.3175 | 0.6212 | 0.3889 | - 3/3 3/3 3/3 | **0.4425** | 0.3889 | 0.4425 | #16 | 0.833 |
| Trend | `minutes_share_trend_horizon` | PERSISTENT | 3/3 | - | 0.4127 | 0.4848 | 0.3472 | - 3/3 3/3 3/3 | **0.4149** | 0.4127 | 0.4149 | #19 | 1.000 |
| Context | `inj_days_out_horizon` | PERSISTENT | 4/4 | 0.2708 | 0.5238 | 0.3030 | 0.4167 | 3/3 3/3 3/3 3/3 | **0.3786** | 0.3598 | 0.3786 | #20 | 1.000 |
| Advanced | `Save rate, %` | PERSISTENT | 4/4 | 0.1667 | 0.5238 | 0.2576 | 0.5000 | 3/3 3/3 3/3 3/3 | **0.3620** | 0.3788 | 0.3620 | #21 | 0.906 |
| Context | `weakest_season_minutes_share_horizon` | PERSISTENT | 3/3 | - | 0.4444 | 0.2121 | 0.2639 | - 3/3 3/3 3/3 | **0.3068** | 0.2639 | 0.3068 | #23 | 0.917 |
| Advanced | `clean_sheet_rate` | PERSISTENT | 4/4 | 0.2917 | 0.3016 | 0.2727 | 0.3056 | 3/3 3/3 3/3 3/3 | **0.2929** | 0.2966 | 0.2929 | #24 | 0.969 |
| Traditional | `Long passes per 90` | PERSISTENT | 4/4 | 0.4792 | 0.3175 | 0.1212 | 0.2222 | 3/3 3/3 3/3 3/3 | **0.2850** | 0.2698 | 0.2850 | #25 | 0.781 |
| Physical | `height_cm` | PERSISTENT | 4/4 | 0.3125 | 0.2381 | 0.2121 | 0.3611 | 3/3 3/3 3/3 3/3 | **0.2810** | 0.2753 | 0.2810 | #26 | 0.875 |
| Traditional | `Exits per 90` | PERSISTENT | 4/4 | 0.3958 | 0.2857 | 0.1515 | 0.2083 | 3/3 3/3 3/3 3/3 | **0.2603** | 0.2470 | 0.2603 | #27 | 0.750 |
| Context | `tier_direction_horizon` | PERSISTENT | 3/3 | - | 0.1111 | 0.2121 | 0.1806 | - 3/3 3/3 3/3 | **0.1679** | 0.1806 | 0.1679 | #28 | 0.958 |
| Market | `mv_vs_prior_peak_horizon` | BROAD | 1/2 | - | - | *NA* | 0.7917 | - - 0/3 3/3 | **0.7917** | 0.7917 | 0.7917 | #4 | 0.688 |
| Trend | `trend_clean_sheet_rate` | BROAD | 2/3 | - | 0.9048 | 0.6667 | *NA* | - 3/3 3/3 0/3 | **0.7857** | 0.7857 | 0.7857 | #5 | 0.667 |
| Trend | `trend_save_rate` | BROAD | 2/3 | - | 0.4286 | *NA* | 0.7778 | - 3/3 0/3 3/3 | **0.6032** | 0.6032 | 0.6032 | #9 | 0.708 |
| Advanced | `Aerial duels won, %` | BROAD | 3/4 | 0.5625 | 0.5556 | 0.6212 | *NA* | 3/3 3/3 3/3 0/3 | **0.5798** | 0.5625 | 0.5798 | #10 | 0.594 |
| Advanced | `Prevented goals per 90` | BROAD | 3/4 | *NA* | 0.4603 | 0.5152 | 0.7500 | 0/3 3/3 3/3 3/3 | **0.5752** | 0.5152 | 0.5752 | #11 | 0.844 |
| Market | `prior_max_paid_transfer_fee_log_horizon` | BROAD | 3/4 | 0.5417 | *NA* | 0.5000 | 0.6250 | 3/3 0/3 3/3 3/3 | **0.5556** | 0.5417 | 0.5556 | #12 | 0.688 |
| Trend | `trend_exits` | BROAD | 2/3 | - | *NA* | 0.4394 | 0.4861 | - 0/3 3/3 3/3 | **0.4628** | 0.4628 | 0.4628 | #14 | 0.792 |
| Context | `minutes_share_horizon` | BROAD | 3/4 | 0.7292 | *NA* | 0.1061 | 0.1111 | 3/3 0/3 3/3 3/3 | **0.3154** | 0.1111 | 0.3154 | #22 | 0.812 |
| Advanced | `xG against per 90` | **LIMITED** | 1/4 | 0.7292 | *NA* | *NA* | *NA* | 3/3 0/3 0/3 0/3 | **0.7292** | 0.7292 | 0.7292 | #8 | 0.531 |
| Traditional | `Average long pass length, m` | **LIMITED** | 1/4 | *NA* | *NA* | *NA* | 0.4306 | 0/3 0/3 0/3 3/3 | **0.4306** | 0.4306 | 0.4306 | #17 | 0.375 |
| Traditional | `Passes per 90` | **LIMITED** | 1/4 | *NA* | *NA* | *NA* | 0.4167 | 0/3 0/3 0/3 3/3 | **0.4167** | 0.4167 | 0.4167 | #18 | 0.562 |
| Market | `prior_paid_transfers_horizon` | **LIMITED** | 2/4 | 0.1042 | 0.2063 | *NA* | *NA* | 3/3 3/3 0/3 0/3 | **0.1553** | 0.1553 | 0.1553 | #29 | 0.344 |
| Advanced | `Accurate short / medium passes, %` | **ABSENT** | 0/4 | *NA* | *NA* | *NA* | *NA* | 0/3 0/3 0/3 0/3 | *NA* | *NA* | *NA* | - | 0.281 |

### D. Professional-only descriptive ranking

**A descriptive reporting lens, not a hypothesis test.** The same already-computed SHAP percentiles, re-ranked over the professional-information families only - `TRADITIONAL_OUTPUT` (basic), `ADVANCED_PERFORMANCE` and `DEVELOPMENT_TREND`. Market value, age, height and context were **not removed from the model** and no SHAP value was recomputed; they are simply set aside for this ranking so the football content is legible. The all-feature rank in sections A-C remains the primary model interpretation.

| P# | all-rank | Family | Feature | coverage | cond mean |
|---:|---:|---|---|---|---:|
| **1** | #2 of 29 | Traditional | `Conceded goals per 90` | PERSISTENT 4/4 | 0.8061 |
| **2** | #5 of 29 | Trend | `trend_clean_sheet_rate` | BROAD 2/3 | 0.7857 |
| **3** | #8 of 29 | Advanced | `xG against per 90` | LIMITED 1/4 | 0.7292 |
| **4** | #9 of 29 | Trend | `trend_save_rate` | BROAD 2/3 | 0.6032 |
| **5** | #10 of 29 | Advanced | `Aerial duels won, %` | BROAD 3/4 | 0.5798 |
| **6** | #11 of 29 | Advanced | `Prevented goals per 90` | BROAD 3/4 | 0.5752 |
| **7** | #13 of 29 | Trend | `trend_avg_long_pass_length` | PERSISTENT 3/3 | 0.4784 |
| **8** | #14 of 29 | Trend | `trend_exits` | BROAD 2/3 | 0.4628 |
| **9** | #15 of 29 | Advanced | `Accurate long passes, %` | PERSISTENT 4/4 | 0.4585 |
| **10** | #17 of 29 | Traditional | `Average long pass length, m` | LIMITED 1/4 | 0.4306 |
| **11** | #18 of 29 | Traditional | `Passes per 90` | LIMITED 1/4 | 0.4167 |
| **12** | #19 of 29 | Trend | `minutes_share_trend_horizon` | PERSISTENT 3/3 | 0.4149 |
| **13** | #21 of 29 | Advanced | `Save rate, %` | PERSISTENT 4/4 | 0.3620 |
| **14** | #24 of 29 | Advanced | `clean_sheet_rate` | PERSISTENT 4/4 | 0.2929 |
| … 2 more of 16 professional features |  |  |  |  |  |


### E. Interpretation

**ADVANCED vs BASIC: +0.0067, the narrowest of the four positions, and not sign-uniform** (2 of 3 algorithms positive, 2 of 4 horizons). Goalkeeping is where basic and advanced information are closest to parity, and where the single strongest professional feature is **basic**: `Conceded goals per 90`, `PERSISTENT 4/4`, 0.8061, strengthening across the window (0.6666, 0.7460, 0.9090, 0.9027). Its advanced counterpart `xG against per 90` is the highest-percentile advanced member in the study (0.7292) but `LIMITED 1/4` - selected at RS1 only, because it loses the correlation pruning to `Conceded goals per 90` at |r| 0.901-0.916 in the other three horizons. `Prevented goals per 90` is `BROAD 3/4` at 0.5751 and `Aerial duels won, %` `BROAD 3/4` at 0.5797, so three advanced members sit in the GK professional top six. **Development is the real GK story**: `trend_clean_sheet_rate` is **#2 of the 16 professional features** at 0.7857 and `trend_save_rate` #4 at 0.6031, both `BROAD 2/3`. Save rate (0.3620) and `clean_sheet_rate` (0.2929) as *levels* are near the bottom - the trend in those same quantities matters far more than the level.

---

## 6.2 DEF

### A. Broad / persistent leaders

The 36 of 40 candidate features that survive selection in every candidate horizon, or all but one, ranked by the equal-horizon mean. **These are the defensible "most important for this position" statements.**

| # | Family | Feature | coverage | equal-horizon mean | median | min-max across horizons | conditional mean | conditional rank |
|---:|---|---|---|---:|---:|---|---:|---:|
| 1 | Market | `mv_log_last_horizon` | PERSISTENT 4/4 | **0.9883** | 0.9899 | 0.9733-1.0000 | 0.9883 | #1 of 40 |
| 2 | Physical | `age_at_first_observed_rs` | PERSISTENT 4/4 | **0.9551** | 0.9695 | 0.8947-0.9867 | 0.9551 | #2 of 40 |
| 3 | Context | `tier1_minutes_share_horizon` | PERSISTENT 4/4 | **0.8057** | 0.7966 | 0.7524-0.8772 | 0.8057 | #3 of 40 |
| 4 | Advanced | `Accurate progressive passes, %` | PERSISTENT 4/4 | **0.6930** | 0.7038 | 0.5747-0.7895 | 0.6930 | #4 of 40 |
| 5 | Context | `minutes_share_horizon` | PERSISTENT 4/4 | **0.6912** | 0.7174 | 0.4267-0.9035 | 0.6912 | #5 of 40 |
| 6 | Advanced | `PAdj Interceptions` | PERSISTENT 4/4 | **0.6746** | 0.6754 | 0.5877-0.7600 | 0.6746 | #6 of 40 |
| 7 | Market | `prior_max_paid_transfer_fee_log_horizon` | PERSISTENT 4/4 | **0.6696** | 0.7337 | 0.3867-0.8246 | 0.6696 | #7 of 40 |
| 8 | Traditional | `Progressive passes per 90` | PERSISTENT 4/4 | **0.6605** | 0.6699 | 0.4400-0.8621 | 0.6605 | #8 of 40 |
| 9 | Advanced | `xG per 90` | PERSISTENT 4/4 | **0.6224** | 0.5839 | 0.5619-0.7600 | 0.6224 | #9 of 40 |
| 10 | Advanced | `PAdj Sliding tackles` | PERSISTENT 4/4 | **0.5967** | 0.5991 | 0.4952-0.6933 | 0.5967 | #10 of 40 |
| 11 | Advanced | `Defensive duels won, %` | PERSISTENT 4/4 | **0.5434** | 0.4939 | 0.4123-0.7733 | 0.5434 | #11 of 40 |
| 12 | Traditional | `Passes per 90` | PERSISTENT 4/4 | **0.5418** | 0.5124 | 0.3793-0.7632 | 0.5418 | #12 of 40 |
| … and 24 further persistent/broad features, all in section B | | | | | | | | |

### B. Every candidate feature of this position

All 40 candidates, ordered by coverage class then by the equal-horizon mean. `NA` means the feature was a candidate at that horizon but survived selection in no algorithm; `-` means it is not a candidate at that horizon at all.

| Family | Feature | coverage | n/N | RS1 | RS1_2 | RS1_3 | RS1_5 | algs per horizon | eq-H mean | eq-H median | cond mean | cond rank | E09 retention |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Market | `mv_log_last_horizon` | PERSISTENT | 4/4 | 0.9733 | 0.9885 | 1.0000 | 0.9912 | 3/3 3/3 3/3 3/3 | **0.9883** | 0.9899 | 0.9883 | #1 | 1.000 |
| Physical | `age_at_first_observed_rs` | PERSISTENT | 4/4 | 0.9867 | 0.9770 | 0.9619 | 0.8947 | 3/3 3/3 3/3 3/3 | **0.9551** | 0.9695 | 0.9551 | #2 | 1.000 |
| Context | `tier1_minutes_share_horizon` | PERSISTENT | 4/4 | 0.8000 | 0.7931 | 0.7524 | 0.8772 | 3/3 3/3 3/3 3/3 | **0.8057** | 0.7966 | 0.8057 | #3 | 1.000 |
| Advanced | `Accurate progressive passes, %` | PERSISTENT | 4/4 | 0.6933 | 0.5747 | 0.7143 | 0.7895 | 3/3 3/3 3/3 3/3 | **0.6930** | 0.7038 | 0.6930 | #4 | 1.000 |
| Context | `minutes_share_horizon` | PERSISTENT | 4/4 | 0.4267 | 0.7586 | 0.6762 | 0.9035 | 3/3 3/3 3/3 3/3 | **0.6912** | 0.7174 | 0.6912 | #5 | 0.975 |
| Advanced | `PAdj Interceptions` | PERSISTENT | 4/4 | 0.7600 | 0.7126 | 0.6381 | 0.5877 | 3/3 3/3 3/3 3/3 | **0.6746** | 0.6754 | 0.6746 | #6 | 1.000 |
| Market | `prior_max_paid_transfer_fee_log_horizon` | PERSISTENT | 4/4 | 0.3867 | 0.7816 | 0.6857 | 0.8246 | 3/3 3/3 3/3 3/3 | **0.6696** | 0.7337 | 0.6696 | #7 | 1.000 |
| Traditional | `Progressive passes per 90` | PERSISTENT | 4/4 | 0.4400 | 0.8621 | 0.6381 | 0.7018 | 3/3 3/3 3/3 3/3 | **0.6605** | 0.6699 | 0.6605 | #8 | 1.000 |
| Advanced | `xG per 90` | PERSISTENT | 4/4 | 0.7600 | 0.5977 | 0.5619 | 0.5702 | 3/3 3/3 3/3 3/3 | **0.6224** | 0.5839 | 0.6224 | #9 | 1.000 |
| Advanced | `PAdj Sliding tackles` | PERSISTENT | 4/4 | 0.6933 | 0.5402 | 0.4952 | 0.6579 | 3/3 3/3 3/3 3/3 | **0.5967** | 0.5991 | 0.5967 | #10 | 1.000 |
| Advanced | `Defensive duels won, %` | PERSISTENT | 4/4 | 0.7733 | 0.5402 | 0.4476 | 0.4123 | 3/3 3/3 3/3 3/3 | **0.5434** | 0.4939 | 0.5434 | #11 | 1.000 |
| Traditional | `Passes per 90` | PERSISTENT | 4/4 | 0.3867 | 0.3793 | 0.6381 | 0.7632 | 3/3 3/3 3/3 3/3 | **0.5418** | 0.5124 | 0.5418 | #12 | 1.000 |
| Context | `inj_days_out_horizon` | PERSISTENT | 4/4 | 0.4933 | 0.5172 | 0.4286 | 0.5614 | 3/3 3/3 3/3 3/3 | **0.5001** | 0.5053 | 0.5001 | #15 | 0.925 |
| Advanced | `xA per 90` | PERSISTENT | 4/4 | 0.4533 | 0.7241 | 0.4095 | 0.4123 | 3/3 3/3 3/3 3/3 | **0.4998** | 0.4328 | 0.4998 | #16 | 0.975 |
| Advanced | `Accurate passes, %` | PERSISTENT | 4/4 | 0.5867 | 0.3563 | 0.5238 | 0.5088 | 3/3 3/3 3/3 3/3 | **0.4939** | 0.5163 | 0.4939 | #17 | 1.000 |
| Market | `mv_vs_prior_peak_horizon` | PERSISTENT | 2/2 | - | - | 0.4000 | 0.5877 | - - 3/3 3/3 | **0.4939** | 0.4939 | 0.4939 | #18 | 1.000 |
| Traditional | `Yellow cards per 90` | PERSISTENT | 4/4 | 0.5333 | 0.3448 | 0.6190 | 0.3772 | 3/3 3/3 3/3 3/3 | **0.4686** | 0.4553 | 0.4686 | #21 | 0.900 |
| Advanced | `Accurate long passes, %` | PERSISTENT | 4/4 | 0.5600 | 0.2989 | 0.5714 | 0.3684 | 3/3 3/3 3/3 3/3 | **0.4497** | 0.4642 | 0.4497 | #22 | 0.900 |
| Traditional | `Goals per 90` | PERSISTENT | 4/4 | 0.4000 | 0.2989 | 0.5048 | 0.5702 | 3/3 3/3 3/3 3/3 | **0.4434** | 0.4524 | 0.4434 | #24 | 1.000 |
| Trend | `trend_padj_interceptions` | PERSISTENT | 3/3 | - | 0.3333 | 0.5619 | 0.2105 | - 3/3 3/3 3/3 | **0.3686** | 0.3333 | 0.3686 | #28 | 1.000 |
| Trend | `trend_defensive_duels_won_pct` | PERSISTENT | 3/3 | - | 0.2759 | 0.6286 | 0.1842 | - 3/3 3/3 3/3 | **0.3629** | 0.2759 | 0.3629 | #31 | 0.933 |
| Traditional | `Defensive duels per 90` | PERSISTENT | 4/4 | 0.4267 | 0.4713 | 0.4000 | 0.1404 | 3/3 3/3 3/3 3/3 | **0.3596** | 0.4133 | 0.3596 | #32 | 1.000 |
| Trend | `trend_progressive_passes` | PERSISTENT | 3/3 | - | 0.4598 | 0.3048 | 0.0789 | - 3/3 3/3 3/3 | **0.2812** | 0.3048 | 0.2812 | #36 | 0.900 |
| Market | `prior_paid_transfers_horizon` | PERSISTENT | 4/4 | 0.1867 | 0.3218 | 0.2286 | 0.1579 | 3/3 3/3 3/3 3/3 | **0.2237** | 0.2076 | 0.2237 | #38 | 0.975 |
| Context | `tier_direction_horizon` | PERSISTENT | 3/3 | - | 0.0000 | 0.2000 | 0.2807 | - 3/3 3/3 3/3 | **0.1602** | 0.2000 | 0.1602 | #39 | 1.000 |
| Physical | `height_cm` | PERSISTENT | 4/4 | 0.1600 | 0.0690 | 0.1048 | 0.0614 | 3/3 3/3 3/3 3/3 | **0.0988** | 0.0869 | 0.0988 | #40 | 0.900 |
| Trend | `minutes_share_trend_horizon` | BROAD | 2/3 | - | *NA* | 0.3714 | 0.6930 | - 0/3 3/3 3/3 | **0.5322** | 0.5322 | 0.5322 | #13 | 0.833 |
| Context | `weakest_season_minutes_share_horizon` | BROAD | 2/3 | - | *NA* | 0.3714 | 0.6316 | - 0/3 3/3 3/3 | **0.5015** | 0.5015 | 0.5015 | #14 | 0.600 |
| Advanced | `Aerial duels won, %` | BROAD | 3/4 | *NA* | 0.5057 | 0.4762 | 0.4298 | 0/3 3/3 3/3 3/3 | **0.4706** | 0.4762 | 0.4706 | #19 | 0.800 |
| Trend | `trend_aerial_won_pct` | BROAD | 2/3 | - | 0.4023 | *NA* | 0.5351 | - 3/3 0/3 3/3 | **0.4687** | 0.4687 | 0.4687 | #20 | 0.733 |
| Traditional | `Touches in box per 90` | BROAD | 3/4 | 0.0933 | *NA* | 0.7810 | 0.4737 | 3/3 0/3 3/3 3/3 | **0.4493** | 0.4737 | 0.4493 | #23 | 0.750 |
| Market | `mv_recent_change_horizon` | BROAD | 2/3 | - | 0.5862 | *NA* | 0.2895 | - 3/3 0/3 3/3 | **0.4378** | 0.4378 | 0.4378 | #25 | 0.667 |
| Trend | `trend_xa` | BROAD | 2/3 | - | *NA* | 0.3048 | 0.5614 | - 0/3 3/3 3/3 | **0.4331** | 0.4331 | 0.4331 | #26 | 0.800 |
| Traditional | `Progressive runs per 90` | BROAD | 3/4 | 0.3200 | *NA* | 0.3048 | 0.5000 | 3/3 0/3 3/3 3/3 | **0.3749** | 0.3200 | 0.3749 | #27 | 0.725 |
| Advanced | `Accurate crosses, %` | BROAD | 3/4 | 0.0933 | *NA* | 0.3714 | 0.5175 | 3/3 0/3 3/3 3/3 | **0.3274** | 0.3714 | 0.3274 | #34 | 0.650 |
| Traditional | `Crosses per 90` | BROAD | 3/4 | *NA* | 0.1494 | 0.3714 | 0.1842 | 0/3 3/3 3/3 3/3 | **0.2350** | 0.1842 | 0.2350 | #37 | 0.700 |
| Context | `minutes_per_appearance_horizon` | **LIMITED** | 2/4 | 0.3200 | *NA* | *NA* | 0.4123 | 3/3 0/3 0/3 3/3 | **0.3661** | 0.3661 | 0.3661 | #29 | 0.550 |
| Traditional | `Long passes per 90` | **LIMITED** | 2/4 | *NA* | 0.3793 | 0.3524 | *NA* | 0/3 3/3 3/3 0/3 | **0.3658** | 0.3658 | 0.3658 | #30 | 0.350 |
| Traditional | `Shots blocked per 90` | **LIMITED** | 2/4 | 0.2933 | *NA* | *NA* | 0.4211 | 3/3 0/3 0/3 3/3 | **0.3572** | 0.3572 | 0.3572 | #33 | 0.575 |
| Traditional | `Aerial duels per 90` | **LIMITED** | 2/4 | *NA* | *NA* | 0.2000 | 0.3772 | 0/3 0/3 3/3 3/3 | **0.2886** | 0.2886 | 0.2886 | #35 | 0.600 |

### D. Professional-only descriptive ranking

**A descriptive reporting lens, not a hypothesis test.** The same already-computed SHAP percentiles, re-ranked over the professional-information families only - `TRADITIONAL_OUTPUT` (basic), `ADVANCED_PERFORMANCE` and `DEVELOPMENT_TREND`. Market value, age, height and context were **not removed from the model** and no SHAP value was recomputed; they are simply set aside for this ranking so the football content is legible. The all-feature rank in sections A-C remains the primary model interpretation.

| P# | all-rank | Family | Feature | coverage | cond mean |
|---:|---:|---|---|---|---:|
| **1** | #4 of 40 | Advanced | `Accurate progressive passes, %` | PERSISTENT 4/4 | 0.6930 |
| **2** | #6 of 40 | Advanced | `PAdj Interceptions` | PERSISTENT 4/4 | 0.6746 |
| **3** | #8 of 40 | Traditional | `Progressive passes per 90` | PERSISTENT 4/4 | 0.6605 |
| **4** | #9 of 40 | Advanced | `xG per 90` | PERSISTENT 4/4 | 0.6224 |
| **5** | #10 of 40 | Advanced | `PAdj Sliding tackles` | PERSISTENT 4/4 | 0.5967 |
| **6** | #11 of 40 | Advanced | `Defensive duels won, %` | PERSISTENT 4/4 | 0.5434 |
| **7** | #12 of 40 | Traditional | `Passes per 90` | PERSISTENT 4/4 | 0.5418 |
| **8** | #13 of 40 | Trend | `minutes_share_trend_horizon` | BROAD 2/3 | 0.5322 |
| **9** | #16 of 40 | Advanced | `xA per 90` | PERSISTENT 4/4 | 0.4998 |
| **10** | #17 of 40 | Advanced | `Accurate passes, %` | PERSISTENT 4/4 | 0.4939 |
| **11** | #19 of 40 | Advanced | `Aerial duels won, %` | BROAD 3/4 | 0.4706 |
| **12** | #20 of 40 | Trend | `trend_aerial_won_pct` | BROAD 2/3 | 0.4687 |
| **13** | #21 of 40 | Traditional | `Yellow cards per 90` | PERSISTENT 4/4 | 0.4686 |
| **14** | #22 of 40 | Advanced | `Accurate long passes, %` | PERSISTENT 4/4 | 0.4497 |
| … 13 more of 27 professional features |  |  |  |  |  |


### E. Interpretation

**ADVANCED vs BASIC: +0.1192, positive and sign-uniform in every algorithm (3 of 3) and every horizon (4 of 4).** This is the clearest pro-advanced result in the study, and the 17-member definition strengthens it: **five of the six strongest professional features in DEF are advanced** - `Accurate progressive passes, %` 0.6929 (**#1 of 27 professional, #4 of all 40**), `PAdj Interceptions` 0.6746, `xG per 90` 0.6224, `PAdj Sliding tackles` 0.5966, `Defensive duels won, %` 0.5433 - all `PERSISTENT 4/4`. The one basic feature among them, `Progressive passes per 90` 0.6604, is the volume counterpart of the advanced leader, so ball progression matters for defenders in both volume and quality. Development contributes modestly: `minutes_share_trend_horizon` 0.5322 (#8 professional, `BROAD 2/3`) and `trend_aerial_won_pct` 0.4687. Contrary evidence inside the family: `Accurate crosses, %` 0.3274 is #24 of 27.

---

## 6.3 MID

### A. Broad / persistent leaders

The 36 of 41 candidate features that survive selection in every candidate horizon, or all but one, ranked by the equal-horizon mean. **These are the defensible "most important for this position" statements.**

| # | Family | Feature | coverage | equal-horizon mean | median | min-max across horizons | conditional mean | conditional rank |
|---:|---|---|---|---:|---:|---|---:|---:|
| 1 | Market | `mv_log_last_horizon` | PERSISTENT 4/4 | **0.9924** | 1.0000 | 0.9697-1.0000 | 0.9924 | #1 of 41 |
| 2 | Physical | `age_at_first_observed_rs` | PERSISTENT 4/4 | **0.9412** | 0.9530 | 0.8739-0.9848 | 0.9412 | #2 of 41 |
| 3 | Context | `tier1_minutes_share_horizon` | PERSISTENT 4/4 | **0.9192** | 0.9149 | 0.8739-0.9730 | 0.9192 | #3 of 41 |
| 4 | Traditional | `Shots per 90` | PERSISTENT 4/4 | **0.6589** | 0.6589 | 0.5882-0.7297 | 0.6589 | #6 of 41 |
| 5 | Traditional | `Non-penalty goals per 90` | PERSISTENT 4/4 | **0.6331** | 0.6351 | 0.5045-0.7576 | 0.6331 | #7 of 41 |
| 6 | Market | `mv_vs_prior_peak_horizon` | PERSISTENT 2/2 | **0.5991** | 0.5991 | 0.5405-0.6577 | 0.5991 | #8 of 41 |
| 7 | Traditional | `Aerial duels per 90` | PERSISTENT 4/4 | **0.5758** | 0.5897 | 0.4865-0.6373 | 0.5758 | #10 of 41 |
| 8 | Traditional | `Assists per 90` | PERSISTENT 4/4 | **0.5715** | 0.6261 | 0.3182-0.7157 | 0.5715 | #11 of 41 |
| 9 | Trend | `trend_progressive_passes` | PERSISTENT 3/3 | **0.5693** | 0.5766 | 0.2883-0.8431 | 0.5693 | #12 of 41 |
| 10 | Market | `prior_max_paid_transfer_fee_log_horizon` | PERSISTENT 4/4 | **0.5683** | 0.5563 | 0.4848-0.6757 | 0.5683 | #13 of 41 |
| 11 | Trend | `trend_xg` | PERSISTENT 3/3 | **0.5564** | 0.4955 | 0.4775-0.6961 | 0.5564 | #14 of 41 |
| 12 | Advanced | `Accurate passes, %` | PERSISTENT 4/4 | **0.5205** | 0.5049 | 0.2973-0.7748 | 0.5205 | #16 of 41 |
| … and 24 further persistent/broad features, all in section B | | | | | | | | |

### B. Every candidate feature of this position

All 41 candidates, ordered by coverage class then by the equal-horizon mean. `NA` means the feature was a candidate at that horizon but survived selection in no algorithm; `-` means it is not a candidate at that horizon at all.

| Family | Feature | coverage | n/N | RS1 | RS1_2 | RS1_3 | RS1_5 | algs per horizon | eq-H mean | eq-H median | cond mean | cond rank | E09 retention |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Market | `mv_log_last_horizon` | PERSISTENT | 4/4 | 0.9697 | 1.0000 | 1.0000 | 1.0000 | 3/3 3/3 3/3 3/3 | **0.9924** | 1.0000 | 0.9924 | #1 | 1.000 |
| Physical | `age_at_first_observed_rs` | PERSISTENT | 4/4 | 0.9848 | 0.9510 | 0.9550 | 0.8739 | 3/3 3/3 3/3 3/3 | **0.9412** | 0.9530 | 0.9412 | #2 | 1.000 |
| Context | `tier1_minutes_share_horizon` | PERSISTENT | 4/4 | 0.8788 | 0.9510 | 0.8739 | 0.9730 | 3/3 3/3 3/3 3/3 | **0.9192** | 0.9149 | 0.9192 | #3 | 1.000 |
| Traditional | `Shots per 90` | PERSISTENT | 4/4 | 0.6061 | 0.5882 | 0.7117 | 0.7297 | 3/3 3/3 3/3 3/3 | **0.6589** | 0.6589 | 0.6589 | #6 | 1.000 |
| Traditional | `Non-penalty goals per 90` | PERSISTENT | 4/4 | 0.7576 | 0.6667 | 0.6036 | 0.5045 | 3/3 3/3 3/3 3/3 | **0.6331** | 0.6351 | 0.6331 | #7 | 0.975 |
| Market | `mv_vs_prior_peak_horizon` | PERSISTENT | 2/2 | - | - | 0.6577 | 0.5405 | - - 3/3 3/3 | **0.5991** | 0.5991 | 0.5991 | #8 | 1.000 |
| Traditional | `Aerial duels per 90` | PERSISTENT | 4/4 | 0.5758 | 0.6373 | 0.6036 | 0.4865 | 3/3 3/3 3/3 3/3 | **0.5758** | 0.5897 | 0.5758 | #10 | 1.000 |
| Traditional | `Assists per 90` | PERSISTENT | 4/4 | 0.3182 | 0.7157 | 0.6847 | 0.5676 | 3/3 3/3 3/3 3/3 | **0.5715** | 0.6261 | 0.5715 | #11 | 0.875 |
| Trend | `trend_progressive_passes` | PERSISTENT | 3/3 | - | 0.8431 | 0.5766 | 0.2883 | - 3/3 3/3 3/3 | **0.5693** | 0.5766 | 0.5693 | #12 | 0.967 |
| Market | `prior_max_paid_transfer_fee_log_horizon` | PERSISTENT | 4/4 | 0.4848 | 0.5000 | 0.6757 | 0.6126 | 3/3 3/3 3/3 3/3 | **0.5683** | 0.5563 | 0.5683 | #13 | 0.950 |
| Trend | `trend_xg` | PERSISTENT | 3/3 | - | 0.6961 | 0.4775 | 0.4955 | - 3/3 3/3 3/3 | **0.5564** | 0.4955 | 0.5564 | #14 | 0.967 |
| Advanced | `Accurate passes, %` | PERSISTENT | 4/4 | 0.5000 | 0.5098 | 0.7748 | 0.2973 | 3/3 3/3 3/3 3/3 | **0.5205** | 0.5049 | 0.5205 | #16 | 0.975 |
| Traditional | `Long passes per 90` | PERSISTENT | 4/4 | 0.7576 | 0.5882 | 0.4234 | 0.1712 | 3/3 3/3 3/3 3/3 | **0.4851** | 0.5058 | 0.4851 | #18 | 0.875 |
| Advanced | `Accurate long passes, %` | PERSISTENT | 4/4 | 0.3485 | 0.4608 | 0.3153 | 0.7838 | 3/3 3/3 3/3 3/3 | **0.4771** | 0.4046 | 0.4771 | #19 | 0.950 |
| Traditional | `Yellow cards per 90` | PERSISTENT | 4/4 | 0.7273 | 0.5098 | 0.4865 | 0.1712 | 3/3 3/3 3/3 3/3 | **0.4737** | 0.4981 | 0.4737 | #20 | 1.000 |
| Trend | `trend_xa` | PERSISTENT | 3/3 | - | 0.6078 | 0.4865 | 0.3153 | - 3/3 3/3 3/3 | **0.4699** | 0.4865 | 0.4699 | #21 | 1.000 |
| Traditional | `Passes per 90` | PERSISTENT | 4/4 | 0.5000 | 0.4118 | 0.4505 | 0.5045 | 3/3 3/3 3/3 3/3 | **0.4667** | 0.4752 | 0.4667 | #22 | 1.000 |
| Traditional | `Progressive runs per 90` | PERSISTENT | 4/4 | 0.3939 | 0.4608 | 0.4414 | 0.5135 | 3/3 3/3 3/3 3/3 | **0.4524** | 0.4511 | 0.4524 | #25 | 1.000 |
| Traditional | `Dribbles per 90` | PERSISTENT | 4/4 | 0.3939 | 0.4216 | 0.4144 | 0.4865 | 3/3 3/3 3/3 3/3 | **0.4291** | 0.4180 | 0.4291 | #27 | 1.000 |
| Physical | `height_cm` | PERSISTENT | 4/4 | 0.3030 | 0.2843 | 0.4775 | 0.5586 | 3/3 3/3 3/3 3/3 | **0.4058** | 0.3903 | 0.4058 | #28 | 0.950 |
| Traditional | `Passes to penalty area per 90` | PERSISTENT | 4/4 | 0.2879 | 0.3529 | 0.4414 | 0.4595 | 3/3 3/3 3/3 3/3 | **0.3854** | 0.3972 | 0.3854 | #30 | 0.925 |
| Traditional | `Smart passes per 90` | PERSISTENT | 4/4 | 0.2424 | 0.4020 | 0.5045 | 0.2613 | 3/3 3/3 3/3 3/3 | **0.3525** | 0.3316 | 0.3525 | #32 | 1.000 |
| Advanced | `PAdj Sliding tackles` | PERSISTENT | 4/4 | 0.3182 | 0.3333 | 0.4505 | 0.1622 | 3/3 3/3 3/3 3/3 | **0.3160** | 0.3258 | 0.3160 | #34 | 0.925 |
| Advanced | `Aerial duels won, %` | PERSISTENT | 4/4 | 0.2727 | 0.2941 | 0.2793 | 0.2613 | 3/3 3/3 3/3 3/3 | **0.2768** | 0.2760 | 0.2768 | #36 | 0.750 |
| Advanced | `xA per 90` | PERSISTENT | 4/4 | 0.1212 | 0.1961 | 0.1802 | 0.4234 | 3/3 3/3 3/3 3/3 | **0.2302** | 0.1881 | 0.2302 | #38 | 0.875 |
| Trend | `minutes_share_trend_horizon` | PERSISTENT | 3/3 | - | 0.0490 | 0.3243 | 0.2883 | - 3/3 3/3 3/3 | **0.2205** | 0.2883 | 0.2205 | #39 | 0.967 |
| Trend | `trend_padj_interceptions` | BROAD | 2/3 | - | *NA* | 0.7838 | 0.8468 | - 0/3 3/3 3/3 | **0.8153** | 0.8153 | 0.8153 | #4 | 0.667 |
| Context | `minutes_share_horizon` | BROAD | 3/4 | *NA* | 0.7941 | 0.6667 | 0.7838 | 0/3 3/3 3/3 3/3 | **0.7482** | 0.7838 | 0.7482 | #5 | 0.800 |
| Context | `minutes_per_appearance_horizon` | BROAD | 3/4 | 0.4697 | *NA* | 0.3874 | 0.7928 | 3/3 0/3 3/3 3/3 | **0.5500** | 0.4697 | 0.5500 | #15 | 0.650 |
| Market | `mv_recent_change_horizon` | BROAD | 2/3 | - | 0.5196 | *NA* | 0.5045 | - 3/3 0/3 3/3 | **0.5121** | 0.5121 | 0.5121 | #17 | 0.667 |
| Traditional | `Progressive passes per 90` | BROAD | 3/4 | *NA* | 0.3627 | 0.3694 | 0.6577 | 0/3 3/3 3/3 3/3 | **0.4633** | 0.3694 | 0.4633 | #23 | 0.775 |
| Context | `weakest_season_minutes_share_horizon` | BROAD | 2/3 | - | *NA* | 0.4324 | 0.4865 | - 0/3 3/3 3/3 | **0.4595** | 0.4595 | 0.4595 | #24 | 0.667 |
| Traditional | `Defensive duels per 90` | BROAD | 3/4 | *NA* | 0.5000 | 0.2883 | 0.5676 | 0/3 3/3 3/3 3/3 | **0.4520** | 0.5000 | 0.4520 | #26 | 0.725 |
| Advanced | `PAdj Interceptions` | BROAD | 3/4 | *NA* | 0.2255 | 0.3243 | 0.4505 | 0/3 3/3 3/3 3/3 | **0.3334** | 0.3243 | 0.3334 | #33 | 0.750 |
| Advanced | `xG per 90` | BROAD | 3/4 | 0.2879 | 0.1667 | 0.4054 | *NA* | 3/3 3/3 3/3 0/3 | **0.2867** | 0.2879 | 0.2867 | #35 | 0.775 |
| Advanced | `Successful dribbles, %` | BROAD | 3/4 | *NA* | 0.2941 | 0.1532 | 0.2793 | 0/3 3/3 3/3 3/3 | **0.2422** | 0.2793 | 0.2422 | #37 | 0.725 |
| Advanced | `Defensive duels won, %` | **LIMITED** | 2/4 | *NA* | 0.4412 | 0.7207 | *NA* | 0/3 3/3 3/3 0/3 | **0.5809** | 0.5809 | 0.5809 | #9 | 0.800 |
| Market | `prior_paid_transfers_horizon` | **LIMITED** | 2/4 | *NA* | 0.1863 | *NA* | 0.6036 | 0/3 3/3 0/3 3/3 | **0.3949** | 0.3949 | 0.3949 | #29 | 0.625 |
| Context | `inj_days_out_horizon` | **LIMITED** | 2/4 | *NA* | 0.5784 | *NA* | 0.1892 | 0/3 3/3 0/3 3/3 | **0.3838** | 0.3838 | 0.3838 | #31 | 0.675 |
| Traditional | `Crosses per 90` | **LIMITED** | 2/4 | *NA* | *NA* | 0.1802 | 0.1081 | 0/3 0/3 3/3 3/3 | **0.1441** | 0.1441 | 0.1441 | #40 | 0.575 |
| Context | `tier_direction_horizon` | **LIMITED** | 1/3 | - | *NA* | 0.0180 | *NA* | - 0/3 3/3 0/3 | **0.0180** | 0.0180 | 0.0180 | #41 | 0.333 |

### D. Professional-only descriptive ranking

**A descriptive reporting lens, not a hypothesis test.** The same already-computed SHAP percentiles, re-ranked over the professional-information families only - `TRADITIONAL_OUTPUT` (basic), `ADVANCED_PERFORMANCE` and `DEVELOPMENT_TREND`. Market value, age, height and context were **not removed from the model** and no SHAP value was recomputed; they are simply set aside for this ranking so the football content is legible. The all-feature rank in sections A-C remains the primary model interpretation.

| P# | all-rank | Family | Feature | coverage | cond mean |
|---:|---:|---|---|---|---:|
| **1** | #4 of 41 | Trend | `trend_padj_interceptions` | BROAD 2/3 | 0.8153 |
| **2** | #6 of 41 | Traditional | `Shots per 90` | PERSISTENT 4/4 | 0.6589 |
| **3** | #7 of 41 | Traditional | `Non-penalty goals per 90` | PERSISTENT 4/4 | 0.6331 |
| **4** | #9 of 41 | Advanced | `Defensive duels won, %` | LIMITED 2/4 | 0.5809 |
| **5** | #10 of 41 | Traditional | `Aerial duels per 90` | PERSISTENT 4/4 | 0.5758 |
| **6** | #11 of 41 | Traditional | `Assists per 90` | PERSISTENT 4/4 | 0.5715 |
| **7** | #12 of 41 | Trend | `trend_progressive_passes` | PERSISTENT 3/3 | 0.5693 |
| **8** | #14 of 41 | Trend | `trend_xg` | PERSISTENT 3/3 | 0.5564 |
| **9** | #16 of 41 | Advanced | `Accurate passes, %` | PERSISTENT 4/4 | 0.5205 |
| **10** | #18 of 41 | Traditional | `Long passes per 90` | PERSISTENT 4/4 | 0.4851 |
| **11** | #19 of 41 | Advanced | `Accurate long passes, %` | PERSISTENT 4/4 | 0.4771 |
| **12** | #20 of 41 | Traditional | `Yellow cards per 90` | PERSISTENT 4/4 | 0.4737 |
| **13** | #21 of 41 | Trend | `trend_xa` | PERSISTENT 3/3 | 0.4699 |
| **14** | #22 of 41 | Traditional | `Passes per 90` | PERSISTENT 4/4 | 0.4667 |
| … 14 more of 28 professional features |  |  |  |  |  |


### E. Interpretation

**ADVANCED vs BASIC: -0.1289, negative and sign-uniform in every algorithm (0 of 3 positive) and every horizon (0 of 4).** Midfield is the position where advanced information is consistently weaker than basic output, and this is **not** a coverage artefact: the advanced members are selected throughout and simply rank low. The strongest advanced member is `Defensive duels won, %` 0.5809, and it is `LIMITED 2/4`; the persistent ones - `Accurate passes, %` 0.5205, `Accurate long passes, %` 0.4771 - sit mid-table. Basic output leads: `Shots per 90` 0.6589 and `Non-penalty goals per 90` 0.6330, both `PERSISTENT 4/4`. **The single strongest professional feature of the position is developmental**: `trend_padj_interceptions` 0.8153, **#1 of 28 professional features and #4 of all 41**, though `BROAD 2/3` - not a candidate at RS1, absent at RS1_2, and present only at RS1_3 (0.7837) and RS1_5 (0.8468), so it is a genuine late-window signal. `trend_progressive_passes` 0.5693 and `trend_xg` 0.5563 are both `PERSISTENT 3/3` and both outrank every persistent advanced member. **In midfielders the developmental component carries H2, not the advanced-current one.**

---

## 6.4 FWD

### A. Broad / persistent leaders

The 37 of 39 candidate features that survive selection in every candidate horizon, or all but one, ranked by the equal-horizon mean. **These are the defensible "most important for this position" statements.**

| # | Family | Feature | coverage | equal-horizon mean | median | min-max across horizons | conditional mean | conditional rank |
|---:|---|---|---|---:|---:|---|---:|---:|
| 1 | Market | `mv_log_last_horizon` | PERSISTENT 4/4 | **0.9940** | 1.0000 | 0.9762-1.0000 | 0.9940 | #1 of 39 |
| 2 | Physical | `age_at_first_observed_rs` | PERSISTENT 4/4 | **0.7358** | 0.8393 | 0.3235-0.9412 | 0.7358 | #4 of 39 |
| 3 | Traditional | `Shots per 90` | PERSISTENT 4/4 | **0.7333** | 0.7454 | 0.4902-0.9524 | 0.7333 | #5 of 39 |
| 4 | Traditional | `Passes per 90` | PERSISTENT 4/4 | **0.6907** | 0.7098 | 0.4020-0.9412 | 0.6907 | #6 of 39 |
| 5 | Context | `tier1_minutes_share_horizon` | PERSISTENT 4/4 | **0.6662** | 0.6642 | 0.3854-0.9510 | 0.6662 | #7 of 39 |
| 6 | Traditional | `Passes to penalty area per 90` | PERSISTENT 4/4 | **0.6630** | 0.6741 | 0.5196-0.7843 | 0.6630 | #8 of 39 |
| 7 | Traditional | `Non-penalty goals per 90` | PERSISTENT 4/4 | **0.6132** | 0.5898 | 0.5476-0.7255 | 0.6132 | #9 of 39 |
| 8 | Traditional | `Offensive duels per 90` | PERSISTENT 4/4 | **0.6030** | 0.6097 | 0.4902-0.7024 | 0.6030 | #11 of 39 |
| 9 | Advanced | `xA per 90` | PERSISTENT 4/4 | **0.5946** | 0.6464 | 0.4286-0.6569 | 0.5946 | #12 of 39 |
| 10 | Traditional | `Assists per 90` | PERSISTENT 4/4 | **0.5934** | 0.6176 | 0.4479-0.6905 | 0.5934 | #13 of 39 |
| 11 | Trend | `trend_dribbles` | PERSISTENT 3/3 | **0.5533** | 0.6078 | 0.3854-0.6667 | 0.5533 | #14 of 39 |
| 12 | Traditional | `Dribbles per 90` | PERSISTENT 4/4 | **0.5427** | 0.5550 | 0.3627-0.6979 | 0.5427 | #16 of 39 |
| … and 25 further persistent/broad features, all in section B | | | | | | | | |

### B. Every candidate feature of this position

All 39 candidates, ordered by coverage class then by the equal-horizon mean. `NA` means the feature was a candidate at that horizon but survived selection in no algorithm; `-` means it is not a candidate at that horizon at all.

| Family | Feature | coverage | n/N | RS1 | RS1_2 | RS1_3 | RS1_5 | algs per horizon | eq-H mean | eq-H median | cond mean | cond rank | E09 retention |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Market | `mv_log_last_horizon` | PERSISTENT | 4/4 | 0.9762 | 1.0000 | 1.0000 | 1.0000 | 3/3 3/3 3/3 3/3 | **0.9940** | 1.0000 | 0.9940 | #1 | 1.000 |
| Physical | `age_at_first_observed_rs` | PERSISTENT | 4/4 | 0.9286 | 0.7500 | 0.9412 | 0.3235 | 3/3 3/3 3/3 3/3 | **0.7358** | 0.8393 | 0.7358 | #4 | 1.000 |
| Traditional | `Shots per 90` | PERSISTENT | 4/4 | 0.9524 | 0.6771 | 0.8137 | 0.4902 | 3/3 3/3 3/3 3/3 | **0.7333** | 0.7454 | 0.7333 | #5 | 1.000 |
| Traditional | `Passes per 90` | PERSISTENT | 4/4 | 0.5238 | 0.8958 | 0.9412 | 0.4020 | 3/3 3/3 3/3 3/3 | **0.6907** | 0.7098 | 0.6907 | #6 | 1.000 |
| Context | `tier1_minutes_share_horizon` | PERSISTENT | 4/4 | 0.5833 | 0.3854 | 0.7451 | 0.9510 | 3/3 3/3 3/3 3/3 | **0.6662** | 0.6642 | 0.6662 | #7 | 1.000 |
| Traditional | `Passes to penalty area per 90` | PERSISTENT | 4/4 | 0.6190 | 0.7292 | 0.7843 | 0.5196 | 3/3 3/3 3/3 3/3 | **0.6630** | 0.6741 | 0.6630 | #8 | 1.000 |
| Traditional | `Non-penalty goals per 90` | PERSISTENT | 4/4 | 0.5476 | 0.5521 | 0.6275 | 0.7255 | 3/3 3/3 3/3 3/3 | **0.6132** | 0.5898 | 0.6132 | #9 | 1.000 |
| Traditional | `Offensive duels per 90` | PERSISTENT | 4/4 | 0.7024 | 0.5625 | 0.6569 | 0.4902 | 3/3 3/3 3/3 3/3 | **0.6030** | 0.6097 | 0.6030 | #11 | 1.000 |
| Advanced | `xA per 90` | PERSISTENT | 4/4 | 0.4286 | 0.6458 | 0.6569 | 0.6471 | 3/3 3/3 3/3 3/3 | **0.5946** | 0.6464 | 0.5946 | #12 | 1.000 |
| Traditional | `Assists per 90` | PERSISTENT | 4/4 | 0.6905 | 0.4479 | 0.5784 | 0.6569 | 3/3 3/3 3/3 3/3 | **0.5934** | 0.6176 | 0.5934 | #13 | 1.000 |
| Trend | `trend_dribbles` | PERSISTENT | 3/3 | - | 0.3854 | 0.6078 | 0.6667 | - 3/3 3/3 3/3 | **0.5533** | 0.6078 | 0.5533 | #14 | 1.000 |
| Traditional | `Dribbles per 90` | PERSISTENT | 4/4 | 0.6786 | 0.6979 | 0.3627 | 0.4314 | 3/3 3/3 3/3 3/3 | **0.5427** | 0.5550 | 0.5427 | #16 | 1.000 |
| Market | `prior_max_paid_transfer_fee_log_horizon` | PERSISTENT | 4/4 | 0.5119 | 0.4688 | 0.6471 | 0.5392 | 3/3 3/3 3/3 3/3 | **0.5417** | 0.5256 | 0.5417 | #17 | 1.000 |
| Context | `minutes_share_horizon` | PERSISTENT | 4/4 | 0.2619 | 0.5521 | 0.5882 | 0.6961 | 3/3 3/3 3/3 3/3 | **0.5246** | 0.5702 | 0.5246 | #19 | 1.000 |
| Traditional | `Progressive runs per 90` | PERSISTENT | 4/4 | 0.2976 | 0.6042 | 0.7451 | 0.4216 | 3/3 3/3 3/3 3/3 | **0.5171** | 0.5129 | 0.5171 | #20 | 1.000 |
| Context | `minutes_per_appearance_horizon` | PERSISTENT | 4/4 | 0.6667 | 0.6250 | 0.4118 | 0.3529 | 3/3 3/3 3/3 3/3 | **0.5141** | 0.5184 | 0.5141 | #21 | 1.000 |
| Traditional | `Touches in box per 90` | PERSISTENT | 4/4 | 0.2976 | 0.5208 | 0.6863 | 0.5294 | 3/3 3/3 3/3 3/3 | **0.5085** | 0.5251 | 0.5085 | #22 | 1.000 |
| Market | `prior_paid_transfers_horizon` | PERSISTENT | 4/4 | 0.6667 | 0.3438 | 0.3431 | 0.6373 | 3/3 3/3 3/3 3/3 | **0.4977** | 0.4905 | 0.4977 | #23 | 0.875 |
| Market | `mv_recent_change_horizon` | PERSISTENT | 3/3 | - | 0.3125 | 0.5392 | 0.4608 | - 3/3 3/3 3/3 | **0.4375** | 0.4608 | 0.4375 | #25 | 0.767 |
| Traditional | `Crosses per 90` | PERSISTENT | 4/4 | 0.4286 | 0.4583 | 0.4118 | 0.4510 | 3/3 3/3 3/3 3/3 | **0.4374** | 0.4398 | 0.4374 | #26 | 0.950 |
| Traditional | `Aerial duels per 90` | PERSISTENT | 4/4 | 0.2024 | 0.4688 | 0.3235 | 0.3529 | 3/3 3/3 3/3 3/3 | **0.3369** | 0.3382 | 0.3369 | #28 | 1.000 |
| Advanced | `PAdj Interceptions` | PERSISTENT | 4/4 | 0.1071 | 0.4792 | 0.2157 | 0.5098 | 3/3 3/3 3/3 3/3 | **0.3279** | 0.3474 | 0.3279 | #29 | 0.875 |
| Advanced | `Shots on target, %` | PERSISTENT | 4/4 | 0.0119 | 0.4271 | 0.3824 | 0.4118 | 3/3 3/3 3/3 3/3 | **0.3083** | 0.3971 | 0.3083 | #31 | 1.000 |
| Trend | `trend_xa` | PERSISTENT | 3/3 | - | 0.5833 | 0.2059 | 0.1275 | - 3/3 3/3 3/3 | **0.3056** | 0.2059 | 0.3056 | #32 | 0.867 |
| Advanced | `Accurate passes, %` | PERSISTENT | 4/4 | 0.3095 | 0.4792 | 0.1863 | 0.1765 | 3/3 3/3 3/3 3/3 | **0.2879** | 0.2479 | 0.2879 | #34 | 1.000 |
| Trend | `trend_touches_in_box` | PERSISTENT | 3/3 | - | 0.2292 | 0.1471 | 0.4314 | - 3/3 3/3 3/3 | **0.2692** | 0.2292 | 0.2692 | #36 | 0.967 |
| Traditional | `Defensive duels per 90` | PERSISTENT | 4/4 | 0.3333 | 0.3125 | 0.1569 | 0.2647 | 3/3 3/3 3/3 3/3 | **0.2669** | 0.2886 | 0.2669 | #37 | 1.000 |
| Traditional | `Fouls suffered per 90` | PERSISTENT | 4/4 | 0.4048 | 0.1562 | 0.2843 | 0.0196 | 3/3 3/3 3/3 3/3 | **0.2162** | 0.2203 | 0.2162 | #38 | 0.875 |
| Context | `tier_direction_horizon` | PERSISTENT | 3/3 | - | 0.0104 | 0.1471 | 0.4804 | - 3/3 3/3 3/3 | **0.2126** | 0.1471 | 0.2126 | #39 | 0.900 |
| Market | `mv_vs_prior_peak_horizon` | BROAD | 1/2 | - | - | *NA* | 0.8235 | - - 0/3 3/3 | **0.8235** | 0.8235 | 0.8235 | #3 | 0.650 |
| Advanced | `Aerial duels won, %` | BROAD | 3/4 | 0.5714 | 0.7083 | 0.5294 | *NA* | 3/3 3/3 3/3 0/3 | **0.6031** | 0.5714 | 0.6031 | #10 | 0.725 |
| Trend | `trend_xg` | BROAD | 2/3 | - | *NA* | 0.3039 | 0.7843 | - 0/3 3/3 3/3 | **0.5441** | 0.5441 | 0.5441 | #15 | 0.700 |
| Context | `weakest_season_minutes_share_horizon` | BROAD | 2/3 | - | *NA* | 0.4020 | 0.6569 | - 0/3 3/3 3/3 | **0.5294** | 0.5294 | 0.5294 | #18 | 0.667 |
| Advanced | `xG per 90` | BROAD | 3/4 | 0.3452 | 0.4583 | 0.5098 | *NA* | 3/3 3/3 3/3 0/3 | **0.4378** | 0.4583 | 0.4378 | #24 | 0.800 |
| Advanced | `Successful dribbles, %` | BROAD | 3/4 | *NA* | 0.3021 | 0.1667 | 0.6471 | 0/3 3/3 3/3 3/3 | **0.3719** | 0.3021 | 0.3719 | #27 | 0.775 |
| Trend | `minutes_share_trend_horizon` | BROAD | 2/3 | - | 0.2708 | *NA* | 0.3333 | - 3/3 0/3 3/3 | **0.3021** | 0.3021 | 0.3021 | #33 | 0.633 |
| Advanced | `Defensive duels won, %` | BROAD | 3/4 | 0.3095 | *NA* | 0.4510 | 0.0882 | 3/3 0/3 3/3 3/3 | **0.2829** | 0.3095 | 0.2829 | #35 | 0.750 |
| Context | `inj_days_out_horizon` | **LIMITED** | 1/4 | 0.8333 | *NA* | *NA* | *NA* | 3/3 0/3 0/3 0/3 | **0.8333** | 0.8333 | 0.8333 | #2 | 0.275 |
| Physical | `height_cm` | **LIMITED** | 1/4 | 0.3095 | *NA* | *NA* | *NA* | 3/3 0/3 0/3 0/3 | **0.3095** | 0.3095 | 0.3095 | #30 | 0.250 |

### D. Professional-only descriptive ranking

**A descriptive reporting lens, not a hypothesis test.** The same already-computed SHAP percentiles, re-ranked over the professional-information families only - `TRADITIONAL_OUTPUT` (basic), `ADVANCED_PERFORMANCE` and `DEVELOPMENT_TREND`. Market value, age, height and context were **not removed from the model** and no SHAP value was recomputed; they are simply set aside for this ranking so the football content is legible. The all-feature rank in sections A-C remains the primary model interpretation.

| P# | all-rank | Family | Feature | coverage | cond mean |
|---:|---:|---|---|---|---:|
| **1** | #5 of 39 | Traditional | `Shots per 90` | PERSISTENT 4/4 | 0.7333 |
| **2** | #6 of 39 | Traditional | `Passes per 90` | PERSISTENT 4/4 | 0.6907 |
| **3** | #8 of 39 | Traditional | `Passes to penalty area per 90` | PERSISTENT 4/4 | 0.6630 |
| **4** | #9 of 39 | Traditional | `Non-penalty goals per 90` | PERSISTENT 4/4 | 0.6132 |
| **5** | #10 of 39 | Advanced | `Aerial duels won, %` | BROAD 3/4 | 0.6031 |
| **6** | #11 of 39 | Traditional | `Offensive duels per 90` | PERSISTENT 4/4 | 0.6030 |
| **7** | #12 of 39 | Advanced | `xA per 90` | PERSISTENT 4/4 | 0.5946 |
| **8** | #13 of 39 | Traditional | `Assists per 90` | PERSISTENT 4/4 | 0.5934 |
| **9** | #14 of 39 | Trend | `trend_dribbles` | PERSISTENT 3/3 | 0.5533 |
| **10** | #15 of 39 | Trend | `trend_xg` | BROAD 2/3 | 0.5441 |
| **11** | #16 of 39 | Traditional | `Dribbles per 90` | PERSISTENT 4/4 | 0.5427 |
| **12** | #20 of 39 | Traditional | `Progressive runs per 90` | PERSISTENT 4/4 | 0.5171 |
| **13** | #22 of 39 | Traditional | `Touches in box per 90` | PERSISTENT 4/4 | 0.5085 |
| **14** | #24 of 39 | Advanced | `xG per 90` | BROAD 3/4 | 0.4378 |
| … 12 more of 26 professional features |  |  |  |  |  |


### E. Interpretation

**ADVANCED vs BASIC: -0.1175, negative in all four horizons, though only 2 of 3 algorithms.** Basic attacking output dominates: `Shots per 90` 0.7333, `Passes per 90` 0.6906, `Passes to penalty area per 90` 0.6630 and `Non-penalty goals per 90` 0.6131, all `PERSISTENT 4/4`. The advanced members that hold up are `Aerial duels won, %` 0.6030 (`BROAD 3/4`, #5 of 26 professional) and **`xA per 90` 0.5945, `PERSISTENT 4/4`, rising across the window** (0.4285, 0.6458, 0.6568, 0.6470). `xG per 90` is `BROAD 3/4` at 0.4377 and rising (0.3452, 0.4583, 0.5098) but pruned at RS1_5 against `Non-penalty goals per 90` at |r| 0.90282 - removed for redundancy, not weakness: it passed the ANOVA screen in 10 of 10 folds with mean F 19.80. `Shots on target, %` 0.3083 is the weakest advanced member here. Development contributes two persistent signals, `trend_dribbles` 0.5533 (`PERSISTENT 3/3`) and `trend_xg` 0.5441 (`BROAD 2/3`), and **at RS1_5 the xG *trend* outranks the xG *level*, which by then is pruned entirely**. Two features in the earlier conditional top three were single-horizon and are flagged as such: `inj_days_out_horizon` `LIMITED 1/4` and `mv_vs_prior_peak_horizon` `BROAD 1/2`.


---

# 7. INTEGRATED H2 INTERPRETATION AND METHODOLOGICAL QUALIFICATIONS

The synthesis keeps the three questions separate, because they are three different claims resting on three different bodies of evidence.

## 1. What the family-level `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` result says

The family-level finding stands exactly as reported above: **`mixed evidence`**. The contrast against `TRADITIONAL_OUTPUT` is +0.0232 overall but flips sign by position - DEF +0.1720 and GK +0.1652 favour advanced indicators, MID -0.1925 and FWD -0.0519 favour traditional ones.

## 2. What the individual Advanced vs Traditional evidence says

- **One advanced indicator is genuinely strong**: `xG against per 90` (goalkeepers, 0.7292) - the **#8 most important of 29** GK features.
- **One more is moderately strong**: `Accurate progressive passes, %` (goalkeepers, 0.6930).
- **All four field-position advanced indicators are below the scale midpoint** when pooled: `xG per 90` 0.4663, `PAdj Sliding tackles` 0.4564, `PAdj Interceptions` 0.4555, `xA per 90` 0.4415.
- **No advanced indicator is ever the single most important feature of any of the 48 cells.**
- The strongest individual feature in the whole comparison is **traditional**: `Conceded goals per 90` at 0.8061.



## 3. What the broader all-family landscape shows — **reported separately, and not H2 evidence**

H2 is a claim about advanced professional performance indicators against conventional output statistics. The five other families are outside that contrast, and the landscape below is therefore recorded as a broader SHAP finding only. It does not raise, lower or qualify the H2 verdict, and no part of it is offered as support for H2.

- The pooled family ordering is `MARKET_VALUATION` 0.6241 > `PHYSICAL_DEMOGRAPHIC` 0.5902 > `CONTEXT_EXPOSURE` 0.5326 > `TRADITIONAL_OUTPUT` 0.4785 > `DEVELOPMENT_TREND` 0.4527 > `ADVANCED_PERFORMANCE` 0.4442. Both families in the H2 comparison sit in the lower half, below the three non-professional families.
- **The two families above them are each carried by one member.** `PHYSICAL_DEMOGRAPHIC` is an age effect (`height_cm` is the 5th weakest of all 65 features and last of all 40 DEF features), and `MARKET_VALUATION` is `mv_log_last_horizon` (excluding it the family falls to 0.4910, which would rank it 4 of 7 rather than 1 of 7 — marginally above `TRADITIONAL_OUTPUT` at 0.4785, but no longer the most prominent family).
- The three strongest individual features overall are `mv_log_last_horizon` 0.9820, `age_at_first_observed_rs` 0.8539 and `Conceded goals per 90` 0.8061 — one market feature, one demographic feature, and one conventional goalkeeping statistic. None belongs to `ADVANCED_PERFORMANCE`.
- A weaker family can still hold a strong member: `Accurate progressive passes, %` is 4th of 40 in DEF while its family ranks 7th of 7.
- `MARKET_VALUATION` carries a **target-overlap limitation** that is documented in full in the H2B analysis: no temporal leakage, but partial construct overlap, because future market standing contributes to parts of the career-trajectory label itself. That limitation is one more reason its prominence is not read as evidence about football development ability — and another reason it is kept out of the H2 contrast.



## Does the individual evidence reinforce, qualify or overturn the family result?

**It reinforces the family-level `mixed evidence`, and it rules out the specific alternative this lens was added to test.** The concern was that a family average could conceal a very strong individual advanced indicator. Here it does not:

| Hypothesis this lens tested | Verdict from the individual evidence |
|---|---|
| Strong individual advanced signals are obscured by the family average | **Not supported.** The only strong advanced indicators are the two goalkeeping-specific ones, and GK is already one of the two positions where the FAMILY result favours advanced indicators - so the average is not hiding them. |
| The family result is driven by one or a few indicators | **Not supported.** Excluding the strongest member shifts the family average by at most -0.0245. |
| Advanced indicators occupy the top of the SHAP rankings | **Not supported.** Zero of 48 cells place an advanced feature at rank 1, and the best advanced indicator outranks the best traditional one in only 1 of 4 positions. |
| The weak family positions reflect weak members throughout | **Supported.** In MID, 0 of 4 advanced members are above the midpoint. |

## The H2 verdict after all three levels

### `mixed evidence` - unchanged

The verdict is **not** changed by the individual lens, and would not have been changed merely because one indicator is strong. The two levels agree: advanced professional indicators carry substantial explanatory value **in goalkeepers and defenders** - as a family, and for GK in one specific indicator - and they do not in midfielders and forwards, where the weakness is present in every individual member rather than being an artefact of averaging. `mixed evidence` is the accurate summary of both levels; the individual lens makes the *shape* of the mixture legible rather than altering its label.


## 7.0 The amended H2 verdict, component by component

The two components are labelled **separately first**, so the reader can see whether advanced-current information, developmental information, both or neither carries the result. Each is read on the same five dimensions; "prominent" means at or above the midpoint of the rank-percentile scale itself, which is a property of the scale and not a chosen cut-point. **No ablation, no significance test and no numeric threshold was introduced.**

| Dimension | Component A — advanced-current | Component D — development |
|---|---|---|
| pooled mean percentile | 0.4442 | 0.4303 |
| members above the midpoint | 3 of 16 | 6 of 16 |
| breadth / concentration | shift if strongest excluded -0.0025 | -0.0091 |
| persistence across horizons | 20 PERSISTENT / 11 BROAD / 2 LIMITED | 19 / 13 / 1 |
| algorithm consistency | RF 0.4421, XGB 0.4628, MLP 0.4277 | RF 0.4310, XGB 0.4398, MLP 0.4202 |
| by position | GK 0.4551, DEF 0.5444, MID 0.3558, FWD 0.3986 | GK 0.4740, DEF 0.3749, MID 0.4904, FWD 0.3925 |
| vs `TRADITIONAL_OUTPUT` (pooled 0.4785) | -0.0343 | -0.0482 *(secondary: a change feature and a level feature do not measure the same thing)* |
| **component label** | **`mixed evidence`** | **`mixed evidence`** |

### `mixed evidence` — the integrated H2 label

The integration rule is a **stated conjunction**, registered in PLAN §17.6 as amended: both components consistent gives `consistent evidence supporting H2`; neither prominent gives `no evidence supporting H2`; anything else gives `mixed evidence`. Here **A = `mixed evidence`** and **D = `mixed evidence`**, so H2 is **`mixed evidence`**.

**Does advanced professional information AND developmental information provide meaningful explanatory value alongside traditional football statistics?** Partly, and position by position rather than uniformly:

- **Advanced-current: yes in goalkeepers and defenders, no in midfielders and forwards.** The family contrast is +0.1652 GK and +0.1720 DEF against -0.1925 MID and -0.0519 FWD, and at individual level only 2 of 6 members clear the midpoint.
- **Development: persistent and consistent, but modest.** Pooled 0.4303 with 6 of 16 members above the midpoint, yet **19 PERSISTENT and 13 BROAD against only 1 LIMITED**, an algorithm spread of just 0.0196, and a mean that **rises monotonically with the observation window** (RS1_2 0.3854, RS1_3 0.4359, RS1_5 0.4588). It is weak in level but structurally dependable, which is a different finding from being absent.
- **The two components do not rank the same way by position.** Advanced-current is strongest in GK/DEF; development is strongest in MID (0.4904) and GK (0.4740) and weakest in DEF (0.3749). In MID a development feature is the **single strongest football-content signal of the position**. Restoring Component D therefore changes what H2 says about midfielders, even though it does not change the overall label.
- **Neither component beats traditional output overall** (-0.0343 and -0.0482 against a pooled 0.4785). The original wording asks whether these kinds of information provide substantial value **alongside** traditional statistics, not whether they beat them in every position — and the honest answer on this evidence is that they contribute materially in some positions and little in others.

**Methodological issue, stated rather than hidden.** The three frozen labels were written for a single family contrast. A two-component hypothesis needs an integration rule, and the conjunction above is the minimum defensible one: it keeps the three labels, adds no threshold, and never lets one component stand in for the whole hypothesis. It is registered as part of the same amendment rather than applied silently.


## 7.0b How this may be worded in the manuscript

The formal label is **`mixed evidence`**, drawn from the three frozen PLAN §17.6 labels. That label is deliberately coarse, and a manuscript may legitimately describe the same evidence as **partial support** or **position-dependent support** for H2. All three wordings are defensible; the numerical evidence behind each is set out here so the choice can be made on the record rather than by preference.

| Candidate wording | What it rests on | Where the evidence is |
|---|---|---|
| **`mixed evidence`** (formal) | neither component is prominent relative to the basic baseline overall. Two distinct quantities, both published: the **cell-paired contrast** ADVANCED-minus-BASIC is **-0.0301** (computed only over cells where both families have an eligible member, the §17.5 summary-3 rule), and the **difference of pooled family means** is -0.0343 for ADVANCED and -0.0482 for DEVELOPMENT against `TRADITIONAL_OUTPUT` 0.4785. Only 3 of 16 advanced and 6 of 16 development members clear the scale midpoint | §7.0, `advanced_vs_traditional_contrast.csv`, `individual_feature_stats.csv` |
| **partial support** | the direction is supportive in a minority of positions but strongly and consistently so there: DEF +0.1192 sign-uniform across all 3 algorithms and all 4 horizons, GK +0.0067; and specific indicators are highly prominent regardless of their family mean | §6.2, §6.1, `contrast_consistency.csv`, `individual_feature_rank_within_position.csv` |
| **position-dependent support** | the sign of the comparison is itself a function of position, uniformly so inside each: DEF and GK positive, MID -0.1289 and FWD -0.1175 negative, MID negative in 0 of 3 algorithms and 0 of 4 horizons | §6.1-§6.4, `contrast_consistency.csv` |

**The substantive reading, position by position.** This is the sentence a manuscript can use directly:

- **DEF — advanced professional information is strongly supportive.** +0.1192, **sign-uniform in every algorithm and every horizon**, and five of the six strongest professional features of the position are advanced.
- **GK — near parity.** +0.0067, and **not** sign-uniform (2 of 3 algorithms, 2 of 4 horizons). The single strongest professional feature of the position is basic.
- **MID — basic output dominates, uniformly.** -0.1289, negative in **0 of 3 algorithms and 0 of 4 horizons**. Not a coverage artefact: the advanced members are selected throughout and simply rank low.
- **FWD — basic output dominates.** -0.1175, negative in all four horizons, 2 of 3 algorithms.
- **Specific advanced indicators are prominent even where their family is not.** `Accurate progressive passes, %` is #1 of 27 DEF professional features and #4 of all 40; `PAdj Interceptions` #2 of 27 — both `PERSISTENT 4/4`.
- **Development is particularly meaningful in GK and MID.** In MID `trend_padj_interceptions` is **#1 of 28 professional features**; in GK `trend_clean_sheet_rate` is **#2 of 16** and `trend_save_rate` #4. FWD contributes `trend_dribbles` (`PERSISTENT 3/3`) and `trend_xg`, the latter outranking the xG *level* at RS1_5 where the level is pruned.
- **DEF development is the weakest of the four**, pooled 0.3749 against MID 0.4904 and GK 0.4740.
- **Development is also internally uneven.** Professional and market-value development carry it (0.4743 and 0.5213); **role development 0.3575 and competition-tier development 0.1640 contribute almost nothing** — `tier_direction_horizon` is the weakest of all 64 features eligible anywhere, and `trend_touches_in_box` 0.2692 is the weakest professional trend, last but two of the 26 FWD professional features.

**So evidence for H2 exists, but it is uniform neither across positions nor across indicators.** That is the whole of the finding, and it is why the formal label is `mixed evidence` while a manuscript may reasonably prefer "partial" or "position-dependent" support. **The formal label is not changed here**, and no wording in this document depends on a family mean alone.


## 7.1 Why MID and FWD look counter-intuitive — a read-only audit of the frozen pipeline

The midfield and forward orderings were audited against the frozen artefacts rather than explained after the fact. **Feature construction, position composition, selection, redundancy, SHAP reconstruction and signed direction were all checked. No defect was found, and no stage is invalid.**

### Construction is correct

Units are per-90 throughout, there is no missingness in any probed MID/FWD metric, and **no column is swapped**: `xG per 90` correlates with `Non-penalty goals per 90` at +0.70 to +0.92 and `xA per 90` with `Assists per 90` at +0.65 to +0.90, while the cross-pairs are near zero in FWD (xG~Assists +0.09, xA~NPG −0.01). Magnitudes are sane: FWD xG 0.29 per 90 against MID xG 0.127.

### Two frozen selection rules explain every coverage gap

Both are Category-**A** inheritances from the published paper, and the plan explicitly records that **no football preference is encoded** — "not xG over shots or goals".

| What happened | Mechanism | Evidence |
|---|---|---|
| MID `Progressive passes per 90` absent at RS1 | **ANOVA F screen** (`F > 0.4`) | 1 of 10 folds, mean F 0.198 at RS1; 10 of 10 with F 2.79 / 1.60 / 3.77 at RS1_2/3/5 |
| MID `trend_padj_interceptions` absent at RS1_2 | ANOVA screen | 0 of 10 folds, F 0.180; then 10 of 10 at RS1_3 and RS1_5 |
| FWD `trend_xg` absent at RS1_2 | ANOVA screen | 2 of 10 folds, F 0.296; then 9 of 10 and 10 of 10 |
| **MID and FWD `xG per 90` absent at RS1_5** | **correlation pruning** (`|r| > 0.90`) against `Non-penalty goals per 90` | the frozen `correlation_decisions.csv`: MID_RS1_5 `|r| = 0.92284`, F 13.54 vs 14.15 → NPG retained; FWD_RS1_5 `|r| = 0.90282`, F 21.81 vs 33.85 → NPG retained. Reason code `anova_higher_F` in both |

**This is the single most important correction to the earlier reading.** FWD `xG per 90` was *not* weak at RS1_5 — it passed the ANOVA screen in 10 of 10 folds with mean F 19.80. It was removed for **redundancy** with a sibling that scored higher on the same screen. In MID the margin was a near-tie, 13.54 against 14.15, resolved deterministically. The same mechanism explains GK `xG against per 90` being `LIMITED 1/4`: it lost to `Conceded goals per 90` at `|r|` 0.901–0.916 in three of the four horizons.

**All 13 correlation-pruning decisions in the entire study are logged**, and they also explain the patchy coverage of the two market-value development features: `mv_recent_change_horizon` and `mv_vs_prior_peak_horizon` correlate at `|r|` 0.972–0.979 at RS1_3 and prune each other in all four positions.

### Nothing failed to enter the models

Of the 17 probed MID metrics and 13 probed FWD metrics, **none failed to enter any model**. Three MID and two FWD features entered inconsistently (the rows above); all the rest entered in every candidate horizon. So the low midfield passing ranks are the third of the three possible findings — **entered consistently, received low attribution** — not a selection artefact.

### Redundancy splits SHAP credit, and the collinearity is real

Every probed MID/FWD pair sits below the 0.90 pruning threshold yet high enough to split attribution: MID `Passes per 90` ~ `Progressive passes per 90` +0.80 at every horizon, `xA per 90` ~ `Assists per 90` +0.73 to +0.90, `Shots per 90` ~ `xG per 90` +0.82 to +0.87; FWD `Shots per 90` ~ `xG per 90` +0.73 to +0.76, `Dribbles per 90` ~ `Offensive duels per 90` +0.79 to +0.81. Credit splitting among such predictors is a plausible contributor to any individual metric ranking lower than its football salience suggests, and the signed-SHAP instability below is consistent with it — but correlation alone does not prove it, and it is not claimed as proven.

### Midfield is genuinely more heterogeneous

Sub-positions (DMF/CMF/AMF) are **not present in any frozen artefact**, so heterogeneity is quantified by in-group dispersion rather than by role labels. Inside MID the *scoring* metrics vary roughly three times as much as the *passing* metrics — `Non-penalty goals per 90` CV 0.803 and `Crosses per 90` 0.816 against `Passes per 90` 0.256 and `Progressive passes per 90` 0.308 — and MID NPG disperses far more than FWD NPG (0.803 vs 0.451). A feature with little relative spread has less to discriminate with, whatever its football importance. 36.9% of MID players have `pos_dominant_share < 1.0`, so the group does mix roles.

### Every published SHAP number reconstructs exactly

All **24 MID/FWD (cell × algorithm) combinations** verified: the explained feature set and its order match the E07 final set exactly, the additivity audit passes, `importance_sum` reconstructs from the raw class-level arrays to within 1e-9, ranks run 1..n, and every percentile reproduces from `1 − (rank−1)/(n−1)`. **There is no SHAP implementation defect.**

### Signed direction: mostly coherent, unstable exactly where collinearity is highest

Descriptive correlations between feature value and signed SHAP, from the persisted E14 arrays:

| Feature | Direction | Algorithm agreement |
|---|---|---|
| `age_at_first_observed_rs` | **+ toward Regular, − toward Elite** — younger at first observation is better | unanimous in all 4 probed cells (RF +0.95/−0.95, XGB +0.88/−0.87, MLP +0.94/−0.92) |
| `mv_log_last_horizon` | − Regular, + Elite, + Superstar | unanimous |
| `tier1_minutes_share_horizon` | − Regular, + Elite | unanimous except MLP FWD_RS1 |
| MID `Shots per 90`, `Non-penalty goals per 90` | − Regular, + Elite | consistent across all three algorithms |
| FWD `Assists per 90` | − Regular, + Elite | consistent in both horizons |
| FWD `trend_xg` at RS1_5 | − Regular, **+ Elite** | unanimous (−0.85/+0.86, −0.71/+0.75, −0.77/+0.83) — a clean Regular-versus-Elite discriminator |
| MID `trend_padj_interceptions` at RS1_5 | − Regular, + Elite | consistent |
| MID `Progressive passes per 90` at RS1_5 | − Regular, + Elite | consistent, just lower in magnitude |
| **MID / FWD `xG per 90`** | **sign flips between algorithms** — MID RS1 RF −0.68/+0.73 but MLP +0.88/−0.92 | **not stable**, and this is exactly the feature most collinear with Shots and NPG |
| MID `Assists per 90` at RS1 | no stable direction | RF +0.38, XGB +0.01, MLP −0.45; becomes consistent by RS1_5 |

**So the ordering is defensible.** Where a signal is stable, its direction is football-sensible. Where it is unstable, the instability is confined to the most collinear metrics, which is the expected behaviour of SHAP under redundancy rather than a fault.

### The target is career trajectory, not current quality

The audit supports four specific explanations for why the ordering differs from a football performance ranking, and each is evidenced rather than asserted:

1. **Developmental stage dominates.** Age is the 2nd strongest feature of all 65 and its direction is unanimous — the model is substantially answering *how young was he when first seen performing at this level*, which is a trajectory question, not a quality question.
2. **Exposure matters more than output.** `tier1_minutes_share_horizon` is in the top 7 of every position, and it correlates only +0.03 to +0.05 with MID `Progressive passes per 90`, so it is **not** a proxy for passing volume — it is independent information about the level the player was trusted at.
3. **Coarse-position heterogeneity is real and quantified** (above).
4. **Redundancy among performance metrics splits credit** (above).

What the audit does **not** support is a collinearity-based suppression story for market value: `mv_log_last_horizon` correlates only **+0.08 to +0.41** with the MID/FWD performance metrics. It is not a linear substitute for them, so it is not mechanically absorbing their signal, and no causal suppression is claimed. See §7.3.


## 7.2 Diagnosis of the FWD `inj_days_out_horizon` result

The single misleading headline this analysis found, traced to its mechanism from frozen artefacts only. **No model was fitted, no SHAP recomputed, no prediction regenerated.** Class-conditional statistics use **TRAIN rows only**.

### What the frozen artefacts show

It survives selection in **FWD RS1 and nowhere else in FWD**, and there in all three algorithms: RF rank 3 of 29 (percentile 0.9286), XGB 4 of 29 (0.8929), MLP 10 of 29 (0.6786) - mean 0.8333.

**Why it disappears from the other three horizons** (E09 `feature_selection_stability.csv`, the frozen per-fold record):

| FWD dataset | folds eligible | survived ANOVA | survived correlation | retained | retention | mean ANOVA F |
|---|---:|---:|---:|---:|---:|---:|
| `FWD_RS1` | 10 | 10 | 10 | 10 | **1.00** | **2.754** |
| `FWD_RS1_2` | 10 | 0 | 0 | 0 | **0.00** | 0.104 |
| `FWD_RS1_3` | 10 | 1 | 1 | 1 | **0.10** | 0.152 |
| `FWD_RS1_5` | 10 | 0 | 0 | 0 | **0.00** | 0.106 |

**The removal mechanism is the ANOVA F screen, not correlation pruning.** In every row `survived ANOVA` = `survived correlation` = `retained`, so nothing was ever lost at the `|r| > 0.90` step; the feature simply falls below the `F > 0.4` threshold once the window lengthens.

### Why F collapses - the data-level reason

The variable is a **cumulative day count over the observation window**, so its distribution changes shape as the window grows (FWD, TRAIN rows):

| FWD horizon | n | missing | zeros | mean | median | Regular mean | Elite mean | Superstar mean | ANOVA F |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RS1 | 392 | 0 | **54.3%** | 20.2 | 0.0 | **17.7** | **28.1** | **25.3** | **2.97** |
| RS1_2 | 398 | 0 | 28.9% | 51.5 | 26.0 | 51.1 | 53.1 | 50.4 | 0.04 |
| RS1_3 | 404 | 0 | 20.5% | 80.6 | 58.0 | 79.7 | 83.8 | 77.5 | 0.09 |
| RS1_5 | 398 | 0 | **8.5%** | 149.8 | 119.5 | 149.4 | 151.1 | 148.1 | 0.01 |

**There is no missingness and no imputation** - zero blank values at every horizon - so this is **not** a missingness artefact. At RS1 the variable behaves almost like an indicator: 54.3% of forwards have no recorded days out, and the class signal lives in that zero rate (Regular 60% zero, Elite 37%, Superstar 38%). By RS1-5 almost everyone has accumulated days out (8.5% zero) and the three class means are within 2 days of each other, so the between-class variance vanishes and F falls to 0.01. **The feature is informative about forwards only in the first observed season.**

### Direction of effect, from the frozen E14 SHAP arrays

Consistent across all three algorithms, and **counter-intuitive**: higher recorded injury days at RS1 push the prediction **away from Regular and toward Elite**.

| FWD RS1 | corr(value, SHAP toward Regular) | corr(value, SHAP toward Elite) | corr(value, SHAP toward Superstar) |
|---|---:|---:|---:|
| RF | **-0.708** | **+0.733** | +0.121 |
| XGB | **-0.687** | **+0.689** | -0.449 |
| MLP | **-0.821** | **+0.885** | -0.712 |

The Regular/Elite channel is unanimous; the Superstar channel changes sign between algorithms and carries no reliable signal (only 3 true Superstar forwards are in the explained set).

### Is it a proxy?

Partly, and the correlations say which way. At RS1 `inj_days_out_horizon` correlates **positively** with attacking output and market standing - `Shots per 90` +0.220, `xG per 90` +0.215, `mv_log_last_horizon` +0.189, `Non-penalty goals per 90` +0.185 - and only weakly negatively with `minutes_share_horizon` (-0.160). As the window lengthens the availability channel takes over and the prominence channel fades: by RS1-5 the strongest association is `minutes_share_horizon` **-0.372**, with `tier1_minutes_share_horizon` +0.236.

So two mechanisms are mixed in at RS1. One is real availability (missing time costs minutes). The other is a **documentation/prominence channel**: an injury is recorded when a player is followed closely enough to be reported on, and the young forwards who are followed closely are the ones with higher market value and more attacking output. That second channel is a plausible explanation for the counter-intuitive direction, and it cannot be separated from the first with the frozen artefacts alone.

### Verdict on this result

| Candidate reading | Supported? |
|---|---|
| A plausible, general early-career availability signal for forwards | **No.** It is informative in RS1 only, and the sign is the opposite of an availability story. |
| A limited-horizon finding | **Yes - this is the primary reading.** `LIMITED 1/4`, RS1 only, with the ANOVA F collapse fully explaining its absence elsewhere. |
| A proxy / correlation effect | **Partly yes.** At RS1 it correlates positively with output and market value, and it pushes toward Elite rather than toward Regular. |
| A missingness or data-coverage artefact | **Not missingness** - zero blanks, no imputation. **Possibly a reporting-coverage effect**, which is a property of the source data rather than of our pipeline. |
| Suspicious enough to invalidate an upstream stage | **No.** Selection, SHAP and the models all behaved exactly as specified; the problem was in how E15 *reported* a conditional-on-selection average, and that is what part 5 fixes. **Case 1 of the rerun map in `E15_REPORT.md` §3c: re-aggregating E15 was sufficient, and that is all that was done.** |

The same variable is `PERSISTENT 4/4` in GK (0.3786, #20 of 29), DEF (0.5001, #15 of 40) and `LIMITED 2/4` in MID (0.3838, #31 of 41). Only the FWD RS1 cell is unusual, which is itself evidence against a systematic construction fault in the feature.


## 7.3 How this interacts with H2B, and what it does not prove

H2B remains a **separate declared extension**: *market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory*, verdict `consistent evidence supporting H2B`. It is not part of H2, and nothing in §7.0 rests on it.

**Why market value dominates the all-feature ranking.** `mv_log_last_horizon` is rank 1 of all eligible features in all four positions, Top-3 in 47 of its 48 cells, retained in all 16 final sets, and above 0.96 in every horizon and every algorithm. Its signed direction is unanimous across algorithms: higher logged market value pushes away from Regular and toward Elite and Superstar.

**The governing limitation, restated because it bounds the reading.** The target definition itself contains market-value criteria — `MV_ELITE` is an Elite qualification route and worldwide market value is a Superstar route. This is **not temporal leakage**: predictors are observed only inside the input window, the outcome is defined over RS6-10, and every E08/E10 leakage assertion passed. But it is **partial construct overlap**, so H2B must not be read as independent evidence about football-development ability. Full treatment in `05_raw_H2B_market_valuation/`.

**Does market value explain the professional-feature ordering?** On this evidence, **not mechanically.** `mv_log_last_horizon` correlates only **+0.08 to +0.41** with the MID and FWD performance metrics - +0.08 to +0.16 with MID `Progressive passes per 90`, +0.21 to +0.24 with MID `Shots per 90`, +0.27 to +0.41 with FWD `xG per 90`. Those are far below the collinearity that would let one variable absorb another, so the low ranks of the midfield passing metrics are **not** explained by market value standing in for them.

What can be said is weaker and defensible: market value is scouts and clubs **pricing the same future the model is asked to predict**, so it carries forward-looking information that no single performance metric contains, and part of that information is definitionally entangled with the label. That makes it a strong predictor and a poor explanation. **No causal mediation or suppression is claimed, and none is testable from the frozen artefacts.**


## Scope limits

- **No ablation was performed**, and no ablation was substituted for the SHAP evidence.
- **No SHAP result fed back** into feature selection, model selection or any reporting choice.
- **No raw column rank was averaged across positions**; every cross-cell statement uses rank percentiles, and every cross-position statement goes through the family map.
- **No feature was ranked in a cell where it was ineligible**, and non-eligibility was never treated as low importance.
- Logistic Regression does not appear in the primary comparison.

