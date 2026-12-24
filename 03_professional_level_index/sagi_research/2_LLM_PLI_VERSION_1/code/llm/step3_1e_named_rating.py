"""Step 3.1e — single-rater rating WITH player names, and a nameless export for the LLM.

    python pli/llm/step3_1e_named_rating.py build    creates, once:
        3.1/NAMED_PRIVATE/RATING_NAMED.xlsx    for the researcher: SCORE, NOTE, player, club, season + statistics
        3.1/NAMED_PRIVATE/PLAYER_MAP.csv       reference code <-> player (never sent to the LLM)
        3.1/FOR_LLM/REFERENCE_STATS.csv        reference code + the same statistics, no name / club / player id
    python pli/llm/step3_1e_named_rating.py export   reads the 96 final scores in 3.1/RATING_R1.xlsx:
        3.1/FOR_LLM/REFERENCE_PROFILES_NAMELESS.json   nameless profiles + scores, in the format prompts.py reads

Rows join on ref_code only. Slot, output percentile and Claude's earlier scores are not shown to the rater.
The export does not touch pli/data/REFERENCE_PROFILES.json (the file behind the frozen index).
"""
import json
import sys
from datetime import date

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from common import C, ROOT, POSITIONS, metric_names
from prompts import norm
from step3_1a_shortlist import pos_string
from step3_1b_rating_sheets import SCALE

OUT = ROOT / "3.1"
PRIVATE, LLM = OUT / "NAMED_PRIVATE", OUT / "FOR_LLM"
BOOK, MAP = PRIVATE / "RATING_NAMED.xlsx", PRIVATE / "PLAYER_MAP.csv"
RATED = OUT / "RATING_R1.xlsx"              # final scores: raw ratings normalised by step3_1f (L23)
STATS, JSON_OUT = LLM / "REFERENCE_STATS.csv", LLM / "REFERENCE_PROFILES_NAMELESS.json"
INFO = ["SCORE", "NOTE", "ref_code", "player", "full name", "club", "competition", "country", "tier", "season",
        "age", "minutes", "matches", "positions"]
WIDTH = [9, 28, 11, 20, 30, 22, 22, 14, 6, 8, 6, 9, 9, 26]


def profiles():
    sel = pd.read_csv(OUT / "SELECTED_PROFILES.csv", encoding="utf-8-sig")
    sel = sel[sel.active][["ref_code", "candidate_id", "slot", "order"]]
    d = sel.merge(pd.read_csv(OUT / "SHORTLIST.csv", encoding="utf-8-sig").drop(columns=["slot"], errors="ignore"),
                  on="candidate_id", how="left", validate="1:1")
    names = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", "Player", "Full name", "club_top"])
    d = d.merge(names, on=["pid", "season"], how="left", validate="1:1", suffixes=("_sl", ""))
    assert len(d) == 96 and d["Player"].notna().all() and d.ref_code.is_unique
    return d


def check_nameless(text, d):
    t = norm(text)
    for col in ("Player", "Full name", "pid"):
        hit = [v for v in d[col].dropna() if len(str(v)) > 3 and norm(v).strip() and norm(v) in t]
        assert not hit, f"identity found in the LLM file ({col}): {hit}"


def build():
    assert not BOOK.exists(), f"{BOOK} already exists; it may hold your scores, so it is not overwritten."
    d = profiles()
    pct = pd.read_parquet(C.DATA / "PERCENTILES.parquet").merge(d[["pid", "season"]], on=["pid", "season"])
    pct = pct.set_index(["pid", "season"])
    PRIVATE.mkdir(exist_ok=True)
    LLM.mkdir(exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "INSTRUCTIONS"
    lines = ["REFERENCE PLAYER RATING — with names (private, never sent to the LLM)", "",
             "Fill the yellow SCORE column (whole number, 0–100) for all 24 players on each of the 4 sheets.",
             "Score THAT SEASON at THAT CLUB: not the player's reputation, best years or later career.",
             "The statistics are the evidence. The name helps you recall the player's role, team and level.",
             "Do not look up market value (Transfermarkt shows it on every player page), transfer fees, FIFA ratings, "
             "awards, the classical index or Claude's earlier scores.",
             "NOTE: a few words on what decided the score. Write 'unknown' if you did not know the player.",
             "The scale is absolute across all leagues, within the position. Tier is context, not the answer.",
             "Season is the starting year: 2023 means 2023/24 in autumn–spring leagues.",
             "Each statistic shows: value (pNN). pNN = percentile against players in the same position, league and "
             "season; p90 = higher than 90% of them.",
             "Darker blue = higher number, NOT always better: for goals conceded or xG against, lower is better.",
             "", "THE SCALE (§7.1)"]
    for i, t in enumerate(lines, 1):
        ws.cell(i, 1, t).font = Font(bold=i in (1, len(lines)))
    for k, (rng, txt) in enumerate(SCALE, len(lines) + 1):
        ws.cell(k, 1, rng).font = Font(bold=True)
        ws.cell(k, 2, txt)
    ws.column_dimensions["A"].width = 14

    blues = ["F7FBFF", "DEEBF7", "C6DBEF", "9ECAE1", "6BAED6"]
    for pos in POSITIONS:
        mets, ws = metric_names(pos), wb.create_sheet(pos)
        for j, h in enumerate(INFO + mets, 1):
            c = ws.cell(1, j, h)
            c.font = Font(bold=True)
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
            ws.column_dimensions[get_column_letter(j)].width = WIDTH[j - 1] if j <= len(INFO) else 14
        ws.row_dimensions[1].height = 62
        dv = DataValidation(type="whole", operator="between", formula1="0", formula2="100", allow_blank=True,
                            showErrorMessage=True, error="Whole number from 0 to 100")
        ws.add_data_validation(dv)
        for i, (_, r) in enumerate(d[d.position_group == pos].sort_values("order").iterrows(), 2):
            info = [None, None, r.ref_code, r["Player"], r["Full name"], r.club_top, r.competition, r.country,
                    int(r.tier), int(r.season), r.Age, int(r["Minutes played"]), r["Matches played"], pos_string(r)]
            for j, v in enumerate(info, 1):
                ws.cell(i, j, None if v is None or pd.isna(v) else v)
            ws.cell(i, 1).fill = PatternFill("solid", fgColor="FFFF00")
            ws.cell(i, 4).font = Font(bold=True)
            dv.add(ws.cell(i, 1))
            p = pct.loc[(r.pid, r.season)]
            for j, m in enumerate(mets, len(INFO) + 1):
                q = p.get(f"{m} [pctl]")
                if pd.isna(r[m]):
                    v = "—"
                else:
                    v = f"{r[m]:.2f}".rstrip("0").rstrip(".") + ("" if pd.isna(q) else f" (p{q:.0f})")
                c = ws.cell(i, j, v)
                c.alignment = Alignment(horizontal="center")
                if pd.notna(r[m]) and pd.notna(q):
                    c.fill = PatternFill("solid", fgColor=blues[min(int(q // 20), 4)])
        ws.freeze_panes = "E2"
    wb.save(BOOK)

    m = d.sort_values(["position_group", "order"])
    m[["ref_code", "Player", "Full name", "club_top", "competition", "season", "position_group", "pid"]].rename(
        columns={"club_top": "club"}).to_csv(MAP, index=False, encoding="utf-8-sig")
    allm = list(dict.fromkeys(x for pos in POSITIONS for x in metric_names(pos)))
    s = m[["ref_code", "position_group", "tier", "competition", "country", "season", "Age", "Minutes played",
           "Matches played"]].assign(positions=[pos_string(r) for _, r in m.iterrows()])
    s = pd.concat([s, m[allm]], axis=1)
    for pos in POSITIONS:                      # keep only the approved metrics of the row's own position
        s.loc[s.position_group == pos, [x for x in allm if x not in metric_names(pos)]] = float("nan")
    check_nameless(s.to_csv(index=False), d)
    s.to_csv(STATS, index=False, encoding="utf-8-sig")
    print(f"Written:\n  {BOOK}\n  {MAP}\n  {STATS}")


def export():
    d = profiles()
    wb = load_workbook(RATED, data_only=True)
    score, bad = {}, []
    for pos in POSITIONS:
        ws = wb[pos]
        for j in range(2, ws.max_column + 1):
            code, v = ws.cell(3, j).value, ws.cell(1, j).value
            if not code:
                continue
            if isinstance(v, (int, float)) and 0 <= v <= 100 and float(v).is_integer() and code not in score:
                score[code] = int(v)
            else:
                bad.append(code)
    missing = sorted(set(d.ref_code) - set(score))
    if bad or missing or set(score) - set(d.ref_code):
        print(f"{len(missing)} players still need a whole-number score (0–100):", ", ".join(missing))
        sys.exit(1)
    # same row order as the frozen run (tier, then slot W/T/S), so that only the scores change
    d = d.assign(o=d.slot.map({"W": 0, "T": 1, "S": 2})).sort_values(["position_group", "tier", "o"])
    prof = [dict(ref_code=r.ref_code, position_group=r.position_group, tier=int(r.tier),
                 context=dict(competition=r.competition, country=r.country, season=int(r.season),
                              age=None if pd.isna(r.Age) else float(r.Age), minutes=int(r["Minutes played"]),
                              matches=None if pd.isna(r["Matches played"]) else int(r["Matches played"]),
                              positions=pos_string(r)),
                 metrics={m: None if pd.isna(r[m]) else float(r[m]) for m in metric_names(r.position_group)},
                 rating=dict(final=float(score[r.ref_code])))
            for _, r in d.iterrows()]
    doc = dict(created=str(date.today()), standing="Single-researcher ratings made with the player's name visible, "
               "linearly normalised to the §7.1 scale (L23). "
               "Illustrative examples of the intended scale, not ground-truth labels (§7.2.5).", profiles=prof)
    text = json.dumps(doc, indent=1, ensure_ascii=False)
    check_nameless(text, d)
    JSON_OUT.write_text(text, encoding="utf-8")
    print(f"Written: {JSON_OUT} ({len(prof)} profiles, no names, clubs or player ids)")


if __name__ == "__main__":
    {"build": build, "export": export}[sys.argv[1]]()
