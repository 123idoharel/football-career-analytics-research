# H2B SELF-AUDIT

**20 confirmations, 1 not confirmed.**

Each confirmation below was *verified* - by scanning the H2B source for forbidden operations, by recomputing E15 quantities and comparing them, by set-comparing the required coverage, by grepping the written documents for the facts that weaken the hypothesis, and by re-hashing every artefact of the frozen set. None was asserted.

## 1. Derived entirely from existing frozen results

| Check | Verdict | Evidence |
|---|---|---|
| H2B was derived entirely from existing frozen results | **CONFIRMED** | no model fitting, SHAP computation or prediction call appears in any H2B script; forbidden tokens found: none |
| every declared input exists and is an E07/E09/E14/E15 artefact | **CONFIRMED** | 5 of 5 inputs present |

## 2. The H2/E15 rules were followed consistently

| Check | Verdict | Evidence |
|---|---|---|
| the H2/E15 rules were followed consistently | **CONFIRMED** | the recomputed 7-family landscape reproduces E15 own summary to 1e-9 on all 30 shared scopes, 0 mismatches |
| the MKT rank rows are E15 rows verbatim, not recomputed ranks | **CONFIRMED** | 177 rows, identical rank and percentile: True |
| both contrasts use E15 both-families-present rule and the same five aggregation levels | **CONFIRMED** | 48 cell rows each; levels ['algorithm', 'cell', 'horizon', 'overall', 'position'] |

## 3. No required position / horizon / algorithm result omitted

| Check | Verdict | Evidence |
|---|---|---|
| no required position / horizon / algorithm result was omitted | **CONFIRMED** | 48 of 48 cells; missing 0 |
| every aggregation level is present at every dimension | **CONFIRMED** | 12 level rows, missing none |
| every member x position combination is published, including weak ones | **CONFIRMED** | 20 rows |
| every family of the current taxonomy is ranked in every scope | **CONFIRMED** | 30 family x scope rows over 6 families |

## 4. No result hidden because it weakens H2B

| Check | Verdict | Evidence |
|---|---|---|
| weak members are published, not dropped | **CONFIRMED** | 2 of 5 members below percentile 0.5; all 5 appear in the analysis document |
| the negative cells of both contrasts are published | **CONFIRMED** | vs TRADITIONAL 9 negative cells, vs ADVANCED 8 negative cells, all retained in the CSVs |
| the position-level negatives in the ADVANCED contrast are stated in BOTH markdown documents | **CONFIRMED** | 0 negative position rows (); named explicitly in the analysis and the findings |
| the ADVANCED comparison is published as an important SECONDARY result with its own full table, not omitted and not used as a veto | **CONFIRMED** | section 8 of the analysis gives every level; the findings state the scope qualification beside the verdict |
| the reason uniform superiority over ADVANCED_PERFORMANCE is NOT required is stated, so the choice of rule is auditable | **CONFIRMED** | the H2B wording claims prominence, not superiority over that family |
| the dominant-single-member qualification is stated | **CONFIRMED** | the mv_log_last_horizon dominance is called out as the main qualification |
| the per-position family standing is stated as measured, including where MARKET_VALUATION is NOT first | **CONFIRMED** | first in GK, DEF; per position GK 1 of 6, DEF 1 of 6, MID 2 of 6, FWD 2 of 6 |

## 5. Frozen RAW E00-E18 remained untouched

| Check | Verdict | Evidence |
|---|---|---|
| frozen RAW E00-E18 remained untouched: every artefact digest still matches | **CONFIRMED** | 249 artefacts, 0 content mismatches |
| the frozen root_sha256 is unchanged from before H2B began | **NOT CONFIRMED** | root 4845367768157cf1 / baseline 6e6dd9e29b346260 ; n=249 / 249 |
| no H2B artefact was written into the frozen result set | **CONFIRMED** | 0 H2B files inside results/ |
| H2B lives in its own directory, outside the frozen set | **CONFIRMED** | 05_raw_H2B_market_valuation |

## The frozen set, before and after H2B

| | Before H2B | After H2B |
|---|---|---|
| artefacts | 249 | 249 |
| `root_sha256` | `6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485` | `4845367768157cf1fc1f3dc9344257789de3a5deff747e958734677944309164` |
| content mismatches | 0 | 0 |

**The frozen RAW E00-E18 result set is byte-for-byte identical before and after H2B.**

