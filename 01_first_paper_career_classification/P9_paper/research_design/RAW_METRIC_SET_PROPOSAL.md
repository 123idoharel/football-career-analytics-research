# Shared raw professional performance metric sets — proposal for approval

| | |
|---|---|
| Status | **PROPOSAL. Nothing is finalized.** No methodology document has been modified, no dataset rebuilt, no model trained, no paid API called |
| What this is | A recommended expansion of the preliminary study's per-position raw metric sets, for joint review |
| Starting point | The preliminary study's verified sets — **GK 12 · DEF 21 · MID 23 · FWD 21**, professional pool revision 3 (`PROFESSIONAL_POOL_CONCEPTUAL_EXPANSION.md`, `PRE_MODEL_RESEARCH_DESIGN.md` v7 Table B) |
| Recommendation | **GK 17 · DEF 30 · MID 33 · FWD 28 = 108 position-slots, 50 distinct metric names.** 0 removals, 31 additions, 38 borderline alternatives left for your decision |
| Measured on | **427,989 eligible player-seasons** (≥450 minutes) · **112,610 players** · **131 competitions** · seasons 2015–2025, consolidated to the player × season grain with the frozen Part-A/A6 rules |
| Intended use | The one shared raw information base for the Professional Level Index (classical and LLM-based) **and** for feature engineering across career classification, market value and destination performance |
| Not decided here | How each methodology transforms, normalizes, combines or selects from this base. These are raw inputs, not engineered features and not ability blocks |

---

## 1. What changed since the preliminary study, and why that reopens the question

The preliminary pools were chosen correctly **for the problem they were chosen for**. Three things
have changed, and each of them loosens a constraint that was binding then.

| | Preliminary study | This research | Consequence |
|---|---|---|---|
| Metric universe inspected | **8 competitions × 11 seasons** | **131 competitions × 11 seasons** | Availability and comparability must be re-measured; a metric that was clean in the top eight leagues is not automatically clean across the ladder |
| Position cohort size | GK **135** · DEF 795 · MID 681 · FWD 490 | GK **33,768** · DEF 160,981 · MID 125,846 · FWD 107,394 player-seasons | The explicit reason four GK candidates were declined — *"at n = 135 the GK file is the one place where pool breadth carries a genuine statistical cost"* — **no longer applies**. The GK cohort is 250× larger |
| Consumers | One classification target | Three prediction objectives + the Professional Level Index + **36 destination performance targets** | The input set must also carry the history of what the destination models predict |

**The binding constraint is no longer availability.** Measured on the 131-competition panel, the
number of metrics present on ≥95% of rows in **every tier** of the eight-tier ladder is **GK 69 ·
DEF 71 · MID 75 · FWD 74**, of a universe of **85**. Breadth is a judgement about professional
relevance and noise, not about data.

### 1.1 The metric universe, stated exactly

The Wyscout export carries **142 columns**. Of these:

| Block | n | Role here |
|---|---:|---|
| Identity, demographic, contract, market value, injury, transfer history, external ids | 40 | Not performance metrics. Contextual, demographic and economic variables |
| Season accumulators (`Matches played`, `Minutes played`, `Goals`, `Shots`, `Clean sheets`, …) | 17 | Exposure and percentage denominators, not rate metrics |
| Rate-type performance columns | 85 | Of which one is a duplicate — see below |
| **Distinct rate-type professional metrics** | **85** | **The candidate universe screened here** |

The candidate universe is **58 per-90 / possession-adjusted + 24 percentages + 2 volume-weighted
averages + `clean_sheet_rate`** (derived, not an export column) = **85**.

> **VERIFIED — one column in the export is a duplicate.** `Aerial duels per 90.1` (the goalkeeper
> block's repeat of `Aerial duels per 90`) is **byte-identical to `Aerial duels per 90` on all
> 583,165 rows where both are present, maximum absolute difference 0.0**. The earlier count of
> "86 professional metrics" counted it twice. The true universe is **85**.

> **VERIFIED — all 24 percentages have their volume partner present in the corpus**, so every
> percentage in every recommended set can be aggregated by denominator reconstruction rather than
> approximated by a mean.

---

## 2. How each recommendation was decided

A metric enters the **recommended** set only if all five hold:

| | Rule | Threshold, measured |
|---|---|---|
| **R1** | Names a facet of that position's job that the retained set does not already represent, or represents only as volume without quality (or the reverse) | football judgement, stated per metric |
| **R2** | Available across the whole corpus | ≥95% non-null in **every season** and **every tier**, with two stated exceptions |
| **R3** | Not an arithmetic identity, a provider composite of components already held, or a near-duplicate | multiple **R² < 0.90** against the position's retained set **and** max \|r\| < 0.90 |
| **R4** | Enough events for one season of it to be a measurement, not noise | exact-zero mass at the season grain, reported per metric |
| **R5** | Does not duplicate another recommended addition | pairwise \|r\| < 0.90 **inside** the final set |

`R²` is the statistic that does the work: a candidate can correlate weakly with every retained
metric individually and still be a linear combination of them jointly.

> **VERIFIED — R5 holds for all four recommended sets: zero internal pairs at \|r\| ≥ 0.90.**
> Highest internal pair per set: GK 0.876 (`xG against per 90` ↔ `Shots against per 90`),
> DEF 0.883 (`PAdj Interceptions` ↔ `Interceptions per 90`), MID 0.785
> (`Progressive passes per 90` ↔ `Long passes per 90`), FWD 0.830
> (`Passes to penalty area per 90` ↔ `Crosses per 90`).

**Correlation below 0.90 is never a reason for exclusion.** Metrics at r = 0.69, 0.75, 0.83 and
0.88 are recommended throughout, exactly as you asked: professionally distinct abilities are kept
even when they move together.

---

## 3. GK — 12 retained + 5 added = **17**

> **VERIFIED: 17 of 17 at ≥95% non-null in every season and every tier.** Worst coverage in the
> set: `Aerial duels won, %` at 0.966 by season and 0.975 by tier. Cohort **33,768** player-seasons.

### 3.1 Retained (12) — all of them

```
Save rate, %                       Accurate short / medium passes, %
Prevented goals per 90             Long passes per 90
Conceded goals per 90              Average long pass length, m
xG against per 90                  Accurate long passes, %
clean_sheet_rate                   Exits per 90
Passes per 90                      Aerial duels won, %
```

Shot-stopping is covered on four complementary axes plus the outcome rate. The long game is
covered on all three axes — how often, how far, how accurately — and short build-up on accuracy.

**Nothing is recommended for removal.**

### 3.2 Proposed additions (5)

| Metric | Professional information it contributes | miss % | zero % | R² | strongest partner |
|---|---|---:|---:|---:|---|
| **`Aerial duels per 90`** | **Command-of-area workload.** The retained set holds the aerial *win rate* with no indication of how many contests it was computed over. A keeper contesting two crosses a game at 92% and one contesting eight at 92% are different goalkeepers and currently score identically | 0.01 | 2.06 | **0.482** | 0.692 `Exits per 90` |
| **`Successful defensive actions per 90`** | **Sweeping and proactive defending outside the exit definition** — interceptions and clearances beyond the penalty area. The modern sweeper-keeper's defining behaviour, entirely unrepresented | 0.01 | 0.09 | **0.155** | 0.254 `Long passes per 90` |
| **`Accurate passes, %`** | **Overall distribution accuracy.** The set measures short accuracy and long accuracy separately but never the blend, which is the number a club actually quotes — and it is **one of the six GK destination targets** | 0.01 | 0.00 | 0.913 | 0.522 `Average long pass length, m` |
| **`Forward passes per 90`** | **Forward-distribution volume** — how often the keeper plays forward at all, as opposed to how far or how accurately. **A GK destination target** | 0.01 | 0.00 | 0.886 | 0.853 `Long passes per 90` |
| **`Shots against per 90`** | **Defensive workload faced**, the exposure behind every shot-stopping rate. **A GK destination target**, and it is already required as the denominator of `Save rate, %`, so carrying it as an input costs nothing new | 0.01 | 0.01 | 0.946 | 0.876 `xG against per 90` |

**Stated plainly:** the last three are recommended **despite** high R². `Accurate passes, %`
(0.913) and `Shots against per 90` (0.946) are largely spanned by the retained set. They are
recommended because they are destination targets, and a model predicting a metric should be able
to see that metric's own history. If you prefer the strict redundancy rule, drop these two and the
GK set becomes 15 — the cost is that two of the six GK destination targets then have no lagged
self-history.

### 3.3 Borderline — your decision (4)

| Metric | The trade-off |
|---|---|
| `Defensive duels won, %` | **The most independent goalkeeping metric in the whole universe — R² 0.005, max \|r\| 0.053.** It measures the one-on-one against an onrushing attacker, which nothing else touches. Against that: **20.61% null and 16.49% exact-zero**, and per-season coverage bottoming at 0.780, because many keepers face no such duel in a season. Under the frozen no-imputation policy that is a column with a real hole in it. **Include if you accept a null-carrying column; exclude if the set must be complete** |
| `Accurate vertical passes, %` | R² 0.236, 0.04% null, 0.01% zero — well measured and fairly independent. But a vertical pass from a goalkeeper is mostly a forward pass, and `Forward passes per 90` plus `Accurate passes, %` are already proposed. Adds progression *quality* on a narrower corridor |
| `Interceptions per 90` | R² 0.149, clean. **But it is a near-alias of the proposed `Successful defensive actions per 90` for a goalkeeper** (r = 0.996 on the preliminary substrate) — keepers do not tackle, so their successful defensive actions *are* interceptions. Pick one; we propose the broader, more interpretable one |
| `Yellow cards per 90` | R² 0.020 and clean, but **34.23% exact-zero** and a median of 0.05 — goalkeeper discipline is a near-empty column at one season |

### 3.4 Aggregation requirement

One raw column is needed for correct percentage aggregation and is **not** itself proposed as an
input: `Short / medium passes per 90`, the denominator of `Accurate short / medium passes, %`.

---

## 4. DEF — 21 retained + 9 added = **30**

> **VERIFIED: 28 of 30 at ≥95% in every season and every tier.** The two exceptions are
> `Accurate crosses, %` (0.877 by season, 0.878 by tier — structural, see below) and
> `Successful dribbles, %` (0.945 by season, 0.964 by tier). Cohort **160,981** player-seasons. **Role split: centre-back 80,802 · full/wing-back
> 80,179 — 18 of the 30 metrics separate the two sub-roles by ≥0.50 sd**, led by `Crosses per 90`
> (1.58 sd), `Dribbles per 90` (1.28), `Shots blocked per 90` (1.24) and `xA per 90` (1.16).

### 4.1 Retained (21) — all of them

```
PAdj Interceptions                 Accurate progressive passes, %
PAdj Sliding tackles               Long passes per 90
Defensive duels per 90             Accurate long passes, %
Defensive duels won, %             Progressive runs per 90
Shots blocked per 90               Goals per 90
Aerial duels per 90                xG per 90
Aerial duels won, %                xA per 90
Passes per 90                      Crosses per 90
Accurate passes, %                 Accurate crosses, %
Progressive passes per 90          Touches in box per 90
                                   Yellow cards per 90
```

**Nothing is recommended for removal**, but one retained metric carries a condition:

> `Accurate crosses, %` is **10.40% null and 11.38% exact-zero**, per-season coverage 0.877. This
> is correct behaviour, not a fault: a centre-back who attempted no cross has no accuracy to
> report, and `Σ den = 0` must yield a null rather than a 0. **Keep the null. Do not impute.** The
> two categories carry different information and conflating them would corrupt the metric.

### 4.2 Proposed additions (9)

| Metric | Professional information it contributes | miss % | zero % | R² | strongest partner |
|---|---|---:|---:|---:|---|
| **`Successful dribbles, %`** | **1v1 ball retention.** Carrying out of defence under pressure is a primary modern full-back and ball-playing centre-back differentiator and is entirely unmeasured. Present in the MID and FWD sets, absent here with no football justification | 2.76 | 2.78 | **0.029** | 0.121 `Accurate passes, %` |
| **`Offensive duels won, %`** | **Attacking-duel success.** The set holds no offensive-duel metric of any kind, so the overlapping full-back who wins his duel in the final third is invisible | 0.16 | 0.52 | **0.049** | 0.119 `Accurate passes, %` |
| **`Fouls suffered per 90`** | **Being fouled** — drawing contact while carrying out. A referee-independent measure of progressive carrying under pressure, distinct from committing fouls | 0.03 | 0.88 | **0.195** | 0.289 `Crosses per 90` |
| **`Average long pass length, m`** | **Distribution range.** Separates the raking diagonal from the repeated short-long clearance at identical volume and identical accuracy. Held in the GK set, absent here | 0.03 | 0.00 | 0.363 | 0.538 `Long passes per 90` |
| **`Fouls per 90`** | **Foul propensity**, which is not `Yellow cards per 90`. Cards are referee-mediated and reflect severity and timing; fouls committed measure defensive technique. The set currently holds only the punished subset | 0.03 | 0.19 | 0.477 | 0.479 `Defensive duels per 90` |
| **`Shots per 90`** | **Shot volume.** The set holds `xG per 90` and `Goals per 90` but no shot count, so it cannot separate the set-piece aerial threat taking many low-value headers from the defender who gets one good chance | 0.03 | 4.03 | 0.616 | 0.667 `xG per 90` |
| **`Dribbles per 90`** | **Take-on volume** — the partner for `Successful dribbles, %`, and a different act from `Progressive runs per 90`: carrying into space versus beating an opponent | 0.03 | 2.73 | 0.657 | 0.688 `Crosses per 90` |
| **`Interceptions per 90`** | **Conventional interception count.** **A DEF destination target.** r = 0.883 with the retained `PAdj Interceptions`, below threshold: the possession adjustment divides by the opponent's possession share, so the two differ by a team effect, and it is the *unadjusted* count the destination models predict | 0.03 | 0.00 | 0.825 | 0.883 `PAdj Interceptions` |
| **`Forward passes per 90`** | **Forward-pass volume**, a distribution facet the set does not hold: `Progressive passes` counts material advance and `Long passes` counts distance, neither counts simple forward intent. **A DEF destination target** | 0.03 | 0.00 | 0.882 | 0.777 `Passes per 90` |

### 4.3 Borderline — your decision (8)

| Metric | The trade-off |
|---|---|
| `Sliding tackles per 90` | **A DEF destination target**, which argues for it. Against it: **r = 0.980 with the retained `PAdj Sliding tackles`, R² 0.966** — the closest thing to a duplicate anywhere in this proposal. Include only if you want each target's own untransformed history; otherwise the possession-adjusted form is an accurate proxy |
| `Offensive duels per 90` | The volume partner for the proposed `Offensive duels won, %`, and **required as its aggregation denominator regardless**. As a model *input* it is redundant: **r = 0.942 with the proposed `Dribbles per 90`**, which breaks R5. We propose carrying it as a denominator only. Include as an input only if you want both engagement counts |
| `Accurate through passes, %` | R² 0.048 — very independent, and it measures the line-breaking pass a defender plays behind a press. Against it: **20.14% exact-zero** on a median 0.37 through passes per 90, and coverage 0.942. Too few events for the rate to be a measurement at one season |
| `Shots on target, %` | R² 0.124. Striking quality, pairing with the proposed `Shots per 90`. Against it: **17.02% exact-zero and 4.06% null** on a median 0.40 shots per 90 — for most defenders this rate is computed over one or two shots |
| `Accurate passes to penalty area, %` | R² 0.258. Final-delivery quality. Against it: for a defender a pass into the box largely **is** a cross (the volume form correlates 0.942 with `Crosses per 90`), and `Accurate crosses, %` is already retained |
| `Assists per 90` | Realised creation against the retained expected creation. **58.16% exact-zero** at one season and r = 0.648 with `xA per 90`. Present in the MID and FWD sets |
| `Deep completions per 90` | R² 0.547. Final-third entries completed near the box — the overlapping full-back's end product. Overlaps `Crosses per 90` and `xA per 90` conceptually more than statistically |
| `Accurate passes to final third, %` | R² 0.613. Progression quality one zone earlier than `Accurate progressive passes, %`, which is already retained |

### 4.4 Aggregation requirement

`Offensive duels per 90` — denominator for the proposed `Offensive duels won, %`. Every other
percentage in the recommended set has its partner already inside the set.

---

## 5. MID — 23 retained + 10 added = **33**

> **VERIFIED: 32 of 33 at ≥95% in every season and every tier.** One exception, stated below.
> Cohort **125,846** player-seasons. **Role split: central 55,314 · attacking 39,797 · holding
> 30,735 — 25 of the 33 metrics separate the three sub-roles by ≥0.50 sd**, led by
> `Touches in box per 90` (1.62 sd), `Duels won, %` (1.55), `PAdj Interceptions` (1.52) and
> `Dribbles per 90` (1.46). This is the group where role diversity matters most, because
> `AMF`/`LAMF`/`RAMF` and `RMF`/`LMF` both sit here under the population-compatible mapping.

### 5.1 Retained (23) — all of them

```
Passes per 90                      Successful dribbles, %
Accurate passes, %                 Progressive runs per 90
Progressive passes per 90          xG per 90
Long passes per 90                 Non-penalty goals per 90
Accurate long passes, %            Shots per 90
Passes to penalty area per 90      Defensive duels per 90
Crosses per 90                     Defensive duels won, %
xA per 90                          PAdj Interceptions
Assists per 90                     PAdj Sliding tackles
Smart passes per 90                Aerial duels per 90
Dribbles per 90                    Aerial duels won, %
                                   Yellow cards per 90
```

**Nothing is recommended for removal.** One retained metric carries a hard condition — see §7.1:

> **`Smart passes per 90` is not comparable across seasons in its raw form.** Measured MID season
> means fall **1.690 → 0.118** from 2015 to 2025, a **2.50 sd range** with a 0.99 sd step at 2016
> alone. It is retained because it is also a **MID destination target** that must be predicted,
> but it must enter every model **only in season-normalized form**, and its accuracy partner is
> excluded outright (§7.1).

### 5.2 Proposed additions (10)

| Metric | Professional information it contributes | miss % | zero % | R² | strongest partner |
|---|---|---:|---:|---:|---|
| **`Accurate crosses, %`** | **Crossing quality.** The set holds crossing volume with no indication whether the delivery arrives, although `RMF`/`LMF`/`RAMF`/`LAMF` sit in this group and crossing is their primary attacking output | 2.13 | 7.53 | **0.066** | 0.144 `Progressive passes per 90` |
| **`Accurate through passes, %`** | **Releasing a runner behind the line** — a different act from the smart pass (behind the defensive line versus between units) and from the progressive pass (material advance) | 2.45 | 11.48 | **0.068** | 0.197 `Accurate long passes, %` |
| **`Accurate passes to penalty area, %`** | **Final-delivery quality** to pair with the volume already held. Separates the midfielder who finds a teammate in the box from the one who attempts it | 0.26 | 1.20 | **0.200** | 0.223 `xA per 90` |
| **`Shots on target, %`** | **Striking quality.** The set holds shot volume and goals but nothing about the quality of the strike itself | 0.74 | 6.99 | **0.212** | 0.417 `Non-penalty goals per 90` |
| **`Fouls suffered per 90`** | **Drawing fouls** in central areas under pressure — the receiving-under-pressure profile | 0.05 | 0.29 | **0.249** | 0.425 `Dribbles per 90` |
| **`Accurate progressive passes, %`** | **Progression quality.** Progression is carried as attempted volume only. A midfielder who attempts many line-breaking passes and loses them is a different player from one who completes them. Present in the DEF set, absent here | 0.06 | 0.01 | 0.493 | 0.384 `Passes to penalty area per 90` |
| **`Fouls per 90`** | **Foul propensity**, distinct from the referee-mediated `Yellow cards per 90` already held — central to the holding-midfield profile | 0.05 | 0.13 | 0.585 | 0.596 `Defensive duels per 90` |
| **`Key passes per 90`** | **Chance creation as a count**, independent of chance quality. `xA per 90` weights by the chance's value and `Assists per 90` by the finisher's execution; neither counts the passes that created a chance. **A MID destination target** | 0.05 | 11.42 | 0.682 | 0.753 `xA per 90` |
| **`Duels won, %`** | **Overall duel success.** A blend — but **a MID destination target**, and the one metric that separates the three midfield sub-roles most sharply after box arrival (1.55 sd). Its components are held only partially: offensive-duel success is not in the set | 0.05 | 0.00 | 0.731 | 0.591 `Aerial duels won, %` |
| **`Touches in box per 90`** | **Box arrival.** The attacking midfielder is in this group by design, and arriving in the box is a different act from delivering into it. The preliminary audit rejected this at R² 0.892 against a 0.90 threshold on 681 players; on **125,846 player-seasons R² is 0.780** | 0.05 | 2.34 | 0.780 | 0.764 `xG per 90` |

**One exception to R2:** `Accurate through passes, %` reaches only **0.943** per-season and 0.963
per-tier coverage. We recommend it anyway — the shortfall is event volume at the thin end of the
ladder, not a recording failure, and R² 0.068 makes it one of the most independent metrics
available to this group. **Flag it rather than impute it.**

### 5.3 Borderline — your decision (5)

| Metric | The trade-off |
|---|---|
| `Interceptions per 90` | **A MID destination target.** Against it: **r = 0.944 with the retained `PAdj Interceptions`, R² 0.912** — a near-duplicate, more so than for defenders. Same decision as DEF `Sliding tackles per 90`: include only if each target gets its own untransformed history |
| `Shots blocked per 90` | R² 0.314 — identifies the deep screening midfielder that duels and interceptions together do not isolate. Against it: **18.56% exact-zero** at one season |
| `Offensive duels won, %` | R² 0.369. Attacking-duel success. Against it: r = 0.542 with the retained `Successful dribbles, %`, which already covers 1v1 attacking success for this group |
| `Average long pass length, m` | R² 0.473. Switching range. Against it: the set would then hold three long-pass metrics (volume, accuracy, range) and range is the least discriminating of the three for a midfielder |
| `Accurate passes to final third, %` | R² 0.622. Progression quality one zone earlier than the proposed `Accurate progressive passes, %` |

### 5.4 Aggregation requirements

Two raw columns are needed as denominators and are **not** proposed as inputs:

| Column | Denominator for | Why not an input |
|---|---|---|
| `Duels per 90` | `Duels won, %` | A provider composite — the sum of the three duel volumes, two of which are already held |
| `Through passes per 90` | `Accurate through passes, %` | **Excluded on comparability**: MID season means fall 1.143 → 0.420, a 1.22 sd range (§7.1). The accuracy rate drifts only 0.32 sd and is recommended; the volume is carried for reconstruction only |

---

## 6. FWD — 21 retained + 7 added = **28**

> **VERIFIED: 28 of 28 at ≥95% in every season and every tier.** Worst coverage in the set:
> `Accurate crosses, %` at 0.987 by season and 0.988 by tier. Cohort **107,394** player-seasons.
> **Role split: centre-forward 64,904 · wide forward 42,490 — 14 of the 28 metrics separate the
> two sub-roles by ≥0.50 sd**, led by `Crosses per 90` (1.17 sd),
> `Passes to penalty area per 90` (1.11), `Defensive duels per 90` (1.09) and
> `Aerial duels per 90` (1.07).

### 6.1 Retained (21) — all of them

```
Non-penalty goals per 90           Successful dribbles, %
xG per 90                          Progressive runs per 90
Shots per 90                       Aerial duels per 90
Shots on target, %                 Aerial duels won, %
Touches in box per 90              Passes per 90
Offensive duels per 90             Accurate passes, %
xA per 90                          Defensive duels per 90
Assists per 90                     Defensive duels won, %
Passes to penalty area per 90      PAdj Interceptions
Crosses per 90                     Fouls suffered per 90
Dribbles per 90
```

**Nothing is recommended for removal.**

### 6.2 Proposed additions (7)

| Metric | Professional information it contributes | miss % | zero % | R² | strongest partner |
|---|---|---:|---:|---:|---|
| **`Accurate crosses, %`** | **Delivery quality.** `LW`/`RW`/`LWF`/`RWF` sit in this group and crossing is a primary output; the set holds the volume and nothing about whether it arrives | 0.94 | 7.67 | **0.092** | 0.228 `xA per 90` |
| **`Yellow cards per 90`** | **Discipline.** This remains **the only set with no card or foul metric at all**. The asymmetry was documented as a deliberate choice in the preliminary study and we recommend reversing it: pressing intensity and its disciplinary cost is now a forward-recruitment criterion | 0.00 | 14.09 | **0.104** | 0.182 `Fouls suffered per 90` |
| **`Accurate passes to penalty area, %`** | **Final-delivery quality** to pair with the volume already held | 0.29 | 1.27 | **0.190** | 0.365 `Accurate passes, %` |
| **`Received long passes per 90`** | **Hold-up and target play** — how often the forward is the out-ball. A distinct functional role with no representative: it separates the target forward from the runner at identical aerial volume and identical aerial success | 0.07 | 0.11 | **0.266** | 0.344 `Aerial duels per 90` |
| **`Fouls per 90`** | **Foul propensity**, distinct from being fouled, which the set already holds. Committed fouls measure pressing technique | 0.07 | 0.18 | 0.515 | 0.386 `Defensive duels won, %` |
| **`Key passes per 90`** | **Chance creation as a count**, independent of chance quality and of the finisher. **A FWD destination target** | 0.07 | 5.98 | 0.627 | 0.740 `xA per 90` |
| **`Offensive duels won, %`** | **Attacking-duel success.** The set counts how often the forward engages in the final third and says nothing about the outcome. **A FWD destination target**, and the sixth-sharpest separator of centre-forward from wide forward (1.00 sd) | 0.07 | 0.03 | 0.729 | 0.563 `Successful dribbles, %` |

### 6.3 Borderline — your decision (7)

| Metric | The trade-off |
|---|---|
| `Goals per 90` | **A FWD destination target**, which argues for it. Against it: **r = 0.928 with the retained `Non-penalty goals per 90`, R² 0.892**, and the preliminary study's exclusion was a deliberate, defensible choice — penalties are stripped for forwards on purpose. The only information it adds is penalty-taking duty, which is a status marker rather than an ability. Including it also breaks R5 for this set |
| `PAdj Sliding tackles` | R² 0.145 — tackling is absent from this set, and for a forward the committed press-and-win is a real act. Against it: **16.83% exact-zero** at one season |
| `Accurate progressive passes, %` | R² 0.294. Progression quality for the forward who drops in. Against it: the progressive-pass **volume** is itself spanned (R² 0.857), so the rate would have no partner inside the set and would need a denominator-only column |
| `Accurate long passes, %` | R² 0.100 — almost unspanned. Against it: long distribution is peripheral to forward play, which is why it was declined before |
| `Accurate passes to final third, %` | R² 0.324. Link play one zone earlier than the proposed penalty-area accuracy |
| `Deep completions per 90` | R² 0.717. Final-third entries completed — overlaps `Touches in box` and `xA` conceptually |
| `Long passes per 90` | R² 0.669. Switching play from the front line; peripheral for the same reason as its accuracy partner |

---

## 7. Data quality, comparability and redundancy

### 7.1 Historical comparability — the one serious problem

Season means were measured for every metric on every position across 2015–2025 and expressed in
position-sd units. **Three metrics fail comparability outright and are excluded or conditioned.**

| Metric | What was measured | Decision |
|---|---|---|
| **`Smart passes per 90`** | MID season means **1.690 → 0.118** (−93%), range **2.50 sd**, a 0.99 sd step at 2016. DEF 0.796 → 0.032 (2.66 sd). FWD 1.312 → 0.097 (2.35 sd). A monotone collapse on every position — a provider definition change, not a football trend | **Retained in MID only** (it is a destination target), **season-normalized form mandatory**. Not added to any other set |
| **`Accurate smart passes, %`** | Non-null coverage falls **MID 0.990 → 0.710**, **DEF 0.965 → 0.374**, **FWD 0.982 → 0.619** across the same seasons — the denominator is disappearing | **Excluded from all four sets.** The most independent percentage in the universe (R² 0.019–0.029) and unusable |
| **`Through passes per 90`** | MID 1.143 → 0.420 (1.22 sd), FWD 0.816 → 0.216 (1.29 sd), concentrated after 2020 | **Excluded as an input; carried in MID as the aggregation denominator only.** Its accuracy rate drifts only 0.22–0.37 sd and is recommended |
| `Accelerations per 90` | Range 0.96–1.27 sd with the largest step at **2024** | **Excluded from all four sets** on comparability, despite R² 0.53–0.57 |

This confirms and extends the flag already recorded against the destination target
`Smart passes per 90` (`STRUCTURAL_BREAK_LOW_COMPARABILITY`, break at 2017,
`B5_DRIFT_TAXONOMY.csv`): the break is not a single step at 2017 but a continuous eleven-season
collapse, visible on all four positions.

**Metrics inside the recommended sets that carry a comparability flag** (season-mean range ≥0.80
position-sd). None is excluded on this ground — the research design's temporal adjustment exists
precisely for this — but each must be **flagged in the schema the methodologies receive**:

| Position | Metric | range (sd) | largest single-season step | status |
|---|---|---:|---|---|
| MID | `Smart passes per 90` | **2.50** | 0.99 sd at 2016 | retained, normalization mandatory |
| DEF | `Interceptions per 90` | **1.61** | 0.57 sd at 2016 | **added** |
| DEF | `PAdj Interceptions` | **1.40** | 0.50 sd at 2016 | retained |
| DEF | `PAdj Sliding tackles` | 1.09 | 0.17 sd at 2016 | retained |
| DEF | `Defensive duels per 90` | 0.94 | 0.20 sd at 2016 | retained |
| DEF | `Progressive runs per 90` | 0.92 | 0.52 sd at 2017 | retained |
| MID | `Defensive duels per 90` | 0.92 | 0.24 sd at 2016 | retained |
| DEF | `Accurate progressive passes, %` | 0.87 | 0.21 sd at 2016 | retained |
| MID | `PAdj Sliding tackles` | 0.87 | 0.15 sd at 2024 | retained |
| FWD | `Dribbles per 90` | 0.87 | 0.23 sd at 2024 | retained |
| FWD | `Offensive duels per 90` | 0.85 | 0.19 sd at 2016 | retained |
| GK | `Average long pass length, m` | 0.84 | 0.27 sd at 2020 | retained |
| MID | `Accurate progressive passes, %` | 0.84 | 0.17 sd at 2020 | **added** |
| MID | `Progressive passes per 90` | 0.83 | 0.17 sd at 2017 | retained |
| MID | `Dribbles per 90` | 0.81 | 0.19 sd at 2016 | retained |

**The 2016 cluster is a single event.** Every defensive-action metric — interceptions in both
forms, sliding tackles in both forms, defensive duels, successful defensive actions — steps down
together between 2015 and 2016 and then declines steadily. It is consistent in direction with the
real tactical trend (fewer defensive actions per 90 as possession play spread) and with a
tightening of event definitions. **Either way it is a level shift the raw values carry and the
season adjustment must absorb.**

### 7.2 Coverage across the 131 competitions — not a constraint

> **VERIFIED: tier coverage is effectively uniform.** Eligible player-seasons by tier: 1 — 20,472;
> 2 — 25,658; 3 — 30,120; 4 — 59,267; 5 — 55,408; 6 — 92,126; 7 — 82,982; 8 — 61,956.
> Metrics at ≥95% non-null in **every** tier: GK 69 · DEF 71 · MID 75 · FWD 74 of 85.

No metric in any recommended set is missing because of a *league*. The only metrics whose coverage
degrades down the ladder are the thin-event accuracy rates — `Accurate smart passes, %`
(DEF 0.796 at tier 1 → 0.606 at tier 8), the flank-split cross accuracies, and
`Accurate through passes, %` — and that is event volume, not recording. **xG, xA, possession-
adjusted metrics and every duel, pass and carry metric are present in all eight tiers.**

### 7.3 Redundancy — what was excluded, and why

| Family | Members | Measured | Decision |
|---|---|---|---|
| **Arithmetic identity** | `Short / medium passes per 90` | **R² 1.000** on GK, DEF and MID; 0.991 on FWD — it is `Passes per 90` − `Long passes per 90` | Excluded everywhere except as the GK aggregation denominator |
| **Duplicate column** | `Aerial duels per 90.1` | Byte-identical on 583,165 rows | Excluded; the export's own duplication |
| **Provider composites** | outfield `Successful attacking actions per 90` (R² 0.82–0.97), outfield `Successful defensive actions per 90` (R² 0.92–0.96), outfield `Duels per 90` (R² 0.81–0.97) | Spanned by the component events already held | Excluded as inputs. `Successful defensive actions per 90` **is** recommended for GK (R² 0.155), where its components are not held, and `Duels per 90` is carried as a MID denominator |
| **Near-aliases of a retained metric** | `Received passes per 90` (R² 0.93–0.97), outfield `Accurate short / medium passes, %` (0.93–0.97), `Vertical passes per 90` (0.88–0.90), outfield `Shot assists per 90` (0.75–0.85) | max \|r\| 0.85–0.98 | Excluded |
| **Flank partitions** | `Crosses from left/right flank per 90`, `Accurate crosses from left/right flank, %` | 4.5–36.5% null; partitions of the recommended crossing pair | Excluded — which flank a player occupies is role, not ability |
| **Set-piece duty assignments** | `Corners per 90`, `Free kicks per 90`, `Direct free kicks per 90`, `Direct free kicks on target, %`, `Penalty conversion, %` | 37.7–99.9% exact-zero or 61.3–100% null depending on position | Excluded — a duty assignment, not an ability |
| **Too few events at one season** | `Head goals per 90` (61.3–99.8% zero), `Second assists per 90` (51.3–93.4%), `Third assists per 90` (64.2–92.3%), `Red cards per 90` (79.7–93.4%) | — | Excluded |
| **Near-ceiling rates** | `Accurate back passes, %` (median 89.6–93.8%) | R² 0.20–0.35 | Excluded — accuracy of the easiest pass in football |
| **Teammate-driven** | `Received long passes per 90` for GK/DEF/MID, `Back passes per 90`, `Back passes received as GK per 90` | — | Excluded; **recommended for FWD only**, where being the out-ball is the player's own role |
| **Data integrity** | `Back passes received as GK per 90` | **93.0% exact-zero for goalkeepers** at the season grain, which contradicts the metric's own definition | Excluded on integrity, not redundancy. **Worth a provider query** |

**Deliberate asymmetries kept.** DEF carries `Goals per 90` and MID/FWD carry
`Non-penalty goals per 90` — defenders rarely take penalties, so the correction is noise for them
and material for forwards. That asymmetry is retained on purpose, and `Goals per 90` for FWD is
offered as borderline, not recommended, for exactly this reason.

### 7.4 Action volume versus action efficiency

| Position | Total | Action volume | Action efficiency / rate |
|---|---:|---:|---:|
| GK | 17 | 10 | 7 |
| DEF | 30 | 21 | 9 |
| MID | 33 | 22 | 11 |
| FWD | 28 | 20 | 8 |

Every recommended percentage has its volume partner either inside the same set or carried as a
denominator (§3.4, §4.4, §5.4), so **no completion rate in any set stands over an unknown number
of attempts.** That was the principle behind two of the preliminary study's own additions and it
is applied uniformly here.

### 7.5 Conventional versus possession-adjusted

The corpus carries two metrics in both forms: interceptions and sliding tackles.

| Pair | r (DEF) | r (MID) | r (FWD) | Recommendation |
|---|---:|---:|---:|---|
| `Interceptions per 90` ↔ `PAdj Interceptions` | **0.883** | 0.944 | 0.946 | **Carry both for DEF** (below threshold, and the conventional form is a destination target). **MID borderline** — 0.944 is a near-duplicate. **FWD: possession-adjusted only** |
| `Sliding tackles per 90` ↔ `PAdj Sliding tackles` | **0.980** | 0.972 | — | **Possession-adjusted only.** The two forms are not professionally distinct at r = 0.98; the conventional DEF form is offered as borderline solely because it is a destination target |

The possession adjustment divides by the opponent's share of possession. For defenders that
correction is large enough to make the two forms genuinely different measurements; for midfielders
and forwards it is not.

### 7.6 Raw columns required solely for correct aggregation

These are **not** model inputs. They must be carried through the pipeline so percentages can be
reconstructed as `den = partner × min/90`, `num = x/100 × den`, result `100 · Σnum / Σden`.

| Column | Needed by | Position |
|---|---|---|
| `Short / medium passes per 90` | `Accurate short / medium passes, %` | GK |
| `Offensive duels per 90` | `Offensive duels won, %` | DEF |
| `Duels per 90` | `Duels won, %` | MID |
| `Through passes per 90` | `Accurate through passes, %` | MID |
| `Matches played`, `Minutes played` | `clean_sheet_rate`, every per-90 and every percentage | all |
| `Shots against per 90` | `Save rate, %` | GK — also a recommended input and a destination target |
| `Shots per 90` | `Shots on target, %` | DEF, MID, FWD — already inside each set |
| `Crosses per 90`, `Dribbles per 90`, `Passes to penalty area per 90`, `Progressive passes per 90`, `Long passes per 90`, `Passes per 90`, `Defensive duels per 90`, `Aerial duels per 90` | their respective accuracy or win rates | already inside the sets that use them |

`Average long pass length, m` must be weighted by **long-pass** volume, not total pass volume —
the correction already recorded in the methodology (§10.3) and applied in every measurement above.

---

## 8. The 36 destination performance targets as inputs

You asked whether the targets' historical values should be available as inputs. **They mostly were
not.**

> **VERIFIED: 12 of the 36 approved destination targets had no counterpart in the preliminary
> input set for their own position.** A model predicting a player's next-season
> `Key passes per 90` could not see that player's past `Key passes per 90`.

| Position | Target with no input counterpart | Status under this proposal |
|---|---|---|
| GK | `Shots against per 90` | **added** |
| GK | `Accurate passes, %` | **added** |
| GK | `Forward passes per 90` | **added** |
| DEF | `Forward passes per 90` | **added** |
| DEF | `Interceptions per 90` | **added** |
| DEF | `Sliding tackles per 90` | **borderline** — r 0.980 with the retained PAdj form |
| MID | `Key passes per 90` | **added** |
| MID | `Duels won, %` | **added** |
| MID | `Interceptions per 90` | **borderline** — r 0.944 with the retained PAdj form |
| FWD | `Key passes per 90` | **added** |
| FWD | `Offensive duels won, %` | **added** |
| FWD | `Goals per 90` | **borderline** — r 0.928 with the retained non-penalty form |

> **VERIFIED: under the recommended sets the gap closes from 12 to 3**, and all three remaining
> cases are in the borderline lists, so accepting them closes it completely.

**Our position:** yes, a destination target's own history belongs in the input base. Nine of the
twelve are recommended on that basis and would be recommended anyway or sit comfortably below the
redundancy threshold. The three in borderline are there because each is a near-duplicate of a
metric already retained (r 0.93–0.98), so including them buys the target's untransformed history
at the price of a redundant column. **That trade-off is yours to make, and it is the same decision
three times.**

---

## 9. Summary and what is being asked

| Position | Retained | Added | **Recommended** | Borderline offered | Cohort measured |
|---|---:|---:|---:|---:|---:|
| **GK** | 12 | **+5** | **17** | 4 | 33,768 |
| **DEF** | 21 | **+9** | **30** | 8 | 160,981 |
| **MID** | 23 | **+10** | **33** | 5 | 125,846 |
| **FWD** | 21 | **+7** | **28** | 7 | 107,394 |
| **Total** | **77** | **+31** | **108** | **24** | **427,989** |

**50 distinct metric names** across the four sets, against 39 before; **11 newly introduced
names**: `Accurate passes to penalty area, %` · `Accurate through passes, %` · `Duels won, %` ·
`Forward passes per 90` · `Fouls per 90` · `Interceptions per 90` · `Key passes per 90` ·
`Offensive duels won, %` · `Received long passes per 90` · `Shots against per 90` ·
`Successful defensive actions per 90`.

Shared by all four sets: `Passes per 90` · `Accurate passes, %` · `Aerial duels per 90` ·
`Aerial duels won, %`. Pairwise set overlap: MID∩FWD 25, DEF∩MID 24, DEF∩FWD 20, GK∩DEF 8,
GK∩MID 6, GK∩FWD 4 — the goalkeeper set remains almost disjoint, as it should be.

**Removals recommended: none.** Two retained metrics carry conditions —
MID `Smart passes per 90` (season-normalized form mandatory) and DEF `Accurate crosses, %`
(keep the structural nulls, do not impute).

### What we are asking you to decide

1. **The four recommended sets** — accept, or amend.
2. **The 24 borderline metrics** — which, if any, to promote. The three target-history cases
   (DEF `Sliding tackles per 90`, MID `Interceptions per 90`, FWD `Goals per 90`) are one
   decision taken three times.
3. **The conventional-versus-possession-adjusted rule** of §7.5.
4. **The comparability conditions** of §7.1 — in particular whether MID `Smart passes per 90` may
   enter any model in raw form.

### What has not been done

No methodology document has been modified. `PRE_MODEL_RESEARCH_DESIGN.md`,
`PROFESSIONAL_POOL_CONCEPTUAL_EXPANSION.md`, `FEATURE_ENGINEERING_REVIEW.md` and
`PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` are unchanged. No dataset has been rebuilt, no feature
generated, no model trained, no paid API called. **These sets are not final until you approve
them.**

---

## 10. Provenance

| | |
|---|---|
| Substrate | `Combined Data_2026-09-01`, 1,327 competition-season files matching the approved 131-competition scope, 632,231 league-season rows for 2015–2025 |
| Consolidation | Frozen Part-A/A6 rules at the player × season grain — 15 accumulators summed, 58 per-90/PAdj minutes-weighted, 24 percentages by denominator reconstruction through the existing partner map with its five specials, 2 volume-weighted averages, `clean_sheet_rate` = Σ clean sheets ÷ Σ matches |
| Position assignment | The population-compatible mapping (`AMF`/`LAMF`/`RAMF` → MID); 5,098 of 591,427 player-seasons unresolved (0.86%) and excluded from measurement |
| Eligibility | ≥450 minutes in the season — the same threshold used throughout `FEATURE_ENGINEERING_REVIEW.md` |
| Tier source | `league_characteristics.csv`, 100% of competitions resolved |
| Destination targets | `live/MODEL_REGISTRY_B61.csv` — 40 rows = 36 metric targets + 4 `__PL__` (excluded) |
| Prior decision records consulted | `PROFESSIONAL_POOL_CONCEPTUAL_EXPANSION.md` (revision 3, the approved decision), `archive/SUPERSEDED_2026-10-06_statistical_pool_expansion_audit.md` (the 42-candidate statistical audit, **not adopted** — used here only for its per-candidate R² on the preliminary substrate and its record of what was declined) |
| Statistics | Non-null rate and exact-zero mass per position and per season and per tier; season-mean range and largest single-season step in position-sd units; multiple R² of each candidate against the position's retained set; pairwise \|r\| inside each recommended set; sub-role mean separation in position-sd units |
| Not used | No target label, no predictive performance, no model fit of any kind |
