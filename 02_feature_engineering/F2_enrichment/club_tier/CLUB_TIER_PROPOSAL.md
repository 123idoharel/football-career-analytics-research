# Club Tier — proposed methodology, evidence and data structure

**Status: PROPOSAL FOR APPROVAL. Nothing has been implemented.** No club tier has been written to
any dataset, and the shared enriched layer is untouched. Every number below is reproducible from
`scripts/x01`–`x04` and the files in `evidence/`; `x04_verify.py` re-asserts 20 headline numbers
mechanically and exits non-zero if any has drifted.

---

## 1. Summary and recommendation

**Club Tier is constructible across all 131 approved competitions, and it works.** A tier built
only from information predating a season separates what clubs actually go on to do in that season:
goal difference per match runs **+0.552, +0.249, −0.097, −0.320** across tiers 1→4, monotone, a
gap of **0.872 goals per match** between the top and bottom tiers.

The recommendation, in one line: **rank clubs within their own competition-season by
minutes-weighted squad market value, cut at 15 / 25 / 30 / 30 per cent, and publish the tier at two
separate as-of dates so that each objective can select the one its own prediction cutoff permits.**

Four findings drive that design, each of which overturned a plausible alternative:

| # | Finding | What it rules out |
|---|---|---|
| 1 | Squad market value predicts next-season sporting outcomes at **ρ = 0.437 (attack) / 0.466 (goal difference)**, far ahead of prior goals scored (0.364 / 0.322) and prior league tier (0.167 / 0.189) | Building the tier on sporting results, which is the intuitive choice |
| 2 | Averaging value with squad pedigree scores **0.403 / 0.430 — worse than value alone** | A composite "club quality index"; the preliminary study's averaging approach |
| 3 | Goalkeeper-derived defensive fields are **non-null and wrong** in 13.7% of competition-seasons | Any use of goals conceded without a per-league-season validity gate |
| 4 | A prior-season-only tier covers just **50.1%** of classification observations, because that objective lives in the earliest seasons and 2015 has no predecessor | A single prior-season reference point |

**The headline cost of rigour:** on the destination side of a transfer, only information from
seasons ≤ S−1 is admissible, which caps coverage at **0.8246–0.8347** on the destination club —
and, since the source side reaches 1.0000, on both clubs jointly. Section 7.1 argues this ceiling
is imposed by the cutoff rule itself and cannot be raised without leaking.

---

## 2. The question, and the constraints it must satisfy

The brief asks for a Club Tier (1–4, strongest to weakest) expressing each club's competitive
standing *relative to other clubs in its own league*, alongside the existing League Tiers (1–8),
as a shared contextual variable across all three research objectives. The binding constraints
were stated as:

1. Time-dependent, built **exclusively** on information available at the relevant prediction
   cutoff; no eventual season outcomes, no future squad information.
2. One consistent methodology across all 131 competitions and both feature-engineering
   approaches, respecting each objective's cutoff.
3. Explicit treatment of promoted and relegated clubs, missing information, and differing
   league sizes — **without forcing equal-sized tiers** unless the evidence justifies them.
4. League and club names stay in the raw infrastructure as reference information but never enter
   the predictive vector; their exclusion happens at representation construction, not by deletion.
5. Club Tier is an additional **raw candidate input** beside League Tier; its predictive
   contribution is investigated separately per objective, later.

Constraint 1 is the one that does real work. It is why Section 4 ends up with two as-of dates
rather than one, and it is the reason the destination-side coverage ceiling in Section 9.1 cannot
simply be engineered away.

### 2.1 The universe

Measured in `x01_feasibility.txt` and reconciled in `x04`:

| Quantity | Value |
|---|---|
| Spell rows | 629,633 |
| Competitions | 131 |
| Seasons | 2015–2025 (11) |
| Distinct clubs | 3,529 |
| Club-season-competition cells | **21,711** |
| Club-seasons (club × season) | 21,491 |
| Club-seasons spanning two competitions | 220 |

Squad coverage is essentially complete, which is what makes club-level aggregation viable at all:
`coverage = minutes / (11 × 90 × max_matches)` has median **1.0925**, and **98.45%** of
club-seasons reach 0.80 — holding at **≥ 0.9711 at every one of the eight league tiers**. Whatever
else is uncertain, we are not aggregating partial squads.

---

## 3. Evidence

### 3.1 Which club-level information is trustworthy

**What was investigated and why.** A tier based on competitive performance is the professionally
natural choice, so the first question is whether sporting results can be reconstructed at all. The
academic layer holds no league tables, but `s09_spell_panel` and `s01_spells` carry **absolute**
season totals per player-club-season — Goals, Conceded goals, Clean sheets, Shots against, xG
against — so team totals can be summed from the squad.

**Method.** A league is a closed system: every goal has both a scorer and a conceder, so within a
competition-season total goals scored must equal total goals conceded. Deviation from that
identity measures reconstruction error without needing any external table.

**Evidence.** The identity holds broadly but fails badly in a minority of leagues:

- median conceded/scored ratio **1.0169**; **86.32%** of competition-seasons within 10% of parity
- but: Irish Premier Division 2018 = 484 scored vs 46 conceded (**ratio 0.095**), 2. HNL 2018
  (0.175), Thai League 1 2017 (0.221), El Salvador Primera 2017 (0.231)

**Diagnosis — and a refuted hypothesis.** The obvious explanation is missing goalkeepers, since
`Conceded goals` is a GK-only field. **That hypothesis is wrong.** GK minute share in the failing
leagues is normal (0.059–0.092 against the 1/11 = 0.0909 a full season implies), only 1.33% of
club-seasons have zero GK minutes, and the correlation between reconstruction error and
zero-GK share is just **0.105**. Nor is the field unpopulated: **99.89%** of goalkeepers with ≥ 450
minutes carry a positive conceded-goals value, and there is no competition-season where none does.

Looking at the actual rows settles it. In Irish Premier Division 2018:

| Player | Club | Minutes | Matches | Conceded | Clean sheets | Shots against |
|---|---|---|---|---|---|---|
| B. Clarke | St. Patrick's Ath. | 3,245 | 36 | **0** | 1 | **3** |
| G. Doherty | Derry City | 3,085 | 34 | 6 | 1 | 23 |
| S. Supple | Bohemians | 2,975 | 33 | 3 | 0 | 4 |

A goalkeeper cannot play 36 matches, face 3 shots and concede none. **These are corrupt source
values, not missing ones** — present, non-null, and wrong by an order of magnitude. A null check
offers no protection against them.

**Interpretation and consequence.** Goals *scored* are sound: the outfield `Goals` field is
non-null on 100% of spells in every one of the 1,287 competition-seasons, and the Irish 2018 total
of 484 over ~198 matches is a plausible 2.44 per match. The **defensive** fields need an explicit
per-league-season validity gate. Two independent gates were built:

- **Gate A (league identity)**: pass if |conceded/scored − 1| ≤ 0.10 → **86.32%** pass
- **Gate B (plausibility)**: pass if median shots-against per goalkeeper *match* ≥ 2.0 → **96.74%**

The two are constructed from different quantities and agree on **89.6%** of competition-seasons,
which is what establishes the defect as real rather than an artefact of one test. Passing both:
**86.32%** (1,111 of 1,287). Validity degrades monotonically with league tier — 0.9455 at tier 1
down to **0.7861 at tier 8** — so any defensive signal is weakest exactly where coverage is already
thinnest.

> **This finding is reusable beyond Club Tier.** Any future work touching goalkeeper or team
> defensive aggregates in this layer must apply the gate in `evidence/x02_def_gate.csv`. The fields
> fail silently.

### 3.2 Candidate signals

**What was investigated and why.** The brief asks explicitly not to commit to a methodology without
examining coverage, limitations and professional justification. Five candidates were therefore
built, all **strictly from seasons ≤ S−1**, so that every one of them is admissible at every
objective's cutoff and they compete on equal terms:

| Signal | Construction | Professional reading |
|---|---|---|
| **Squad market value** | minutes-weighted mean of player valuations | what the market thinks the squad is worth |
| **Goals scored per match** | team total ÷ max matches | attacking output |
| **Goal difference per match** | scored − conceded, **gated** per 3.1 | overall sporting record |
| **Squad pedigree** | minutes-weighted mean of each player's best league tier reached before S | the level the squad has previously competed at |
| **Prior league tier** | the club's league tier in S−1 | divisional standing |

**Coverage.** All five degrade with league tier, and market value degrades most:

| Signal | Overall | t1 | t2 | t3 | t4 | t5 | t6 | t7 | t8 |
|---|---|---|---|---|---|---|---|---|---|
| Squad market value | 0.7820 | 0.91 | 0.91 | 0.87 | 0.86 | 0.81 | 0.76 | 0.75 | **0.62** |
| Goals scored per match | 0.8058 | 0.91 | 0.91 | 0.88 | 0.86 | 0.82 | 0.78 | 0.77 | 0.70 |
| Goal difference (gated) | 0.6959 | 0.85 | 0.88 | 0.81 | 0.79 | 0.70 | 0.66 | 0.64 | 0.54 |
| Squad pedigree | 0.7520 | 0.82 | 0.82 | 0.81 | 0.79 | 0.75 | 0.72 | 0.74 | 0.69 |
| Prior league tier | 0.8058 | 0.91 | 0.91 | 0.88 | 0.86 | 0.82 | 0.78 | 0.77 | 0.70 |

At least one signal exists for **80.58%** of cells; all five for 65.7%; **none for 19.1%** — a gap
Section 4.2 addresses directly rather than imputing.

### 3.3 The signals disagree, so the choice matters

Spearman correlation computed *within* competition-season and averaged over competition-seasons
with ≥ 8 clubs carrying both (`evidence/x02_agreement.csv`):

|  | value | attack | gd | pedigree | prev. league |
|---|---|---|---|---|---|
| **value** | 1.000 | 0.269 | 0.256 | 0.570 | 0.532 |
| **attack** | 0.269 | 1.000 | 0.739 | 0.132 | −0.254 |
| **gd** | 0.256 | 0.739 | 1.000 | 0.119 | −0.399 |
| **pedigree** | 0.570 | 0.132 | 0.119 | 1.000 | 0.489 |
| **prev. league** | 0.532 | −0.254 | −0.399 | 0.489 | 1.000 |

Three readings matter:

1. **Squad quality and sporting output are only weakly related within a league** (0.256–0.269).
   This is the single most consequential number in the table: it means "club strength" is not one
   latent thing that any reasonable proxy would recover. Picking a signal is a real decision.
2. The two sporting measures agree strongly (0.739), as they must — goal difference contains
   attack. They are one signal, not two.
3. Prior league tier correlates **negatively** with sporting output (−0.254, −0.399). Within a
   competition-season most clubs share the same prior tier, so this column is near-degenerate and
   is driven entirely by the promoted and relegated minorities: clubs arriving from a *higher*
   division score less. Section 3.5 unpacks that.

### 3.4 The decisive test: out-of-sample validation

**What was investigated and why.** Every signal correlates with itself in-sample, so internal
consistency proves nothing. The honest question is whether a signal built from seasons ≤ S−1
orders clubs by what they actually do **during** season S — an outcome it was not built from.

**Method.** For each competition-season, the Spearman correlation between the prior-season signal
and the club's within-league rank in season S on (a) goals scored per match and (b) gated goal
difference per match; averaged across the 1,287 competition-seasons.

| Signal (built from ≤ S−1) | vs ATTACK in S | vs GD in S | cells |
|---|---|---|---|
| **Squad market value** | **0.4366** | **0.4656** | 1,087 |
| Goals scored per match | 0.3640 | 0.3224 | 1,125 |
| Goal difference (gated) | 0.3440 | 0.3849 | 955 |
| Squad pedigree | 0.2983 | 0.3194 | 1,043 |
| Prior league tier | 0.1673 | 0.1885 | 754 |
| *Mean of value and pedigree ranks* | *0.4032* | *0.4300* | *1,122* |

**Interpretation.** Squad market value wins on both outcomes, and by a wide margin — it predicts
next season's goal difference better than last season's goal difference does (0.466 vs 0.385).
Professionally this is unsurprising once stated: squad value is a forward-looking market consensus
about playing quality, whereas a single season's results carry a large component of variance that
does not persist.

**The averaged composite is worse than its best ingredient** — 0.430 against 0.466 on goal
difference, a loss of 0.036. This is the clearest negative result in the study, and it directly
contradicts the preliminary project's practice of averaging a value measure with a tier measure.
Averaging dilutes a strong signal with a weak one unless the weak one carries independent
information, and per 3.3 pedigree is 0.570-correlated with value — mostly redundant, not
complementary. **Recommendation: a single signal, not a composite.**

### 3.5 Promoted and relegated clubs

**What was investigated and why.** The brief requires explicit treatment of promotion and
relegation, and the professionally intuitive rule — "newly promoted clubs are the weakest" — is a
prior worth testing rather than assuming. Promotion and relegation are derivable from competition
changes between consecutive seasons: of 17,283 consecutive club-season pairs, 12.12% changed
competition, 6.05% were promoted, 5.87% relegated, 0.43% moved between competitions at the same
tier.

| Group | Cells | Mean attack rank in S | Mean GD rank in S | Mean prior value rank |
|---|---|---|---|---|
| Promoted into S | 1,047 | 0.4034 | 0.3814 | **0.1636** |
| Relegated into S | 1,191 | 0.6266 | 0.6434 | **0.8745** |
| Continuing | 15,256 | 0.5441 | 0.5441 | 0.5334 |
| New to the universe | 4,217 | 0.4814 | 0.4668 | — |

**The naive rule is refuted.** Promoted clubs are below average but nowhere near uniformly weakest:
their median attack rank is 0.364, **48.04%** finish in the bottom third, and **18.82%** finish in
the **top** third. Forcing promoted clubs to tier 4 would badly misclassify nearly one in five.

**And no special rule is needed.** Squad market value is denominated in euros, an absolute
cross-league scale, so a promoted club's prior-season squad simply ranks where it belongs in its new
competition — value rank 0.178, correctly near the bottom but with real spread. Relegated clubs
land at 0.874, and they genuinely do outperform (GD rank 0.639). **The chosen signal handles
promotion and relegation natively**; a bespoke adjustment would add assumptions without adding
information. This is a direct consequence of choosing value over sporting results: a goals-based
signal is league-relative and would need an explicit cross-league translation for exactly these
2,422 club-seasons.

### 3.6 League size and the shape of within-league strength

**What was investigated and why.** The brief forbids forcing equal-sized tiers absent evidence, so
the distribution of strength within leagues has to be looked at, not assumed.

Clubs per competition-season: min 6, q25 12, median 16, q75 19, **max 92**. 16.16% of
competition-seasons have fewer than 12 clubs; 0.16% fewer than 8.

Concentration of squad value, measured as top club ÷ league median and the share held by the top 2
(`evidence/x02_concentration.csv`):

| League tier | Cells | Median top/median | Median top-2 share |
|---|---|---|---|
| 1 | 50 | **6.61** | 0.3488 |
| 2 | 60 | 5.58 | 0.3156 |
| 3 | 79 | 4.77 | 0.4010 |
| 4 | 167 | 3.87 | 0.3312 |
| 5 | 163 | 2.96 | 0.3238 |
| 6 | 227 | 2.43 | 0.2736 |
| 7 | 221 | 2.07 | 0.2941 |
| 8 | 123 | 2.19 | 0.2859 |

Overall: top/median has median 2.88 and q95 **19.16**. Extreme cases are real and structural —
Argentina Primera Nacional 2025 (top/median **524**, top-2 share 0.941), Uruguay Primera División
2020 (212, 0.938), Honduran Liga Nacional 2023 (134, 0.940).

**Interpretation.** Strength is **not** evenly spread, and it is *most* concentrated in the
strongest leagues. The top of a league is further from its median than a quartile boundary
suggests, which is the evidence basis for a top tier narrower than 25%.

### 3.7 How many prior seasons, and how stable is the result

**What was investigated and why.** A tier that flips every year measures noise, not standing. One,
two and three prior seasons were compared on accuracy, coverage and stability simultaneously —
on the corrected `(comp, season, club)` key (see Section 10.2).

| Candidate | Coverage | vs ATTACK | vs GD | Tier unchanged year-on-year |
|---|---|---|---|---|
| **One prior season** | 0.7820 | **0.4366** | **0.4655** | 0.4802 |
| Mean of two prior seasons | 0.8067 | 0.4335 | 0.4588 | **0.5854** |
| Mean of three prior seasons | 0.8148 | 0.4299 | 0.4505 | 0.6242 |

**This is a genuine trade-off, not a dominance.** Two seasons costs **−0.0067** on goal-difference
agreement and buys **+0.1051** stability and **+0.0247** coverage. A third season buys a further
+0.0388 stability for −0.0082 accuracy.

**Recommendation: emit both, prefer two.** A 1.4% relative accuracy loss for a 22% relative gain in
year-on-year stability is a good trade for a variable whose professional purpose is to describe
standing. But because the judgement is close, both the one-season and two-season tiers are emitted
as separate columns, and the continuous percentile is emitted alongside, so feature selection can
settle it per objective with evidence rather than inheriting this call.

### 3.8 Do the resulting tiers separate real outcomes?

The final check: a tier built only from pre-season information should order what clubs actually do
during the season. Using the recommended signal and the 15/25/30/30 boundaries:

| Club tier | Cells | Goals/match | Conceded/match | **GD/match** | Mean attack rank |
|---|---|---|---|---|---|
| 1 | 2,103 | 1.653 | 1.110 | **+0.552** | 0.7455 |
| 2 | 4,459 | 1.449 | 1.208 | **+0.249** | 0.6451 |
| 3 | 5,198 | 1.255 | 1.353 | **−0.097** | 0.5081 |
| 4 | 5,734 | 1.134 | 1.454 | **−0.320** | 0.4156 |

Monotone on every column, in both the attacking and defensive directions, with a top-to-bottom gap
of **0.872 goals per match**. Year-on-year the tier is unchanged on 0.4726 of consecutive pairs and
within one tier on **0.8478** — it moves, but it does not jump.

---

## 4. The proposed methodology

### 4.1 Definition

For each club-season-competition cell `(club, season S, competition C)`:

1. **Strength signal** — minutes-weighted mean squad market value, aggregated over the club's
   **whole season across all competitions** (a club-season is one thing even when it spans two
   competitions):

   ```
   strength(club, S) = Σ_p [ minutes_p(S) × mv_start_p ] / Σ_p [ minutes_p(S) · 1(mv_start_p exists) ]
   ```

2. **Within-league percentile** — rank descending within `(C, S)`, so 0 is the strongest club:
   `strength_pct ∈ (0, 1]`.

3. **Tier boundaries** — `RULE V`:

   | Tier | Percentile band | Realised share | Meaning |
   |---|---|---|---|
   | **1** | top 15% | 0.120 | the league's elite |
   | **2** | next 25% | 0.255 | established upper half |
   | **3** | next 30% | 0.297 | lower half |
   | **4** | bottom 30% | 0.328 | the league's weakest |

   Chosen over equal quartiles (`RULE Q`, realised 0.228 / 0.260 / 0.239 / 0.273) on the Section 3.6
   concentration evidence. Both are emitted; see 9.3.

### 4.2 The fallback hierarchy, and the gap that stays open

Applied in order, with the source recorded per cell:

| Order | Source | Fires on (prior reference) | Accuracy where it fires |
|---|---|---|---|
| 1 | Squad market value | 0.7820 | 0.4366 / 0.4656 |
| 2 | Goals scored per match | 0.0238 (554 cells) | 0.3345 vs attack |
| 3 | **NULL, with a reason code** | 0.1942 | — |

The fallback raises coverage to **0.8058** and changes the ordering essentially not at all
(hierarchical 0.4350 / 0.4620 against value-only 0.4366 / 0.4656) — it extends reach without
diluting. Goal difference is deliberately **not** in the hierarchy: it is the least covered signal
(0.6959), it is less accurate than value, and it depends on the corrupt fields of Section 3.1.

On the own-season reference the same hierarchy reaches **1.0000** — 0.9648 from market value and
0.0352 from the fallback — because a club that played season S necessarily has season-S goals.
Coverage is therefore reported **by source** throughout Section 6, so a tier resting on the weaker
signal is never presented as though it rested on the stronger one.

**The remaining 19.42% of the prior reference is left NULL on purpose.** The brief has not yet approved imputation
procedures, and inventing a default tier here would hard-code an imputation decision into a shared
resource that three objectives consume. Each cell instead carries `club_tier_missing_reason` ∈
{`no_prior_season`, `no_valuation_coverage`, `insufficient_league_size`}, so each methodology can
choose its own treatment under separate approval.

### 4.3 Two as-of dates, one methodology

This is the design's one subtlety, and Constraint 1 forces it.

The strength signal is **minutes-weighted over season S**. Minutes played in season S are a
season-S outcome, and a player signed in August appears with non-zero season-S minutes. So the
own-season signal embeds both how much each player ended up playing and **who was at the club at
all**. Whether that is admissible depends entirely on where the cutoff sits:

| Objective / side | Prediction cutoff | Own-season signal | Why |
|---|---|---|---|
| Career classification A/B | season **end** | **Admissible** | season-S minutes precede the cutoff |
| Market value | season **end** | **Admissible** | same |
| Destination — **source** club | start of destination season | **Admissible** | the source season has finished |
| Destination — **destination** club | start of destination season | **INADMISSIBLE** | season-S minutes and squad follow the cutoff |

A note on how this was established: `transfer_cutoff` **equals** `season_start_d` in 95.58% of
destination observations, so comparing the two dates is circular and proves nothing. The argument
above rests instead on what enters the signal — season-S minutes as weights — which is
cutoff-relative by construction and needs no date forensics.

The resource therefore publishes the **same methodology at two reference points**, never merged:

- **`club_tier_season`** — as-of the **season end**; uses the club's own season S.
  For classification, market value, and the destination **source** side.
- **`club_tier_prior`** — as-of the **season start**; uses seasons ≤ S−1 only.
  Valid at every cutoff in every objective, and the **only** admissible tier for the destination
  side.

One methodology, one signal, one set of boundaries; only the as-of date differs, which is precisely
what "respecting each objective's prediction cutoff" requires. Each row carries its reference date
so a builder can assert cutoff safety mechanically, exactly as `e01_build.py` already does for the
economic fields.

The own-season reference is both better covered (**0.9648** against 0.7820) and more accurate
(**0.5125 / 0.5457** against 0.4366 / 0.4656) — the current squad predicts current performance
better than last year's squad does, as it should. Combined availability across both references is
**0.9834**.

### 4.4 Differing league sizes and group competitions

| Case | Cells | Rule |
|---|---|---|
| Fewer than 8 clubs with a signal | 2 (0.16%) | **No tier.** Reason `insufficient_league_size`. Four tiers over <8 clubs is not meaningful |
| 8–11 clubs | 208 (16.2%) | Tier assigned; tier 1 averages **1.0 club**. Flagged `club_tier_small_league` |
| 30+ clubs | 48 (3.7%) | Tier assigned across the whole competition; flagged `club_tier_grouped_competition` |

On group competitions: Segunda RFEF fields up to 92 clubs in a season, Serie C 63, Primera RFEF 42
— these are played in regional groups, and **no group identifier exists anywhere in the layer**
(checked across `s01_spells`; there is no group, division, conference, stage or region column, and
`fmt` carries only the season-calendar convention). Clubs in separate groups never meet, so a
single ranking compares clubs that did not play each other. The brief defines Club Tier as standing
"relative to other clubs in its own league", and Segunda RFEF *is* one league, so ranking across the
competition is literally correct — but the flag lets feature selection exclude or downweight these
48 cells rather than discovering the issue later.

Tier sizes that actually result:

| League size | Cells | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| 6–11 clubs | 208 | 1.0 | 2.1 | 2.6 | 2.9 |
| 12–15 | 322 | 1.1 | 3.0 | 3.5 | 3.8 |
| 16–20 | 571 | 2.0 | 4.1 | 4.7 | 5.1 |
| 21–29 | 138 | 2.8 | 5.3 | 6.2 | 6.7 |
| 30+ | 48 | 5.0 | 9.2 | 10.5 | 11.0 |

### 4.5 Player-seasons involving multiple clubs

**Evidence.** 68,478 of 839,785 player-seasons (**8.15%**) involve more than one club; 0.33%
involve three or more. For those, the share of the season's minutes at the most-played club is:
q10 0.553, q25 0.640, **median 0.790**, q75 0.923, q90 0.974 — at least 60% in **81.66%** of cases
and at least 80% in 48.34%.

**Proposal, consistent with the approved player-season construction rules.** Those rules already
attribute a player-season to its **most-played club**. Club Tier follows that attribution rather
than introducing a second, competing notion of "the player's club" — a dominant club exists in four
cases out of five, and a different rule here would make the club tier disagree with the competition
and league tier already attached to the same row. Alongside it, two companions let the alternative
be tested instead of assumed:

- `club_tier` — the tier of the most-played club (the primary, matching existing attribution)
- `club_tier_minutes_weighted` — minutes-weighted mean tier across all the season's clubs, a
  continuous value for the 8.15% where attribution is lossy
- `club_tier_n_clubs` — how many clubs the player-season spans, so rows with ambiguous
  attribution can be identified, weighted or excluded

For destination performance the question does not arise: source and destination clubs are explicit
per observation, and each takes its own tier under the 4.3 reference rule.

---

## 5. Required data structure

A single shared resource, `club_tier/data/club_tier.parquet`, keyed
**`(club, season, competition)`** — the same grain as the club-season-competition cell, so it joins
to every objective without fan-out:

| Column | Type | Notes |
|---|---|---|
| `club` | string | join key; **reference information, never a predictive input** |
| `season` | int16 | join key |
| `comp` | string | join key; reference information |
| `tier` | float | existing League Tier 1–8, carried for convenience |
| `club_tier_season` | int8 | **1–4**, as-of season end; nullable |
| `club_tier_season_pct` | float | continuous within-league percentile behind it |
| `club_tier_prior` | int8 | **1–4**, as-of season start, seasons ≤ S−1 only; nullable |
| `club_tier_prior_pct` | float | continuous percentile behind it |
| `club_tier_prior2` | int8 | two-prior-season variant (§3.7); nullable |
| `club_tier_prior2_pct` | float | continuous percentile behind it |
| `club_tier_source` | string | `value` / `attack` / `none` |
| `club_tier_asof_season` | date | reference date for `club_tier_season` |
| `club_tier_asof_prior` | date | reference date for `club_tier_prior` |
| `club_tier_missing_reason` | string | `no_prior_season` / `no_valuation_coverage` / `insufficient_league_size` |
| `club_tier_small_league` | bool | <12 clubs |
| `club_tier_grouped_competition` | bool | ≥30 clubs, group structure, no group id available |
| `n_clubs_in_league` | int16 | denominator behind the percentile |
| `squad_value_eur` | float | the raw strength signal, for auditing |
| `squad_value_coverage` | float | minutes-weighted valuation coverage |
| `def_fields_valid` | bool | the §3.1 gate, exposed for any downstream defensive aggregate |

Per objective, attached to each observation:

- **Classification A/B, market value** — `club_tier_season` (+ `_pct`, `_source`), plus
  `club_tier_minutes_weighted` and `club_tier_n_clubs` per §4.5.
- **Destination performance** — `club_tier_season_s` for the source club (admissible per §4.3) and
  `club_tier_prior_d` for the destination club (the only admissible choice), beside the existing
  `ctx_src_tier` / `ctx_dst_tier`. For the multi-season setting, the same pair per historical slot.

### 5.1 Placement in the five-class input specification

Club Tier is a **raw candidate input alongside League Tier**, exactly as the brief specifies, and it
inherits the existing classes without new machinery:

| Field | Class | Reasoning |
|---|---|---|
| `club_tier_season`, `club_tier_prior`, `club_tier_prior2`, their `_pct` | **`predictive_input`** | candidate model inputs; contribution tested per objective later |
| `club_tier_source`, `club_tier_asof_*`, `club_tier_missing_reason`, `club_tier_small_league`, `club_tier_grouped_competition`, `n_clubs_in_league`, `squad_value_coverage`, `def_fields_valid` | **`supporting_availability`** / **`structural_metadata`** | describe the tier's provenance and admissibility; not inputs |
| `squad_value_eur` | **`structured_source`** | raw information for feature engineering, auditable, not an input itself |
| `club`, `comp` | **`context_reference_key`** | **already their class today.** Names stay as reference information and are excluded at representation construction, not by deletion — satisfying Constraint 4 with no change to the registry |

Only the first row adds anything to the predictive vector. Everything else is already-provided-for
supporting context, which is why this resource does not disturb the 370 validation checks.

---

## 6. Coverage this proposal commits to

Measured by joining the candidate tier onto the real observation keys of all 32 enriched datasets
(`x03_design.txt` §3.7–3.8):

| Objective | Observations | With a club tier | …of which from market value | Reference used |
|---|---|---|---|---|
| Classification A | 2,101 | **1.0000** | 0.9971 | `club_tier_season` |
| Classification B | 3,754 | **0.9845** | 0.9835 | `club_tier_season` |
| Market value | 58,057 | **1.0000** | 0.9872 | `club_tier_season` |
| Destination — source club | 20,091 | **1.0000** | — | `club_tier_season_s` |
| Destination — destination club | 20,091 | **0.8246–0.8347** | — | `club_tier_prior_d` |
| Destination — both clubs | 20,091 | **0.8246–0.8347** | — | — |

Coverage by source for the resource as a whole: `club_tier_season` is 0.9648 market value /
0.0352 fallback / 0.0000 missing; `club_tier_prior` is 0.7820 / 0.0238 / 0.1942. The destination
pair is limited entirely by the destination side, so "both clubs" equals the destination-club
figure. Classification B's 1.55% shortfall is club-season keys that do not resolve into the
spell universe, not a tier-construction failure.

For contrast, a prior-season-only design — the obvious first design — would deliver classification A
**0.5012**, market value **0.5110** and destination-both **0.3473–0.3955**. The two-reference design
in §4.3 is what makes the variable usable rather than nominal.

---

## 7. Limitations, and alternatives considered and rejected

### 7.1 The destination-side ceiling is structural

Destination-club coverage stops at ~0.83 and cannot honestly be raised. The destination season has
not begun at the cutoff, so no spell at the destination club spans it; the club's own season-S
squad is exactly the "future squad information" the brief prohibits. The ~17% shortfall is clubs
with **no observed prior season at all** — clubs promoted into a covered competition from a division
outside the 131, and the whole of 2015, the first observed season (prior-season availability is
**0.0000** for 2015 and 0.6840 for 2016, reaching ~0.89–0.90 by 2022–2025). For those, nothing
admissible exists. **This is a limit of the cutoff rule, not a data gap**, and the honest response
is a NULL with a reason code, not a fabricated tier.

### 7.2 Alternatives rejected, with reasons

| Alternative | Why rejected |
|---|---|
| **Tier from sporting results** (the intuitive choice) | 0.322–0.385 against value's 0.466; depends on the §3.1 corrupt fields; needs a cross-league translation for the 2,422 promoted/relegated club-seasons that value handles natively |
| **Composite of value and pedigree** | Measurably **worse than value alone** (0.430 vs 0.466). Pedigree is 0.570-correlated with value — redundant, not complementary |
| **Prior league tier as the tier** | Weakest signal by far (0.167 / 0.189), and near-degenerate within a competition-season |
| **"Promoted ⇒ tier 4"** | Refuted in §3.5: 18.82% of promoted clubs finish in the top third of their new league |
| **Equal quartiles (`RULE Q`)** | Defensible, and emitted as an alternative — but §3.6 shows strength is concentrated, most sharply in the strongest leagues |
| **Per-league data-driven breaks** | Most faithful in principle, but unstable on a median of 16 clubs, and it destroys cross-league comparability of the tier label |
| **A single as-of date** | Either leaks on the destination side or halves coverage everywhere else (§6) |
| **Imputing the 19.1% gap** | Would hard-code an unapproved imputation into a resource three objectives share |

### 7.3 Residual limitations

- **Squad value coverage collapses at league tier 8** (minutes-weighted median 0.2372; only 27.52%
  of tier-8 club-seasons reach 0.70 coverage). The tier is correspondingly least reliable there;
  `squad_value_coverage` is exposed so it can be filtered on.
- **Market value is endogenous to perceived quality**, not an independent measurement. It is a
  market consensus, and it is validated here only against sporting output.
- **48 grouped competition-seasons** rank clubs that never met (§4.4).
- **The tier moves**: unchanged on only 0.4726 of consecutive seasons, though within one tier on
  0.8478. The two-season variant raises that to 0.5854.
- **Validation targets are themselves reconstructed**, not official league tables. Goals scored is
  sound; goal difference is restricted to the 86.32% of competition-seasons passing the gate.

---

## 8. What implementation would involve, on approval

1. `c01_build_club_tier.py` — build `club_tier.parquet` at `(club, season, comp)` grain per §4–5.
2. `c02_validate_club_tier.py` — assert: key uniqueness; tiers within 1–4; percentiles within
   (0,1]; realised tier shares; **no row where `club_tier_prior` draws on season ≥ S**; monotone
   goal difference across tiers; coverage per objective matching §6.
3. Extend `e01_build.py` to attach the tier per §5, and `e03_specification.py` to register the new
   fields per §5.1 — additive only; the existing 370 checks and all populations, targets, splits,
   metric sets and history settings are untouched.
4. Re-run `e01 → e03 → e02` and confirm the check count rises by the new assertions with **0
   failures**.
5. Document in both `SHARED_RAW_INPUT_LAYER.md` files so classical and advanced methodologies read
   the identical resource.

**None of this has been done.** Awaiting approval of the methodology above.

---

## 9. Reproduction

Run from the repository root, in order:

```
python -X utf8 -W ignore -I research/.../club_tier/scripts/x01_feasibility.py
python -X utf8 -W ignore -I research/.../club_tier/scripts/x02_signals.py
python -X utf8 -W ignore -I research/.../club_tier/scripts/x03_design.py
python -X utf8 -W ignore -I research/.../club_tier/scripts/x04_verify.py   # exits non-zero on drift
python -X utf8 -W ignore -I research/.../club_tier/scripts/x05_verify_proposal.py   # likewise
```

| Script | Produces |
|---|---|
| `x01_feasibility.py` | universe, squad coverage, team-results reconstruction, value coverage, promotion/relegation |
| `x02_signals.py` | the defensive gate, the five candidate signals, coverage, agreement, out-of-sample validation, promoted/relegated, league shape |
| `x03_design.py` | fallback hierarchy, competition structure, tier boundaries, stability, discrimination, multi-club seasons, coverage per objective, the second reference point, lag depth |
| `x04_verify.py` | the lag-join correction and **20 headline assertions — all passing** |
| `x05_verify_proposal.py` | **55 further assertions** recomputed from source for every dataset-derived figure in this document — all passing |

Between them, `x04` and `x05` re-derive **75 of the numbers quoted here**; both exit non-zero on
any drift, so the document cannot silently fall out of step with the evidence.

### 9.1 Three corrections made during the investigation

Recorded because each changed reported numbers:

1. **The working frame was inflated.** `x02` originally lagged on `(club, season)` while the frame
   is keyed `(comp, season, club)`; because 220 club-seasons span two competitions, the join
   produced 22,078 rows for 21,711 cells. Fixed by collapsing the prior season to one record per
   `(club, season)` first — rebuilding ratios from re-summed numerators rather than averaging
   ratios — with an assertion that the join preserves row count. All §3 numbers are post-fix;
   conclusions were unchanged and value's advantage grew slightly (0.4240→0.4366 attack,
   0.4534→0.4656 GD).
2. **The lag-depth conclusion reversed.** On the inflated frame, two prior seasons appeared to
   *improve* accuracy; corrected, one prior season is most accurate and two trades −0.0067 accuracy
   for +0.1051 stability. §3.7 states it as the trade-off it is.
3. **The promoted-club figures were quoted from the pre-fix run**, and `x03`'s *saved* frame was
   separately inflated by its own section-3.9 lag merge. Writing `x05` is what caught both. The
   promoted-club conclusion survives but is weaker than first stated: 18.82% of promoted clubs
   finish in the top third of their new league, not 23.79%, and the median attack rank is 0.364
   rather than 0.389. §3.5 and §7.2 carry the corrected figures, and `x03` now asserts that the
   frame it saves is not inflated.

A note on the pattern behind all three: each arose from joining a `(club, season)`-keyed table onto
a `(comp, season, club)`-keyed frame. Any implementation of this resource should assert row-count
preservation at every join, which is why §8 step 2 makes key uniqueness the first validation check.
