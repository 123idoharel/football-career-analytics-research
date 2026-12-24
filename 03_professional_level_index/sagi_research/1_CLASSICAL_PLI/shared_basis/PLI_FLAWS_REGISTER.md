# PLI article: flaws register

**Baseline review: 2026-12-23.** Compares `PLI_ARTICLE/PLI_article.html` and the work behind it with the
approved plan: `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` ("the plan"), `DATA_CONSTRUCTION.md`, `README.md`.

At the baseline **every flaw below is OPEN**. This file lists what was wrong and what counts as fixed.

| baseline file | sha256 (start) |
|---|---|
| `PLI_ARTICLE/PLI_article.html` | `b9b991c9340b5500` |
| `PL_LLM_DEVELOPMENT_STEP/3.1/REFERENCE_PROFILES.json` | `ef1e2254f30040cd` |
| `PL_LLM_DEVELOPMENT_STEP/PLI_LLM.parquet` | `8c7a1ba687cf2c62` |
| classical index (`PL_CLASSICAL_DEVELOPMENT_STEP/FREEZE.json`, `classical_sha256`) | `2a26ff9cf000e480` |

**Short paths used below:** `2.x/`, `_v2_archive/` and D/R/A decisions are in `PL_CLASSICAL_DEVELOPMENT_STEP/`;
`3.x/` and L decisions are in `PL_LLM_DEVELOPMENT_STEP/`; `4.x/`, `5.x/` and E decisions are in `PL_EVALUATION_STEP/`.

---

## Instructions for the reviewing agent

1. **Review only.** Do not edit the article, data, code or this register. Do not call any paid API.
2. **Check the evidence yourself.** Do not accept a flaw as fixed because a log, summary or the article says so.
   Open the data or code named under "Check", and recompute the number where one is given.
3. Numbers below describe the baseline. After a rerun, LLM numbers should change: compare the article with the
   **current** data, not with the baseline values. Baseline outputs may have been moved to an archive folder.
4. Read the article text from the HTML, and confirm that the PDF was regenerated and says the same.
5. Give each flaw one verdict:
   - **FIXED**: every "Fixed when" condition is met.
   - **DISCLOSED**: the deviation remains, but the article states it plainly. Accept this only where the flaw's
     "Fixed when" allows disclosure.
   - **PARTIAL**: some conditions are met. Say which are not.
   - **NOT FIXED**.
   - **CANNOT VERIFY**: say what is missing.
6. Look for **new** problems caused by the fixes: numbers that disagree between abstract, text, tables, figure
   and conclusion; old LLM values left in the text; conclusions that no longer follow from the results.
7. If you think a flaw listed here is itself wrong, say so and show the evidence.
8. Report a table (`ID | verdict | evidence | what remains`), then new problems, then an overall answer:
   are all flaws FIXED or validly DISCLOSED?

---

## A. Major flaws

### F1. The LLM's reference scores follow a formula, not independent human ratings
- **Plan:** §7.2.2 Stage 3: two researchers rate independently. §7.2.3: the selection percentile "does not
  decide the score". §7.2.2 Stage 2: the researchers choose the profiles manually.
- **Found:** Claude rated all 96 profiles using a tier baseline (T1 about 68 to T8 about 39), about -6 for the
  weak slot and about +10 for the strong slot (`LLM_DECISIONS.md` L10). Tier + slot explain **98.9%** of the
  variance in the scores. Claude had seen the player names, so the rating was not fully blind. Profile selection
  was automated (L8). The article says only that the ratings are "provisional ratings produced by Claude".
- **Check:** `3.1/RATING_CLAUDE_RANKED.csv`: regress `score_claude` on tier and slot dummies, R². For the new
  ratings use `RATING_R1.xlsx`, `RATING_R2.xlsx`, `RATING_COMPARISON.xlsx`, `RATING_AGREEMENT.csv` and
  `REFERENCE_PROFILES.json` (both copies: `3.1/` and `pli/data/`).
- **Fixed when all hold:**
  1. All 96 profiles have separate scores from two human raters; gaps above 5 points were resolved or replaced.
  2. `REFERENCE_PROFILES.json` holds both ratings and the final score, and is not marked provisional.
  3. E1 was really rerun with the new scores. Check that `pli/llm_calls/config_E1/requests.jsonl`,
     `evaluation/requests.jsonl` and `consistency_probe/requests.jsonl` contain the new reference scores.
     **Known trap:** `api.run_batch` returns an existing `results.jsonl` without calling the API, so a rerun
     without archiving the old runs silently reuses the old results.
  4. References are still ordered by tier, then weak/typical/strong. **Known trap:** at baseline,
     `step3_1c_merge_ratings.py` sorts them strong/typical/weak.
  5. Configuration selection, evaluation, consistency and freeze were rerun, and all of §9 was recomputed
     on the new freeze. If the selected configuration is no longer E1, conditions 3 and 4 apply to the
     configuration-selection run only.
  6. The article reports rater agreement, the automated profile selection, and the tier + slot R² of the new
     scores. The R² is descriptive: it has no pass threshold, because tier should legitimately matter.
  7. The article says the rerun came **after** the first evaluation and market-value results were known.
- Human ratings by only one person: PARTIAL at best.

> **Note added 2026-12-23, after the fixes (the text above is unchanged).** One researcher rated all 96 profiles; the
> second did not. The ratings are therefore still not what the plan asked for, and conditions 1, 2 and the rater
> agreement in 6 are not met. When configuration selection was rerun with these ratings, the rule chose the
> **baseline**, which shows the model no reference profiles, so no reference score enters the final index. The ratings
> still influenced which configuration was selected. The reviewer decides the verdict. Evidence: `LLM_DECISIONS.md`
> L22-L27, `3.1/REFERENCE_KEY_completed.csv` (raw), `3.1/RATING_R1_NORMALIZED.csv`, `3.4/`, and the request files in
> `pli/llm_calls/`.

### F2. "The LLM leans more on tier" is presented as a trait of the LLM route
- **Plan:** §6 (a controlled comparison of configurations), §6.5, §9.2.
- **Found:** it depends on the configuration. Variance explained by tier (η²) on the 1,200
  configuration-development observations: baseline 0.276, **E1 (chosen) 0.320**, **E2 (rejected) 0.154**,
  classical 0.188 on the same observations. The article does not report this. The formula-based references (F1)
  may also have contributed.
- **Check:** `3.4/CONFIG_SCORES.csv` (mean of two passes per observation) joined to tier; one-way η².
- **Fixed when:** η² by configuration is reported from the current data, and the claim is limited to the
  configuration used wherever it appears (abstract, results, discussion, conclusion).

### F3. The classical scale is pinned to population percentiles, but the article denies it
- **Plan:** §2.5(d): the scale is not pinned to population quantiles. §7.1: no distributional requirement;
  anchor on the qualitative definition.
- **Found:** decision D16 and `2.6/MAPPING.csv` fix the 5th percentile at 30, the median regular at 52.5, the
  median tier-1 regular at 67.5 and the 99th percentile of tier-1 regulars at 90. Article §3.1 says "No target
  distribution is imposed". Raw-scale comparisons between the indices (means, SDs, Bland-Altman) partly reflect
  this choice.
- **Fixed when either:** (a) the mapping is rebuilt without population-quantile anchors, then refrozen and
  re-evaluated; **or** (b) DISCLOSED: the false statement is removed, the four anchors are called a deviation
  from the plan, and the article says that raw-scale differences partly reflect the mapping.

### F4. Cost decided the model, and the failed pilot checks are only partly reported
- **Plan:** §10.2: "cost must not decide the model question". §6.8 and §10.1: pilot criteria.
- **Found:** Haiku was kept for cost after failing the Sonnet agreement check (0.70, needs 0.90); the article
  says this. It does not say that the **revised** pilot also failed repeatability (Spearman 0.874, needs 0.90)
  and triggered the scale-use warning (IQR 8, trigger below 10). It reads as if the revised prompt solved the
  pilot's problems.
- **Check:** `3.3/PLI_PILOT_REPORT.md`, `LLM_DECISIONS.md` L18-L19.
- **Fixed when either:** (a) the main runs use the model the criteria call for; **or** (b) DISCLOSED: all three
  missed criteria are reported with values, and the cost decision is called a breach of the plan's rule.

### F5. Award results were seen before the final classical version was chosen
- **Plan:** §9.6: awards must not influence construction, calibration or configuration selection.
- **Found:** v1 (four groups) was frozen on 2026-12-18. An eight-group v2 was then built and frozen, and both
  were compared on awards on 2026-12-20 (`_v2_archive/2.8/`). The researchers returned to v1 later that day
  (A1-A3). The log gives no award-based reason, and v1 reproduces its original freeze. The article never
  mentions v2 or this order of events.
- **Fixed when:** DISCLOSED: the article states that v2 existed, that both versions were compared on awards
  before v1 was finally chosen, and why v1 was chosen. The order of events cannot be undone.

### F6. The classical goalkeeper index is not usable across leagues, but is pooled into the headlines
- **Plan:** §1.1 (comparable across leagues), §12.3. The project's own log (R1) says to report goalkeepers separately.
- **Found:** goalkeepers in the Uzbek Super League (tier 6) average **99.2**, against 57.0 in tier 1. Of 455
  goalkeeper scores of 90 or more, 267 are in tier 6 and 9 in tier 1. η² is 0.52 by competition but 0.03 by tier.
  The article mentions the weakness, but not the 99.2 mean or the counts of 90+ scores. Without goalkeepers,
  the Spearman agreement between the indices rises from 0.52 to 0.60 on the core sample (0.51 to 0.59 on all
  5,633 pairs).
- **Check:** `2.7/PLI_CLASSICAL.parquet`, goalkeepers, by competition and tier.
- **Fixed when either:** (a) the goalkeeper index is rebuilt and refrozen, the extreme league means are gone, and
  the article says the rebuild came after the results were known; **or** (b) DISCLOSED: goalkeepers are reported
  separately, headline results are also given without them, the extreme values are shown, and the article says
  the classical goalkeeper score should not be used to compare leagues.

---

## B. Incorrect or misleading statements

### F7. "Offsets estimated from 73,694 league switches"
- **Found:** 73,694 is the plan's count for the whole population (§4.4). The offsets were fitted on the dev-fit
  players only: about **29,700** movers (DEF 11,771; MID 8,047; FWD 7,878; GK 2,008).
- **Check:** `n_movers` in `2.4/CONTEXT_DIAGNOSTICS.csv` (take one value per position, do not sum over blocks).
- **Fixed when:** the abstract, §3.2 and Table 1 give the number actually used.

### F8. "Between 55% and 98% of the raw effect survived"
- **Found:** four of 27 blocks are below 55%: GK shot-stopping 5%, DEF discipline 40%, DEF finishing 45%,
  MID discipline 52%.
- **Check:** `share_surviving_conditioning` in `2.4/CONTEXT_DIAGNOSTICS.csv`.
- **Fixed when:** the full range is given, or the range is limited to named blocks and the exceptions are stated.

### F9. Table 1 overstates the inputs of the classical index
- **Plan:** §4.8: both approaches receive the minutes distribution across positions.
- **Found:** the classical code never uses position shares. Age enters only as a covariate when league offsets
  are estimated. Many approved metrics are read but not scored ("descriptors"): 15 of 71 DEF, 15 of 71 MID,
  16 of 68 FWD, 11 of 21 GK.
- **Check:** search `pli/classical/*.py` for position-share columns; `(descriptor)` rows in `2.2/BLOCKS.csv`.
- **Fixed when:** Table 1 and §3.2 state the real inputs and the number of scored metrics, and the missing
  position shares are named as a deviation (or are actually used).

### F10. "All 24 award rows ... fall in the top 10% ... under both indices"
- **Found:** false for the classical index: it is 23 of 24 (Mendy 2020 is at the 56th percentile, as the next
  sentence of the article says). The 24 rows cover only 14 different players.
- **Check:** `4.6/AWARD_ROWS.csv`, evaluation rows.
- **Fixed when:** the count is correct for each index, and the number of distinct players is given.

### F11. Player recognition is under-reported
- **Plan:** §6.2 and §9.1: report how often the model *believes* it recognises a player, and whether recognition
  goes with higher scores.
- **Found:** the article gives only correct guesses (0.43%). It omits that the model believed it recognised 2.8%
  of players (**19% in tier 1**), that believed-recognised players score about **4.0 points** above their
  position-and-tier mean, and correctly recognised ones about 5.2.
- **Check:** `llm_believes_recognises`, `llm_recognition_correct` and `score` in `PLI_LLM.parquet`.
- **Fixed when:** belief rate (overall and tier 1), correct rate and score inflation are all reported, and the
  claim that recognition "is not driven by identity" is softened to match.

### F12. "All were specified before any statistic was computed"
- **Found:** the planned (league, season, position) cells were empty in the core sample, so other cells were
  used after the fact (`EVAL_DECISIONS.md` E13).
- **Fixed when:** the article says the planned cells were empty and which cells replaced them.

### F13. Table 2 and the abstract mix samples and weighting
- **Plan:** §8.6: population-level statements use the sampling weights.
- **Found:** the table is titled "on the shared evaluation sample", but the classical η² of 0.17 is from the full
  population while the LLM's 0.32 is from the weighted core. The like-for-like classical value is 0.16. The means
  and SDs (50.6/14.0 and 42.9/7.3) are unweighted over all 5,633 pairs; the weighted core values are 47.8/12.7
  and 41.1/5.8.
- **Check:** `4.2/VARIANCE_DECOMPOSITION.csv`, `4.2/DIST_OVERALL.csv`.
- **Fixed when:** compared values come from the same sample and weighting, or each is labelled.

---

## C. Methods that differ from the plan and are not disclosed

### F14. The classical version was selected on other criteria
- **Plan:** §11.1 step 13: select on §9.1(b), §9.2 and §9.4 evidence.
- **Found:** league context was selected on mover error and weights on season-to-season persistence (D15). The v2
  log (V8) calls the persistence rule a "construct-validity failure" because it rewards stable, style-driven
  blocks. The article presents persistence as the reason for the weights. The chosen weights also tied with
  reliability weights (0.709 each).
- **Check:** `2.5/STEP_2_5_REPORT.md`; `_v2_archive/CLASSICAL_DECISIONS.md` V8.
- **Fixed when:** the article states the deviation, its reason, the tie and the known weakness of persistence.

### F15. Transfer model: role is not controlled for, and composition is not reported
- **Plan:** §4.4.1: condition on age, role, team strength, form and minutes. §4.4.2: report the composition share.
- **Found:** role is not conditioned on and this is not stated (team strength is). Composition explains 4-39% of
  the offsets and is not in the article. Tier offsets alone came close to the chosen model (mover error 0.117
  against 0.114), also unreported.
- **Check:** `2.4/STEP_2_4_REPORT.md`, `2.5/CONFIG_METRICS.csv`.
- **Fixed when:** all three are stated.

### F16. League offsets were estimated on unshrunk scores
- **Plan:** §4.5: the reliability treatment must come before context adjustment.
- **Found:** offsets are fitted on unshrunk block scores, weighted by noise variance, then added to shrunk scores (D13).
- **Fixed when:** the article states this and why, or the order is changed.

### F17. The same five-metric composite is used to build, select and judge the LLM
- **Plan:** allowed by §6.7 and §7.2.2, but it limits what §9.4 can show.
- **Found:** `CORE_INDICATORS` (`pli/config.py`) shaped the reference shortlist, served as a selection criterion
  for E1, and is the yardstick in §9.4. The classical route reported it but did not select on it.
- **Fixed when:** the article states this overlap where it reports the within-cell results.

---

## D. Missing limitations (plan §12.3)

### F18. Required limitations are absent
- **Found:** the article's limitations omit:
  1. role heterogeneity (the median midfielder plays his nominal position 41% of the time);
  2. hand-assigned tiers that stay fixed across a decade;
  3. lower-tier coverage that expands sharply until 2021;
  4. residual player identifiability;
  5. no comparability across positions;
  6. no index for players under 450 minutes.
- The plan also says the uneven external comparison (market-value coverage high at tier 1, low at tier 8)
  "belongs in the abstract". It is not there.
- **Fixed when:** all six are stated, and the abstract mentions the market-value coverage gap.

---

## Checked and found consistent with the plan

These should still hold after the fixes:
- Population: 427,558 scoreable player-seasons, 111,935 players, 131 competitions, 2015-2025.
- Metric sets: 21 / 71 / 71 / 68.
- Sample: 4,500 core players, equal across tiers, plus 300 trajectories; 5,634 observations.
- Partitions split by player; no evaluation player appears in development or among the references.
- For the baseline article, market value was read only after both indices were frozen. After an LLM rerun this
  can no longer be a blind test, see F1 condition 7.
- No classical output or economic data in the LLM prompts.

## Where the replaced versions are (added 2026-12-23)

- LLM version 1: `PL_LLM_DEVELOPMENT_STEP/_v1_archive_claude_refs/`, `pli/llm_calls/_v1_archive_claude_refs/`
- Classical index before the goalkeeper fix (D17): `PL_CLASSICAL_DEVELOPMENT_STEP/_v1_archive_before_gk_fix/`
- First evaluation, its code and the baseline article: `PL_EVALUATION_STEP/_v1_archive_before_refreeze/`

## Baseline summary

| ID | flaw | severity | can disclosure alone settle it? | baseline |
|---|---|---|---|---|
| F1 | formula-based reference scores | major | no | OPEN |
| F2 | tier reliance depends on configuration | major | no, needs numbers | OPEN |
| F3 | scale pinned to percentiles | major | yes | OPEN |
| F4 | cost decided the model | major | yes | OPEN |
| F5 | awards seen before final version choice | major | yes, only option | OPEN |
| F6 | goalkeeper index | major | yes, with separate results | OPEN |
| F7 | number of league switches | wrong statement | no, correct it | OPEN |
| F8 | share of effect surviving | wrong statement | no, correct it | OPEN |
| F9 | classical inputs | wrong statement | no, correct it | OPEN |
| F10 | award rows | wrong statement | no, correct it | OPEN |
| F11 | player recognition | incomplete | no, needs numbers | OPEN |
| F12 | pre-specification | wrong statement | no, correct it | OPEN |
| F13 | mixed samples and weights | misleading | no, correct or label | OPEN |
| F14 | classical selection criteria | undisclosed | yes | OPEN |
| F15 | transfer model gaps | undisclosed | yes | OPEN |
| F16 | order of shrinkage and offsets | undisclosed | yes | OPEN |
| F17 | shared composite | undisclosed | yes | OPEN |
| F18 | missing limitations | omission | yes | OPEN |
