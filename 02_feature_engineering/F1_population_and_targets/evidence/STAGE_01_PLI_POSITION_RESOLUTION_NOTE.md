# U8 — Position resolution: the Professional Level Index and the prediction population

**Prepared for the Stage 1 record, 19 December 2026. Approved under §1 of the final brief.**

This note documents a difference between two position-resolution procedures. It changes nothing.
**Sagi's handover package has not been modified** — it was opened read-only, and the evidence below was
produced by `investigation/k07_pli_exposure.py`, which reads and does not write.

The difference is **not** the competition-folding problem. U4 established that the Professional Level
Index is unaffected by that: it filters competitions before the file is read, aggregates at the
`(pid, season)` grain, has no club-season grain anywhere, and reads nothing from
`s06_club_seasons.parquet`. U4 is closed. What follows is a separate matter found while carrying out
that inspection.

---

## 1. What each procedure does

Both constructions resolve a player-season's positional group from `Primary position`, then from the
`Position` list. They differ in what happens when both fail.

### The Professional Level Index — carry the **latest** resolved group

`HANDOVER_SAGI/DATA_CONSTRUCTION.md` §7 states the rule:

> *"if still unresolved, **carry the player's own latest resolved group across his other seasons** (the
> career-carry rule)"*

and both reconstruction scripts implement it that way:

| file | line | code |
|---|---|---|
| `p01_pop.py` | 126 | `groupby('pid').pos.last()` over seasons sorted ascending |
| `p03_panel.py` | 163 | the same |

Sorted ascending, `.last()` returns the player's **final** resolved season. For a player-season early in
a career, the group therefore comes from a **later** season — in some cases several years later.

### Stage 1 — carry only from an **earlier** season

Stage 1 resolves the same two sources in the same order, and where both fail carries the group from the
player's **most recent earlier** resolved season only. Where no earlier season resolves, the group stays
missing and the observation is not admitted.

---

## 2. Why Stage 1 cannot use the documented rule

Stage 1's destination-performance objective predicts how a player performs **after** a transfer, from
information available at or before the transfer cutoff. A positional group carried from a future season
is information from after the cutoff: it can only be known once the later season has been played. Under
D1 of the approved corrections, the positional group must be resolved from pre-transfer information,
and §9 of the previous brief required the carry to be backward-only. Stage 1's figures reflect that.

This is a requirement of the prediction setting, not a defect in the PLI's own purpose. The Index is a
descriptive measure of competitive level, computed over a historical panel, where using a player's
career-long group is a defensible choice. Nothing here says the PLI is wrong for what it does.

---

## 3. The measured divergence

| | Professional Level Index | Stage 1 |
|---|---|---|
| carry direction | the player's **latest** resolved season | only an **earlier** resolved season |
| implementation | `groupby('pid').pos.last()` | most recent prior resolved season |
| player-seasons resolved by the carry | 363 of 587 (`DATA_CONSTRUCTION.md` §7: 587 unresolved, 224 remaining) | **132** |
| of those, carried from a **later** season | by construction, some are | **0** |
| eligible / scoreable player-seasons | **427,558** (`DATA_CONSTRUCTION.md` §8) | **427,327** |

**The divergence is 231 player-seasons** — 0.054% of the panel. These are player-seasons the PLI counts
as scoreable because a future season supplied the group, and that Stage 1 does not.

---

## 4. What this means in practice

**For the Professional Level Index: nothing needs to change.** The 231 rows are a rounding-scale
difference in a 427,000-row panel, they do not enter any competition-scope question, and the Index's own
methodology is internally consistent and correctly documented.

**For anyone reproducing either construction, two things follow:**

1. **A rebuild that follows `DATA_CONSTRUCTION.md` §7 as written will not reproduce Stage 1's eligible
   population.** It will produce 427,558 rows against Stage 1's 427,327. Neither is an error; they are
   answers to two different questions.
2. **The PLI's positional group for an early unresolved season is decided in part by a later season.**
   Any downstream use of the PLI that is itself time-sensitive — a feature computed as of a date, a
   backtest, or a prediction — should either resolve positions backward-only itself or verify that the
   231 divergent player-seasons do not reach its own population.

**If either becomes a problem for the Index's own users,** the change needed is a single line in each
script: replace `groupby('pid').pos.last()` with a backward-only carry, and update §7 and the §8
population table to match. **That change has not been made, and is not recommended here** — it is
recorded so the decision stays available to the PLI's owner.

---

## 5. Evidence

| artefact | what it holds |
|---|---|
| `investigation/k07_pli_exposure.py` | the inspection, read-only on the handover package |
| `investigation/out/k07_run.txt` | its full output, including the U4 closure |
| `investigation/out/k07_pli_evidence.csv` | the per-question evidence table |
| `validation/v03_source_level.py` check **P10** | asserts that Stage 1 carries **0** positional groups from a later season — 132 carried groups, all from an earlier season |
