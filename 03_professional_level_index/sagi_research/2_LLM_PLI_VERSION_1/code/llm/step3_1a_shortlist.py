"""Step 3.1a — reference-profile shortlist and selection workbook (methodology §7.2.2, Stage 1).

Rule (descriptive only — no model fit, no classical output, no economic data):
  * output composite = mean of the five position-core indicator percentiles (config.CORE_INDICATORS, all
    oriented higher = better), each a within-(competition, season, position) percentile from PERCENTILES.parquet;
    at least 4 of 5 must be present;
  * output percentile = share of the cell's reference rows (>= 900 minutes, same competition, season, position)
    whose composite is <= the player's (cells with < 20 reference rows pool the competition's other seasons);
  * eligible: development partition, scoreable, >= 1,800 minutes, player not in the 1,200 configuration-
    development or 400 pilot observations (any season);
  * per (position, tier, slot): slot targets 25 / 50 / 90. The 60 eligible rows nearest the target percentile
    form a window; candidates are ranked by rank(|pct - target|) + rank(distance to the window's centroid in
    z-scored metric space). 15 are kept, at most one season per player within a position and at most 3 per
    competition within a slot.

Outputs (PL_LLM_DEVELOPMENT_STEP/3.1/):
  SHORTLIST.csv               all candidates, raw metrics, output percentile (pid kept here for audit only)
  REFERENCE_SELECTION.xlsx    the joint selection workbook for the two researchers (anonymised)
  STEP_3_1A_REPORT.md
"""
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from common import C, ROOT, POSITIONS, metric_names, load_population, md

OUT = ROOT / "3.1"
SLOTS = [("W", 25, "relatively weak"), ("T", 50, "typical"), ("S", 90, "relatively strong")]
N_CAND, WINDOW, LEAGUE_CAP = 15, 60, 3
MIN_MIN = 1800
FILL = {"W": "FDE9D9", "T": "FFF2CC", "S": "E2EFDA"}


def output_percentile(pop):
    pc = pd.read_parquet(C.DATA / "PERCENTILES.parquet")
    pop = pop.merge(pc[["pid", "season"] + sorted({f"{m} [pctl]" for v in C.CORE_INDICATORS.values() for m in v})],
                    on=["pid", "season"], how="left")
    comp = np.full(len(pop), np.nan)
    for pos in POSITIONS:
        m = (pop.position_group == pos).to_numpy()
        X = pop.loc[m, [f"{c} [pctl]" for c in C.CORE_INDICATORS[pos]]]
        comp[m] = np.where(X.notna().sum(axis=1) >= 4, X.mean(axis=1), np.nan)
    pop["output_composite"] = comp
    pct = np.full(len(pop), np.nan)
    pool = np.array([""] * len(pop), dtype=object)
    ref = pop["Minutes played"] >= C.PCTL_REF_MINUTES
    for (c, p), g in pop.groupby(["competition", "position_group"]):
        r_all = g[ref.loc[g.index]]
        for s, gs in g.groupby("season"):
            r = r_all[r_all.season == s].output_composite.dropna().to_numpy()
            lvl = "competition-season"
            if len(r) < C.PCTL_MIN_CELL:
                r = r_all[(r_all.season - s).abs() <= 1].output_composite.dropna().to_numpy()
                lvl = "adjacent seasons"
            if len(r) < C.PCTL_MIN_CELL:
                r = r_all.output_composite.dropna().to_numpy()
                lvl = "competition history"
            r = np.sort(r)
            v = gs.output_composite.to_numpy()
            pct[gs.index] = np.where(np.isnan(v), np.nan, np.searchsorted(r, v, side="right") / max(len(r), 1) * 100)
            pool[gs.index] = lvl
    pop["output_pct"] = pct
    pop["output_pct_pooling"] = pool
    return pop


def shortlist(pop):
    excl = set(pd.read_parquet(C.DATA / "DEV_SAMPLES.parquet", columns=["pid"]).pid)
    el = pop[(pop.partition == "development") & (pop["Minutes played"] >= MIN_MIN) & pop.output_pct.notna()
             & ~pop.pid.isin(excl)].copy()
    rows = []
    for pos in POSITIONS:
        mets = metric_names(pos)
        gp = el[el.position_group == pos]
        Z = gp[mets].astype(float)
        Z = ((Z - Z.mean()) / Z.std(ddof=0).replace(0, 1)).fillna(0.0)
        used = set()
        for tier in C.TIERS:
            gt = gp[gp.tier == tier]
            for code, target, label in SLOTS:
                win = WINDOW
                while True:      # widen the window if the player / league constraints leave the slot short
                    w = gt.assign(gap=(gt.output_pct - target).abs()).nsmallest(win, "gap")
                    zw = Z.loc[w.index]
                    w["centroid_dist"] = np.sqrt(((zw - zw.mean()) ** 2).sum(axis=1))
                    w["rank_score"] = w.gap.rank() + w.centroid_dist.rank()
                    picked, per_comp, seen = [], {}, set()
                    for idx, r in w.sort_values(["rank_score", "gap"]).iterrows():
                        if r.pid in used or r.pid in seen or per_comp.get(r.competition, 0) >= LEAGUE_CAP:
                            continue
                        seen.add(r.pid)
                        per_comp[r.competition] = per_comp.get(r.competition, 0) + 1
                        picked.append(r)
                        if len(picked) == N_CAND:
                            break
                    if len(picked) == N_CAND or win >= len(gt):
                        break
                    win *= 2
                assert len(picked) == N_CAND, (pos, tier, code, len(picked))
                for k, r in enumerate(picked, 1):
                    used.add(r.pid)
                    rows.append(dict(r.to_dict(), slot=code, slot_label=label, target_pct=target, cand_no=k,
                                     window=win, candidate_id=f"{pos}-T{tier}-{code}-{k:02d}"))
    return pd.DataFrame(rows)


def pos_string(r):
    parts = []
    for a, b in (("Primary position", "Primary position, %"), ("Secondary position", "Secondary position, %"),
                 ("Third position", "Third position, %")):
        if pd.notna(r[a]) and str(r[a]).strip():
            parts.append(f"{r[a]} {int(r[b])}%" if pd.notna(r[b]) else str(r[a]))
    return ", ".join(parts)


def fmt(v):
    if pd.isna(v):
        return "—"
    return round(float(v), 2)


def workbook(sl):
    wb = Workbook()
    ws = wb.active
    ws.title = "INSTRUCTIONS"
    text = [
        "REFERENCE PROFILE SELECTION — joint task for the two researchers (methodology §7.2.2, Stage 2)",
        "",
        "Each sheet is one (positional group, tier) cell. It holds 45 candidates: 15 per slot —",
        "  W = relatively weak (near the 25th output percentile of its league-season),",
        "  T = typical (near the 50th),  S = relatively strong (near the 90th).",
        "Profiles are anonymised. All candidates are development-partition player-seasons with >= 1,800 minutes.",
        "",
        "TASK: in each sheet choose exactly ONE candidate per slot (3 per sheet, 24 per group, 96 in total)",
        "by typing x in the 'SELECT' row. Choose a clean, interpretable example of its cell; reject candidates with",
        "distorting features (freak conversion over few shots, a role that does not match the positional label,",
        "a misleading metric pattern). Optionally write a reason in the 'NOTE' row (for rejected or chosen ones).",
        "",
        "Do NOT look up who the player is. Do NOT consult classical index scores, market value or any economic data.",
        "The output percentile decides which player-season is shown — it is NOT a professional level score (§7.2.3).",
        "",
        "When done, save the file and run:  python pli/llm/step3_1b_rating_sheets.py",
        "That validates the selection and writes one rating workbook per researcher (rated independently).",
    ]
    for i, t in enumerate(text, 1):
        ws.cell(i, 1, t).font = Font(bold=(i == 1))
    ws.column_dimensions["A"].width = 120
    thin = Side(style="thin", color="BBBBBB")
    dv_note = "x"
    for pos in POSITIONS:
        mets = metric_names(pos)
        core = C.CORE_INDICATORS[pos]
        for tier in C.TIERS:
            g = sl[(sl.position_group == pos) & (sl.tier == tier)].sort_values(["target_pct", "cand_no"])
            ws = wb.create_sheet(f"{pos}_T{tier}")
            fields = (["SELECT (x)", "NOTE", "candidate", "slot", "output percentile (league-season)",
                       "competition", "country", "tier", "season", "age", "minutes", "matches",
                       "minutes per match", "positions (share of minutes)", "foot", "height"]
                      + [f"[core pctl] {c}" for c in core] + ["— raw metrics —"] + mets)
            for i, f in enumerate(fields, 1):
                c = ws.cell(i, 1, f)
                c.font = Font(bold=i <= 2 or f.startswith("—"))
            dv = DataValidation(type="list", formula1='"x"', allow_blank=True)
            ws.add_data_validation(dv)
            for j, (_, r) in enumerate(g.iterrows(), 2):
                vals = ["", "", r.candidate_id, f"{r.slot} — {r.slot_label}", fmt(r.output_pct), r.competition,
                        r.country, int(r.tier), int(r.season), fmt(r.Age), int(r["Minutes played"]),
                        int(r["Matches played"]) if pd.notna(r["Matches played"]) else "—",
                        fmt(r["Minutes played"] / r["Matches played"]) if r["Matches played"] else "—",
                        pos_string(r), r.Foot if pd.notna(r.Foot) else "—", fmt(r.Height)]
                vals += [fmt(r[f"{c} [pctl]"]) for c in core] + [""] + [fmt(r[m]) for m in mets]
                for i, v in enumerate(vals, 1):
                    cell = ws.cell(i, j, v)
                    cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
                    if i <= 4:
                        cell.fill = PatternFill("solid", fgColor=FILL[r.slot])
                    cell.alignment = Alignment(horizontal="center", wrap_text=(i == 14))
                dv.add(ws.cell(1, j))
                ws.cell(1, j).fill = PatternFill("solid", fgColor="FFFF00")
                ws.column_dimensions[get_column_letter(j)].width = 15
            ws.column_dimensions["A"].width = 44
            ws.row_dimensions[14].height = 45
            ws.freeze_panes = "B5"
    return wb


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pop = output_percentile(load_population())
    sl = shortlist(pop)
    keep = (["candidate_id", "pid", "season", "position_group", "tier", "slot", "slot_label", "target_pct",
             "cand_no", "output_pct", "output_pct_pooling", "output_composite", "gap", "centroid_dist",
             "competition", "country", "Minutes played", "Matches played", "Age"])
    sl.to_csv(OUT / "SHORTLIST.csv", index=False, encoding="utf-8-sig",
              columns=keep + [c for c in sl.columns if c not in keep])
    workbook(sl).save(OUT / "REFERENCE_SELECTION.xlsx")

    summ = sl.groupby(["position_group", "tier", "slot"]).agg(
        n=("pid", "size"), pct_min=("output_pct", "min"), pct_max=("output_pct", "max"),
        competitions=("competition", "nunique"), seasons=("season", "nunique")).round(1)
    rep = ["# Step 3.1a — reference-profile shortlist (§7.2.2, Stage 1)", "",
           "Descriptive selection only (core-indicator output percentile within league-season-position; no "
           "classical output, no economic data). Eligible pool: development partition, >= 1,800 minutes, "
           "players not in the configuration-development or pilot samples.", "",
           f"- candidates: {len(sl):,} = 4 positions × 8 tiers × 3 slots × {N_CAND}",
           f"- distinct players: {sl.pid.nunique():,} (one season per player within a position)",
           f"- output-percentile pooling: " + ", ".join(f"{k} {v}" for k, v in sl.output_pct_pooling.value_counts().items()),
           "", "## Cells", "", md(summ), "",
           "## Next", "", "Joint selection in `REFERENCE_SELECTION.xlsx` (one x per slot), then "
           "`python pli/llm/step3_1b_rating_sheets.py`."]
    (OUT / "STEP_3_1A_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep[:8]))


if __name__ == "__main__":
    main()
