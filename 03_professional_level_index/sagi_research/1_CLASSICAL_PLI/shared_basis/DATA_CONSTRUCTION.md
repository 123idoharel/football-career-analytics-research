# Data Construction — Professional Level Index research

**Self-contained specification for rebuilding the PLI analysis population from `Combined Data_2026-09-01/`.**

Version 1.0 · 2026-12-17 · companion to `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md`

---

## 0. What this document is

Everything needed to turn the raw `Combined Data_2026-09-01/` directory into the exact player-season
population the Professional Level Index methodology operates on. No processed dataset is transferred:
the population is **reconstructed** from Combined Data using the rules below, and verified against the
reconciliation gate in §9.

The rules here were validated by rebuilding the population from Combined Data and comparing it, cell by
cell, against the established project artifact. The rebuild reproduces it **exactly** — identical spell
count, identical player-season set, and identical minutes on 100.0000% of cells (§9).

Two inputs beyond Combined Data are required, both in `reference/`:

| file | why it cannot be derived from Combined Data |
|---|---|
| `leagues.csv` | the 131-competition scope and the hand-assigned tier 1–8 are research definitions |
| `identity_exceptions.csv` | 595 manually adjudicated identity decisions (§4.3) |

`season_windows.csv` is a convenience index of the files; it could be parsed from filenames, but the
mapping is shipped to remove any ambiguity.

---

## 1. Scope

| dimension | value |
|---|---|
| Source | `Combined Data_2026-09-01/` — 2,043 CSV files, one per competition-season |
| Competitions | **131** senior professional competitions, 79 countries, tiers 1–8 (`reference/leagues.csv`) |
| Seasons | **2015–2025** (eleven seasons) |
| In-scope files | **1,290** |
| Excluded | season **2026** — incomplete at the extract date; 37 files |
| Grain | one row per player-season after aggregation |

Season **2026 must be excluded**. It is partially played and its per-90 and percentage metrics are not
comparable to completed seasons. `reference/season_windows.csv` carries an `in_scope` flag for this.

---

## 2. Competition attribution — **the file defines the competition**

> **Trap.** Combined Data has a `Competition` column. It is **not** the competition of the file. It holds
> the player's own competition of record, which is frequently a different league. In `1. HNL 15-16.csv`,
> only 33 rows carry `Competition = "1. HNL"`. **Filtering on this column yields 230,397 rows instead of
> 648,510 — it silently discards 64% of the data.**

The competition of a row is the competition of **the file it came from**. Resolve it through
`reference/season_windows.csv`:

```
file                 competition     season   season_start   season_end   in_scope
1. HNL 15-16.csv     1. HNL          2015     2015-07-01     2016-06-30   True
```

Ignore the `Competition`, `Team logo` and `Contract expires` columns entirely. `Contract expires` is
excluded by a standing leakage constraint and is never reconstructed historically.

---

## 3. Season conventions

The `season` label is the **starting year** of the competition's season window.

| format | meaning | example |
|---|---|---|
| `european` | split-year season, labelled by the starting year | `1. HNL 15-16.csv` → season **2015**, window 2015-07-01 → 2016-06-30 |
| `calendar` | single-calendar-year season | `Brasileirão 2019.csv` → season **2019**, window 2019-01-01 → 2019-12-31 |

Both formats coexist in the same panel; `season` merges the two calendars. A player can therefore appear
in two competitions labelled with the same `season` whose real windows barely overlap — this is intended
and is handled by the aggregation in §6.

---

## 4. Player identification

### 4.1 Identifiers available in Combined Data

| column | coverage (in-scope rows) | note |
|---|---|---|
| `Wyscout id` | 100% — never null | the source key; **may be negative** |
| `tm_id` | 90.0% | Transfermarkt id, already merged into Combined Data |
| `sofa_id` | 41.1% | SofaScore id — **must not be used for identity** (§4.5) |

> **Trap.** Roughly half of the in-scope Wyscout ids are **negative** (81,170 of 163,531, carrying
> 174 million minutes across all eleven seasons). These are ordinary players, not artifacts. **Do not
> drop negative ids.**

### 4.2 The standard rule

```python
pid = "TM" + str(tm_id)       if tm_id is present
      "WY" + str(wyscout_id)  otherwise
```

Concatenation is literal: `tm_id = 325105` → `TM325105`; `wyscout_id = 40` → `WY40`;
`wyscout_id = -848925` → `WY-848925`. **The hyphen comes from the negative id, not from the rule.**

`tm_id` is resolved **per Wyscout id across the whole corpus**, not per row: take the id's `tm_id`
wherever it is present and apply it to all of that id's rows. Combined Data is internally consistent
here — **zero** Wyscout ids carry two different `tm_id` values.

This rule alone reproduces the authoritative identity for **163,028 of 163,531 in-scope Wyscout ids
(99.6924%)**.

### 4.3 The exceptions — `reference/identity_exceptions.csv`

595 rows covering every case the rule gets wrong. These are manual adjudications made against evidence
outside Combined Data; they cannot be re-derived from it.

| column | content |
|---|---|
| `wyscout_id` | the id as it appears in Combined Data |
| `status` | `REMAP` (377) or `EXCLUDE` (218) |
| `production_player_id` | the correct pid; empty when `EXCLUDE` |
| `merge_status` | `MERGED_TM` / `MERGED_NO_TM` / `CONFLICT_NOT_MERGED` |
| `resolution_reason` | the adjudication, so each row is auditable rather than merely trusted |

**Categories**

| category | n | what it is |
|---|---|---|
| Merge where Combined Data carries no `tm_id` | 276 | an external Transfermarkt match found a link the Wyscout export lacks |
| Merge on name + DOB + shared club | 85 | no Transfermarkt id on either side; evidence recorded as `dob=… \| nat=… \| shared_clubs=1` |
| Held apart despite apparent evidence | 16 | two valid but conflicting Transfermarkt ids, or contradictory dates of birth |
| **Excluded identities** | **218** | 212 unresolvable conflicts + 6 others |

The exclusions are not negligible: they carry 503,660 in-scope minutes over 585 source rows, and **136 of
them would pass the ≥450-minute screen** if retained. Typical reasons are
`contradictory DOB (['1998-11-08', '1998-11-09'])` and
`2 different valid Transfermarkt ids ([159134.0, 168678.0])`.

### 4.4 Application order

1. Compute `pid` for every row by the §4.2 rule.
2. Overwrite `pid` where `status = REMAP`, keyed on `wyscout_id`.
3. Drop every row whose `wyscout_id` has `status = EXCLUDE`.

126 ids appear under both concerns; this ordering resolves them correctly.

Result: **162,095 distinct players** across the in-scope corpus.

### 4.5 `sofa_id` must not be used as a merge key

Of the 112 `sofa_id` values shared by more than one Wyscout id, **7 are groups the adjudication
deliberately keeps separate**, and **none** of the 85 name/DOB/club merges has a `sofa_id` at all. Using
it as an identity key adds no correct merges and introduces wrong ones.

---

## 5. Spell construction

A **spell** is one player at one club in one competition in one season.

### 5.1 The club column

> **Trap.** Use **`Team within selected timeframe`**, not `Team`. `Team` holds the player's most recent
> club and is identical across genuinely different spells — the two columns differ on **63.68%** of rows.
> Keying on `Team` merges a player's mid-season transfer into a single spell and loses the minutes.

```python
club = row["Team within selected timeframe"]
if club is null:
    club = row["Team"]          # 93 rows; required for exact reproduction
```

### 5.2 Duplicate-spell rule

Combined Data contains duplicate rows for the same spell. Deduplicate on
`(pid, season, competition, club)`:

```python
rows.sort_values(["Minutes played", "Matches played"], ascending=False)
    .drop_duplicates(["pid", "season", "competition", "club"], keep="first")
```

The highest-minutes row wins; ties break on matches played. **2,012 duplicate spells are dropped**,
leaving **629,633 spells**.

---

## 6. Aggregation to one row per (pid, season)

Only **6.67%** of player-seasons aggregate more than one spell; the maximum is 4.

> **Aggregate only spells in the 131 approved competitions.** Minutes and metrics from youth competitions
> and from senior competitions outside the 131 are excluded. This is the corrected aggregation scope and
> it matters: the earlier cross-competition panel admitted youth minutes into 2,529 senior player-seasons
> (median 18.4% of the row, maximum 57.8%) and out-of-scope senior minutes into 4,743 more. Filtering the
> competitions **before** aggregating removes this entirely — there is not a single youth spell inside the
> 131 competitions.

### 6.1 Metric families

Families are derived from the CSV header:

| family | definition |
|---|---|
| `ACC` | accumulators: `Matches played, Minutes played, Goals, Assists, xG, xA, Shots, Yellow cards, Red cards, Clean sheets, Conceded goals, Shots against, xG against, Prevented goals, Penalties taken, Non-penalty goals, Head goals` |
| `PER90` | every column ending `per 90` or `per 90.1` |
| `PADJ` | every column starting `PAdj` |
| `AVG` | every column starting `Average` |
| `PCT` | every column containing `%`, except the three position-share columns |
| `POSPCT` | `Primary position, %`, `Secondary position, %`, `Third position, %` |

> **Trap.** `Aerial duels per 90` appears **twice** in the header. Pandas renames the second to
> `Aerial duels per 90.1`. Both belong to `PER90`.

### 6.2 Aggregation rules

| family | rule |
|---|---|
| `ACC` | `sum(min_count=1)` |
| `PER90` + `PADJ` | minutes-weighted mean: `Σ(x · min) / Σ(min over rows where x is non-null)` |
| `AVG` | weighted by **pass volume** `_pv = Passes per 90 · min / 90` |
| `PCT` | numerator/denominator reconstruction: `num = x/100 · den`; `den = partner per-90 · min/90` if the partner is a per-90 column, else the partner accumulator; `den` masked where `x` is null; then `100 · Σnum / Σden` |
| unpaired `PCT` | minutes-weighted mean |
| attributes | taken from the **highest-minutes spell**: `Player, Full name, Birthday, Birth country, Passport country, Foot, Height, Weight, Age, tm_id, sofa_id, Primary position, Position, On loan`, and `Primary/Secondary/Third position, %` |

### 6.3 Percentage partner map

Explicit specials:

| percentage column | partner |
|---|---|
| `Goal conversion, %` | `Shots per 90` |
| `Shots on target, %` | `Shots per 90` |
| `Save rate, %` | `Shots against per 90` |
| `Penalty conversion, %` | `Penalties taken` |
| `Direct free kicks on target, %` | `Direct free kicks per 90` |

Otherwise: strip `, %`, strip a leading `Accurate ` or `Successful `, strip a trailing ` won`, then look
for `<base> per 90`. A percentage with no partner is treated as unpaired.

### 6.4 Competition and tier of a player-season

The player-season's competition is that of its **highest-minutes spell**; its tier is that competition's
tier from `reference/leagues.csv`.

---

## 6.5 Which columns to read — the approved metric sets

The approved raw metric sets are in `reference/metric_sets.md` (complete lists, families, denominators,
per-league availability) and in Appendix C of the methodology.

| group | metrics | further columns for aggregation | total source columns |
|---|---|---|---|
| GK | 21 | `Clean sheets`, `Matches played` | 23 |
| DEF | 71 | — | 71 |
| MID | 71 | — | 71 |
| FWD | 68 | — | 68 |

**231 positional assignments · 81 distinct metrics.** 80 of the 81 match a Combined Data column name
exactly; `clean_sheet_rate` is derived.

**Amendment of 2026-12-18.** `Short / medium passes per 90` and `Vertical passes per 90` (GK),
`Duels per 90` (DEF, MID, FWD) and `Penalties taken` (FWD) were previously carried for aggregation only.
They are now **regular approved input metrics**, so **every percentage denominator is a member of its own
set** and the only non-metric columns still required are `Clean sheets` and `Matches played`.
`Matches played` and `Minutes played` are in any case needed as aggregation denominators for every group.

### 6.5.1 `clean_sheet_rate`

```python
clean_sheet_rate = sum(Clean sheets) / sum(Matches played)     # per (pid, season)
```

Both inputs are `ACC` accumulators, so **sum first, divide once** — never average per-spell rates.
`Matches played = 0` is treated as null.

### 6.5.2 Denominators

All 70 percentage assignments in the approved sets resolve to a denominator — none is unpaired, so none
falls back to a minutes-weighted mean of rates. Since the 2026-12-18 amendment every one of those
denominators is itself an approved metric of the same set, so a denominator is read once and used twice:
as an aggregation partner (§6.2–6.3) and as an input in its own right.

`Penalty conversion, %` is the one percentage whose denominator is a **season accumulator**
(`Penalties taken`) rather than a per-90 rate, so its reconstruction is `den = sum(Penalties taken)` with no
minutes term.

`Clean sheets` and `Matches played` are **not** metrics and are not scored; they are the inputs to
`clean_sheet_rate` (§6.5.1).

### 6.5.3 `Aerial duels per 90.1` is dropped

`Aerial duels per 90` appears twice in the header; pandas renames the second to `Aerial duels per 90.1`.
Measured across all 632,231 in-scope rows the two are **identical on 100.0000% of rows where both are
populated** (583,165 rows, maximum absolute difference 0.000000, identical null pattern). It is an export
artifact, not an independent metric.

### 6.5.4 Availability — three different things

| concept | result |
|---|---|
| **source-column availability** — the column exists in the export | **100.00% for all 231 assignments.** One identical 142-column header across all 1,290 in-scope files |
| **non-null availability** — the player-season carries a measured value | **≥99.85% overall for every assignment**; ≥96.33% in every one of the 131 leagues; ≥99.27% in every season. **Nothing falls below 95% anywhere** |
| **defined-value availability** — a percentage's denominator is non-zero | **11 of the 70 percentage assignments are below 95% overall.** The sharpest is `Penalty conversion, %` (FWD) at **27.9%** |

The methodology's ≥95% requirement is the **non-null** measure, and it is satisfied, so no approved metric
re-opens the league scope.

**A percentage whose denominator is zero is undefined, not missing** — the player attempted none of the
action. Keep it `NaN`; **never impute 0**, which would record "attempted and failed everything". The volume
partner carries what the ratio cannot, and since the amendment it is always available as a metric.
Per-assignment figures: `reference/metric_sets.md` §6.1.2.

---

## 7. Positional mapping

**This is an existing research definition carried over from the preliminary study, not a new decision.**
Four groups: **GK / DEF / MID / FWD**.

```python
POSMAP = {}
for c in ['GK']:
    POSMAP[c] = 'GK'
for c in ['CB','LCB','RCB','LCB3','RCB3','LB','RB','LB5','RB5','LWB','RWB']:
    POSMAP[c] = 'DEF'
for c in ['DMF','LDMF','RDMF','CMF','LCMF','RCMF','LCMF3','RCMF3','RMF','LMF',
          'AMF','LAMF','RAMF']:
    POSMAP[c] = 'MID'
for c in ['LW','RW','LWF','RWF','CF','SS']:
    POSMAP[c] = 'FWD'

def coarse_position(primary):
    if primary is None or (isinstance(primary, float) and np.isnan(primary)):
        return ''
    first = re.split(r'[,/]', str(primary).strip())[0].strip().upper()
    for cand in (first, re.sub(r'\d+$', '', first)):
        if cand in POSMAP:
            return POSMAP[cand]
    core = re.sub(r'\d+$', '', first)
    if len(core) > 2 and core[0] in 'LR':
        core = core[1:]
    if core in POSMAP:
        return POSMAP[core]
    if core == 'GK':                                     return 'GK'
    if core.endswith(('WB','CB')) or core == 'B':        return 'DEF'
    if core.endswith('MF'):                              return 'MID'
    if core.endswith(('WF','W')) or core in ('CF','SS'): return 'FWD'
    return ''
```

**Only the first token of `Primary position` is read.** Three choices here are decisions, not conventions,
and must be preserved:

- **`AMF` / `LAMF` / `RAMF` → MID.** The operational project sends attacking midfielders to its attacking
  family; this research does not.
- **`SS` → FWD.**
- **`LWB` / `RWB` → DEF.**

**Resolution order.** Apply `coarse_position` to `Primary position`; if unresolved, apply it to the
`Position` list; if still unresolved, **carry the player's own latest resolved group across his other
seasons** (the career-carry rule). On the screened population: 587 rows unresolved from `Primary position`,
587 after the `Position` list, **224 after career-carry**. Those 224 are dropped.

---

## 8. Eligibility

| step | rule | effect |
|---|---|---|
| 1 | competition ∈ the 131 (`reference/leagues.csv`) | league eligibility, already decided |
| 2 | season ∈ 2015–2025 | excludes partial 2026 |
| 3 | identity exceptions applied (§4.4) | 218 identities removed |
| 4 | **total minutes ≥ 450** across the player-season's in-scope spells | the **screened** population |
| 5 | positional group resolved (§7) | the **scoreable** population |

The ≥450 threshold is applied to **in-scope minutes only** — minutes played in youth or out-of-scope
competitions never count toward it.

---

## 9. Reconciliation gate — verify your rebuild against these

Every number below was produced by rebuilding from Combined Data with exactly the rules in this document.

| checkpoint | expected |
|---|---|
| In-scope source rows (131 competitions, 2015–2025) | **632,231** |
| Distinct Wyscout ids | **163,531** |
| Distinct players after identity rule + exceptions | **162,095** |
| Duplicate spells dropped | **2,012** |
| **Spells** | **629,633** |
| Player-seasons with any in-scope minutes | **589,542** |
| **Screened player-seasons (≥450 min)** | **427,782** |
| **Screened players** | **112,159** |
| Position unresolved after career-carry | **224** |
| **Scoreable player-seasons** | **427,558** |
| **Scoreable players** | **111,935** |
| Competitions represented | **131** |

**Scoreable by tier**

| T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 |
|---|---|---|---|---|---|---|---|
| 20,462 | 25,650 | 30,072 | 59,181 | 55,318 | 92,037 | 83,010 | 61,828 |

**Scoreable by positional group**

| DEF | MID | FWD | GK |
|---|---|---|---|
| 160,806 | 125,738 | 107,232 | 33,782 |

**Scoreable by season**

| 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| 21,282 | 29,023 | 33,296 | 35,290 | 38,138 | 40,757 | 45,711 | 46,453 | 45,987 | 45,796 | 45,825 |

**Validation performed.** This specification was executed against Combined Data and compared with the
established project artifact restricted to the same 131 competitions:

```
spells       rebuild 629,633 | established 629,633 | difference  0
screened     rebuild 427,782 | established 427,782 | difference  0
set difference between the two player-season sets:  0
minutes identical on shared cells: 427,782 / 427,782  (100.0000%)
```

If your rebuild does not hit these numbers, the cause is almost always one of the three traps: the
`Competition` column (§2), the `Team` column (§5.1), or dropped negative Wyscout ids (§4.1).

---

## 10. Economic firewall — columns that must never be read

Market value, transfer fees and any economically derived quantity **must never be used to construct,
calibrate, select or optimise the index**. Combined Data contains these columns, so the firewall is
enforced by a read blocklist, not by withholding data.

**Blocked for construction — any column matching:**

```
mv_*            mv_start_eur, mv_start_date, mv_end_eur, mv_end_date
tm_prior_*      tm_prior_paid_sale, tm_prior_paid_transfer_count,
                tm_prior_last_paid_fee_eur, tm_prior_last_paid_date, …
inj_*           inj_count, inj_days_out, inj_games_missed, inj_max_days
Contract expires
```

`mv_end_eur` is permitted **only** in the §9.3 external-validation step of the methodology, after the
index has been frozen and hashed. Nothing else economic enters at any stage.

**Market-value coverage for that validation step**, on the scoreable population:

| | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | total |
|---|---|---|---|---|---|---|---|---|---|
| `mv_end_eur` present | 99.1% | 94.8% | 93.9% | 92.1% | 79.9% | 81.8% | 71.7% | 40.8% | **77.6%** |

> **Note.** The methodology previously reported 83.3% coverage. That figure counted a player-season as
> covered if **either** `mv_start_eur` **or** `mv_end_eur` was present. §9.3 is a level-based comparison
> and uses `mv_end_eur` only, whose true coverage is **77.6%**. `mv_start_eur` is a start-of-season level
> and is not a valid substitute for an end-of-season one.

---

## 11. Known source-data issues

All 1,290 in-scope files share an **identical 142-column header** (verified). Combined Data ships its own
`KNOWN_ISSUES.md`; read it. The items that affect this reconstruction:

| issue | handling |
|---|---|
| `Competition` column is not the file's competition | §2 — attribute by file |
| `Team` vs `Team within selected timeframe` | §5.1 — use the timeframe column |
| Negative Wyscout ids | §4.1 — retain them |
| `Aerial duels per 90` duplicated in the header | §6.1 — both are `PER90` |
| Zero-vs-null convention | a zero may encode "not recorded"; check per metric before treating zeros as observed values |
| NCAA grain | NCAA competitions are not among the 131 and do not arise |
| Retained overlaps | the same player-season can appear in two files; the duplicate-spell rule (§5.2) resolves it |
| UTF-8 BOM on the first header field | the first column reads as `\ufeffPlayer`; strip the BOM or read with `encoding="utf-8-sig"` |

---

## 12. What is deliberately **not** in this package

- **No processed performance dataset.** Every metric is read from Combined Data.
- **No operational Professional Level scores or their derivatives.** The operational `PL_CANON`, `pl_*`,
  `sq_wmean`, `LEVEL` and `B61_PL` artifacts are void for this research — not an input, not a baseline,
  not a comparator.
- **No market-value dataset.** `mv_end_eur` is read from Combined Data at validation time only.
- **No identity crosswalk.** Replaced by the rule in §4.2 plus 595 exceptions.
- **No processed metric tables.** The approved metric columns are read directly from Combined Data per §6.5.
