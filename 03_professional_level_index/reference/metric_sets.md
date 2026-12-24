# Position-specific raw performance metric sets — APPROVED

**Status: approved and final.** 2026-12-18 · companion to `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` §4.2

These sets define the **shared professional information base** used by both research components. They are
not the classical ability blocks, not weights, not normalised indicators and not the LLM scoring
representation — each approach remains methodologically independent in how it uses this base.

## Summary

| positional group | metrics | of which also serve as a denominator | further columns to read |
|---|---|---|---|
| GK | **21** | 6 | 2 (`Clean sheets`, `Matches played`) |
| DEF | **71** | 20 | 0 |
| MID | **71** | 20 | 0 |
| FWD | **68** | 21 | 0 |
| **total** | **231 assignments · 81 distinct** | | |

**Verified against the Combined Data header:** all 1,290 in-scope files share an identical 142-column
header. **80 of the 81 distinct metrics match a source column name exactly.** The single exception is
`clean_sheet_rate`, which is derived (§3).

**Amendment of 2026-12-18.** The six assignments previously carried for aggregation only —
`Short / medium passes per 90` and `Vertical passes per 90` (GK), `Duels per 90` (DEF, MID, FWD) and
`Penalties taken` (FWD) — are now **regular approved input metrics**. They keep their role in
denominator reconstruction (§4); they are additionally available as ordinary inputs to both
methodologies. This raises the sets from 19/70/70/66 to **21/71/71/68**, from 225 to **231**
positional assignments, and from 79 to **81** distinct metrics.

## How to read the two availability columns

Three different things are called "availability", and they are **not** interchangeable. §6.1 defines them
in full; the per-metric tables below report the second and third:

| | what it measures | value here |
|---|---|---|
| **source-column availability** | the column exists in the export | **100% for all 231 assignments** — one identical 142-column header across all 1,290 files |
| **non-null availability** | the player-season has a measured value | the first number in each cell |
| **defined-value availability** | a percentage's denominator is non-zero, so the ratio exists | the second number; **"—" means it equals the first**, which is the case for every count and rate |

A percentage whose denominator is zero is **undefined, not missing**: the player attempted none of the
action. It must stay `NaN` and must never be read as 0.

---

## GK — 21 metrics

| # | column | family | denominator | GK non-null / defined |
|---|---|---|---|---|
| | **Shot stopping** | | | |
| 1 | `Save rate, %` | PCT | `Shots against per 90` | 100.00% / 99.84% |
| 2 | `Prevented goals per 90` | PER90 | — | 99.85% / — |
| 3 | `Conceded goals per 90` | PER90 | — | 99.85% / — |
| 4 | `xG against per 90` | PER90 | — | 99.85% / — |
| 5 | `clean_sheet_rate` | DERIVED | — | 100.00% / — |
| 6 | `Shots against per 90` | PER90 | — | 99.85% / — |
| | **Command of the area** | | | |
| 7 | `Exits per 90` | PER90 | — | 99.85% / — |
| 8 | `Back passes received as GK per 90` | PER90 | — | 99.85% / — |
| 9 | `Aerial duels per 90` | PER90 | — | 99.85% / — |
| 10 | `Aerial duels won, %` | PCT | `Aerial duels per 90` | 99.85% / 97.79% |
| | **Distribution** | | | |
| 11 | `Passes per 90` | PER90 | — | 99.85% / — |
| 12 | `Accurate passes, %` | PCT | `Passes per 90` | 99.85% / — |
| 13 | `Short / medium passes per 90` | PER90 | — | 99.85% / — |
| 14 | `Accurate short / medium passes, %` | PCT | `Short / medium passes per 90` | 99.85% / 99.84% |
| 15 | `Long passes per 90` | PER90 | — | 99.85% / — |
| 16 | `Accurate long passes, %` | PCT | `Long passes per 90` | 99.85% / 99.84% |
| 17 | `Forward passes per 90` | PER90 | — | 99.85% / — |
| 18 | `Vertical passes per 90` | PER90 | — | 99.85% / — |
| 19 | `Accurate vertical passes, %` | PCT | `Vertical passes per 90` | 99.85% / 99.82% |
| 20 | `Average long pass length, m` | AVG | — | 100.00% / — |
| | **Defensive involvement** | | | |
| 21 | `Successful defensive actions per 90` | PER90 | — | 99.85% / — |

## Common outfield base — 66 metrics

Included in full in **DEF**, **MID** and **FWD**.

| # | column | family | denominator | DEF non-null / defined | MID non-null / defined | FWD non-null / defined |
|---|---|---|---|---|---|---|
| | **Finishing and shooting** | | | | | |
| 1 | `Goals per 90` | PER90 | — | 100.00% / — | 100.00% / — | 100.00% / — |
| 2 | `Non-penalty goals per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 3 | `Head goals per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 4 | `xG per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 5 | `Shots per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 6 | `Shots on target, %` | PCT | `Shots per 90` | 99.88% / 95.86% | 99.89% / 99.20% | 99.89% / 99.75% |
| 7 | `Goal conversion, %` | PCT | `Shots per 90` | 100.00% / 95.86% | 100.00% / 99.20% | 100.00% / 99.75% |
| 8 | `Touches in box per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| | **Chance creation** | | | | | |
| 9 | `xA per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 10 | `Assists per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 11 | `Key passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 12 | `Shot assists per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 13 | `Second assists per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 14 | `Third assists per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 15 | `Smart passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 16 | `Accurate smart passes, %` | PCT | `Smart passes per 90` | 99.88% / 70.82% | 99.89% / 91.52% | 99.89% / 89.66% |
| 17 | `Through passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 18 | `Accurate through passes, %` | PCT | `Through passes per 90` | 99.88% / 95.34% | 99.89% / 97.50% | 99.89% / 92.38% |
| 19 | `Deep completions per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 20 | `Passes to penalty area per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 21 | `Accurate passes to penalty area, %` | PCT | `Passes to penalty area per 90` | 99.88% / 98.87% | 99.89% / 99.69% | 99.89% / 99.67% |
| | **Crossing** | | | | | |
| 22 | `Crosses per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 23 | `Accurate crosses, %` | PCT | `Crosses per 90` | 99.88% / 89.52% | 99.89% / 97.81% | 99.89% / 99.02% |
| 24 | `Crosses from left flank per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 25 | `Accurate crosses from left flank, %` | PCT | `Crosses from left flank per 90` | 99.88% / 63.45% | 99.89% / 88.68% | 99.89% / 93.04% |
| 26 | `Crosses from right flank per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 27 | `Accurate crosses from right flank, %` | PCT | `Crosses from right flank per 90` | 99.88% / 68.80% | 99.89% / 93.92% | 99.89% / 95.50% |
| 28 | `Crosses to goalie box per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 29 | `Deep completed crosses per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| | **Passing** | | | | | |
| 30 | `Passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 31 | `Accurate passes, %` | PCT | `Passes per 90` | 99.88% / — | 99.89% / — | 99.89% / — |
| 32 | `Short / medium passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 33 | `Accurate short / medium passes, %` | PCT | `Short / medium passes per 90` | 99.88% / — | 99.89% / — | 99.89% / — |
| 34 | `Long passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 35 | `Accurate long passes, %` | PCT | `Long passes per 90` | 99.88% / 99.87% | 99.89% / 99.82% | 99.89% / 98.89% |
| 36 | `Forward passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 37 | `Accurate forward passes, %` | PCT | `Forward passes per 90` | 99.88% / — | 99.89% / 99.89% | 99.89% / 99.88% |
| 38 | `Back passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 39 | `Accurate back passes, %` | PCT | `Back passes per 90` | 99.88% / 99.82% | 99.89% / 99.88% | 99.89% / 99.88% |
| 40 | `Vertical passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 41 | `Accurate vertical passes, %` | PCT | `Vertical passes per 90` | 99.88% / — | 99.89% / 99.89% | 99.89% / 99.89% |
| 42 | `Average pass length, m` | AVG | — | 100.00% / — | 100.00% / — | 100.00% / — |
| 43 | `Average long pass length, m` | AVG | — | 100.00% / — | 100.00% / — | 100.00% / — |
| 44 | `Received passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 45 | `Received long passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| | **Progression** | | | | | |
| 46 | `Progressive passes per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 47 | `Accurate progressive passes, %` | PCT | `Progressive passes per 90` | 99.88% / 99.88% | 99.89% / 99.88% | 99.89% / 99.82% |
| 48 | `Passes to final third per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 49 | `Accurate passes to final third, %` | PCT | `Passes to final third per 90` | 99.88% / 99.86% | 99.89% / 99.87% | 99.89% / 99.80% |
| 50 | `Progressive runs per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 51 | `Accelerations per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| | **Dribbling** | | | | | |
| 52 | `Dribbles per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 53 | `Successful dribbles, %` | PCT | `Dribbles per 90` | 99.88% / 97.15% | 99.89% / 99.63% | 99.89% / 99.83% |
| | **Defensive actions** | | | | | |
| 54 | `PAdj Interceptions` | PADJ | — | 100.00% / — | 100.00% / — | 100.00% / — |
| 55 | `PAdj Sliding tackles` | PADJ | — | 100.00% / — | 100.00% / — | 100.00% / — |
| | **Duels** | | | | | |
| 56 | `Duels per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 57 | `Duels won, %` | PCT | `Duels per 90` | 99.88% / — | 99.89% / — | 99.89% / — |
| 58 | `Defensive duels per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 59 | `Defensive duels won, %` | PCT | `Defensive duels per 90` | 99.88% / 99.88% | 99.89% / 99.89% | 99.89% / 99.88% |
| 60 | `Offensive duels per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 61 | `Offensive duels won, %` | PCT | `Offensive duels per 90` | 99.88% / 99.75% | 99.89% / 99.88% | 99.89% / — |
| | **Aerial play** | | | | | |
| 62 | `Aerial duels per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 63 | `Aerial duels won, %` | PCT | `Aerial duels per 90` | 99.88% / 99.86% | 99.89% / 99.85% | 99.89% / 99.87% |
| | **Discipline and fouls** | | | | | |
| 64 | `Fouls per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| 65 | `Fouls suffered per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |
| | **Attacking composite** | | | | | |
| 66 | `Successful attacking actions per 90` | PER90 | — | 99.88% / — | 99.89% / — | 99.89% / — |

## DEF and MID — 71 metrics each

The complete 66-metric outfield base, plus:

| # | column | family | denominator | DEF non-null / defined | MID non-null / defined |
|---|---|---|---|---|---|
| 67 | `Interceptions per 90` | PER90 | — | 99.88% / — | 99.89% / — |
| 68 | `Sliding tackles per 90` | PER90 | — | 99.88% / — | 99.89% / — |
| 69 | `Shots blocked per 90` | PER90 | — | 99.88% / — | 99.89% / — |
| 70 | `Successful defensive actions per 90` | PER90 | — | 99.88% / — | 99.89% / — |
| 71 | `Yellow cards per 90` | PER90 | — | 100.00% / — | 100.00% / — |

## FWD — 68 metrics

The complete 66-metric outfield base, plus:

| # | column | family | denominator | FWD non-null / defined |
|---|---|---|---|---|
| 67 | `Penalty conversion, %` | PCT | `Penalties taken` | 100.00% / 27.86% |
| 68 | `Penalties taken` | ACC | — | 100.00% / — |

---

## 3. The one derived metric — `clean_sheet_rate`

`clean_sheet_rate` is the only approved metric that is **not** a Combined Data column:

```
clean_sheet_rate = Clean sheets / Matches played
```

Both inputs are `ACC` accumulators, so the ratio aggregates correctly across a multi-club season by summing
each input first and dividing once — **never** by averaging per-spell rates:

```python
clean_sheet_rate = sum(Clean sheets) / sum(Matches played)      # per (pid, season)
```

`Matches played = 0` is treated as null, not as a zero rate.

---

## 4. Denominators, and the two further columns to read

Each percentage metric is reconstructed from its volume partner rather than averaged
(`DATA_CONSTRUCTION.md` §6.2–6.3):

```
den = partner x minutes / 90        num = pct/100 x den        result = 100 x sum(num) / sum(den)
```

**After the 2026-12-18 amendment every denominator is itself an approved metric of the same set**, so no
column has to be carried outside the set for percentage aggregation:

| group | percentages | distinct denominators | all inside the set |
|---|---|---|---|
| GK | 6 | 6 | yes |
| DEF | 21 | 20 | yes |
| MID | 21 | 20 | yes |
| FWD | 22 | 21 | yes |

`Penalty conversion, %` is the one percentage whose denominator is a **season accumulator**
(`Penalties taken`) rather than a per-90 rate, so its reconstruction is `den = sum(Penalties taken)` with
no minutes term.

**Two columns must still be read that are not metrics:** `Clean sheets` and `Matches played`, the inputs to
`clean_sheet_rate`. `Matches played` and `Minutes played` are in any case required as aggregation
denominators for every group.

---

## 5. Duplicate export column — `Aerial duels per 90.1`

The Combined Data header contains **`Aerial duels per 90` twice**; pandas renames the second occurrence to
`Aerial duels per 90.1`.

**Measured across all 632,231 in-scope source rows: the two columns are identical on 100.0000% of the
583,165 rows where both are populated**, with a maximum absolute difference of 0.000000 and an identical
null pattern.

`Aerial duels per 90.1` is therefore a pure export artifact. It is **dropped**, not treated as an
independent metric.

---

## 6. Measured data-quality limitations

Recorded as required, **without removing any approved metric**. None of these findings is a reason to
change the sets; they are documented so that results can be read with them in mind.

### 6.1 Three kinds of availability — and which one the §4.2 gate is about

The §4.2 requirement that every metric be "available on ≥95% of player-seasons in every eligible league"
is a requirement on **non-null availability**. Keeping the three concepts apart matters, because they give
very different numbers for the same metric:

| concept | question it answers | measured result |
|---|---|---|
| **source-column availability** | does the column exist in the export? | **100.00% for all 231 assignments.** All 1,290 in-scope files share one identical 142-column header, so no metric is missing for any league or season because of the export format |
| **non-null availability** | does this player-season carry a measured value? | **≥99.85% overall for all 231 assignments**; ≥96.33% in every one of the 131 leagues; ≥95.74% in every season x tier cell. **No assignment falls below 95% anywhere** |
| **defined-value availability** | for a percentage, is the denominator non-zero, so that the ratio exists at all? | **11 of the 70 percentage assignments are below 95% overall**, and 23 fall below 95% in at least one season x tier cell. The worst is `Penalty conversion, %` for FWD at **27.9%** |

**The handover's "≥95% in every league" claim is true and remains the §4.2 gate — it is a claim about
non-null availability.** It was never a claim that every percentage is *defined* for 95% of player-seasons,
and §6.1.2 below reports the defined-value figures that the earlier revision did not state.

#### 6.1.1 Non-null availability

Measured at the player-season level on the approved scoreable population (427,558 rows), within positional
group, per league.

| group | n | lowest non-null availability (any metric) | assignments below 99% overall | assignments below 95% in any league |
|---|---|---|---|---|
| GK | 33,782 | 99.85% (`Prevented goals per 90`) | 0 | **0** |
| DEF | 160,806 | 99.88% (`Non-penalty goals per 90`) | 0 | **0** |
| MID | 125,738 | 99.89% (`Non-penalty goals per 90`) | 0 | **0** |
| FWD | 107,232 | 99.89% (`Non-penalty goals per 90`) | 0 | **0** |

**All 231 (group, metric) pairs satisfy the ≥95% requirement of §4.2 in every one of the 131 leagues.** The
league screen that defined the 131-competition scope and the approved metric sets are mutually consistent:
no metric re-opens the league scope.

#### 6.1.2 Defined-value availability — undefined percentages

A percentage is **undefined**, not missing, when its denominator is zero: the player attempted none of the
action. A centre-back who never crossed from the left flank has no left-flank cross accuracy; a forward who
took no penalty has no penalty conversion rate. The value must stay `NaN`, must never be imputed as 0, and
the **volume partner carries the information that the ratio cannot** — which is one reason the amendment of
2026-12-18 promoted the denominators to full metrics.

Every percentage assignment whose defined-value coverage falls below 95% in at least one season x tier cell:

| group | percentage | denominator | defined overall | min over the 131 leagues | min over season x tier |
|---|---|---|---|---|---|
| DEF | `Accurate crosses from left flank, %` | `Crosses from left flank per 90` | **63.5%** | 44.3% | 55.6% |
| DEF | `Accurate crosses from right flank, %` | `Crosses from right flank per 90` | **68.8%** | 46.6% | 59.1% |
| DEF | `Accurate smart passes, %` | `Smart passes per 90` | **70.8%** | 40.0% | 32.1% |
| DEF | `Accurate crosses, %` | `Crosses per 90` | **89.5%** | 72.6% | 81.8% |
| DEF | `Accurate through passes, %` | `Through passes per 90` | **95.3%** | 78.8% | 85.8% |
| DEF | `Shots on target, %` | `Shots per 90` | **95.9%** | 80.8% | 87.5% |
| DEF | `Goal conversion, %` | `Shots per 90` | **95.9%** | 80.8% | 87.5% |
| DEF | `Successful dribbles, %` | `Dribbles per 90` | **97.2%** | 88.4% | 90.5% |
| DEF | `Accurate passes to penalty area, %` | `Passes to penalty area per 90` | **98.9%** | 91.8% | 91.9% |
| DEF | `Offensive duels won, %` | `Offensive duels per 90` | **99.7%** | 95.9% | 94.6% |
| FWD | `Penalty conversion, %` | `Penalties taken` | **27.9%** | 12.7% | 17.3% |
| FWD | `Accurate smart passes, %` | `Smart passes per 90` | **89.7%** | 70.7% | 58.2% |
| FWD | `Accurate through passes, %` | `Through passes per 90` | **92.4%** | 76.6% | 77.8% |
| FWD | `Accurate crosses from left flank, %` | `Crosses from left flank per 90` | **93.0%** | 78.0% | 86.2% |
| FWD | `Accurate crosses from right flank, %` | `Crosses from right flank per 90` | **95.5%** | 80.9% | 89.8% |
| GK | `Aerial duels won, %` | `Aerial duels per 90` | **97.8%** | 81.7% | 91.0% |
| MID | `Accurate crosses from left flank, %` | `Crosses from left flank per 90` | **88.7%** | 68.5% | 76.5% |
| MID | `Accurate smart passes, %` | `Smart passes per 90` | **91.5%** | 73.4% | 66.2% |
| MID | `Accurate crosses from right flank, %` | `Crosses from right flank per 90` | **93.9%** | 78.5% | 84.6% |
| MID | `Accurate through passes, %` | `Through passes per 90` | **97.5%** | 85.8% | 87.6% |
| MID | `Accurate crosses, %` | `Crosses per 90` | **97.8%** | 88.4% | 91.0% |
| MID | `Shots on target, %` | `Shots per 90` | **99.2%** | 92.5% | 94.3% |
| MID | `Goal conversion, %` | `Shots per 90` | **99.2%** | 92.5% | 94.3% |

**`Penalty conversion, %` is the sharpest case and is stated plainly: it is defined for 27.9% of
forward-seasons**, because roughly three quarters of forwards took no penalty. The missingness is itself
informative — "took penalties at all" and "converted them" are two different facts, and the set now carries
both, the indicator through `Penalties taken` and the rate through `Penalty conversion, %`.

**No metric is removed on these grounds.** Undefined-percentage structure is a property of the game, not a
data defect, and both methodologies are expected to handle it explicitly.

### 6.2 Historical comparability

Non-null availability measured per season, 2015–2025, within group.

- **Minimum single-season non-null availability anywhere: 99.27%** (`GK`, 2015).
- **No assignment falls below 99% in any season**, and none below 95%.
- The 2015 goalkeeper dip is **uniform across all 21 GK columns at exactly 99.27%**, so it is a small number
  of goalkeeper-seasons carrying no metrics at all, not a metric-specific gap that would bias one construct
  against another.

Non-null availability is therefore **not** a source of temporal incomparability. Defined-value coverage is
less stable across seasons — 16 percentage assignments drop below 95% defined in at least one season — and
§6.1.2 is the reference for which.

The real temporal structure in this population is the expansion of lower-tier *coverage* between 2015 and
2021 (methodology §2.6.4), which is a population property, not a metric property.

### 6.3 Redundancy

Pearson correlations computed within each positional group on the 392,006 single-spell player-seasons
(91.7% of the scoreable population), which avoids confounding the correlation with aggregation effects.

| group | pairs with \|r\| ≥ 0.90 | highest |
|---|---|---|
| GK | **1** | 0.946 `Short / medium passes per 90` ~ `Vertical passes per 90` |
| DEF | 12 | 0.982 `PAdj Sliding tackles` ~ `Sliding tackles per 90` |
| MID | 12 | 0.983 `Passes per 90` ~ `Short / medium passes per 90` |
| FWD | 6 | 0.974 `Passes per 90` ~ `Short / medium passes per 90` |

**No pair reaches 0.99 in any group**, so no two approved metrics are substitutes. The recurring structures
are the expected ones and are retained deliberately:

- a possession-adjusted metric beside its raw counterpart (`PAdj Sliding tackles` ~ `Sliding tackles per 90`
  at 0.982; `PAdj Interceptions` ~ `Interceptions per 90` at 0.945 in MID) — volume and possession-adjusted
  volume are different constructs;
- `Passes per 90` with its largest sub-component `Short / medium passes per 90` and with
  `Received passes per 90` — involvement measured three ways;
- `Goals per 90` ~ `Non-penalty goals per 90` (0.925–0.929) — differing only in penalty volume, which is
  exactly what the pair is there to expose.

The single GK pair is new, introduced by the 2026-12-18 amendment: a goalkeeper's short/medium passing and
vertical passing move together at 0.946. It is below the 0.99 substitute threshold and is retained.

The full list of 31 pairs is in `reference/metric_redundancy.csv`.

### 6.4 `Smart passes per 90`

Retained as an ordinary raw input with **no mandatory normalisation**. Its one known limitation is carried
in metadata rather than hidden: in the project's wider feature documentation it is classified inconsistently
with its neighbours. For this research it is read, aggregated and used exactly like any other `PER90`
column, and it is paired with `Accurate smart passes, %` whose denominator it supplies — a percentage that
is itself defined for only 70.8% of DEF seasons (§6.1.2).

---

## 7. Constraints these sets satisfy

| constraint | status |
|---|---|
| One common base per positional group, shared by both components | satisfied — a single set per group |
| Exact Combined Data column names | **80 of 81 exact**; `clean_sheet_rate` derived and defined in §3 |
| ≥95% **non-null** availability in every one of the 131 leagues | **satisfied for all 231 (group, metric) pairs** |
| Undefined percentages documented, not silently treated as missing | satisfied — §6.1.2 |
| No economically derived column (`mv_*`, `tm_prior_*`, `inj_*`, `Contract expires`) | satisfied — none appears |
| No operational Professional Level output or derivative | satisfied — none appears |
| Every metric assigned to its aggregation family | satisfied — see the family column in each table |
| Duplicate export columns not counted as independent metrics | satisfied — §5 |
| Accumulator and denominator columns retained where aggregation requires them | satisfied — §4; after the amendment every denominator is itself an approved metric |
| No metric removed for missingness, comparability or redundancy | satisfied — §6 documents, it does not prune |

## 8. Positional groups

GK · DEF · MID · FWD, with attacking midfielders (`AMF`, `LAMF`, `RAMF`) mapped to **MID**. The full mapping
is in `DATA_CONSTRUCTION.md` §7 and is an existing research definition carried over from the preliminary
study, not a new decision.
