# Phase 2 — classical Professional Level Index: summary

> **Updated 2026-12-23 (D17): refrozen, `classical_sha256 = 68bd05f42e02ee12ccb562137fbb11ce5294191e27f7e5f51f420b3c9705525d`.** Goalkeepers now use tier
> offsets (C1) instead of league offsets (C3), which rested on too few league changers. Outfield scores are identical to
> the 2026-12-18 freeze. The text below describes that first freeze (`_v1_archive_before_gk_fix/`); its goalkeeper
> medians, anchors and hash are superseded. Goalkeeper scores remain low-resolution and are reported separately.

**Status: frozen 2026-12-18.** `classical_sha256 = 2a26ff9cf000e480cb851bfe2a278d27350a5ea9fc48b4fad951faae19962e94`
(see `FREEZE.json`). Evaluation-partition rows were scored only after the freeze and have not been inspected.

Every choice is in `CLASSICAL_DECISIONS.md` (D1–D16 decisions, F1–F2 implementation corrections), each
recorded before the result it governs. Code: `pli/classical/`. Each step folder has a `STEP_2_x_REPORT.md`.

## The index

```
raw metrics ─2.1→ transformed (logit / log / sqrt), oriented
            ─2.2→ capped, z within (league, season, position), 3 GK / 8 outfield formative blocks
            ─2.3→ empirical-Bayes shrinkage by minutes (block reliability R(m) = m/(m+k))
            ─2.4→ + league × period strength offsets (C3, first-difference model on player moves)
            ─2.5→ weighted composite (W2 football-prior weights)
            ─2.6→ monotone 0–100 mapping, anchored on calibration rows, 90% interval
```

## Selected configuration and why

| choice | selected | evidence (dev-holdout players) |
|---|---|---|
| competitive context | **C3** league × period offsets | mover error 0.114 vs 0.156 with no adjustment (C0), 0.117 tier-only (C1), 0.130 characteristics (C2); C4 (C3+C2 blend) 0.112 was within the 2% tie margin, so the simpler C3 was kept |
| weights | **W2** football prior | highest stayer persistence (0.709, tied with reliability weights); the correlation-adjusted W3 was 0.671 |
| robustness | — | 500 random weight perturbations: median rank correlation with the selected composite 0.97–0.99 |

## Key findings

1. **League strength is real and large.** Moving to a stronger league lowers within-league scores; tier 1
   vs tier 8 ≈ 1.6–1.9 within-league SD for progression/circulation, ≈ 1.2 for forward finishing. 55–98%
   of the raw effect survives conditioning on age, minutes and pre-move form; up- and down-move estimates
   agree in sign and broadly in size; composition explains 4–39% of the offsets.
2. **Outfield blocks are formative, not reflective** (CFA CFI 0.44–0.50; partly volume vs efficiency).
   Reported, not used to re-draw the blocks (§4.3).
3. **Reliability:** median block R = 0.55 at 900 minutes, 0.71 at 1,800.
4. **Score gradient by tier** (median, dev + calibration): outfield ≈ 64 at tier 1 → ≈ 41 at tier 8,
   with wide overlap between tiers — the index differentiates players, not only leagues.
5. **Interval width** (90%, calibration rows, ≥2,700 minutes): MID ≈ 10, FWD ≈ 14, DEF ≈ 20 points.

## Limitations to state in the write-up

- **Goalkeepers are low-resolution.** Shot-stopping metrics (save rate, prevented goals) have almost no
  season-to-season signal (year-to-year r ≈ 0.06 even at 1,800+ minutes), so that block is shrunk almost
  to its prior; the GK index rests mainly on command of area and distribution, its tier gradient is weak
  (median 53 at tier 1 vs ≈ 41–43 at tiers 5–8), its anchors are close together, and its 90% intervals are
  ≈ 50 points wide. GK results should be reported separately and with this caveat.
- **52 goalkeeper player-seasons are unscored** — no goalkeeper metric is populated in the source.
- **No team-strength conditioning** in the context model — no non-circular measure exists in the data.
- **C4 for goalkeepers** collapses onto C2 (too few GK movers for C3 to carry weight) — relevant only if
  C4 is revisited.

## Outputs

| file | content |
|---|---|
| `2.7/PLI_CLASSICAL.parquet` | **the frozen index**: 427,558 player-seasons — latent, SE, score 0–100, 90% interval, 8/3 adjusted block scores, freeze hash |
| `FREEZE.json` | parameter, code and output hashes |
| `2.1/` | indicator spec (transform, direction), transformed values |
| `2.2/` | block map, caps, standardisation cells, block scores, CFA/EFA evidence |
| `2.3/` | reliability constants, prior means, shrunk blocks |
| `2.4/` | league × period offsets (C1–C4, SEs), diagnostics |
| `2.5/` | weights for 5 schemes, metrics for 25 configurations, perturbation, `SELECTED.json` |
| `2.6/` | anchors, development + calibration scores |
