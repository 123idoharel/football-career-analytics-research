# Supplementary research materials

Three standalone documents, each readable on its own. They sit here rather than inside
[`../02_feature_engineering/`](../02_feature_engineering/) because they serve the wider research
programme rather than the feature-engineering record specifically.

| document | what it is | read it when |
|---|---|---|
| [`PROFESSIONAL_LEVEL_INDEX_MOTIVATION.md`](PROFESSIONAL_LEVEL_INDEX_MOTIVATION.md) | **4.1** — why market value alone cannot measure a player's current professional level, and why a cross-league professional measure is needed. Built from the approved PLI methodology plus empirical findings from this project's own completed research | writing the motivation section of the paper, or presenting the case for the index |
| [`FIRST_PAPER_CLASSIFICATION_FINDINGS.md`](FIRST_PAPER_CLASSIFICATION_FINDINGS.md) | **4.2** — a substantive account of the completed first paper on career classification: design, results, hypothesis verdicts, limitations. Metrics preserved exactly as published | citing the first paper, or explaining what this project already established |
| [`FEATURE_ENGINEERING_SUMMARY.md`](FEATURE_ENGINEERING_SUMMARY.md) | **4.3** — the short but technically substantial version of the feature-engineering and selection record: objectives, the three approaches, MALMAS and LLM SELECT configurations, statistical rules, decisions, sensitivity results, comparative findings | preparing a presentation, a supervisor discussion, or a paper draft without reading the full record |

The full technical record document 4.3 summarises is
[`../02_feature_engineering/F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md`](../02_feature_engineering/F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md).

---

## Three constraints that apply across all three documents

1. **No predictive model has been trained in the feature-engineering stage.** Retention, statistical
   relevance and LLM-assessed usefulness are **not** evidence of predictive superiority. Any claim
   that one approach is "better" must wait for downstream evaluation.
2. **The Professional Level Index has since been built and evaluated; refinement continues.**
   Document 4.1 argues the *motivation* for the index and was written before the index existed, so
   it should be read for why the measure is needed, not for what the built index shows. Two indices
   are now complete and frozen — a classical statistical index over 427,558 player-seasons and an
   LLM-scored index over 5,634 — and they have been compared on the same player-seasons (Spearman
   0.47; 0.53 excluding goalkeepers). A second LLM version, with a revised prompt and a new
   evaluation sample, is **in progress and not approved**. The research is in
   [`../03_professional_level_index/`](../03_professional_level_index/).
3. **In the first paper, discrimination and categorical identification are
   different things** and must not be reported as one. The study's sharpest case — ROC AUC 0.967
   alongside Recall 0.000 for Superstar defenders — is the reason document 4.2 keeps them apart
   throughout.

---

## Where the three connect

The first paper (4.2) found that **market value and transfers was the most important feature
family in every model**, while declaring that market value also enters the definition of the career
classes — so its prominence cannot be read as an independent contribution. That confound is the
starting point of 4.1, which sets out why a professional-level measure independent of economics is
needed, and reinforces it with evidence from the feature-engineering work (4.3): the market-value
objective retains **under 40%** of professional football metrics but **63%–83%** of contextual ones,
while a genuine football-performance objective reverses the ordering.
