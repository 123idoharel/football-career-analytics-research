# Why Eight Leagues for Input and Five Leagues for Domestic Career Outcomes

**Verification report — 2026-10-22**

| | |
|---|---|
| Question | Is the eight-league input universe / five-league domestic-outcome asymmetry empirically justified, and what exactly do the documented 95.1% and 84.4% figures mean? |
| Scope | League selection, early-career coverage, and the consequence of five versus eight leagues. Nothing else. |
| Status of this folder | **New, additive, read-only with respect to the study.** No frozen dataset, label file, model result or experiment output was altered. Every number below was recomputed by the scripts in `scripts/`; logs in `logs/`; derived tables in `data/`. |
| Authority | Where this report and an authoritative master disagree, **the master prevails**. The authoritative sources are `research/career_population_scope_audit/FINAL_POPULATION_DEFINITION.md` and `research/academic_research/POPULATION_AND_LEAGUE_SCOPE_CURRENT.md`. |

**Headline.** The input-side justification is confirmed exactly as documented. The
outcome-side justification is **not** the one a reader might assume: restricting domestic
outcome evidence to the top five is **not** a choice that leaves the labels unchanged. It
changes 28 of 2,101 final classes, four of them into Superstar. The asymmetry is therefore
a substantive construct-validity decision, not a free one, and Section 4.3.1 must argue it
on construct grounds rather than on "it makes no difference".

---

## 0. Reproduction gates

Every gate below was recomputed from the frozen substrate before any new result was accepted.

| Gate | Recomputed | Expected | |
|---|---:|---:|---|
| Eligible players, top five only | 1,324 | 1,324 | PASS |
| Eligible players, top five + Eredivisie + Primeira Liga | 1,685 | 1,685 | PASS |
| Eligible players, eight leagues | 2,101 | 2,101 | PASS |
| Reference benchmark | 81 S / 294 E | 81 S / 294 E | PASS |
| Frozen `Q1` population | 74 S / 374 E / 1,653 R | 74 / 374 / 1,653 | PASS |
| `Q1` labels reproduced player-for-player | 0 differences | 0 | PASS |
| Players with zero qualifying top-five seasons | 144,242 | 144,242 | PASS |
| Of those, Superstar on the whole-career window | 0 | 0 | PASS |
| Of those, Elite on the whole-career window | 12 | 12 | PASS |

The `Q1` control is the important one: the Claim B experiment reclassifies the population
from source, and it reproduces all 2,101 frozen labels exactly before any league scope is
varied. The measured deltas are therefore attributable to the scope change alone.

---

## 1. What eight leagues bought on the input side

### Table A — early-career input coverage

| Measure | Top five input leagues | Eight input leagues | Difference |
|---|---:|---:|---:|
| Eligible players | 1,324 | 2,101 | **+777** |
| Superstar reference players covered | 73 | 77 | +4 |
| Superstar coverage (%) | 90.1 | **95.1** | +4.9 pp |
| Elite reference players covered | 222 | 248 | +26 |
| Elite coverage (%) | 75.5 | **84.4** | +8.8 pp |
| Players with earlier qualifying observations | 0 *(by construction)* | **435** | +435 |

Denominators: 81 reference Superstars, 294 reference Elites. Source: `t1_input_universe.py`,
`data/t1_table_a.csv`.

The last row needs its definition stated, because under a five-league universe a player's
first qualifying season *is* by construction his first top-five season — so the five-league
column is 0 by definition, not by measurement. The 435 decompose as:

| | n | of | share |
|---|---:|---:|---:|
| Eligible **only** with eight leagues | 777 | 2,101 | 37.0% |
| …of which have **no** qualifying top-five season at all | 332 | 2,101 | 15.8% |
| Eligible either way, but first qualifying season is **earlier** under eight leagues | 106 | 1,324 | 8.0% |
| Newly eligible **and** starting earlier than their first top-five season | 329 | 777 | 42.3% |
| **Players whose early-career observation window changes at all** | **883** | 2,101 | **42.0%** |

Mean shift among the 106 players eligible under either configuration: **2.04 seasons
earlier** (216 season-years in total). Across all 435 moved players the mean shift is 2.99
seasons (1,299 season-years).

### The sequential ladder

| Step | Universe | Leagues | Eligible | Ref S | S % | Ref E | E % |
|---|---|---:|---:|---:|---:|---:|---:|
| U0 | Top five | 5 | 1,324 | 73 | 90.1 | 222 | 75.5 |
| U1 | + Eredivisie | 6 | 1,518 | 73 | 90.1 | 232 | 78.9 |
| U2 | + Primeira Liga | 7 | 1,685 | 75 | 92.6 | 241 | 82.0 |
| **U3** | **+ Championship (final)** | **8** | **2,101** | **77** | **95.1** | **248** | **84.4** |

The Eredivisie recovers 0 additional reference Superstars; the Primeira Liga recovers 2
(**Alejandro Grimaldo**, **Vítor Machado Ferreira**); the Championship recovers 2
(**David Raya**, **Michael Olise**). All four were individually confirmed in this
verification, and all four match the documented names.

### Early-career contribution of each added league

Over the whole final population (2,101), on the eight-league research-season clock:

| | Eredivisie | Primeira Liga | Championship |
|---|---:|---:|---:|
| Players with ≥1 RS1–5 season there | 248 | 205 | **517** |
| RS1–5 seasons contributed | 884 | 738 | **1,687** |
| Players for whom it is Research Season 1 | 227 | 173 | **377** |

**36.8%** of the final population begins its research-season clock in one of the three added
leagues (Championship 17.9%, Eredivisie 10.8%, Primeira Liga 8.1%) — a larger share than any
single top-five league contributes.

Replicating the documented per-league statistic exactly (all 375 reference high-level
players, universe = top five + Eredivisie + Primeira Liga + the candidate) reproduces the
published Championship figures to the digit: **40** high-level careers touched in RS1–5,
Research Season 1 for **30**, **68** early qualifying seasons contributed.

### Effect concentrated on the players who matter

| Group | n | Eligible only with 8 leagues | Starts earlier | Total affected |
|---|---:|---:|---:|---:|
| Whole population | 2,101 | 777 | 106 | 883 (42.0%) |
| Reference Superstars in population | 77 | 4 | 8 | 12 (15.6%) |
| Reference Elites in population | 248 | 26 | 28 | 54 (21.8%) |
| `Q1` Superstars | 74 | 4 | 7 | 11 (14.9%) |
| `Q1` Elites | 374 | 35 | 49 | 84 (22.5%) |

**Answer to "what did we gain".** 777 additional eligible players (a 58.7% larger study
population), four additional reference Superstars and 26 additional reference Elites, and
earlier observed early-career seasons for 435 players. For 332 players — 15.8% of the final
population — the three additional leagues are the only reason any early-career observation
exists at all.

---

## 2. What 95.1% and 84.4% actually mean

They are **external coverage yardsticks, not accuracy figures, and not properties of the
study population.**

- **95.1% = 77 / 81.** The denominator is the **reference benchmark**: players who satisfy
  the Superstar definition when the definition is evaluated on the *all-senior-career*
  chronology, i.e. across every senior competition in the corpus, ignoring the eight-league
  universe entirely. 81 such players exist. 77 of them also accumulate ≥6 qualifying seasons
  inside the eight-league universe and therefore enter the study.
- **84.4% = 248 / 294**, the same construction for reference Elites.

Three cautions a reader must not miss:

1. **The denominator is not the study population.** It is a separate benchmark computed on a
   different clock, used only to ask "how many genuinely high-level careers does this
   competition universe see?". It was never used to build the universe.
2. **The complement is eligibility loss, not misclassification.** The four missing
   Superstars are not errors; they simply never played six qualifying seasons inside the
   eight competitions — Kvaratskhelia (4), Undav (4), Dovbyk (2), Retegui (2). Reaching 100%
   would require four separate one-player league annexations, one of them a German third
   division, widening the competition band from 9.2× to 25.4× the Premier League's median
   world market-value rank.
3. **These are not the study's own class counts.** The study population's labels are
   `Q1`: 74 Superstars, 374 Elites, 1,653 Regulars on 2,101 players. The `Pop S`/`Pop E`
   columns of the published universe ladder (74 / 222) were computed under the Elite form
   current when the universe was chosen, and are retained only as the historical record.

---

## 3. Do the top five cover 100% of the Superstars?

**Yes for Superstars, in every population tested — and no, not for Elites.** The two must be
reported separately.

| Population | Class | n | ≥1 qualifying top-five season **anywhere** | ≥1 **inside RS6–10** |
|---|---|---:|---:|---:|
| `Q1` study population | Superstar | 74 | **74 (100.00%)** | **74 (100.00%)** |
| `Q1` study population | Elite | 374 | 373 (99.73%) | 371 (99.20%) |
| `Q1` study population | Regular | 1,653 | 1,322 (79.98%) | 1,144 (69.21%) |
| Reference benchmark | Superstar | 81 | **81 (100.00%)** | — |
| Reference benchmark | Elite | 294 | 289 (98.30%) | — |

Among the 74 `Q1` Superstars, 72 (97.3%) have **≥2** top-five seasons inside the outcome
window; the distribution of top-five outcome seasons is 1→2 players, 2→3, 3→15, 4→10, 5→44.

**The corpus-wide result is the strongest form of the claim.** Of **144,242** players with
*zero* qualifying top-five seasons in 2015/16–2025/26, evaluated on the most generous window
available (their entire qualifying senior career) and with every league-independent route
active (Ballon d'Or, Yashin, FIFPRO XI, Champions League, European Golden Shoe, worldwide
market value):

- **0** satisfy the Superstar definition;
- **12** satisfy the Elite definition — via `MV_ELITE` (9), `BDOR_YASHIN_LIST` (3),
  `SCORE_TOP5_ANY` (1).

This is an **empirical corpus result, not a theoretical impossibility**: the Superstar
criteria contain league-independent routes, so a zero-top-five Superstar is not structurally
forbidden. It simply does not occur.

The five reference Elites with no qualifying top-five season — Trubin, Çakır, Quiñones,
Livaković, Inácio — are the honest counter-examples on the Elite side, and the Elite claim
must be stated as 98.3–99.7%, never as 100%.

---

## 4. Does extending domestic outcome criteria to eight leagues change anything?

**It does. Claim B is refuted.** This is the one documented expectation that this
verification does not support.

### Experimental design

The eight-league eligible population (2,101), the research-season clock, the RS6–10 outcome
window, every threshold, every precedence and nesting rule, and every league-independent
criterion were held fixed. Only the set of leagues whose **domestic** achievements count as
outcome evidence was varied.

### Table B — career-outcome coverage

| Measure | Top-five domestic criteria | Eight-league domestic criteria | Difference |
|---|---:|---:|---:|
| Superstar classifications | 74 | **78** | **+4** |
| Elite classifications | 374 | **398** | **+24** |
| Regular classifications | 1,653 | 1,625 | **−28** |
| Players whose final class changed | 0 *(reference)* | **28** | **+28** |
| Players with additional eligible achievement evidence | 0 *(reference)* | **63** | **+63** |

Source: `t2b_claim_b.py`, `data/t2b_table_b.csv`. Migrations: 24 Regular→Elite,
4 Regular→Superstar. **No player loses a class and no criterion that fired under the frozen
definition stops firing** (0 lost evidence seasons, 0 lost criteria), so the extension is
strictly monotone and the 28 changes are all upward promotions.

### Additional eligible achievement evidence, by criterion family

| Criterion family | Players gaining | Player-seasons added |
|---|---:|---:|
| `CS_TOP2_80PCT` clean sheets | +39 | +45 |
| `GA15` goals + assists | +26 | +43 |
| `ASSIST_TOP5` | +23 | +30 |
| `SCORE_TOP5` | +8 | +12 |
| `GA25` | +7 | +10 |
| `ASSIST_LEADER` | +6 | +9 |
| `POTS` Player of the Season | +4 | +4 |
| `GA30` | +3 | +4 |
| `SCORE_LEADER` | +3 | +3 |

### The four Regular → Superstar promotions

All four turn on the **same single mechanism**: `POTS_T5_OR_UCL` is a *Primary* criterion,
and one Primary alone makes a Superstar. Extending it to the Eredivisie and Primeira Liga
promotes a domestic Player of the Season in those leagues to the same evidential weight as a
Premier League Player of the Season.

| Player | Pos | Decisive new evidence | Also gained |
|---|---|---|---|
| Dušan Tadić | FWD | Eredivisie POTS 2020/21 | assist leader ×3, G+A ≥30 ×2 |
| Luuk de Jong | FWD | Eredivisie POTS 2023/24 | scoring leader, G+A ≥30 |
| Otávio | FWD | Primeira Liga POTS 2022/23 | clean sheets ×2 |
| Sebastián Coates | DEF | Primeira Liga POTS 2020/21 | clean sheets ×2 |

### What could not be tested — and why +28 is a lower bound

A **complete** zero-change verification is impossible with the data this project holds. The
following could not be extended, and are reported as limitations, not as zeros:

| Not extendable | Why | Consequence |
|---|---|---|
| **The Championship, entirely** | 0 panel season rows, 0 team clean-sheet rows, no award file | The headline league of the input universe contributes **nothing** to the tested extension |
| **Team of the Season for NL / PT** | `02_team_of_the_season.csv` is top-five only; no such selection was collected | `T5_TOTS_2X` (Primary), `TOTS_ANY` (Secondary and Elite) untested |
| **The nine positional performance forms** | `k1_natural.pkl` percentile substrate covers the top five only (21,070 rows, 5 leagues) | The `PERFORMANCE` concept cannot be re-scoped |
| **Club final-standing / top-30% finish** | `top5_actual_league_standings_2015_2026.csv` is top-five only | `ESTABLISHED` branch B cannot be re-scoped |

So the honest statement is: **extending domestic outcome evidence to two of the three
additional leagues, for the subset of criteria where comparable data exists, already changes
28 final classes including 4 Superstars. The full eight-league figure can only be larger.**

A sensitivity variant that additionally counts domestic *participation* over the extended
universe (`n ≥ 2` target seasons) changes **29** classes (one more Elite, Justin Bijlow, via
the market branch) — so the result is not an artefact of where the participation gate is
drawn.

### A note on comparability of the extension data

The extension used `09_league_awards_EREDIVISIE_PRIMEIRA.csv`, which is methodologically
parallel to the top-five file: Top Scorer and Top Assists are `WYSCOUT_DERIVED` rankings in
both files, and Player of the Season is an `EXTERNAL_OFFICIAL_AWARD` in both. The extension
is therefore a fair test, not a loosening of evidence standards.

---

## 5. The academic justification for the asymmetry

Because the measured answer to Claim B is "it changes the labels", the asymmetry cannot be
defended as inert. It must be defended — and can be — on three grounds that the data
supports:

1. **Construct validity.** The outcome variable is meant to denote arrival at the top of
   European club football. A Primeira Liga Player of the Season is a real achievement, but
   equating it with a Premier League Player of the Season changes what the label *means*.
   The measured consequence is concrete: it would add Tadić, Luuk de Jong, Otávio and Coates
   to a 74-player Superstar class alongside Ballon d'Or and FIFPRO-XI winners, raising the
   Superstar rate from 3.52% to 3.71% by diluting the criterion rather than by finding new
   top-of-game careers.
2. **Non-circularity.** The Eredivisie, the Primeira Liga and the Championship supply
   predictors — 36.8% of the population starts its research-season clock there, and they
   contribute 3,309 RS1–5 input seasons. If the same competitions also supplied the evidence
   that the prediction was correct, the same competition would sit on both sides of the
   design: `Predictor ≠ OutcomeEvidence` would fail.
3. **Empirical sufficiency of the top-five anchor.** The restriction costs nothing in
   *recall of genuine top-of-game careers*: 100% of Superstars in both the study population
   and the 81-player reference benchmark have a qualifying top-five season, and 0 of 144,242
   zero-top-five players reach Superstar on the most generous window available. What the
   restriction excludes is strong *domestic* careers in strong-but-not-top-five leagues —
   which is exactly what it is designed to exclude.

Global, continental and worldwide evidence remains league-independent throughout: Ballon
d'Or, Yashin Trophy, FIFPRO World 11, Champions League awards, European Golden Shoe and
worldwide market-value ranking all count regardless of the player's domestic league. The
asymmetry is confined to *domestic* achievement evidence.

**What would we lose by restricting domestic outcome achievements to the top five?** Not
coverage of top-of-game careers — that is 100%. We lose 4 Superstar and 24 Elite labels that
would otherwise be awarded on Eredivisie and Primeira Liga domestic achievements, and we
accept that strong domestic careers in those leagues are recorded as Regular. That is a
deliberate, quantified, construct-driven exclusion, and 4.3.1 should say so.

---

## 6. Paragraph for Section 4.3.1 *(238 words)*

> The study deliberately applies different league scopes to its predictors and its outcome.
> Early-career observations are drawn from eight competitions — the European top five plus
> the Eredivisie, the Primeira Liga and the EFL Championship — whereas domestic
> achievement-based outcome criteria are restricted to the top five. The input decision is
> driven by coverage. Restricting inputs to the top five yields 1,324 eligible players and
> captures 73 of 81 benchmark Superstars (90.1%) and 222 of 294 benchmark Elites (75.5%);
> the eight-competition universe yields 2,101 eligible players and captures 77 of 81
> Superstars (95.1%) and 248 of 294 Elites (84.4%). The three additional leagues recover
> four benchmark Superstars (Grimaldo, Vítor Ferreira, Raya, Olise), supply the first
> observed qualifying season for 36.8% of the population, and give 435 players earlier
> observed early-career seasons; for 332 players they are the only source of early-career
> observation. The outcome decision is driven by construct validity rather than by coverage.
> Every Superstar in the study population, and every Superstar in the 81-player benchmark,
> has at least one qualifying top-five season, and no player among the 144,242 with no
> qualifying top-five season satisfies the Superstar definition on their entire senior
> career. Extending domestic outcome evidence to the Eredivisie and the Primeira Liga would
> promote 28 players, four of them to Superstar, entirely through domestic
> Player-of-the-Season and production criteria. The restriction is therefore an intentional
> definition of what the outcome denotes, not a coverage limitation.

---

## 7. Provenance of every principal result

| Result | Recomputed? | Script | Inputs | Numerator / denominator |
|---|---|---|---|---|
| 1,324 eligible, top five | **yes** | `t1_input_universe.py` | `e0_season_rows.pkl` | ≥6 qualifying seasons in 5 leagues |
| 2,101 eligible, eight leagues | **yes** | `t1_input_universe.py` | `e0_season_rows.pkl` | ≥6 qualifying seasons in 8 leagues |
| 90.1% / 75.5% | **yes** | `t1_input_universe.py` | + `d2_state.pkl` (`REF`) | 73/81, 222/294 |
| 95.1% / 84.4% | **yes** | `t1_input_universe.py` | + `d2_state.pkl` (`REF`) | 77/81, 248/294 |
| 4 recovered Superstars, by name | **yes** | `t1_input_universe.py` | `e0`, `d2` | set difference |
| 435 / 106 / 777 / 332 / 883 | **yes** | `t1c_decompose.py` | `e0`, `d2`, `verify_q1_player_level.csv` | first-season comparison |
| Championship 40 / 30 / 68 | **yes** | `t1b_reconcile.py` | `e0`, `d2` | replicates `e1_competition_universe.py` |
| RS1 league shares (36.8%) | **yes** | `t1c_decompose.py` | `e0` | first qualifying season's league |
| 74/74 Superstars with a top-five season | **yes** | `t2a_claim_a.py` | `verify_q1_player_level.csv`, `e0` | 74/74 anywhere, 74/74 in RS6–10 |
| 373/374 Elites | **yes** | `t2a_claim_a.py` | same | 373/374 |
| 144,242 / 0 / 12 | **yes** | `t2a_claim_a.py` | `e0`, `labels_state.pkl`, `mv_world_index_v2.pkl`, `team_clean_sheets.csv`, `panel_player_seasons.csv` | replicates `f1_final_population.py` |
| `Q1` control 74/374/1,653, 0 diffs | **yes** | `t2b_claim_b.py` | `g0_evidence.pkl`, `h1_state.pkl`, `k1_natural.pkl`, `j1_state.pkl`, `classlib.py` | 2,101 players |
| Table B: +4 S, +24 E, 28 changed, 63 with new evidence | **yes** | `t2b_claim_b.py` | + `09_league_awards_EREDIVISIE_PRIMEIRA.csv`, `panel_player_seasons.csv`, `team_clean_sheets.csv` | 28/2,101 |
| The four promotions and their routes | **yes** | `t2c_detail.py` | same | per-player criterion trace |
| Monotonicity (0 losses) | **yes** | `t2c_detail.py` | same | 0 lost seasons, 0 lost criteria |
| Championship / TOTS / metric / standings limits | **yes, as absence** | `t2b_claim_b.py` | league counts of each substrate | 0 rows |
| U1 / U2 ladder rows, league comparability bands (6.5×, 9.2×) | **located, not recomputed** | — | `FINAL_POPULATION_DEFINITION.md` §11 | — |

### What could not be verified

- Any domestic Championship achievement criterion, in any form. No substrate exists.
- Eredivisie / Primeira Liga Team of the Season. No such selection was collected.
- The re-scoping of the nine positional performance forms and of club final-standing
  evidence. Both substrates are top-five only.
- The market-value comparability multipliers (6.5×, 7.3×, 9.2×, 13.0×) and the normalization
  shift percentages in the published league-comparability table were read from the
  authoritative document and not independently recomputed; they are not load-bearing for any
  claim in this report.

---

## 8. Recommendation for the manuscript

1. Keep the asymmetry. All three justifying grounds in §5 hold.
2. **Do not write that extending domestic outcome criteria to eight leagues changes
   nothing.** It changes 28 labels including 4 Superstars, and the claim would be falsifiable
   from this project's own data.
3. State the 95.1% / 84.4% figures as *benchmark coverage of an external reference group*,
   with the 81 / 294 denominators given explicitly, and never as accuracy.
4. State the Superstar top-five result as 100% with its population and window named, and the
   Elite result as 99.2–99.7% — not as 100%.
5. Describe RS1 as the first qualifying season **inside the competition universe**, never as
   the player's professional debut. 15.8% of the population has no qualifying top-five
   season at all, and the eight-league clock is explicitly not an all-senior career clock.
