"""Step 3.1d — REFERENCE_PROFILES.json from the provisional Claude ratings (decisions L10, L17).

Same structure as step3_1c_merge_ratings.py output; `rating` = {claude, final, provisional: true}. When the
researchers' own ratings exist, run step3_1c_merge_ratings.py instead — it overwrites this file.
"""
import json
from datetime import date

import pandas as pd

from common import C, ROOT, metric_names
from step3_1a_shortlist import pos_string

OUT = ROOT / "3.1"


def main():
    sel = pd.read_csv(OUT / "SELECTED_PROFILES.csv", encoding="utf-8-sig")
    sel = sel[sel.active]
    r = pd.read_csv(OUT / "RATING_CLAUDE.csv").set_index("ref_code")
    sl = pd.read_csv(OUT / "SHORTLIST.csv", encoding="utf-8-sig").set_index("candidate_id")
    order = {"W": 0, "T": 1, "S": 2}
    sel = sel.assign(o=sel.slot.map(order)).sort_values(["position_group", "tier", "o"])
    profiles = []
    for _, x in sel.iterrows():
        s = sl.loc[x.candidate_id]
        profiles.append(dict(
            ref_code=x.ref_code, position_group=x.position_group, tier=int(x.tier),
            context=dict(competition=s.competition, country=s.country, season=int(s.season),
                         age=None if pd.isna(s.Age) else float(s.Age), minutes=int(s["Minutes played"]),
                         matches=None if pd.isna(s["Matches played"]) else int(s["Matches played"]),
                         positions=pos_string(s)),
            metrics={m: (None if pd.isna(s[m]) else float(s[m])) for m in metric_names(x.position_group)},
            rating=dict(claude=float(r.loc[x.ref_code, "score_claude"]), final=float(r.loc[x.ref_code, "score_claude"]),
                        provisional=True),
            provenance=dict(candidate_id=x.candidate_id, slot=x.slot, output_pct=float(x.output_pct)),
            pid=str(x.pid)))
    doc = dict(created=str(date.today()), provisional=True,
               standing="PROVISIONAL: single-rater Claude ratings (decision L10). Illustrative examples of the "
                        "intended scale, not ground-truth labels (§7.2.5).", profiles=profiles)
    for p in (OUT / "REFERENCE_PROFILES.json", C.DATA / "REFERENCE_PROFILES.json"):
        p.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"REFERENCE_PROFILES.json (provisional): {len(profiles)} profiles")


if __name__ == "__main__":
    main()
