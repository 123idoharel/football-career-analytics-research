"""Step 2.2 (draft) — assign every approved metric to a named professional ability block, per position.

Blocks are named and justified in football terms BEFORE any data is examined (methodology §4.3).
Direction-0 metrics (step 2.1, approved) are 'descriptor': kept as role/style context, not in a level block.
Writes PL_CLASSICAL_DEVELOPMENT_STEP/2.2/BLOCKS.csv and validates full coverage of the 231 assignments.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_population import SETS  # noqa: E402
import data_access as D            # noqa: E402

OUT = D.DEV_ROOT / "2.2"

BLOCK_DEF = {
    # ---- goalkeepers -------------------------------------------------------------------------------
    ("GK", "Shot-stopping"): ("Stopping the shots faced, net of their quality",
        ["Save rate, %", "Prevented goals per 90"]),
    ("GK", "Command of area"): ("Leaving the line: sweeping, claiming, defensive interventions",
        ["Exits per 90", "Aerial duels per 90", "Aerial duels won, %", "Successful defensive actions per 90"]),
    ("GK", "Distribution"): ("Accuracy of distribution across pass types",
        ["Accurate passes, %", "Accurate short / medium passes, %", "Accurate long passes, %",
         "Accurate vertical passes, %"]),
    # ---- outfield (DEF / MID / FWD share one taxonomy; emphasis differs by position in step 2.5) ----
    ("OUT", "Finishing"): ("Producing and converting goal threat",
        ["Goals per 90", "Non-penalty goals per 90", "Head goals per 90", "xG per 90", "Shots per 90",
         "Shots on target, %", "Goal conversion, %", "Touches in box per 90", "Penalty conversion, %"]),
    ("OUT", "Chance creation"): ("Creating chances for others: final pass, through balls, delivery quality",
        ["xA per 90", "Assists per 90", "Key passes per 90", "Shot assists per 90", "Second assists per 90",
         "Third assists per 90", "Smart passes per 90", "Accurate smart passes, %", "Through passes per 90",
         "Accurate through passes, %", "Deep completions per 90", "Passes to penalty area per 90",
         "Accurate passes to penalty area, %", "Accurate crosses, %", "Accurate crosses from left flank, %",
         "Accurate crosses from right flank, %", "Deep completed crosses per 90"]),
    ("OUT", "Circulation"): ("Involvement and secure ball retention (link play for forwards)",
        ["Passes per 90", "Accurate passes, %", "Accurate short / medium passes, %", "Accurate long passes, %",
         "Accurate back passes, %", "Received passes per 90", "Forward passes per 90",
         "Accurate forward passes, %"]),
    ("OUT", "Progression"): ("Moving the ball up the pitch by pass or carry",
        ["Progressive passes per 90", "Accurate progressive passes, %", "Passes to final third per 90",
         "Accurate passes to final third, %", "Vertical passes per 90", "Accurate vertical passes, %",
         "Progressive runs per 90", "Accelerations per 90"]),
    ("OUT", "Carrying and 1v1"): ("Beating opponents with the ball",
        ["Dribbles per 90", "Successful dribbles, %", "Offensive duels won, %",
         "Successful attacking actions per 90"]),
    ("OUT", "Defending"): ("Anticipation and defensive actions: intercepting, tackling, blocking",
        ["PAdj Interceptions", "PAdj Sliding tackles", "Interceptions per 90", "Sliding tackles per 90",
         "Shots blocked per 90", "Successful defensive actions per 90"]),
    ("OUT", "Duelling"): ("Winning contested duels, on the ground and in the air",
        ["Duels won, %", "Defensive duels won, %", "Aerial duels won, %"]),
    ("OUT", "Discipline"): ("Avoiding fouls and cautions",
        ["Fouls per 90", "Yellow cards per 90"]),
}


# D6: team-outcome metrics keep their approved direction but are descriptors, not level indicators
DESCRIPTOR_OVERRIDE = {("GK", "Conceded goals per 90"): "team defensive outcome (D6)",
                       ("GK", "clean_sheet_rate"): "team defensive outcome (D6)"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    spec = pd.read_csv(D.DEV_ROOT / "2.1" / "INDICATORS_SPEC.csv")
    rows = []
    for pos in ["GK", "DEF", "MID", "FWD"]:
        key = "GK" if pos == "GK" else "OUT"
        member = {}
        for (k, block), (desc, metrics) in BLOCK_DEF.items():
            if k != key:
                continue
            for m in metrics:
                member[m] = (block, desc)
        s = spec[spec.position_group == pos].set_index("metric")
        for m, _ in SETS[pos]:
            d = int(s.loc[m, "direction"])
            if d == 0 or (pos, m) in DESCRIPTOR_OVERRIDE:
                rows.append(dict(position_group=pos, block="(descriptor)", metric=m, direction=d,
                                 transform=s.loc[m, "transform"],
                                 block_description=DESCRIPTOR_OVERRIDE.get(
                                     (pos, m), "role / style / exposure context; not a level indicator")))
                continue
            assert m in member, f"{pos}: '{m}' has a direction but no block"
            b, desc = member[m]
            rows.append(dict(position_group=pos, block=b, metric=m, direction=d,
                             transform=s.loc[m, "transform"], block_description=desc))
    out = pd.DataFrame(rows)
    n = out.groupby("position_group").size().to_dict()
    assert n == {"GK": 21, "DEF": 71, "MID": 71, "FWD": 68}, n
    assert not out.duplicated(["position_group", "metric"]).any()
    out.to_csv(OUT / "BLOCKS.csv", index=False)
    summary = out.groupby(["position_group", "block"]).size().unstack(0).fillna(0).astype(int)
    print(summary.to_string())


if __name__ == "__main__":
    main()
