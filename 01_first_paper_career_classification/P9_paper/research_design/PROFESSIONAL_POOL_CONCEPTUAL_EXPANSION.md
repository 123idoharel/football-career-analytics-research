# Professional-pool expansion — FINAL APPROVED DECISION (candidate pool revision 3)

| | |
|---|---|
| Status | **DECIDED AND IMPLEMENTED — 2026-10-06.** The 16 RAW files in `data/pre_model_raw/` are the canonical golden reference at revision 3 |
| What this document is | The decision record for the professional-pool expansion. The authoritative methodology is `PRE_MODEL_RESEARCH_DESIGN.md` **v7**, whose Table B, Table C, §§13–16, §18.3 and §25 carry the final pools, trends and counts |
| Basis of the decision | **Football concept, availability and correct aggregability only.** No ANOVA, no `final_class`, no predictive performance, no pairwise-correlation threshold, no multiple-R², no correlation pruning. Those belong to the downstream selection stage (§26) |
| Approved | **13 new professional LEVEL features** — GK +1 · DEF +4 · MID +5 · FWD +3. **1 new professional TREND** — DEF `trend_defensive_duels_won_pct` |
| Removals | **None.** All 64 pre-existing professional features and all 16 pre-existing trends are retained, with values bit-for-bit unchanged |
| Final pools | **GK 12 · DEF 21 · MID 23 · FWD 21** level · trends **GK 4 · DEF 5 · MID 4 · FWD 4** · **559** model-feature slots |
| Supersedes | `archive/SUPERSEDED_2026-10-06_statistical_pool_expansion_audit.md` (the 42-feature statistical audit — **not adopted**), and the earlier 16-level / 4-trend conceptual proposal that this file previously contained, of which **a subset was approved** |

> **Reading note.** This file previously proposed 16 level additions and 4 trend additions. That
> proposal is **closed**. Four of its level candidates and three of its four trend candidates were
> **not approved**. §2 below is the decision as taken; §3 records exactly what was considered and
> declined, so the history stays legible without any unapproved item appearing active.

---

## 1. How the decision was reached

A metric was admitted only if all of the following held:

1. it names a meaningful facet of that position's job in football terms;
2. the current pool did not already represent that facet, or represented it **too narrowly**;
3. it is usable — available with acceptable coverage across all four horizons;
4. it fits an aggregation family already frozen in §A6, with its denominator or event-volume
   partner available where one is required;
5. it is observed strictly inside the horizon, so it is leakage-safe.

No metric was admitted because another position's pool contained it, and none was admitted to
complete a volume ↔ success-rate pair. Candidates were set aside without any statistical test
only where they are obviously unusable: arithmetic identities, exact aliases, provider composites
whose named components the pool already carries, metrics null or constant-zero for the position,
and fields with coverage or integrity problems.

**No count was targeted.** The four positions received 1, 4, 5 and 3 additions respectively; the
totals are uneven because the concept gaps were.

---

## 2. FINAL APPROVED

### 2.1 GK — 12 level features (+1), 4 trends (unchanged)

**Final level pool**

```
Save rate, %                        Accurate short / medium passes, %   <- NEW
Prevented goals per 90              Long passes per 90
Conceded goals per 90               Average long pass length, m
xG against per 90                   Accurate long passes, %
clean_sheet_rate                    Exits per 90
Passes per 90                       Aerial duels won, %
```

| Addition | Football concept | Why the pool did not already cover it | Aggregation | Partner | Coverage |
|---|---|---|---|---|---|
| `Accurate short / medium passes, %` | **Short build-up** | The pool measured pass *volume* (`Passes per 90`) and the long game on all three axes — how often, how far, how accurately — but nothing about playing out from the back under pressure, the defining change in the goalkeeper's job over the study period. Overall `Accurate passes, %` is **not** the right substitute: for a keeper it blends the five-metre pass with the 60-metre kick into one number, and the long half is already measured | PCT — denominator reconstruction | `Short / medium passes per 90` (present) | **Clean** — 0.00% null and 0.00% exact-zero at all four horizons; median 98.0% |

**Final trend pool — unchanged**

```
trend_save_rate · trend_clean_sheet_rate · trend_avg_long_pass_length · trend_exits
```

### 2.2 DEF — 21 level features (+4), 5 trends (+1)

**Final level pool**

```
PAdj Interceptions                  Accurate progressive passes, %      <- NEW
PAdj Sliding tackles      <- NEW    Long passes per 90
Defensive duels per 90              Accurate long passes, %
Defensive duels won, %              Progressive runs per 90
Shots blocked per 90                Goals per 90
Aerial duels per 90                 xG per 90
Aerial duels won, %                 xA per 90
Passes per 90                       Crosses per 90
Accurate passes, %                  Accurate crosses, %                 <- NEW
Progressive passes per 90           Touches in box per 90               <- NEW
                                    Yellow cards per 90
```

| Addition | Football concept | Why the pool did not already cover it | Aggregation | Partner | Coverage |
|---|---|---|---|---|---|
| `PAdj Sliding tackles` | **Tackling** | **No pool in revision 2 contained any tackle metric.** A defensive duel is an engagement of any kind, an interception is a pass cut out, a block is a shot stopped — none of them is a tackle, which is a distinct technical act with a distinct risk profile. Possession-adjusted form chosen so it shares the scale of the pool's existing `PAdj Interceptions` | PAdj — minutes-weighted | — | **Clean** — 0.00% null; 2.14% exact-zero at RS1 falling to 0.00% by RS1–5 |
| `Accurate crosses, %` | **Crossing quality** | Crossing was carried as volume only (`Crosses per 90`). For full-backs — the primary crossers in this corpus — crossing is the main attacking output, and delivery that does not arrive is not an attacking contribution | PCT — denominator reconstruction | `Crosses per 90` (present) | **See §4** — 8.93% null and 10.69% exact-zero at RS1 (centre-backs who never cross), 0.25% / 1.11% by RS1–5 |
| `Accurate progressive passes, %` | **Progression quality** | Progression was carried as **attempted** volume only. For a defender that is the decisive distinction: a centre-back who attempts many forward passes and loses them is a liability, while the same volume completed is the ball-playing profile clubs pay for | PCT — denominator reconstruction | `Progressive passes per 90` (present) | **Clean** — 0.00% null, 0.00% exact-zero at all four horizons |
| `Touches in box per 90` | **Attacking penetration** | The attacking full-back is one of the defining modern defensive profiles, and the pool could only infer it indirectly from crossing volume and `xA`. Arriving in the box is a different act from delivering into it | PER90 — minutes-weighted | — | **Clean** — 0.00% null; 1.01% exact-zero at RS1, 0.00% thereafter |

**Final trend pool**

```
trend_padj_interceptions · trend_aerial_won_pct · trend_progressive_passes · trend_xa
· trend_defensive_duels_won_pct      <- NEW
```

| Trend addition | Source metric | Concept | Why it was approved |
|---|---|---|---|
| `trend_defensive_duels_won_pct` | `Defensive duels won, %` (already in the DEF level pool) | **Ground 1v1 defending development** | The DEF trend block tracked reading, aerial play, progression and creation and contained **no measure of ground defending at all**, although becoming a reliable one-on-one defender is the central developmental task of a young centre-back or full-back. `trend_padj_interceptions` tracks reading the game, a different skill; `trend_aerial_won_pct` covers only the aerial contest |

Form unchanged — the frozen **Form A** of §18.1:

```
trend(x) = value in last observed Research Season − mean(value over earlier observed RS)
```

No trend at RS1; present at RS1–2, RS1–3 and RS1–5 only.

### 2.3 MID — 23 level features (+5), 4 trends (unchanged)

**Final level pool**

```
Passes per 90                       Successful dribbles, %
Accurate passes, %                  Progressive runs per 90
Progressive passes per 90           xG per 90
Long passes per 90        <- NEW    Non-penalty goals per 90
Accurate long passes, %   <- NEW    Shots per 90
Passes to penalty area per 90       Defensive duels per 90
Crosses per 90            <- NEW    Defensive duels won, %
xA per 90                           PAdj Interceptions
Assists per 90                      PAdj Sliding tackles                <- NEW
Smart passes per 90                 Aerial duels per 90                 <- NEW
Dribbles per 90                     Aerial duels won, %
                                    Yellow cards per 90
```

| Addition | Football concept | Why the pool did not already cover it | Aggregation | Partner | Coverage |
|---|---|---|---|---|---|
| `Long passes per 90` | **Long distribution / switching play** | **The MID pool contained no long-pass metric of any kind**, although switching the point of attack is a defining central-midfield function and the deep-lying playmaker's signature act. `Progressive passes per 90` counts forward progress of any length and `Passes to penalty area per 90` counts final delivery; neither identifies the player who changes the side of the pitch | PER90 — minutes-weighted | — | **Clean** — 0.00% null, 0.00% exact-zero at all four horizons |
| `Accurate long passes, %` | **Switching-play quality** | Admitted alongside the volume **not for symmetry** but because neither half is a measurement alone: volume identifies the role, while a completion rate over an unknown number of attempts is uninterpretable | PCT — denominator reconstruction | `Long passes per 90` (added above) | **Clean** — 0.00% null; 0.29% exact-zero at RS1, 0.00% thereafter |
| `PAdj Sliding tackles` | **Tackling** | No pool contained a tackle metric. For the holding midfielder the committed tackle is a core function, distinct from the engagement count in `Defensive duels per 90` and from the anticipation in `PAdj Interceptions` | PAdj — minutes-weighted | — | **Clean** — 0.00% null; 4.70% exact-zero at RS1, 0.15% by RS1–5 |
| `Aerial duels per 90` | **Aerial involvement** | The pool held `Aerial duels won, %` — a success rate with no indication of how many duels it was computed over. The holding midfielder who contests headers in front of the back four and the technician who avoids them can register the same win rate on entirely different involvement. Aerial *involvement* is the facet, and it was the one the pool could not see | PER90 — minutes-weighted | — | **Clean** — 0.00% null, 0.00% exact-zero at all four horizons |
| `Crosses per 90` | **Wide delivery** | `RMF` / `LMF` / `RAMF` / `LAMF` sit in this pool under the population-compatible map (§9) and crossing is their primary attacking output. `Passes to penalty area per 90` counts ground passes into the box — a different act from a different place on the pitch | PER90 — minutes-weighted | — | **Clean** — 0.00% null; 0.59% exact-zero at RS1, 0.00% thereafter |

**Final trend pool — unchanged**

```
trend_progressive_passes · trend_xa · trend_xg · trend_padj_interceptions
```

### 2.4 FWD — 21 level features (+3), 4 trends (unchanged)

**Final level pool**

```
Non-penalty goals per 90            Successful dribbles, %
xG per 90                           Progressive runs per 90
Shots per 90                        Aerial duels per 90
Shots on target, %                  Aerial duels won, %
Touches in box per 90               Passes per 90
Offensive duels per 90              Accurate passes, %
xA per 90                           Defensive duels per 90
Assists per 90                      Defensive duels won, %              <- NEW
Passes to penalty area per 90       PAdj Interceptions                  <- NEW
Crosses per 90            <- NEW    Fouls suffered per 90
```

| Addition | Football concept | Why the pool did not already cover it | Aggregation | Partner | Coverage |
|---|---|---|---|---|---|
| `Defensive duels won, %` | **Pressing outcome** | The pool held `Defensive duels per 90` — how often the forward engages — and nothing about the outcome, so a forward who presses constantly and wins nothing scored identically to one who presses constantly and wins the ball. Front-line pressing is now a first-order criterion in forward recruitment | PCT — denominator reconstruction | `Defensive duels per 90` (present) | **Clean** — 0.00% null, 0.00% exact-zero at all four horizons; median 53.9% |
| `PAdj Interceptions` | **Counter-pressing / anticipation high up** | A distinct act from the duel: the duel is a contest for a ball both players can reach, the interception is reading a pass and taking it before anyone arrives. Counter-pressing in the opposition half is a specific, coached forward behaviour the pool had no way to detect. Possession-adjusted, matching its use in the DEF and MID pools | PAdj — minutes-weighted | — | **Clean** — 0.00% null, 0.00% exact-zero at all four horizons |
| `Crosses per 90` | **Wide delivery** | `LW` / `RW` / `LWF` / `RWF` sit in this pool and crossing is a primary output for them. Without it the pool could not distinguish a wide forward's creative output from a central striker's | PER90 — minutes-weighted | — | **Clean** — 0.00% null; 0.41% exact-zero at RS1, 0.00% thereafter |

**Final trend pool — unchanged**

```
trend_xg · trend_touches_in_box · trend_xa · trend_dribbles
```

---

## 3. CONSIDERED BUT NOT APPROVED

Everything in this section is **deliberately absent** from the candidate pool. The verifier
asserts its absence file by file, so none of it can reappear by accident.

### 3.1 Level candidates proposed and declined

| Position | Candidate | Concept it would have added | Why it was not approved |
|---|---|---|---|
| GK | `Interceptions per 90` | Sweeping / proactive defending beyond the goal area | Real facet, but at **n = 135** the GK file is the one place where pool breadth carries a genuine statistical cost. Box control stays represented by `Exits per 90` and `Aerial duels won, %` |
| GK | `Defensive duels won, %` | The one-on-one against an onrushing attacker | Same n = 135 constraint, **and** thin at the shortest horizon: 14.8% null and 22.2% exact-zero at RS1, so roughly a third of goalkeepers carry no information there |
| FWD | `Yellow cards per 90` | Discipline — FWD remains the only pool with no card or foul feature | Not approved. The forward pool stays focused on attacking output, pressing and link play; discipline is accepted as unrepresented for this position |
| MID / FWD | crossing **accuracy** (`Accurate crosses, %`) | Delivery quality for wide midfielders and wide forwards | Only the crossing **volume** was approved for these two pools, as the missing role marker. Delivery quality is already reflected in `xA per 90` and `Assists per 90`, both present |

### 3.2 Trend candidates proposed and declined

| Position | Candidate trend | Why it was not approved |
|---|---|---|
| GK | Form A on `Accurate short / medium passes, %` | The level feature was approved; the trend was not. The four GK trends stay exactly `trend_save_rate`, `trend_clean_sheet_rate`, `trend_avg_long_pass_length`, `trend_exits` |
| MID | Form A on `Accurate long passes, %` | The two level features were approved; the trend was not. The four MID trends are unchanged |
| FWD | Form A on `PAdj Interceptions` | The level feature was approved; the trend was not. The four FWD trends are unchanged |
| DEF | Form A on `PAdj Sliding tackles` | A rising or falling tackle rate is **ambiguous in direction** — defenders often tackle *less* as they mature and learn to hold position — so the trend would be stylistic rather than a measure of improvement. The level feature was approved; the trend was not |

**A new level feature does not earn a trend.** Only one trend was approved in total, and it is on
`Defensive duels won, %`, a metric that was **already** in the DEF level pool before this
revision.

### 3.3 The superseded statistical audit

`archive/SUPERSEDED_2026-10-06_statistical_pool_expansion_audit.md` proposed 42 level additions
using multiple-R² and |r| ≥ 0.90 screening thresholds. **That methodology is not adopted and that
proposal is not approved.** Twenty-nine of its 42 candidates are absent from the final pool. The
archived file is retained for one purpose only: its descriptive inventory of which Wyscout
columns exist and what their coverage is.

---

## 4. The one real coverage caveat

**DEF `Accurate crosses, %` — 8.93% null and 10.69% exact-zero at RS1**, falling to 0.25% null
and 1.11% exact-zero by RS1–5.

This is correct behaviour, not a recording fault, and the two categories are **not** conflated:

* **null** means the denominator is undefined — the defender attempted **no cross at all** in the
  horizon, so no accuracy exists to report. Under denominator reconstruction, `Σ den = 0` yields
  a null rather than a zero.
* **exact zero** means the defender did attempt crosses and **none** was accurate — a genuine
  measured value.

A centre-back who never crosses is therefore null, not 0%, which is the only defensible encoding.
Nothing is imputed at this stage.

Every other one of the 13 additions is null-free at all four horizons, and all 13 are
exact-zero-free by RS1–5.

Separately, and **not** part of the pool: `Back passes received as GK per 90` appears unreliable
as recorded — only 49.6% of goalkeepers have a non-zero value across five Research Seasons, which
contradicts the metric's own definition. It was excluded on that ground. Worth a provider query.

---

## 5. Final counts

| Position | Level before | Level added | **Level after** | Trends before | Trends added | **Trends after** |
|---|---:|---:|---:|---:|---:|---:|
| GK | 11 | **+1** | **12** | 4 | +0 | **4** |
| DEF | 17 | **+4** | **21** | 4 | **+1** | **5** |
| MID | 18 | **+5** | **23** | 4 | +0 | **4** |
| FWD | 18 | **+3** | **21** | 4 | +0 | **4** |
| **Total** | **64** | **+13** | **77** | **16** | **+1** | **17** |

### 5.1 Model-feature counts per file

Common block 9 at RS1 / 10 at multi-season; development block 7 / 8 / 8 — and **one more for DEF**
at every multi-season horizon.

| Horizon | GK | DEF | MID | FWD | Row total |
|---|---:|---:|---:|---:|---:|
| RS1 | **21** | **30** | **32** | **30** | 113 |
| RS1–2 | **29** | **39** | **40** | **38** | 146 |
| RS1–3 | **30** | **40** | **41** | **39** | 150 |
| RS1–5 | **30** | **40** | **41** | **39** | 150 |

**Total model-feature slots: 559** = 504 + (13 level × 4 horizons) + (1 DEF trend × 3
multi-season horizons) = 504 + 52 + 3.

### 5.2 What did not change

The `Q1` population and target (2,101 players; Superstar 74 / Elite 374 / Regular 1,653), every
row count and class count per file, the position-assignment rule and all 16 position cohorts, the
horizon definitions, every aggregation rule, the entire common block (age, height, participation,
market-value, transfer, injury and Tier features), the role trend, the market-value development
pair, the Tier development column, all audit columns including `rs1…rs5_calendar_year`, the
missingness policy, and the §6 pre-split rule barring temporally normalised features from RAW.
`foot_is_left` and `league_changed_in_horizon` remain **absent**.

An old-versus-new column diff confirmed that **every pre-existing model-feature value is
identical** to revision 2, with the original column order preserved and only approved columns
appended.

---

## 6. Provenance

| | |
|---|---|
| Authoritative methodology | `PRE_MODEL_RESEARCH_DESIGN.md` **v7** — Table B (final pools), Table C (final trends), §§13–16 (per-position rationale), §18.3 (trend selection), §25 (final schema and counts) |
| Builder | `scripts/build_pre_model_raw_datasets.py` — one builder, updated in place |
| Verifier | `scripts/verify_pre_model_raw_datasets.py` — one verifier, extended in place with the revision-3 check block (R1–R10) |
| Datasets | `data/pre_model_raw/` — the same 16 canonical files, regenerated; no `v3` or parallel folder exists |
| Metric universe inspected | Combined Data, 8 competitions × 11 seasons — 86 professional metrics measurable under the frozen §A6 families |
| Not used in the decision | ANOVA, `final_class`, predictive performance, correlation of any kind, redundancy statistics |
| Superseded | `archive/SUPERSEDED_2026-10-06_statistical_pool_expansion_audit.md` — descriptive inventory only |
