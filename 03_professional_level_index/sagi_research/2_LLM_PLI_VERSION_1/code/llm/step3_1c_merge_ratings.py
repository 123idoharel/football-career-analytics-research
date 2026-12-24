"""Step 3.1c — merge the two researchers' independent ratings, report agreement, resolve, publish
(methodology §7.2.2 Stage 3, §7.2.5).

Run 1 (both rating workbooks complete): writes RATING_COMPARISON.xlsx and RATING_AGREEMENT.csv.
    Profiles whose ratings differ by <= 5 points get FINAL = mean of the two. Profiles differing by > 5 are
    flagged: discuss and type the agreed FINAL, or type REPLACE (then pick another candidate in
    REFERENCE_SELECTION.xlsx and run step3_1b_rating_sheets.py --add).
Run 2 (every flagged profile resolved, every slot filled): writes REFERENCE_PROFILES.json (3.1/ and pli/data/),
    with both raters' independent scores, the final value and the selection provenance.
"""
import json
import sys
from datetime import date

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

from common import C, ROOT, POSITIONS, metric_names, md
from step3_1a_shortlist import pos_string

OUT = ROOT / "3.1"
GAP = 5.0


def read_rater(r):
    rows = []
    for f in sorted(OUT.glob(f"RATING_{r}*.xlsx")):
        wb = load_workbook(f, data_only=True)
        for pos in POSITIONS:
            if pos not in wb.sheetnames:
                continue
            ws = wb[pos]
            for j in range(2, ws.max_column + 1):
                code = ws.cell(3, j).value
                if code:
                    rows.append(dict(ref_code=code, **{f"score_{r}": ws.cell(1, j).value, f"note_{r}": ws.cell(2, j).value}))
    d = pd.DataFrame(rows)
    d[f"score_{r}"] = pd.to_numeric(d[f"score_{r}"], errors="coerce")
    return d


def icc21(x, y):
    """Two-way random, absolute agreement, single rater ICC(2,1)."""
    Y = np.column_stack([x, y])
    n, k = Y.shape
    gm = Y.mean()
    msr = k * ((Y.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((Y.mean(0) - gm) ** 2).sum() / (k - 1)
    sse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


def main():
    sel = pd.read_csv(OUT / "SELECTED_PROFILES.csv", encoding="utf-8-sig")
    d = sel.merge(read_rater("R1"), on="ref_code", how="left").merge(read_rater("R2"), on="ref_code", how="left")
    missing = d[d.score_R1.isna() | d.score_R2.isna()]
    if len(missing):
        print(f"{len(missing)} profiles not yet rated by both researchers:", ", ".join(missing.ref_code))
        sys.exit(1)
    d["gap"] = (d.score_R1 - d.score_R2).abs()

    comp_path = OUT / "RATING_COMPARISON.xlsx"
    resolved = {}
    if comp_path.exists():
        ws = load_workbook(comp_path, data_only=True)["COMPARISON"]
        hdr = [c.value for c in ws[1]]
        for row in ws.iter_rows(min_row=2, values_only=True):
            r = dict(zip(hdr, row))
            if r.get("FINAL") not in (None, ""):
                resolved[r["ref_code"]] = r["FINAL"]
    d["FINAL"] = d.ref_code.map(resolved)
    auto = d.FINAL.isna() & (d.gap <= GAP)
    d.loc[auto, "FINAL"] = (d.loc[auto, "score_R1"] + d.loc[auto, "score_R2"]) / 2

    act = d[d.active]
    agree = []
    for name, g in [("all", act)] + [(p, act[act.position_group == p]) for p in POSITIONS]:
        agree.append(dict(subset=name, n=len(g), icc21=icc21(g.score_R1.to_numpy(float), g.score_R2.to_numpy(float)),
                          pearson=g.score_R1.corr(g.score_R2), spearman=g.score_R1.corr(g.score_R2, method="spearman"),
                          mean_abs_diff=g.gap.mean(), mean_diff_R1_minus_R2=(g.score_R1 - g.score_R2).mean(),
                          share_gap_over_5=(g.gap > GAP).mean()))
    A = pd.DataFrame(agree).round(3)
    A.to_csv(OUT / "RATING_AGREEMENT.csv", index=False)

    cols = ["ref_code", "position_group", "tier", "competition", "season", "score_R1", "score_R2", "gap",
            "note_R1", "note_R2", "FINAL", "active"]
    d[cols].sort_values(["position_group", "tier", "ref_code"]).to_excel(comp_path, sheet_name="COMPARISON", index=False)
    wb = load_workbook(comp_path)
    ws = wb["COMPARISON"]
    for c in ws[1]:
        c.font = Font(bold=True)
    gi, fi = cols.index("gap") + 1, cols.index("FINAL") + 1
    for row in ws.iter_rows(min_row=2):
        if row[gi - 1].value is not None and row[gi - 1].value > GAP and row[fi - 1].value in (None, ""):
            for c in row:
                c.fill = PatternFill("solid", fgColor="F8CBAD")
    wb.save(comp_path)

    todo = d[d.active & d.FINAL.isna()]
    replace = d[d.active & (d.FINAL.astype(str).str.upper() == "REPLACE")]
    print(md(A, index=False))
    if len(todo) or len(replace):
        print(f"\n{len(todo)} profiles differ by > {GAP} points and need an agreed FINAL in RATING_COMPARISON.xlsx; "
              f"{len(replace)} marked REPLACE (choose another candidate, then step3_1b_rating_sheets.py --add).")
        sys.exit(2)

    final = d[d.active].copy()
    final["FINAL"] = final.FINAL.astype(float)
    sl = pd.read_csv(OUT / "SHORTLIST.csv", encoding="utf-8-sig").set_index("candidate_id")
    n_slots = final.groupby(["position_group", "tier", "slot"]).size()
    assert len(n_slots) == 96 and (n_slots == 1).all(), "every (group, tier, slot) needs exactly one active profile"
    profiles = []
    for _, r in final.sort_values(["position_group", "tier", "slot"]).iterrows():
        s = sl.loc[r.candidate_id]
        profiles.append(dict(
            ref_code=r.ref_code, position_group=r.position_group, tier=int(r.tier),
            context=dict(competition=s.competition, country=s.country, season=int(s.season),
                         age=None if pd.isna(s.Age) else float(s.Age), minutes=int(s["Minutes played"]),
                         matches=None if pd.isna(s["Matches played"]) else int(s["Matches played"]),
                         positions=pos_string(s), foot=None if pd.isna(s.Foot) else s.Foot,
                         height=None if pd.isna(s.Height) else float(s.Height)),
            metrics={m: (None if pd.isna(s[m]) else float(s[m])) for m in metric_names(r.position_group)},
            rating=dict(researcher_1=float(r.score_R1), researcher_2=float(r.score_R2), final=float(r.FINAL)),
            provenance=dict(candidate_id=r.candidate_id, slot=r.slot, output_pct=float(r.output_pct),
                            selection_note=None if pd.isna(r.selection_note) else r.selection_note),
            pid=str(r.pid)))
    doc = dict(created=str(date.today()), standing="Illustrative examples of the intended scale, not ground-truth "
               "labels (§7.2.5). Never used as targets or to score either index.",
               agreement=A.to_dict(orient="records"), profiles=profiles)
    for p in (OUT / "REFERENCE_PROFILES.json", C.DATA / "REFERENCE_PROFILES.json"):
        p.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    rep = ["# Step 3.1c — reference-profile ratings (§7.2.2 Stage 3)", "", md(A, index=False), "",
           "## Final scores by tier and slot", "",
           md(final.pivot_table(index=["position_group", "tier"], columns="slot", values="FINAL")[["W", "T", "S"]])]
    (OUT / "STEP_3_1C_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"\nREFERENCE_PROFILES.json written: {len(profiles)} profiles.")


if __name__ == "__main__":
    main()
