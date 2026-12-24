# Manuscript back matter and appendix — 2026-10-23

Everything that follows the article's main body, plus the review of the body itself.

| File | What it is |
|---|---|
| `ARTICLE_REVIEW_AND_CORRECTIONS.md` | Section-by-section review of Chapters 1, 2, 4, 5, 6, 7 against the frozen artefacts and the reference NBA article. Contains six numbered numerical/factual corrections (C1–C6) and five disclosure additions (D1–D5), each as complete paste-ready replacement text, plus a draft abstract and keywords and a pre-submission checklist. |
| `APPENDIX.md` | Appendices A–I. ~2,670 lines, ~360 table rows of data per the section census. **Generated — do not hand-edit.** |
| `BACK_MATTER.md` | Acknowledgements, ORCID iDs, ethical approval and informed consent, author contributions, funding, declaration of conflicting interests, data availability statement, seven notes, and 42 references. Eleven bracketed placeholders remain for the author. |
| `build_appendix.py` | Generates Appendices A–D from the frozen CSVs. |
| `build_appendix2.py` | Generates Appendices E–I from the frozen CSVs. |

## Regenerating the appendix

```
python -I build_appendix.py
python -I build_appendix2.py
cat _part1.md _part2.md > APPENDIX.md && rm _part1.md _part2.md
```

Both scripts are read-only with respect to every frozen artefact. They read from:

- `research/academic_research/04_raw_E11_E18/e18_freeze/results/` (RAW arm)
- `sagi_pool/SAGI_NORMALIZED_E10_E18/e18_freeze/results/` (NORMALIZED arm)
- `research/academic_research/E19_RAW_VS_NORMALIZED/tables/` (joint comparison)

If any of those is ever amended, rerun rather than editing `APPENDIX.md`.

## Constraints observed

- No frozen dataset, label, model result or experiment output was altered.
- Nothing was written into `research/academic_research/PAPER_WRITING_PACKAGE/`, whose own README
  forbids it.
- Chapter 3 (the literature review) was deliberately **not** written, per instruction.
- No value in `APPENDIX.md` was recomputed: every figure is read from a frozen CSV, with
  round-half-up formatting applied at display time only. The two exceptions, both labelled as
  such in place, are the cross-algorithm means in D.3 (averages of already-aggregated D.2
  figures) and the disjoint error decomposition in F.3 (arithmetic on the frozen shape counts).
- The claims guardrail from the writing package is respected throughout: no causal claim, no
  incremental-value claim for any feature family, no representation-level significance claim, no
  independent predictive claim for market valuation, and no overall-superiority claim for either
  representation.
