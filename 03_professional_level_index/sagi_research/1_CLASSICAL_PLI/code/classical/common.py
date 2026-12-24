"""Shared helpers for classical steps 2.3-2.7."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import data_access as D  # noqa: E402
import config as C       # noqa: E402

ROOT = D.DEV_ROOT
POSITIONS = ["GK", "DEF", "MID", "FWD"]
PERIODS = [(2015, 2018, "P1"), (2019, 2021, "P2"), (2022, 2025, "P3")]
EXPOSURE = [(450, 900, "450-900"), (900, 1800, "900-1800"), (1800, 2700, "1800-2700"), (2700, 10 ** 6, "2700+")]


def u01(key):
    h = hashlib.sha256((C.SALT + "|" + key).encode("utf-8")).hexdigest()
    return int(h[:15], 16) / 16 ** 15


def period_of(season):
    s = np.asarray(season)
    return np.select([s <= 2018, s <= 2021], ["P1", "P2"], "P3")


def exposure_of(minutes):
    m = np.asarray(minutes, dtype=float)
    return np.select([m < 900, m < 1800, m < 2700], ["450-900", "900-1800", "1800-2700"], "2700+")


def blocks_of(pos):
    b = pd.read_csv(ROOT / "2.2" / "BLOCKS.csv")
    return list(dict.fromkeys(b[(b.position_group == pos) & (b.block != "(descriptor)")].block))


def load_scores():
    """Block scores (development + calibration) with dev-fit / dev-holdout labels and age."""
    s = pd.read_parquet(ROOT / "2.2" / "BLOCK_SCORES.parquet")
    s["split"] = np.where(s.partition == "calibration", "calibration",
                          np.where([u01("holdout|" + p) < 0.2 for p in s.pid], "dev-holdout", "dev-fit"))
    pop = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", "Age", "Birthday"])
    by = pd.to_datetime(pop.Birthday, errors="coerce").dt.year
    pop["Age"] = pop.Age.where(pop.Age.between(15, 50), (pop.season - by).where(lambda a: a.between(15, 50)))
    s = s.merge(pop[["pid", "season", "Age"]], on=["pid", "season"], how="left")
    s["age_band"] = pd.cut(s.Age, [0, 21, 25, 29, 99], labels=["<=21", "22-25", "26-29", "30+"]).astype(str)
    s.loc[s.Age.isna(), "age_band"] = "unknown"
    s["period"] = period_of(s.season)
    s["exposure"] = exposure_of(s["Minutes played"])
    return s


def adjacent_pairs(s, pos):
    """Adjacent-season pairs (t, t+1) of the same player, both rows in position `pos`."""
    a = s[s.position_group == pos]
    b = a.copy()
    b["season"] = b["season"] - 1
    return a.merge(b, on=["pid", "season"], suffixes=("_A", "_B"))


def md(df, index=True, floatfmt=3):
    d = df.reset_index() if index else df
    f = lambda v: "" if (isinstance(v, float) and np.isnan(v)) else (f"{v:.{floatfmt}f}" if isinstance(v, float) else str(v))
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * len(d.columns)] +
                     ["| " + " | ".join(f(v) for v in r) + " |" for r in d.itertuples(index=False)])
