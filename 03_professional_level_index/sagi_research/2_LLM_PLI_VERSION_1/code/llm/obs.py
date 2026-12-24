"""Observation loading for LLM scoring: profile fields, §6.5 percentiles and identity fields (build gate only)."""
import json

import pandas as pd

from common import C, ROOT, load_population

IDENT = ["Player", "Full name", "club_top"]


def load_refs():
    return json.loads((C.DATA / "REFERENCE_PROFILES.json").read_text(encoding="utf-8"))


def load_obs(keys):
    """keys: DataFrame with pid, season. Returns rows (in key order) with profile, percentile and identity fields."""
    pop = load_population()
    ident = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season"] + IDENT)
    pc = pd.read_parquet(C.DATA / "PERCENTILES.parquet")
    k = keys[["pid", "season"]].copy()
    k["_order"] = range(len(k))
    d = (k.merge(pop, on=["pid", "season"], how="left").merge(ident, on=["pid", "season"], how="left")
         .merge(pc, on=["pid", "season"], how="left").sort_values("_order"))
    assert d.position_group.notna().all(), "observation without population row"
    return d.reset_index(drop=True)


def obs_id(r):
    return f"{r['pid']}_{int(r['season'])}"
