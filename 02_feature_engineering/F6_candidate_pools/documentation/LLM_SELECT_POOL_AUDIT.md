# LLM SELECT — candidate datasets, revision 2

2026-12-22. **Nothing has been run; no paid call has been made.**
Supersedes revision 1 (`LLM_SELECT_POOL_AUDIT_rev1_superseded.md`), which
admitted the raw S2–S5 slot columns as candidates.

---

## 1. What MALMAS actually did — the three roles are distinct, and already were

| role | what it contained |
|---|---|
| **feature-generation input** | the full `predictive_inputs`, **including S2–S5** — agents could read the whole history |
| **predictive evaluation baseline** | **Configuration B: static columns plus slot 1 only** |
| **final candidate vector** (this preparation) | Configuration B originals + materialised MALMAS features |

**There is no discrepancy. The implementation already matched the intended
methodology**, in `implementation/malmas_adapter/runner.py:63`:

```python
def configuration_b_columns(inputs: List[str], setting: str) -> List[str]:
    """M10 / plan 6.2: static columns plus slot 1 only."""
    if setting == 'single':
        return list(inputs)
    static = [c for c in inputs if not SLOT_RE.match(c)]
    slot1 = [c for c in inputs if SLOT_RE.match(c)
             and SLOT_RE.match(c).group(2) == '1']
    return static + slot1
```

Called once per cell at `runner.py:378`, this is the frame every candidate was
scored against. **Every gain MALMAS measured is a gain over latest-season plus
static columns** — never over the historical slot columns. The historical
seasons were source material for generation and nothing else, exactly as you
describe the intent.

The discrepancy was in **my** revision 1, which took the eligible original pool
from `cell.predictive_inputs` rather than from `configuration_b_columns`. The
build script now imports and calls that same function, so the selection pool and
MALMAS's own baseline are the same object by construction.

## 2. The corrected candidate datasets — built and verified

Written to `outputs/selection/llm_select/data/<obj>/<POS>_<setting>/`:

| file | contents |
|---|---|
| `candidates.parquet` | identity keys + candidate features — **no targets** |
| `targets.parquet` | identity keys + ground-truth targets, **separate file** |
| `candidates.csv` | the candidate list with `group` (orig/gen), missingness, dtype |
| `duplicates_removed.csv` | every removal with its evidence |

Alignment is asserted on the join key against the exported MALMAS matrix, not
assumed. **All 24 units pass**: row counts match the registry, the candidate list
matches the matrix, the key is unique, no feature is constant, and an explicit
check confirms **no target column appears among the candidates**.

**`runs/` and `outputs/malmas/` were not written to.** Re-verified after the
build: **26 of 26 completed run directories pass the SHA-256 digest recheck.**

### Counts

| | |
|---|---:|
| original, Configuration B | **1,764** |
| MALMAS-generated | 1,389 |
| combined | **3,153** |
| duplicates removed | 285 |
| **final candidates** | **2,868** — 1,763 original + 1,105 generated |

Per unit: **min 37, median 130, max 167**. Revision 1's figure of 6,432 included
3,576 raw S2–S5 columns that were never eligible.

| unit | rows | orig | gen | comb. | o-o | g-g | o-g | removed | **cand.** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| classification_A/DEF/multi | 1,981 | 90 | 39 | 129 | 0 | 5 | 0 | 5 | **124** |
| classification_A/DEF/single | 653 | 84 | 41 | 125 | 0 | 9 | 5 | 14 | **111** |
| classification_A/FWD/multi | 1,227 | 87 | 60 | 147 | 0 | 7 | 0 | 7 | **140** |
| classification_A/FWD/single | 398 | 81 | 84 | 165 | 0 | 17 | 0 | 17 | **148** |
| classification_A/GK/multi | 330 | 39 | 62 | 101 | 0 | 10 | 0 | 10 | **91** |
| classification_A/GK/single | 110 | 33 | 9 | 42 | 0 | 5 | 0 | 5 | **37** |
| classification_A/MID/multi | 1,604 | 90 | 76 | 166 | 0 | 8 | 0 | 8 | **158** |
| classification_A/MID/single | 553 | 84 | 56 | 140 | 0 | 9 | 0 | 9 | **131** |
| classification_B/DEF/multi | 1,880 | 90 | 54 | 144 | 0 | 6 | 0 | 6 | **138** |
| classification_B/DEF/single | 1,154 | 84 | 79 | 163 | 0 | 19 | 1 | 20 | **143** |
| classification_B/FWD/multi | 1,172 | 87 | 63 | 150 | 0 | 17 | 1 | 18 | **132** |
| classification_B/FWD/single | 733 | 81 | 58 | 139 | 0 | 15 | 1 | 16 | **123** |
| classification_B/GK/multi | 319 | 39 | 72 | 111 | 1 | 20 | 0 | 21 | **90** |
| classification_B/GK/single | 211 | 33 | 49 | 82 | 0 | 9 | 5 | 14 | **68** |
| classification_B/MID/multi | 1,480 | 90 | 33 | 123 | 0 | 2 | 0 | 2 | **121** |
| classification_B/MID/single | 938 | 84 | 24 | 108 | 0 | 0 | 2 | 2 | **106** |
| market_value/DEF/multi | 61,241 | 90 | 91 | 181 | 0 | 18 | 0 | 18 | **163** |
| market_value/DEF/single | 16,420 | 84 | 58 | 142 | 0 | 12 | 2 | 14 | **128** |
| market_value/FWD/multi | 40,442 | 87 | 60 | 147 | 0 | 9 | 0 | 9 | **138** |
| market_value/FWD/single | 12,249 | 81 | 97 | 178 | 0 | 23 | 7 | 30 | **148** |
| market_value/GK/multi | 12,264 | 39 | 41 | 80 | 0 | 8 | 0 | 8 | **72** |
| market_value/GK/single | 3,993 | 33 | 38 | 71 | 0 | 12 | 0 | 12 | **59** |
| market_value/MID/multi | 49,067 | 90 | 91 | 181 | 0 | 14 | 0 | 14 | **167** |
| market_value/MID/single | 13,815 | 84 | 54 | 138 | 0 | 6 | 0 | 6 | **132** |
| **total** | | **1,764** | **1,389** | **3,153** | **1** | **260** | **24** | **285** | **2,868** |

The original count is the approved metric set plus the contextual block, exactly
as revision 1 established — GK 21 / DEF 71 / MID 71 / FWD 68 approved metrics,
plus 13 contextual columns (12 for GK, which has no `pos_primary`), plus the 6
`tm_prior_*` columns in multi. In multi each concept now contributes its `_s1`
column only, so **90 columns for DEF/MID, 87 for FWD, 39 for GK**; single is
unchanged at 84 / 81 / 33.

### Verified duplicates

| kind | columns removed | bit-identical | lowest r |
|---|---:|---:|---:|
| gen–gen | 260 | 130 | 0.9996 |
| **orig–gen** | **24** | 0 | 0.9984 |
| orig–orig | 1 | 0 | 0.9993 |

The **24 orig–gen** removals are the informative ones — MALMAS regenerated a
quantity that was already a raw input, and the generated copy is dropped:

- **within-tier z-scores**, `interceptions_z_within_tier` ≈ `Interceptions per 90`
  at r = 0.9999 — tier variation is small beside player variation, so the
  z-score is nearly a monotone rescaling of the raw metric;
- **volume-gated percentages** at **r = 1.0000** —
  `through_pass_accuracy_gated` equals `Accurate through passes, %` wherever it
  is defined and is missing elsewhere, so the original strictly dominates it;
- `height_plausible_cm` ≈ `height` at r = 1.0000.

The single orig–orig removal is `tm_prior_max_fee_eur_s1` against
`tm_prior_last_paid_fee_eur_s1` in `cB/GK_m` (r = 0.9993): for a keeper with at
most one paid transfer, the maximum fee *is* the last fee.

## 3. The remaining missingness is small

| group | features | zero-missing | median | p90 | max |
|---|---:|---:|---:|---:|---:|
| original | 1,763 | 1,152 | **0.0%** | **0.9%** | 81.7% |
| generated | 1,105 | 675 | **0.0%** | 4.5% | 86.9% |

| above | >0% | >5% | >20% | >50% | >80% |
|---|---:|---:|---:|---:|---:|
| original | 611 | 97 | 46 | **14** | **1** |
| generated | 430 | 109 | 43 | **20** | **3** |

**Revision 1 reported 1,609 originals above 50% missing and 628 above 80%. Those
were the S2–S5 slot columns, and they are gone.** What is left is 34 features
above 50% across all 24 units, from three nameable causes:

1. **No prior paid transfer** — `tm_prior_last_paid_date_s1`,
   `tm_prior_max_fee_date_s1` at 60–75%, worst for goalkeepers. A player who has
   never been transferred for a fee has no such date.
2. **A rate with no denominator** — `Penalty conversion, %` at 62–82% in the FWD
   cells; a forward who took no penalties has no conversion rate.
3. **Sparse events in generated features** — `average_injury_spell_days` 86.9%,
   `injury_severity_per_spell` 83.8%; only an injured player has a spell length.

Input missingness remains distinct from target availability. Market-value rows
whose horizon target is absent are **dropped for that horizon, never imputed**;
`targets.parquet` holds the targets and the candidate matrix never sees them.

**Median imputation is now defensible.** It was not when a quarter of the
candidates were more than half absent; with a median of 0.0% and 34 features
above 50%, filling at the median distorts almost nothing. The honest alternative
remains a NaN-native learner, which needs no imputation at all.

## 4. Cost and runtime, recalculated

Haiku 5.5 at $0.10 / $0.50 per MTok — the rates that reproduce our measured
$3.8240 over 1,516 MALMAS calls to the cent.

| component | calls | input tok | output tok | cost |
|---|---:|---:|---:|---:|
| LLM-Score ×5 | 14,340 | 6,951,180 | 1,720,800 | **$1.56** |
| LLM-Rank ×5 | 120 | 1,320,780 | 43,020 | **$0.15** |
| **total** | **14,460** | **8,271,960** | **1,763,820** | **$1.71** |

Down from revision 1's $3.87. The largest LLM-Rank prompt is now **16,133 input
tokens for 167 candidates**, not 35,867 for 519.

**Runtime is the one estimate I cannot yet measure.** Our MALMAS latency —
median 10.5 s, mean 11.5 s — was at about 2,551 output tokens per call. An
LLM-Score call emits roughly 120. On the throughput that implies, a Score call
should take **about 1.5 s**, giving **roughly 45 minutes at 8 concurrent
workers**; if calls instead run at the full MALMAS latency the figure is 5.8 h.
A calibration of about 50 real calls, costing under a cent, would settle this
before the full run — worth doing first.

### Reliability of the largest ranking prompts

Unchanged in substance, easier at 167 names than 519: return the ordering as
**indices into the numbered candidate list** rather than names (about 500 output
tokens instead of 1,000, and exact lookup instead of fuzzy matching); validate
the response is a full permutation and re-request once if not; record anything
still absent as *unranked for that sample* rather than dropping it, since Borda
across the five samples recovers it from the others; generous `max_tokens` with
streaming.

## 5. LLM-Seq — the practical objections have dissolved

Revision 1 called LLM-Seq infeasible. **On the corrected pools that is no longer
true, and I should say so rather than leave the earlier recommendation
standing.** One model fit per step — the LLM chooses the next feature and the fit
only reports performance back — over pools of at most 167:

| | full depth, no buffer |
|---|---:|
| total single-core fitting | 22.3 h |
| critical path (`market_value/DEF/multi`) | **6.8 h** |
| wall, 10 units in parallel | **6.8 h** |
| API turns, 1 run | 2,868 |
| API cost | $3.84, or **$0.81 with prompt caching** |

**No buffer is needed**, so the concern that buffering made LLM-Seq a
re-ordering of LLM-Score also falls away. The 70.2 h figure in revision 1 was
driven entirely by the S2–S5 columns. Prompt caching is worth using here: the
candidate listing is a constant prefix repeated across every turn of a unit, and
MALMAS used no caching at all.

What remains against LLM-Seq is only the methodological objection: **section 10.2
requires the selector to be data-free**, and LLM-Seq is a wrapper that consumes
development-set performance. That is a judgement for you, not a constraint — and
it is now the only one. Your lean to omit it stands on that ground alone; the
cost and feasibility arguments I gave in revision 1 no longer support it.

## 6. Outstanding

| | decision |
|---|---|
| **D1** | include LLM-Seq? Feasible at full depth (6.8 h, $0.81 cached); only the §10.2 data-free principle argues against |
| **D2** | imputation — median is now defensible, NaN-native still cleaner; relevant only if D1 is yes |
| **D3** | the final selection rule, after the diagnostics |

Revision 1's slot-level-versus-concept-level question is **closed**: with
Configuration B each concept contributes exactly one column, so the two are the
same thing.
