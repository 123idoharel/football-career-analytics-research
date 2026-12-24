"""Step 5.2 — PROFESSIONAL_LEVEL_INDEX_RESULTS.md (§11.1 step 24).

Assembles the results file: header with both freeze hashes, the key-findings section (5.2/KEY_FINDINGS.md,
written after all analyses were run), then every step report in methodology order, with figure links.
"""
import re

from common import ROOT, verify_freezes

ORDER = [("4.1", "STEP_4_1_REPORT.md", "§9.1 Consistency"),
         ("4.2", "STEP_4_2_REPORT.md", "§9.2 Professional level score distributions"),
         ("4.5", "STEP_4_5_REPORT.md", "§9.3 Relationship with market value"),
         ("4.3", "STEP_4_3_REPORT.md", "§9.4 Differentiation between professional performance levels"),
         ("4.4", "STEP_4_4_REPORT.md", "§9.5 Professional development over time"),
         ("4.6", "STEP_4_6_REPORT.md", "§9.6 Exceptional-player recognition (supplementary)"),
         ("5.1", "STEP_5_1_REPORT.md", "§9.7 Comparing the two approaches"),
         ("4.7", "STEP_4_7_REPORT.md", "Supplementary results (post-hoc)")]


def demote(text, step):
    lines = text.splitlines()
    body = []
    for ln in lines[1:]:                                   # drop the report's own H1
        if ln.startswith("Frozen indices"):
            continue
        if ln.startswith("#"):
            ln = "#" + ln
        # make figure / file references point into the step folder
        ln = re.sub(r"`((?:fig_|[A-Z0-9_]+\.)[^`]*\.(?:png|csv|parquet))`", rf"`{step}/\1`", ln)
        body.append(ln)
    return "\n".join(body).strip()


def main():
    fz = verify_freezes()
    key = (ROOT / "5.2" / "KEY_FINDINGS.md").read_text(encoding="utf-8")
    out = ["# Professional Level Index — results", "",
           f"Classical index (frozen {fz['classical_frozen_on']}, `classical_sha256 " + fz["classical_sha256"] + "`, output `"
           + fz["classical_output_sha256"] + f"`) and LLM index (frozen {fz['llm_frozen_on']}, `llm_sha256 " + fz["llm_sha256"]
           + "`, output `" + fz["llm_output_sha256"] + f"`; configuration {fz['llm_configuration']}, model "
           f"`{fz['llm_model']}`). Hashes re-verified when this file was built; both indices were refrozen on "
           "2026-12-23 after a first evaluation, including market value and awards, had been seen (E17), so this is not a "
           "blind test. Superseded results: `_v1_archive_before_refreeze/`.", "",
           "Paths are relative to `PL_EVALUATION_STEP/`. Decisions: `EVAL_DECISIONS.md` (E1–E12 pre-specified "
           "before any §9 statistic; later entries post-hoc). There is no ground-truth label: no analysis below "
           "establishes that either index is correct.", "", key.strip(), ""]
    for step, f, title in ORDER:
        out += ["---", "", f"## {title}  (step {step})", "", demote((ROOT / step / f).read_text(encoding="utf-8"), step),
                ""]
    (ROOT / "PROFESSIONAL_LEVEL_INDEX_RESULTS.md").write_text("\n".join(out), encoding="utf-8")
    print(f"wrote {ROOT / 'PROFESSIONAL_LEVEL_INDEX_RESULTS.md'} ({len(out)} lines)")


if __name__ == "__main__":
    main()
