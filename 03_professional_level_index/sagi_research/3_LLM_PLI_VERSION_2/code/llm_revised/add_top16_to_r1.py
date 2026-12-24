"""Add the researcher's 16 ratings (TOP_16_KEY.csv, column rate) to RATING_R1.xlsx as new columns, same layout, no names.
Existing cells are not changed. Backup: RATING_R1_BEFORE_TOP16.xlsx. Also fills the scores in REFERENCE_SET_112.csv."""
import shutil
import sys
from copy import copy
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "llm")]
from common import C, load_population                      # noqa: E402
from step3_1a_shortlist import fmt, pos_string             # noqa: E402

ROOT = HERE.parents[1]
R1, PRIV = ROOT / "PL_LLM_DEVELOPMENT_STEP/3.1/RATING_R1.xlsx", ROOT / "REFERENCE_PLAYERS_R1_PLUS_TOP16/PRIVATE"
BACK = R1.with_name("RATING_R1_BEFORE_TOP16.xlsx")
RATE_TEXT = {"clean_sheet_rate": "clean_sheet_rate"}

k = pd.read_csv(PRIV / "TOP_16_KEY.csv", encoding="utf-8-sig")
assert len(k) == 16 and k.rate.between(0, 100).all()
full = pd.read_csv(PRIV / "REFERENCE_SET_112.csv", encoding="utf-8-sig")
p = load_population()
p["season"] = p.season.astype(int)
extra = [c for c in ("Foot", "Height", "country") if c not in p]
if extra:
    e = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", *extra])
    e["season"] = e.season.astype(int)
    p = p.merge(e, on=["pid", "season"], validate="1:1")
d = k[["ref_code", "rate"]].merge(full[["ref_code", "pid", "season"]], on="ref_code", validate="1:1").merge(p, on=["pid", "season"], validate="1:1")
assert len(d) == 16
assert not BACK.exists(), "already added"
wb = load_workbook(R1)
for g, x in d.groupby("position_group"):
    ws = wb[g]
    last = ws.max_column
    dv = ws.data_validations.dataValidation[0]
    assert ws.cell(3, last).value and ws.cell(15, 1).value.startswith("—")
    for j, r in enumerate(x.sort_values("ref_code").to_dict("records"), last + 1):
        top = [r["rate"], None, r["ref_code"], r["competition"], r["country"], int(r["tier"]), r["season"], fmt(r["Age"]),
               int(r["Minutes played"]), int(r["Matches played"]), fmt(r["Minutes played"] / r["Matches played"]), pos_string(r),
               r["Foot"] if pd.notna(r["Foot"]) else "—", fmt(r["Height"]), None]
        vals = top + [fmt(r[ws.cell(i, 1).value]) for i in range(16, ws.max_row + 1)]
        for i, v in enumerate(vals, 1):
            c, s = ws.cell(i, j, v), ws.cell(i, last)
            c.border, c.alignment, c.fill, c.font = copy(s.border), copy(s.alignment), copy(s.fill), copy(s.font)
        dv.add(ws.cell(1, j))
        ws.column_dimensions[get_column_letter(j)].width = 15
shutil.copy2(R1, BACK)
wb.save(R1)
m = d.set_index("ref_code").rate
full["score"] = [m.get(c, s) for c, s in zip(full.ref_code, full.score)]
full.to_csv(PRIV / "REFERENCE_SET_112.csv", index=False, encoding="utf-8-sig")
