"""Step 3.1b — validate the joint selection and write one independent rating workbook per researcher
(methodology §7.2.2, Stage 3).

Reads 3.1/REFERENCE_SELECTION.xlsx (one 'x' per slot). Writes:
  SELECTED_PROFILES.csv      the 96 chosen candidates with an anonymous reference code (order shuffled, seeded)
  RATING_R1.xlsx, RATING_R2.xlsx
      one sheet per positional group, 24 profiles in shuffled order; slot and output percentile are hidden so
      the rating is made from the profile and its context alone.

--add : after profiles were replaced in the selection workbook, write RATING_R1_add<k>.xlsx / RATING_R2_add<k>.xlsx
        holding only the newly selected profiles (existing ratings are kept).
"""
import sys

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from common import C, ROOT, POSITIONS, metric_names
from step3_1a_shortlist import pos_string, fmt

OUT = ROOT / "3.1"
SCALE = [("90–100", "Among the very best in the world in this position."),
         ("75–90", "Elite professional: a leading performer in a strong competition, or an outstanding one in a "
                   "mid-level competition."),
         ("60–75", "Established high-level professional: a dependable regular in a competitive environment, or a "
                   "standout in a weaker one."),
         ("45–60", "Typical senior professional: holding down a regular place somewhere in the eligible population."),
         ("30–45", "Marginal or rotational professional, or a player performing below the standard of his own "
                   "environment."),
         ("0–30", "Below the standard required to compete in the eligible population.")]


def read_selection():
    wb = load_workbook(OUT / "REFERENCE_SELECTION.xlsx", data_only=True)
    sel, problems = [], []
    for pos in POSITIONS:
        for tier in C.TIERS:
            ws = wb[f"{pos}_T{tier}"]
            picks = {}
            for j in range(2, ws.max_column + 1):
                cid = ws.cell(3, j).value
                if cid and str(ws.cell(1, j).value or "").strip().lower() == "x":
                    picks.setdefault(cid.split("-")[2], []).append((cid, ws.cell(2, j).value))
            for slot in "WTS":
                p = picks.get(slot, [])
                if len(p) != 1:
                    problems.append(f"{pos}_T{tier} slot {slot}: {len(p)} selected")
                else:
                    sel.append(dict(candidate_id=p[0][0], selection_note=p[0][1]))
    return pd.DataFrame(sel), problems


def write_rating(df, path, rater):
    wb = Workbook()
    ws = wb.active
    ws.title = "INSTRUCTIONS"
    lines = [f"REFERENCE PROFILE RATING — {rater} (methodology §7.2.2, Stage 3)", "",
             "Rate INDEPENDENTLY. Do not discuss scores with the other researcher until both workbooks are complete.",
             "Do not consult classical index scores, market value, economic data, or try to identify the player.",
             "",
             "For every profile enter an overall professional level 0–100 in the 'SCORE' row (whole or half points),",
             "judged against the scale below, which is ABSOLUTE across all leagues and defined within the positional",
             "group. A strong performer in a weak league and a modest one in a strong league are not ranked by their",
             "environment alone. Use the 'NOTE' row for anything that drove your score.", "",
             "Profiles are shown in random order; the tier and league are context, not the answer.", "",
             "THE SCALE (§7.1)"]
    for i, t in enumerate(lines, 1):
        ws.cell(i, 1, t).font = Font(bold=(i in (1, len(lines))))
    for k, (rng, d) in enumerate(SCALE, len(lines) + 1):
        ws.cell(k, 1, rng).font = Font(bold=True)
        ws.cell(k, 2, d)
    ws.column_dimensions["A"].width = 16
    ws.column_dimensions["B"].width = 110
    ws.cell(len(lines) + 8, 1, "When both are done: python pli/llm/step3_1c_merge_ratings.py")
    thin = Side(style="thin", color="BBBBBB")
    for pos in POSITIONS:
        g = df[df.position_group == pos].sort_values("order")
        if g.empty:
            continue
        mets = metric_names(pos)
        ws = wb.create_sheet(pos)
        fields = (["SCORE (0–100)", "NOTE", "reference code", "competition", "country", "tier", "season", "age",
                   "minutes", "matches", "minutes per match", "positions (share of minutes)", "foot", "height",
                   "— raw metrics —"] + mets)
        for i, f in enumerate(fields, 1):
            ws.cell(i, 1, f).font = Font(bold=i <= 3 or f.startswith("—"))
        dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="100", allow_blank=True,
                            showErrorMessage=True, error="Score must be between 0 and 100")
        ws.add_data_validation(dv)
        for j, (_, r) in enumerate(g.iterrows(), 2):
            vals = ["", "", r.ref_code, r.competition, r.country, int(r.tier), int(r.season), fmt(r.Age),
                    int(r["Minutes played"]), int(r["Matches played"]) if pd.notna(r["Matches played"]) else "—",
                    fmt(r["Minutes played"] / r["Matches played"]) if r["Matches played"] else "—",
                    pos_string(r), r.Foot if pd.notna(r.Foot) else "—", fmt(r.Height), ""] + [fmt(r[m]) for m in mets]
            for i, v in enumerate(vals, 1):
                c = ws.cell(i, j, v)
                c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
                c.alignment = Alignment(horizontal="center", wrap_text=(i == 12))
            ws.cell(1, j).fill = PatternFill("solid", fgColor="FFFF00")
            dv.add(ws.cell(1, j))
            ws.column_dimensions[get_column_letter(j)].width = 15
        ws.column_dimensions["A"].width = 44
        ws.row_dimensions[12].height = 45
        ws.freeze_panes = "B4"
    wb.save(path)


def main():
    add = "--add" in sys.argv
    sel, problems = read_selection()
    if problems:
        print("Selection incomplete — fix REFERENCE_SELECTION.xlsx:\n  " + "\n  ".join(problems))
        sys.exit(1)
    sl = pd.read_csv(OUT / "SHORTLIST.csv", encoding="utf-8-sig")
    df = sel.merge(sl, on="candidate_id", how="left")
    assert df.pid.notna().all()
    prev = OUT / "SELECTED_PROFILES.csv"
    rng = np.random.default_rng(C.SEED + 31)
    if add:
        old = pd.read_csv(prev, encoding="utf-8-sig")
        new = df[~df.candidate_id.isin(old.candidate_id)].copy()
        if new.empty:
            print("No newly selected profiles.")
            return
        start = int(old.ref_code.str[-3:].astype(int).max()) + 1
        new["ref_code"] = [f"{p}-R{start + i:03d}" for i, p in enumerate(new.position_group)]
        new["order"] = rng.permutation(len(new))
        k = 1 + len(list(OUT.glob("RATING_R1_add*.xlsx")))
        for r in ("R1", "R2"):
            write_rating(new, OUT / f"RATING_{r}_add{k}.xlsx", f"Researcher {r[-1]} (additional profiles, round {k})")
        out = pd.concat([old.assign(active=old.candidate_id.isin(df.candidate_id)), new.assign(active=True)])
        out.to_csv(prev, index=False, encoding="utf-8-sig")
        print(f"{len(new)} new profiles -> RATING_R1_add{k}.xlsx, RATING_R2_add{k}.xlsx")
        return
    assert not (OUT / "RATING_R1.xlsx").exists(), "Rating workbooks exist — use --add for replacements."
    df["order"] = 0
    codes = []
    for pos in POSITIONS:
        m = df.position_group == pos
        perm = rng.permutation(m.sum())
        df.loc[m, "order"] = perm
        codes += [(i, f"{pos}-R{o + 1:03d}") for i, o in zip(df.index[m], perm)]
    df["ref_code"] = pd.Series(dict(codes))
    df["active"] = True
    for r in ("R1", "R2"):
        write_rating(df, OUT / f"RATING_{r}.xlsx", f"Researcher {r[-1]}")
    keep = ["ref_code", "candidate_id", "pid", "season", "position_group", "tier", "slot", "output_pct",
            "competition", "selection_note", "order", "active"]
    df[keep].to_csv(prev, index=False, encoding="utf-8-sig")
    key_path = OUT / "REFERENCE_KEY.csv"
    names = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", "Player", "Full name", "club_top"])
    key = (df[["ref_code", "candidate_id", "pid", "season", "position_group", "tier", "slot", "competition",
               "selection_note"]].merge(names, on=["pid", "season"], how="left").rename(columns={"club_top": "club"})
           .sort_values(["position_group", "tier", "slot"]))
    key.to_csv(key_path, index=False, encoding="utf-8-sig")
    print(f"Selection valid: {len(df)} profiles. Wrote RATING_R1.xlsx and RATING_R2.xlsx in {OUT}")


if __name__ == "__main__":
    main()
