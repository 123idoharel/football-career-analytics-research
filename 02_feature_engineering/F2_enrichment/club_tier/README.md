# Club Tier — shared historical club-context resource

**Status: FINAL, AWAITING APPROVAL FOR INTEGRATION.**
Read **[`CLUB_TIER_METHODOLOGY.md`](CLUB_TIER_METHODOLOGY.md)**.

The resource is standalone at `data/club_tier.parquet`. **It is not attached to any shared dataset,
the input specification is unmodified, and no feature engineering has begun.**

## What it is

One authoritative **`club_tier` ∈ {1,2,3,4}** per **(club, season, competition)**, all 131
competitions, 2015–2025. Clubs are ranked within their competition-season on squad market value —
or, where valuation coverage is insufficient, on gate-validated goal difference, or as a last
resort on goals scored — averaged over the window **{S−1, S, S+1}**, and cut at
**15 / 25 / 30 / 30 per cent**.

| | |
|---|---|
| Cells / with a tier | 21,711 / **21,571 (0.9936)** |
| Club references across all 32 datasets | 1,242,142, **all resolving**, **0.9980 tiered** |
| **Complete observations** (every required reference tiered) | **370,398 / 372,761 = 0.9937** |
| Discrimination (tier 1 → 4 goal difference per match) | +0.742 / +0.287 / −0.125 / −0.483, **gap 1.225** |
| Persistence (tier unchanged / within one) | **0.7051 / 0.9802** |
| Validation | **c02 14/14 checks · c03 67/67 assertions** |

## Read this before using it

1. **It is retrospective — it uses subsequent-season information, by design.** The window is
   centred on S, so a 2019 tier may draw on 2020–2021, and 83% of cells average more than one
   season. The tier describes standing rather than forecasting it, and is **not valid as a
   point-in-time forecasting input** without a separate temporal review. A strictly point-in-time
   variant would need a backward-only rebuild.
2. **Goalkeeper defensive fields are non-null and WRONG in 13.7% of competition-seasons** — a
   keeper with 3,245 minutes over 36 matches recorded as facing 3 shots and conceding 0. A null
   check does not protect you. Goals *scored* are sound everywhere, which is why they serve as the
   last-resort measure.
3. **Club display names collide across countries, and league tier alone will not separate them.**
   37 names span two or more countries (533 cells); for six of them two countries sit at the *same*
   league tier, and 174 adjacent-season candidate pairs are same-tier across countries. `s01_spells`
   has no club key. The build therefore applies a **hard country filter** from
   `professional_level/HANDOVER_SAGI/reference/leagues.csv` (131/131 competitions, league tier
   agrees 131/131) before tier proximity. **Normalise "China PR" → "China"** or 22 Chinese club
   names lose their windows.
4. **Two strata are weaker and are labelled in `strength_measure`:** the 272 `value_low_coverage`
   cells (tier 1 averages −0.076 goal difference against tier 4's −0.678) and the 275
   `goals_scored` cells (monotone, but persistence 0.5217 against 0.7051 resource-wide).

## Layout

```
CLUB_TIER_METHODOLOGY.md   the built resource: method, validation, coverage   <- read this
CLUB_TIER_PROPOSAL.md      the prior investigation that led to the design
data/club_tier.parquet     the resource (also .csv), 21,711 x 12
scripts/c00_threshold.py   establishes the valuation-coverage threshold
scripts/c04_identity.py    club-identity evidence (country mapping, name collisions)
scripts/c01_build.py       builds the resource
scripts/c02_validate.py    14 checks + mapping and complete-row coverage over all 32 datasets
scripts/c03_verify.py      67 assertions re-deriving every documented figure
scripts/x01..x05           the earlier investigation
evidence/                  .txt logs, .csv tables
```

Run from the **repository root** with `python -X utf8 -W ignore -I <script>`, in order
`c00 → c04 → c01 → c02 → c03`. `c02` and `c03` exit non-zero on failure — run both after editing
the methodology document.

## Environment notes

- `-I` ignores `PYTHONPATH`; each script bootstraps its own `sys.path`.
- Windows `MAX_PATH` is 260 — keep new filenames in this tree short.
- Assert row-count preservation on every join between a `(club, season)` table and a
  `(comp, season, club)` frame; that mistake produced three separate corrections in the earlier
  investigation.
- Patch these scripts with the Edit tool, not with a Python string-replace helper: a replace whose
  anchor does not match fails **silently**, and two such patches were lost that way.
