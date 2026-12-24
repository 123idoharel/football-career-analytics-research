"""Replace the 17 reference players that overlap with V3 by the researcher's chosen and rated candidates (2026-12-24).
Same columns and layout in RATING_R1.xlsx, new anonymous codes REP-01..REP-17, new scores. Backups are written first."""
import shutil
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "llm")]
from common import C, load_population                      # noqa: E402
from step3_1a_shortlist import fmt, pos_string             # noqa: E402

ROOT = HERE.parents[1]
R1 = ROOT / "PL_LLM_DEVELOPMENT_STEP/3.1/RATING_R1.xlsx"
SET = ROOT / "REFERENCE_PLAYERS_R1_PLUS_TOP16/PRIVATE/REFERENCE_SET_112.csv"
REP = ROOT / "REFERENCE_REPLACEMENTS/PRIVATE"
B1, B2 = R1.with_name("RATING_R1_BEFORE_REPLACEMENT.xlsx"), SET.with_name("REFERENCE_SET_112_BEFORE_REPLACEMENT.csv")
assert not B1.exists() and not B2.exists(), "already done"

ws = load_workbook(REP / "REPLACEMENT_CANDIDATES.xlsx", data_only=True)["Choose and rate"]
h = {c.value: i for i, c in enumerate(ws[1])}
rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if str(r[h["CHOOSE (x)"]] or "").strip().lower() == "x"]
c = pd.DataFrame([dict(Slot=r[0], Type=r[1], score=(r[h["RATING 1 (0-100)"]] + r[h["RATING 2 (0-100)"]]) / 2) for r in rows])
assert len(c) == 17 and c.Slot.is_unique and c.score.between(0, 100).all()
c = c.merge(pd.read_csv(REP / "CANDIDATE_IDS.csv", encoding="utf-8-sig"), on=["Slot", "Type"], validate="1:1")
c["season"] = c.season.astype(int)
c["new"] = [f"REP-{17 if s == 'FWD-R007' else int(s[4:]):02d}" for s in c.Slot]

full = pd.read_csv(SET, encoding="utf-8-sig")
bad = set()
for f in ("ALL_PLAYER_SEASONS", "BALLON_DOR_SAMPLE", "LONGITUDINAL_SAMPLE", "MAIN_SAMPLE", "SCORING_KEYS_NO_NAMES"):
    bad |= set(pd.read_csv(ROOT / f"PL_EVALUATION_SAMPLE_V3/{f}.csv", low_memory=False).pid.dropna())
assert set(full.ref_code[full.pid.isin(bad)]) == set(c.Slot) and not set(c.pid) & (bad | set(full.pid))

p = load_population()
p["season"] = p.season.astype(int)
extra = [x for x in ("Foot", "Height", "country") if x not in p]
if extra:
    e = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", *extra])
    e["season"] = e.season.astype(int)
    p = p.merge(e, on=["pid", "season"], validate="1:1")
d = c.merge(p, on=["pid", "season"], validate="1:1")
assert len(d) == 17 and set(d.partition) == {"development"}

wb = load_workbook(R1)
where = {wb[g].cell(3, j).value: (g, j) for g in ("GK", "DEF", "MID", "FWD") for j in range(2, wb[g].max_column + 1)}
for r in d.to_dict("records"):
    g, j = where[r["Slot"]]
    assert g == r["position_group"]
    w = wb[g]
    top = [r["score"], None, r["new"], r["competition"], r["country"], int(r["tier"]), r["season"], fmt(r["Age"]), int(r["Minutes played"]),
           int(r["Matches played"]), fmt(r["Minutes played"] / r["Matches played"]), pos_string(r), r["Foot"] if pd.notna(r["Foot"]) else "—", fmt(r["Height"]), None]
    for i, v in enumerate(top + [fmt(r[w.cell(i, 1).value]) for i in range(16, w.max_row + 1)], 1):
        w.cell(i, j).value = int(v) if i == 1 and v == int(v) else v
shutil.copy2(R1, B1)
shutil.copy2(SET, B2)
wb.save(R1)
n = d.set_index("Slot")
for i, code in full.ref_code.items():
    if code in n.index:
        q = n.loc[code]
        full.loc[i, ["ref_code", "pid", "season", "position_group", "tier", "competition", "score", "source"]] = [q["new"], q.pid, q.season, q.position_group, int(q.tier), q.competition, q.score, f"replacement for {code}"]
full.to_csv(SET, index=False, encoding="utf-8-sig")
