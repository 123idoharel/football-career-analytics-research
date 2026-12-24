# Phase 3 — LLM Professional Level Index: status

> **Updated 2026-12-23: superseded by a rerun, `llm_sha256 24985fd1...`.** The rerun used the researcher's own reference
> ratings for E1 (L22-L24); rule L15 then selected **baseline**, which shows no reference profiles (L26). Current results:
> `3.4/`, `3.5/`, `3.6/` reports. The text below describes version 1 (`_v1_archive_claude_refs/`).

**Status: FROZEN 2026-12-21 — `PLI_LLM.parquet`, `llm_sha256 eaee1a97a12e3ac6…` (`LLM_FREEZE.json`).**
Configuration **E1** (24 reference profiles), model `claude-haiku-5-5` (cheapest model — researcher decision, declared
deviation from §6.8, L19), prompt v2, effort medium, 2 passes averaged. Decisions: `LLM_DECISIONS.md` (L1–L20).
Code: `pli/llm/`. Four positional groups (L1). Classical counterpart: v1 (`PL_CLASSICAL_DEVELOPMENT_STEP/`,
`classical_sha256 2a26ff9c…`) — never read by this phase (§5). Total API cost ≈ $6.3.

## Steps (methodology §11.1, steps 14–19)

| step | content | result |
|---|---|---|
| 3.1 | reference profiles: shortlist (1,440) → rule-based selection (L8) → ratings → `REFERENCE_PROFILES.json` | 96 profiles; ratings provisional (Claude, L10) |
| 3.2 | prompts (baseline, E1, E2, combined), output schema, firewall / economic-leakage gate | `pli/llm/prompts.py`, prompt v2 |
| 3.3 | pilot, 9 checks → `3.3/PLI_PILOT_REPORT.md`, `3.3/GATE.json` | v1 failed (L18); v2: schema, leakage, 24 refs pass; scale, repeatability, Haiku–Sonnet fail → Haiku kept (L19) |
| 3.4 | baseline / E1 / E2 on 1,200 configuration-development obs, 2 passes, rule L15 | **E1** selected (ICC 0.953, ρ 0.421); E2 not beneficial (neighbour gap +1.35) |
| 3.5 | evaluation sample 5,634 obs × 2 passes (`3.5/EVAL_SCORES.csv`) | 100% schema-valid; two-pass ICC 0.949; 1 leakage hit = false positive ("e*valuation*") |
| 3.6 | consistency (250 × 5), recognition probe, freeze | repeat ICC 0.942, MAD 1.16, Spearman 0.927; recognised-and-correct 0.43% |

## Key figures

- **Scores** (0–100, mean of 2 passes): mean 42.9, SD 7.3, IQR 38–47.5, range 20–76.
  Tier means T1 48.8 → T2 47.3 → T3 44.8 → T4 43.8 → T5 42.2 → T6 41.2 → T7 39.5 → T8 35.3 (monotone).
  Group means GK 45.3, MID 43.7, DEF 42.9, FWD 40.2.
- **Consistency (§9.1a)**: ICC 0.942 overall; weakest tier 7–8 (ICC 0.849, Spearman 0.786). Self-reported confidence
  does not predict repeat spread (ρ −0.02).
- **Recognition (§6.2)**: model believes it recognises 2.8% (tier 1: 19%); correct guess 24 / 5,634 (tier 1: 2.8%).
  Correctly recognised players score +5.2 above their position × tier mean — a small, flagged inflation; the
  `llm_recognition_correct` column allows a sensitivity analysis without them.

## Limitations to report

1. Haiku 5.5 instead of Sonnet 5.5 (L19): compressed scale (Sonnet pilot mean 47.5 vs Haiku 41.6), Haiku–Sonnet
   ρ 0.70 in the pilot.
2. Reference ratings are Claude's provisional ratings (L10, L17); researchers' own ratings (`3.1/RATING_R1/R2.xlsx`)
   would supersede them and require re-running 3.4–3.6.
3. Neighbour-deviation criterion in L15 rises mechanically with score spread, penalising configurations that use more
   of the scale (affected E2's exclusion).

## Outputs

| file | content |
|---|---|
| `PLI_LLM.parquet` (also `pli/data/`) | 5,634 evaluation player-seasons: score, pass scores, confidence, reasoning, recognition flags |
| `LLM_FREEZE.json` | hashes of code, references, gate, selection, output |
| `3.1/` | shortlist, selection workbook, reference key (with names), Claude ratings, `REFERENCE_PROFILES.json` |
| `3.3/` | pilot scores, checks, report, gate (`pilot_v1/` = archived failed pilot) |
| `3.4/` | configuration scores, metrics, per-cell metrics, `SELECTED.json`, report |
| `3.5/` | evaluation scores (all calls), report |
| `3.6/` | consistency scores and metrics, recognition probe, report |
| `pli/llm_calls/` | raw API request / result logs per run |
