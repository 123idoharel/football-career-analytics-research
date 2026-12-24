"""Step 3.1a2 — rule-based selection of the 96 reference profiles (decision L8; replaces the manual Stage 2 of
§7.2.2 at the researchers' request). Ratings (Stage 3) remain the two researchers' independent work.

For each (group, tier, slot), candidates are taken in shortlist rank order and must pass four checks:
  R1 complete     <= 10% of the group's metrics missing
  R2 role         >= 60% of the listed position share is in the player's own positional group
  R3 conversion   (outfield) not Goal conversion > 35% with < 1.5 shots per 90 (freak finishing over few shots)
  R4 outlier      no core indicator beyond |z| > 3.5 within the (group, tier) candidate pool
Among passing candidates the preference is: a competition not already used in that (group, tier) cell, then age
22–30, then shortlist rank. The SELECT and NOTE rows of REFERENCE_SELECTION.xlsx are (re)written — the researchers
may override any pick with their own x — and REFERENCE_KEY.csv lists the chosen players by name (names are never
shown to the LLM).
"""
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

from common import C, ROOT, POSITIONS, metric_names

import sys
sys.path.insert(0, str(C.PLI))
from build_population import coarse_position   # noqa: E402

OUT = ROOT / "3.1"


def role_share(r, pos):
    tot = own = 0.0
    for a, b in (("Primary position", "Primary position, %"), ("Secondary position", "Secondary position, %"),
                 ("Third position", "Third position, %")):
        if pd.notna(r[a]) and str(r[a]).strip() and pd.notna(r[b]) and r[b] > 0:
            tot += r[b]
            own += r[b] if coarse_position(r[a]) == pos else 0
    return own / tot if tot else np.nan


def checks(sl):
    out = []
    for pos in POSITIONS:
        g = sl[sl.position_group == pos]
        mets = metric_names(pos)
        core = C.CORE_INDICATORS[pos]
        for tier in C.TIERS:
            gt = g[g.tier == tier]
            z = (gt[core] - gt[core].mean()) / gt[core].std(ddof=0).replace(0, 1)
            for idx, r in gt.iterrows():
                fails = []
                miss = r[mets].isna().mean()
                if miss > 0.10:
                    fails.append(f"R1 {miss:.0%} metrics missing")
                rs = role_share(r, pos)
                if not (rs >= 0.60):
                    fails.append(f"R2 only {rs:.0%} of position share in {pos}")
                if pos != "GK" and r["Goal conversion, %"] > 35 and r["Shots per 90"] < 1.5:
                    fails.append(f"R3 conversion {r['Goal conversion, %']:.0f}% on {r['Shots per 90']:.2f} shots/90")
                zz = z.loc[idx].abs()
                if (zz > 3.5).any():
                    fails.append("R4 outlier: " + ", ".join(f"{m} z={z.loc[idx, m]:+.1f}" for m in zz[zz > 3.5].index))
                out.append(dict(idx=idx, role_share=rs, fails="; ".join(fails)))
    c = pd.DataFrame(out).set_index("idx")
    return sl.join(c)


def pick(sl):
    sl["picked"] = False
    sl["why"] = ""
    for (pos, tier), g in sl.groupby(["position_group", "tier"]):
        used = set()
        for slot in ("S", "T", "W"):
            gs = g[(g.slot == slot)].sort_values("cand_no")
            ok = gs[gs.fails == ""]
            if ok.empty:
                raise RuntimeError(f"no candidate passes the checks in {pos} T{tier} {slot}")
            pref = ok.assign(league_used=ok.competition.isin(used),
                             age_out=~ok.Age.between(22, 30)).sort_values(["league_used", "age_out", "cand_no"])
            best = pref.index[0]
            r = sl.loc[best]
            sl.loc[best, "picked"] = True
            sl.loc[best, "why"] = (f"AUTO-PICK (rule L8): shortlist rank {int(r.cand_no)}, output pct {r.output_pct:.1f}, "
                                   f"passes R1–R4, role share {r.role_share:.0%}, age {r.Age:.0f}"
                                   + ("" if not pref.loc[best, "league_used"] else ", league already used in cell"))
            used.add(r.competition)
            for i in gs.index:
                if i == best:
                    continue
                if sl.loc[i, "fails"]:
                    sl.loc[i, "why"] = "rejected — " + sl.loc[i, "fails"]
                elif sl.loc[i, "cand_no"] < r.cand_no:
                    sl.loc[i, "why"] = "passes; not chosen (league already in cell or age outside 22–30)"
    return sl


def main():
    sl = pd.read_csv(OUT / "SHORTLIST.csv", encoding="utf-8-sig")
    sl = pick(checks(sl))
    wb = load_workbook(OUT / "REFERENCE_SELECTION.xlsx")
    m = sl.set_index("candidate_id")
    for ws in wb.worksheets[1:]:
        for j in range(2, ws.max_column + 1):
            cid = ws.cell(3, j).value
            r = m.loc[cid]
            ws.cell(1, j).value = "x" if r.picked else None
            ws.cell(2, j).value = r.why or None
            ws.cell(1, j).fill = PatternFill("solid", fgColor="00B050" if r.picked else "FFFF00")
    wb.save(OUT / "REFERENCE_SELECTION.xlsx")

    names = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", "Player", "Full name", "club_top"])
    key = (sl[sl.picked].merge(names, on=["pid", "season"], how="left")
           [["candidate_id", "position_group", "tier", "slot", "Player", "Full name", "club_top", "competition",
             "season", "Age", "Minutes played", "output_pct", "why"]]
           .rename(columns={"club_top": "club"}).sort_values(["position_group", "tier", "slot"]))
    key.to_csv(OUT / "REFERENCE_KEY.csv", index=False, encoding="utf-8-sig")

    rej = sl[sl.fails != ""]
    lines = ["# Step 3.1a2 — rule-based selection of reference profiles (L8)", "",
             f"- picked: {int(sl.picked.sum())} (one per group × tier × slot)",
             f"- candidates failing at least one check: {len(rej)} of {len(sl)}",
             *[f"  - {k}: {int(rej.fails.str.contains(k).sum())}" for k in ("R1", "R2", "R3", "R4")],
             f"- picks at shortlist rank 1: {int((sl.picked & (sl.cand_no == 1)).sum())}; median rank of picks: "
             f"{sl[sl.picked].cand_no.median():.0f}",
             f"- distinct competitions among picks: {sl[sl.picked].competition.nunique()}",
             f"- picks aged 22–30: {int(sl[sl.picked].Age.between(22, 30).sum())}",
             "", "Names are in `REFERENCE_KEY.csv` only; rating workbooks and LLM prompts stay anonymised."]
    (OUT / "STEP_3_1A2_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
