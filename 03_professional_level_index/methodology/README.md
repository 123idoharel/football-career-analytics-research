# Professional Level Index — research handover package

**For: Sagi · From: Ido · 2026-12-18**

Everything needed to begin the Professional Level Index research from the `Combined Data_2026-09-01/`
directory you already have. **No processed performance dataset is included, by design** — the analysis
population is reconstructed from Combined Data using the documented rules, and verified against a
reconciliation gate.

---

## Start here

1. **`DATA_CONSTRUCTION.md`** — read this first. It specifies how to turn Combined Data into the analysis
   population: competition attribution, season conventions, player identification, spell construction,
   aggregation, positional mapping, eligibility. It ends (§9) with a **reconciliation gate**: the exact
   counts your rebuild must produce.
2. **`PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md`** — the approved methodology. What the index is, the two
   independent approaches, the evaluation design, and every settled research decision (§12.2).
3. **`reference/metric_sets.md`** — the approved raw metric sets and which columns to read.
4. Rebuild the population, check it against §9 of `DATA_CONSTRUCTION.md`, then begin.

---

## Contents

| path | what it is | why it is here |
|---|---|---|
| `DATA_CONSTRUCTION.md` | self-contained construction specification + reconciliation gate | the only way to rebuild the population correctly; three documented traps silently corrupt a naive rebuild |
| `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` | the approved PLI methodology | the research definition; both approaches, evaluation design, settled decisions |
| `reference/leagues.csv` | the 131 competitions: country, tier 1–8, screened counts, metric availability, MV coverage | the league scope and the hand-assigned tiers are research definitions and cannot be derived from the data |
| `reference/season_windows.csv` | file → competition → season → window, with `in_scope` | resolves competition and season from the filename; removes all ambiguity about the 2026 exclusion |
| `reference/identity_exceptions.csv` | 595 adjudicated identity decisions | the standard identification rule is in `DATA_CONSTRUCTION.md` §4.2; these 595 are the cases it cannot get right |
| `reference/metric_sets.md` | the approved metric sets: GK 21 / DEF 71 / MID 71 / FWD 68, with families, denominators, the three kinds of availability and measured data-quality findings | the shared professional information base both components read from Combined Data |
| `reference/metric_redundancy.csv` | the 31 within-group metric pairs with \|r\| ≥ 0.90 | the measured redundancy record; no metric is removed on these grounds |
| `awards/` | the **three global recognition lists** only — Ballon d'Or, FIFPRO World 11, European Golden Shoe — with their gaps, completeness counts and absence evidence, and a `README.md` | supplementary sanity check only (methodology §9.6); keyed on `Wyscout_id`, so the same identification rule applies. Per-league awards, Teams of the Season and Champions League awards are not used by the evaluation framework and are not shipped |

---

## The three traps

A rebuild that ignores any of these will look plausible and be wrong. All three are documented with
measurements in `DATA_CONSTRUCTION.md`.

| trap | consequence if missed |
|---|---|
| The `Competition` column is **not** the file's competition | discards 64% of the data |
| `Team` vs `Team within selected timeframe` | collapses mid-season transfers into one spell; the columns differ on 63.68% of rows |
| Negative `Wyscout id` values are **real players** | deletes roughly half the population |

---

## What is deliberately excluded

- **Processed performance datasets.** You have Combined Data; duplicating a derived panel would duplicate
  both the data and the preprocessing work.
- **The full identity crosswalk.** Replaced by a documented rule plus 595 exceptions — verified to
  reproduce the authoritative identification exactly, at 0.4% of the rows.
- **Operational Professional Level scores and derivatives.** Void for this research: not an input, not a
  baseline, not a comparator.
- **Market-value datasets.** `mv_end_eur` is read from Combined Data at the external-validation step only,
  after the index is frozen and hashed.

---

## Status

| item | status |
|---|---|
| League scope — 131 competitions, 79 countries, tiers 1–8 | settled |
| Positional groups and mapping | settled |
| Season conventions and competition attribution | settled |
| Player identification and exceptions | settled, verified exact |
| Aggregation scope — 131 competitions only, filtered before aggregating | settled |
| Eligibility criteria and population counts | settled, verified exact |
| Methodology — both approaches, evaluation design | approved |
| Position-specific raw performance metric sets | settled — **231 assignments, 81 distinct metrics** after the 2026-12-18 amendment; availability verified |

| Population reconciliation against `FEATURE_ENGINEERING_REVIEW.md` | settled — methodology §2.6.5 |
| LLM token and cost estimates | recomputed on the final sets — methodology §7.2.4, §10.2 |

**No blocker remains.** The package is complete and the research can begin.

---

## Changes on 2026-12-18

1. **Metric sets amended.** The six previously aggregation-only assignments are now regular input metrics:
   GK gains `Short / medium passes per 90` and `Vertical passes per 90`; DEF, MID and FWD gain
   `Duels per 90`; FWD also gains `Penalties taken`. **21 / 71 / 71 / 68 — 231 assignments, 81 distinct.**
   Every percentage denominator is now a member of its own set.
2. **Availability reported as three distinct concepts** — source-column, non-null and defined-value
   (methodology §4.2.2, `reference/metric_sets.md` §6.1, `DATA_CONSTRUCTION.md` §6.5.4). The ≥95% gate is
   the non-null measure and is satisfied everywhere; 11 percentage assignments are *defined* on fewer than
   95% of player-seasons, `Penalty conversion, %` on 27.9% of forward-seasons.
3. **Population reconciled** with the feature engineering document (methodology §2.6.5). 427,558 / 111,935
   stands.
4. **Token and cost estimates recomputed** on the final sets (methodology §7.2.4, §10.2).
5. **Awards reduced** to the three global recognition lists used by §9.6.
