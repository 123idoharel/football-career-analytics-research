"""Reference set chosen by the researcher on 2026-12-24: the 96 rated players of RATING_R1 + 16 named top players, 2024/25
(season 2024 in the database). Writes a rating sheet for the 16 and the combined set; their scores stay empty until rated.
Usage: python build_reference_set_r1.py OUTPUT_FOLDER (refuses a non-empty folder)."""
import sys
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

import select_references as S
from common import C, load_population
from prompt import profile_text
from reference import Reference
from roles import ROLE_NAME, main_role

TOP = {"TM315858": ("Gianluigi Donnarumma", "GK"), "TM105470": ("Alisson Becker", "GK"), "TM42205": ("Yann Sommer", "GK"),
       "TM108390": ("Thibaut Courtois", "GK"), "TM398073": ("Achraf Hakimi", "DEF"), "TM139208": ("Virgil van Dijk", "DEF"),
       "TM616341": ("Nuno Mendes", "DEF"), "TM661171": ("Willian Pacho", "DEF"), "TM487469": ("Vitinha", "MID"),
       "TM683840": ("Pedri", "MID"), "TM568177": ("Cole Palmer", "MID"), "TM581678": ("Jude Bellingham", "MID"),
       "TM288230": ("Ousmane Dembélé", "FWD"), "TM937958": ("Lamine Yamal", "FWD"), "TM148455": ("Mohamed Salah", "FWD"),
       "TM342229": ("Kylian Mbappé", "FWD")}
SEASON = 2024


def main():
    out = Path(sys.argv[1])
    if out.exists() and any(out.iterdir()):
        raise SystemExit("folder is not empty; nothing written")
    (out / "PRIVATE").mkdir(parents=True, exist_ok=True)
    p = load_population()
    p["season"] = p.season.astype(int)
    d = p[p.pid.isin(TOP) & (p.season == SEASON)].set_index("pid").loc[list(TOP)].reset_index()
    assert len(d) == 16
    ids = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", "club_top"])
    ids["season"] = ids.season.astype(int)
    d = d.merge(ids, on=["pid", "season"], validate="1:1")
    d["ref_code"] = [f"TOP-{i:02d}" for i in range(1, 17)]
    d["name"], d["listed_as"] = d.pid.map(lambda k: TOP[k][0]), d.pid.map(lambda k: TOP[k][1])
    d["role"] = [main_role(r, r["position_group"]) for r in d.to_dict("records")]
    ref = Reference(p)
    key = pd.read_csv(S.PROJ / "PL_LLM_DEVELOPMENT_STEP/3.1/REFERENCE_KEY_completed.csv", encoding="utf-8-sig")
    sc = pd.read_csv(S.PROJ / "PL_LLM_DEVELOPMENT_STEP/3.1/RATING_R1_NORMALIZED.csv", encoding="utf-8-sig")
    old = key.merge(sc[["ref_code", "score_normalized"]], on="ref_code", validate="1:1").rename(columns={"score_normalized": "score"})
    assert len(old) == 96
    with pd.ExcelWriter(out / "PRIVATE/TOP_16_TO_RATE.xlsx") as w:
        t = pd.DataFrame({"Code": d.ref_code, "SCORE 0-100": "", "Player": d.name, "Club": d.club_top, "Competition": d.competition,
                          "Season": "2024/25", "Position in the data": d.position_group, "Main role": d.role.map(ROLE_NAME),
                          "Age": d.Age, "Minutes": d["Minutes played"], "Comment": ""})
        t.to_excel(w, sheet_name="Rate here", index=False)
        ws = w.sheets["Rate here"]
        dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="100", allow_blank=True, showErrorMessage=True, error="Please type a number from 0 to 100.")
        ws.add_data_validation(dv)
        for i in range(2, 18):
            ws.cell(i, 2).fill = PatternFill("solid", fgColor="FFF2CC")
            dv.add(ws.cell(i, 2))
        for i, x in enumerate(["Rate the league season 2024/25 shown here, not the career, the club or other seasons.",
                               "Use the same scale as your scores in RATING_R1 (see the sheet 'Already rated'; the highest there is 85).",
                               "90-100: among the very best in the world in this position. 75-89: elite. 60-74: established high level.",
                               "Do not use classical or LLM scores, market value or awards.",
                               "This file contains names and must never be sent to the LLM."], 20):
            ws.cell(i, 1, x)
        for c, x in zip("ABCDEFGHIJK", (9, 13, 24, 20, 18, 9, 20, 26, 6, 9, 40)):
            ws.column_dimensions[c].width = x
        ws.freeze_panes = "D2"
        ws = w.book.create_sheet("Statistics")
        for c, x in zip("ABCD", (44, 34, 18, 18)):
            ws.column_dimensions[c].width = x
        for r in d.to_dict("records"):
            ws.append([f"{r['ref_code']}  {r['name']}"])
            for c in range(1, 5):
                ws.cell(ws.max_row, c).fill = PatternFill("solid", fgColor="1F3864")
            ws.cell(ws.max_row, 1).font = Font(bold=True, color="FFFFFF")
            for x in profile_text(r, ref).split("\n")[1:]:
                if not x or x.startswith("|---"):
                    continue
                if x.startswith("- "):
                    ws.append(x[2:].split(": ", 1))
                elif x.startswith("### "):
                    ws.append([x[4:] + " metrics"])
                    ws.cell(ws.max_row, 1).font = Font(bold=True)
                else:
                    v = x.strip("| ").split(" | ")
                    if v[0] == "metric":
                        v = ["Metric", "Value"] + (["Group percentile", "Role percentile"] if len(v) == 4 else ["Percentile"])
                    ws.append([float(q) if i and q.replace(".", "", 1).replace("-", "", 1).isdigit() else q for i, q in enumerate(v)])
                    for c in (2, 3, 4):
                        ws.cell(ws.max_row, c).alignment = Alignment(horizontal="right")
            ws.append([""])
            ws.append([""])
        a = old.sort_values(["position_group", "score"], ascending=[True, False])[["ref_code", "score", "Player", "club", "competition", "season", "position_group", "tier"]]
        a.to_excel(w, sheet_name="Already rated", index=False)
        for c, x in zip("ABCDEFGH", (12, 8, 24, 24, 26, 8, 15, 6)):
            w.sheets["Already rated"].column_dimensions[c].width = x
    n = d.assign(score="", source="top players 2024/25")[["ref_code", "pid", "season", "position_group", "tier", "competition", "score", "source"]]
    o = old.assign(source="RATING_R1")[["ref_code", "pid", "season", "position_group", "tier", "competition", "score", "source"]]
    al = pd.concat([o, n], ignore_index=True)
    assert len(al) == 112 and al.pid.is_unique
    al.to_csv(out / "PRIVATE/REFERENCE_SET_112.csv", index=False, encoding="utf-8-sig")
    d[["ref_code", "name", "listed_as", "position_group", "role", "club_top", "Minutes played"]].to_csv(out / "PRIVATE/TOP_16_KEY.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
