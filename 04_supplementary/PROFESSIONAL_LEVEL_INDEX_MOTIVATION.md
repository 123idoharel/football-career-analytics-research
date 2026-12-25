# Why market value is not a measure of a player's professional level

**Supplementary research document 4.1** · compiled 2026-12-24

**Status, stated at the top because it governs everything below.** This document is the case for
*why* a cross-league professional measure is needed. It was written against the approved research
design, before any index existed, and it is **not** a report on the index.

**The Professional Level Index has since been built and evaluated.** Two indices are complete and
frozen: a classical statistical index covering 427,558 player-seasons, and an LLM-scored index
covering 5,634, built independently and compared on the same player-seasons (Spearman 0.47; 0.53
excluding goalkeepers). A **second LLM version** — revised prompt, new evaluation sample, 112
reference players — is **in progress and not approved**; no version 2 scores exist. That research,
its evaluation and its findings are in
[`../03_professional_level_index/`](../03_professional_level_index/), and that is where to look for
what the index does. Nothing *in this document* is evidence that the index works: what follows
argues the need, which is a separate question from whether the construction succeeds.

---

## 1. The problem in one paragraph

Football analytics needs a way to say *how good a player currently is*, comparably across
competitions. The obvious candidate is **transfer market value**, which is available, continuous,
widely understood and already used as a de facto quality ranking throughout the industry and the
literature. This document sets out why market value cannot carry that role: it is a **price**, and a
price is a forward-looking, economically determined quantity that answers a different question from
*how well did this player play*. The two are strongly related, and that relation is exactly what
makes the substitution tempting and the error easy to miss.

---

## 2. What market value actually measures

A transfer market value is **the expected price of acquiring a player's registration**. Its
determinants are not confined to demonstrated ability. At minimum it embeds:

| determinant | why it moves price without moving professional level |
|---|---|
| **Age and remaining career** | a 21-year-old and a 31-year-old playing to an identical standard carry very different prices, because the buyer purchases *future seasons*, not the observed one |
| **Expected future development** | price capitalises potential; a player who has not yet played well can be expensive on projection alone |
| **Contract length and status** | the same player is worth materially less with twelve months remaining; a free agent's market value and transfer price diverge completely |
| **Club wealth and league economics** | the buying and selling clubs' resources set the range in which a price can land |
| **League visibility** | a player in a widely televised competition is priced by more bidders than an equally good player in a peripheral one |
| **Nationality, work permits and squad rules** | homegrown status, non-EU quotas and similar rules shift price without touching performance |
| **Position and role scarcity** | scarcity premia are market facts, not professional ones |
| **Injury history and perceived risk** | price discounts risk; the standard a player demonstrated when fit is unaffected |

The research record states the consequence directly: *"market value is biased by age, contract,
nationality, league visibility and club wealth, and **is not a professional level measure**."*

### 2.1 The decisive structural point: current ability against expected future value

**Market value is a forward-looking expectation; professional level is a backward-looking
observation.** A player's level in a season is a fact about football that was played. A player's
market value at the end of that season is a forecast about seasons not yet played, discounted by
contract and risk.

These come apart systematically rather than randomly, and the direction is predictable:

- **Young players are priced above their demonstrated level**, because the price includes
  development that has not happened yet.
- **Older players are priced below their demonstrated level**, because the remaining horizon is
  short, however well they are still playing.

A measure of *current professional level* that inherits this age gradient is not measuring current
professional level. It is measuring the market's view of a player's remaining economic life. **For
any analysis in which age is a variable of interest — development, peak identification, career
trajectory, recruitment at different career stages — using price as the quality variable builds the
confound into the design.**

---

## 3. Empirical evidence from this project's own completed research

Three independent findings from research already completed in this project bear on the question. All
three are descriptive; none of them, individually or together, establishes that any particular index
would be better.

### 3.1 Market value dominates career-class prediction — and that is a warning as much as a result

The first paper on career classification ran SHAP analyses over 48 non-linear models and ranked
six feature families by mean importance rank percentile:

| feature family | raw | normalized |
|---|---:|---:|
| **Market value and transfers** | **0.6241** | **0.6263** |
| Demographic and physical | 0.5902 | 0.5962 |
| Participation and competitive context | 0.5326 | 0.5363 |
| Traditional performance metrics | 0.4785 | 0.4816 |
| Developmental features | 0.4527 | 0.4623 |
| Advanced performance metrics | 0.4442 | 0.4351 |

**The economic family ranked first in both representations**, and the single most recent observed
market value (`mv_log_last_horizon`) was selected in **all 16 datasets**, appeared among the three
most important features in **47 of 48 models**, and reached a mean importance rank percentile of
**0.9820**.

**The study's own caveat is the important part, and it is stated in the paper rather than left
implicit:** market value also enters some of the criteria that *define* the career classes, so there
is partial conceptual overlap between predictor and outcome. The paper concludes that this
prominence *"should not be interpreted as evidence that economic information independently
contributes to the prediction of professional success."*

**The methodological lesson generalises beyond that one study.** Market value is so widely used both
as an input and as a component of outcome definitions that it tends to appear important partly
because it is already inside the target. **A quality measure built from football alone cannot have
this problem**, which is precisely why the PLI design excludes economic information from
construction entirely and reads market value only once, after the index is frozen and hashed.

### 3.2 Predicting market value is substantially not a football problem

The feature-engineering research reported in the companion document selected features for four
prediction objectives using two independent selection methods on identical candidate pools. For the
**market-value** objective, the professional content retained was the lowest of any objective, under
both methods:

| objective | professional content retained (LLM / statistical) | contextual content retained (LLM / statistical) |
|---|---:|---:|
| **market_value** | **39.4% / 38.4%** | **82.5% / 63.1%** |
| classification_A | 53.7% / 44.6% | 70.5% / 56.3% |
| classification_B | 60.8% / 48.0% | 72.0% / 66.1% |
| destination_performance | 66.8% / 79.1% | 57.2% / 58.8% |

**Market value is the only objective where fewer than 40% of professional football metrics clear a
relevance screen under either method, while 63%–83% of contextual variables — age, career stage,
competition, club context, playing time, transfer history — do.**

The contrast with **destination performance** is the informative part. That objective predicts
*next-season football performance*, and there the ordering reverses: professional metrics are
retained at 66.8%/79.1% and contextual at 57.2%/58.8%. **The same candidate pool, the same selection
machinery, opposite compositions — because one target is a price and the other is football.**

> **This is the clearest empirical statement this project can make on the question.** Price and
> performance are associated, but the variables that carry information about a price are substantially
> not the variables that carry information about playing well.

### 3.3 Trajectory evidence points the same way

Within the classical arm, the *same family* of hand-engineered historical professional constructions
— performance against peak, against previous season, against prior mean, and slope — is retained at:

| objective | retention of historical professional constructions |
|---|---:|
| classification_B | **7.1%** |
| classification_A | **15.4%** |
| destination performance | 78.0% |
| **market value** | **84.2%** |

**A player's professional trajectory is strongly associated with his price and weakly associated with
his eventual career class.** Price tracks form and direction of travel. This is consistent with
market value behaving as a forward-looking expectation that updates on recent performance, and it is
a further reason not to treat price as a statement about the standard a player demonstrated.

---

## 4. Why a cross-league measure specifically

Even setting aside the forward-looking problem, market value fails a requirement that is central to
this project's work: **comparing players across competitive environments.**

**Observed output confounds the player with his circumstances** — the difficulty of the competition,
his tactical role, the quality of his team, his playing time, and chance. Raw per-90 metrics are not
comparable between a top-five league and a tier-6 competition. The obvious repairs do not work:

| candidate | why it fails as a cross-league quality measure |
|---|---|
| **raw metrics** | not comparable across environments at all |
| **within-league percentiles** | say "above average *for this league*"; by construction they cannot support cross-environment comparison |
| **market value** | *is* cross-league comparable, but is a price — it carries league visibility and club wealth directly, so it ranks environments as much as players |
| **league tier** | a property of the competition, not of the player |

A cross-league **professional level** measure is the missing object: the standard a player
demonstrated, on a scale whose meaning does not depend on where he played, so that *"two forwards
with the same score played to the same professional standard, whether in the Premier League or the
Icelandic Besta-deild karla."*

### 4.1 Market value cannot even serve as the validation target everywhere

A practical constraint reinforces the point. Market value covers **77.6%** of the scoreable
population, and coverage is **highly uneven by tier — 99.1% at tier 1 against 40.8% at tier 8**
(99.6% and 48.9% on the evaluation sample's own measurement).

> **The index is best compared where it is least needed and least compared where it is most novel.**

Market value is abundant exactly where cross-league comparison is easy — the top of the pyramid, where
everyone is watching — and scarce exactly where an independent professional measure would add the
most. This is both an argument for building the measure and an honest limit on how well it can be
externally checked.

---

## 5. What a successful index would and would not look like

The approved evaluation design makes an unusual and important commitment: **a near-perfect
correlation with market value would be a negative result, not a success.** If the index reproduced
price, it would be a redundant re-derivation of something already available.

| correlation with market value | reading |
|---|---|
| near-perfect | **failure** — the index is a price proxy |
| **substantial but imperfect** | **convergent validity** — the target |
| negligible | the index is not measuring football quality |

**The value proposition is the systematic, football-explicable disagreement**, and the design
examines it directly: players in the same league with very different prices (do their scores differ,
and in the same direction?), players with similar scores but different prices, and players with
similar prices but very different scores.

**The evaluation explicitly cannot conclude that the index is right where it disagrees with price**,
because market value is biased in the ways listed in section 2 and is not a professional level
measure. *Disagreement is the thing being catalogued, not adjudicated.*

---

## 6. Honest limits on what the proposed index can deliver

Required reading alongside anything positive above. These are the design's own declared limitations.

1. **There is no ground-truth professional level label.** No analysis in the design establishes
   correctness. The construct is defined, not validated against a known answer.
2. **External comparison is concentrated at the top of the pyramid** (§4.1), and the recognition
   lists — Ballon d'Or, FIFPRO World 11, European Golden Shoe — cover only a few dozen players in
   tiers 1–2, and serve as a **supplementary sanity check only**.
3. **The central methodological question is open.** How to make scores comparable across competitive
   environments is explicitly *"the central open question of the classical approach"* and is not
   settled by the methodology document.
4. **Movement-based calibration would be quantified, not solved.** A player's metrics changing after
   a league move **does not identify a difference in competitive difficulty** — development and
   decline, tactical role, team quality, selection and playing opportunity all produce the same
   observation. Severe selection into downward moves has already been measured in this project. If
   that direction is pursued, upward- and downward-derived estimates must be reported separately,
   because their divergence measures residual selection directly.
5. **A composition artefact may remain.** In a related cross-league measure, an apparent spread of
   **26.06 points** across destination environments at economic parity, against an anchor spread of
   2.97, fell to **14.32** under per-destination-tier re-centring — implying roughly **45% of the
   apparent cross-league effect was a centring artefact** of differing player composition rather than
   a real difference between environments.
6. **Hand-assigned league tiers are time-invariant** across a decade in which real league strength
   moved.
7. **Role heterogeneity is only partly handled** — the median midfielder plays his nominal role **41%**
   of the time.
8. **Reference profiles are researcher-rated illustrative anchors**, not validated labels.
9. **Minutes thresholds define who the index speaks about** — a player with 300 minutes has no index.
10. **No cross-position comparability is claimed.** The scale is defined within positional group.
11. **Both proposed approaches read the same underlying metrics**, so a defect in the source data
    would affect both, and their agreement would not reveal it.

---

## 7. Conclusions suitable for the paper and the presentation

1. **Market value is a price, not a performance measure.** It answers *what would it cost to sign this
   player*, which embeds age, contract, club wealth, league visibility, nationality rules and risk.
   Professional level answers *how well did this player play*. (§2)
2. **The two separate systematically, not randomly.** Price is forward-looking and professional level
   is backward-looking, so young players are priced above their demonstrated level and older players
   below it. Any analysis in which age matters inherits this confound. (§2.1)
3. **This project has measured the separation.** Under two independent selection methods on identical
   candidate pools, the market-value objective retains under 40% of professional football metrics but
   63%–83% of contextual ones, while a genuine football-performance objective reverses the ordering.
   (§3.2)
4. **Price tracks trajectory; career class does not.** The same historical construction family is
   retained at 84.2% for market value and 7.1%–15.4% for career class. (§3.3)
5. **Economic information is also entangled with how success is defined**, which inflates its apparent
   importance wherever outcome definitions use it — a confound the first paper found and
   declared. (§3.1)
6. **No existing quantity meets the requirement.** Raw metrics are not cross-league comparable,
   within-league percentiles cannot be by construction, league tier describes competitions rather than
   players, and market value is a price. (§4)
7. **A measure of demonstrated professional standard, independent of competition and of economics, is
   therefore a genuine gap** — and the gap is widest in exactly the environments where market value is
   least available. (§4.1)
8. **The index that fills it has since been built, so what it delivers is now a question for its
   evaluation rather than for this document.** The classical and first LLM indices are complete,
   frozen and compared. Cross-environment comparability remains the sharpest open question: for
   goalkeepers the median 90% interval is still 46 points, and the evaluation recommends reporting
   them separately. **The motivation is well evidenced here; the evidence about the solution is in
   [`../03_professional_level_index/`](../03_professional_level_index/).** (§6)

---

## 8. Sources

All material is drawn from the project's own approved records; no claim here is new research.

| | |
|---|---|
| construct, boundaries, research problem, contribution | [`../03_professional_level_index/methodology/PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md`](../03_professional_level_index/methodology/PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md) §1 |
| population (427,558 scoreable player-seasons, 111,935 players) | same, §2.6 |
| competitive-context adjustment, transfer-calibration limits, composition artefact | same, §4.4, §4.4.1, §4.4.2 |
| relationship with market value, coverage, interpretation protocol | same, §9.3 |
| limitations to carry into the write-up | same, §12.3 |
| population construction and the three traps | [`../03_professional_level_index/methodology/DATA_CONSTRUCTION.md`](../03_professional_level_index/methodology/DATA_CONSTRUCTION.md) |
| SHAP feature-family results, H2B and the overlap caveat | [`../01_first_paper_career_classification/P9_paper/manuscript/workspace/CH6_Results_and_Discussion.md`](../01_first_paper_career_classification/P9_paper/manuscript/workspace/CH6_Results_and_Discussion.md) §6.9, [`CH7_Conclusions.md`](../01_first_paper_career_classification/P9_paper/manuscript/workspace/CH7_Conclusions.md) §7.2.4 |
| professional vs contextual retention by objective | [`../02_feature_engineering/F9_final_vectors_and_comparison/outputs/tables/T10_objective_nature_retention.csv`](../02_feature_engineering/F9_final_vectors_and_comparison/outputs/tables/T10_objective_nature_retention.csv) |
| historical construction retention by objective | [`../02_feature_engineering/F9_final_vectors_and_comparison/outputs/tables/T12_classical_block_retention.csv`](../02_feature_engineering/F9_final_vectors_and_comparison/outputs/tables/T12_classical_block_retention.csv) |
