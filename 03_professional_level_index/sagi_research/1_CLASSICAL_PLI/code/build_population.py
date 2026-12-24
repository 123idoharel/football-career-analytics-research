"""Rebuild the PLI player-season population from Combined Data, per DATA_CONSTRUCTION.md.

Usage:  python build_population.py "<path to Combined Data_2026-09-01>"
Output: pli/data/POPULATION.parquet  (screened player-seasons, scoreable flagged)
        pli/data/BUILD_REPORT.txt     (reconciliation gate, DATA_CONSTRUCTION.md §9)

Economic firewall (§10): only an explicit allow-list of columns is ever read, so mv_*, tm_prior_*,
inj_* and Contract expires are never loaded.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PKG = HERE.parent                     # handover package root
REF = PKG / "reference"
OUT = HERE / "data"

# ----------------------------------------------------------------------------------------------
# Approved metric sets (reference/metric_sets.md)
# ----------------------------------------------------------------------------------------------
def parse_metric_sets():
    text = (REF / "metric_sets.md").read_text(encoding="utf-8")
    sections = {"GK": [], "BASE": [], "DEFMID": [], "FWD": []}
    current = None
    for line in text.splitlines():
        if line.startswith("## GK"):
            current = "GK"
        elif line.startswith("## Common outfield base"):
            current = "BASE"
        elif line.startswith("## DEF and MID"):
            current = "DEFMID"
        elif line.startswith("## FWD"):
            current = "FWD"
        elif line.startswith("## "):
            current = None
        if current:
            m = re.match(r"^\| \d+ \| `([^`]+)` \| (\w+) \|", line)
            if m:
                sections[current].append((m.group(1), m.group(2)))
    sets = {
        "GK": sections["GK"],
        "DEF": sections["BASE"] + sections["DEFMID"],
        "MID": sections["BASE"] + sections["DEFMID"],
        "FWD": sections["BASE"] + sections["FWD"],
    }
    sizes = {g: len(v) for g, v in sets.items()}
    assert sizes == {"GK": 21, "DEF": 71, "MID": 71, "FWD": 68}, sizes
    family = {}
    for v in sets.values():
        for col, fam in v:
            family[col] = fam
    assert len(family) == 81, len(family)
    return sets, family


SETS, FAMILY = parse_metric_sets()
SOURCE_METRICS = [c for c in FAMILY if c != "clean_sheet_rate"]          # 80 source columns

ID_COLS = ["Wyscout id", "tm_id", "sofa_id"]
CLUB_COLS = ["Team within selected timeframe", "Team"]
ATTR_COLS = ["Player", "Full name", "Birthday", "Birth country", "Passport country", "Foot", "Height",
             "Weight", "Age", "Primary position", "Position", "On loan",
             "Secondary position", "Third position",
             "Primary position, %", "Secondary position, %", "Third position, %"]
ACC_EXTRA = ["Minutes played", "Matches played", "Clean sheets"]
READ_COLS = list(dict.fromkeys(ID_COLS + CLUB_COLS + ATTR_COLS + ACC_EXTRA + SOURCE_METRICS))

BLOCKED = re.compile(r"^(mv_|tm_prior_|inj_)|^Contract expires$")
assert not any(BLOCKED.search(c) for c in READ_COLS)


def pct_partner(col):
    specials = {
        "Goal conversion, %": "Shots per 90",
        "Shots on target, %": "Shots per 90",
        "Save rate, %": "Shots against per 90",
        "Penalty conversion, %": "Penalties taken",
        "Direct free kicks on target, %": "Direct free kicks per 90",
    }
    if col in specials:
        return specials[col]
    base = col.replace(", %", "")
    for p in ("Accurate ", "Successful "):
        if base.startswith(p):
            base = base[len(p):]
    if base.endswith(" won"):
        base = base[: -len(" won")]
    for cand in (base + " per 90", base[:1].upper() + base[1:] + " per 90"):
        if cand in READ_COLS:
            return cand
    return None


PCT_COLS = [c for c in SOURCE_METRICS if FAMILY[c] == "PCT"]
PARTNER = {c: pct_partner(c) for c in PCT_COLS}
assert all(PARTNER.values()), {c: p for c, p in PARTNER.items() if not p}
PER90_COLS = [c for c in SOURCE_METRICS if FAMILY[c] in ("PER90", "PADJ")]
AVG_COLS = [c for c in SOURCE_METRICS if FAMILY[c] == "AVG"]
ACC_COLS = list(dict.fromkeys(ACC_EXTRA + [c for c in SOURCE_METRICS if FAMILY[c] == "ACC"]))

# ----------------------------------------------------------------------------------------------
# Positional mapping (§7) — copied verbatim
# ----------------------------------------------------------------------------------------------
POSMAP = {}
for c in ["GK"]:
    POSMAP[c] = "GK"
for c in ["CB", "LCB", "RCB", "LCB3", "RCB3", "LB", "RB", "LB5", "RB5", "LWB", "RWB"]:
    POSMAP[c] = "DEF"
for c in ["DMF", "LDMF", "RDMF", "CMF", "LCMF", "RCMF", "LCMF3", "RCMF3", "RMF", "LMF",
          "AMF", "LAMF", "RAMF"]:
    POSMAP[c] = "MID"
for c in ["LW", "RW", "LWF", "RWF", "CF", "SS"]:
    POSMAP[c] = "FWD"


def coarse_position(primary):
    if primary is None or (isinstance(primary, float) and np.isnan(primary)):
        return ""
    first = re.split(r"[,/]", str(primary).strip())[0].strip().upper()
    for cand in (first, re.sub(r"\d+$", "", first)):
        if cand in POSMAP:
            return POSMAP[cand]
    core = re.sub(r"\d+$", "", first)
    if len(core) > 2 and core[0] in "LR":
        core = core[1:]
    if core in POSMAP:
        return POSMAP[core]
    if core == "GK":
        return "GK"
    if core.endswith(("WB", "CB")) or core == "B":
        return "DEF"
    if core.endswith("MF"):
        return "MID"
    if core.endswith(("WF", "W")) or core in ("CF", "SS"):
        return "FWD"
    return ""


def position_from_list(pos_list):
    if pos_list is None or (isinstance(pos_list, float) and np.isnan(pos_list)):
        return ""
    for tok in re.split(r"[,/]", str(pos_list)):
        g = coarse_position(tok)
        if g:
            return g
    return ""


# ----------------------------------------------------------------------------------------------
def main(src):
    src = Path(src)
    report = []

    def log(msg=""):
        print(msg, flush=True)
        report.append(msg)

    windows = pd.read_csv(REF / "season_windows.csv")
    leagues = pd.read_csv(REF / "leagues.csv")
    exc = pd.read_csv(REF / "identity_exceptions.csv")
    windows = windows[windows["in_scope"].astype(str) == "True"]
    windows = windows[windows["competition"].isin(leagues["competition"])]
    assert len(windows) == 1290, len(windows)

    # ---- 1. read in-scope files; competition from the FILE (§2) -----------------------------
    frames = []
    for _, w in windows.iterrows():
        f = src / w["file"]
        df = pd.read_csv(f, encoding="utf-8-sig", usecols=lambda c: c in READ_COLS, low_memory=False)
        missing = set(READ_COLS) - set(df.columns)
        assert not missing, (w["file"], missing)
        df["competition"] = w["competition"]
        df["season"] = int(w["season"])
        frames.append(df)
    raw = pd.concat(frames, ignore_index=True)
    del frames
    log(f"In-scope source rows: {len(raw):,}  (expected 632,231)")
    log(f"Distinct Wyscout ids: {raw['Wyscout id'].nunique():,}  (expected 163,531)")

    # ---- 2. identity (§4) --------------------------------------------------------------------
    raw["Wyscout id"] = raw["Wyscout id"].astype("int64")
    tm = raw.dropna(subset=["tm_id"]).groupby("Wyscout id")["tm_id"].nunique()
    assert (tm <= 1).all(), "a Wyscout id carries two tm_id values"
    tm_by_wy = raw.dropna(subset=["tm_id"]).groupby("Wyscout id")["tm_id"].first()
    tm_by_wy = tm_by_wy.astype("float64").astype("int64").astype(str)
    wy = raw["Wyscout id"]
    raw["pid"] = np.where(wy.map(tm_by_wy).notna(), "TM" + wy.map(tm_by_wy).fillna(""), "WY" + wy.astype(str))
    remap = exc[exc["status"] == "REMAP"].set_index("wyscout_id")["production_player_id"]
    is_remap = wy.isin(remap.index)
    raw.loc[is_remap, "pid"] = wy[is_remap].map(remap).values
    excl = set(exc.loc[exc["status"] == "EXCLUDE", "wyscout_id"])
    n_before = len(raw)
    raw = raw[~raw["Wyscout id"].isin(excl)].copy()
    log(f"Rows dropped by EXCLUDE: {n_before - len(raw):,}  (doc: 585)")
    log(f"Distinct players after identity rule + exceptions: {raw['pid'].nunique():,}  (expected 162,095)")

    # ---- 3. spells (§5) ----------------------------------------------------------------------
    raw["club"] = raw["Team within selected timeframe"].where(raw["Team within selected timeframe"].notna(),
                                                              raw["Team"])
    raw = raw.sort_values(["Minutes played", "Matches played"], ascending=False, kind="mergesort")
    n_before = len(raw)
    sp = raw.drop_duplicates(["pid", "season", "competition", "club"], keep="first").copy()
    del raw
    log(f"Duplicate spells dropped: {n_before - len(sp):,}  (expected 2,012)")
    log(f"Spells: {len(sp):,}  (expected 629,633)")

    # ---- 4. aggregation to (pid, season) (§6) -------------------------------------------------
    key = ["pid", "season"]
    mins = sp["Minutes played"].astype("float64")
    g = sp.groupby(key, sort=False)
    out = g[ACC_COLS].sum(min_count=1)
    out["n_spells"] = g.size()
    out["n_competitions"] = g["competition"].nunique()

    def wmean(x, w):
        num = (x * w).where(x.notna())
        den = w.where(x.notna())
        tmp = pd.DataFrame({"n": num, "d": den})
        tmp[key] = sp[key].values
        s = tmp.groupby(key, sort=False)[["n", "d"]].sum(min_count=1)
        return s["n"] / s["d"].replace(0, np.nan), None

    for c in PER90_COLS:
        out[c] = wmean(sp[c].astype("float64"), mins)[0]

    pv = sp["Passes per 90"].astype("float64") * mins / 90
    for c in AVG_COLS:
        v_pv = wmean(sp[c].astype("float64"), pv)[0]
        v_min = wmean(sp[c].astype("float64"), mins)[0]
        out[c] = v_pv.where(v_pv.notna(), v_min)   # fallback when total pass volume is 0 / null

    for c in PCT_COLS:
        x = sp[c].astype("float64")
        p = PARTNER[c]
        if FAMILY.get(p) == "ACC" or p in ACC_COLS:
            den = sp[p].astype("float64")
        else:
            den = sp[p].astype("float64") * mins / 90
        den = den.where(x.notna())
        num = x / 100 * den
        tmp = pd.DataFrame({"n": num, "d": den})
        tmp[key] = sp[key].values
        s = tmp.groupby(key, sort=False)[["n", "d"]].sum(min_count=1)
        out[c] = 100 * s["n"] / s["d"].where(s["d"] > 0)       # zero denominator -> undefined (NaN)

    mp = out["Matches played"].where(out["Matches played"] > 0)
    out["clean_sheet_rate"] = out["Clean sheets"] / mp

    # attributes, competition and tier from the highest-minutes spell (§6.2, §6.4)
    top = sp.drop_duplicates(key, keep="first").set_index(key)   # sp is sorted by minutes desc
    out = out.join(top[["competition", "club", "Wyscout id", "tm_id", "sofa_id"] + ATTR_COLS])
    out = out.rename(columns={"club": "club_top"})
    out = out.reset_index()
    out = out.merge(leagues[["competition", "country", "tier"]], on="competition", how="left")
    assert out["tier"].notna().all()

    log(f"Player-seasons with any in-scope minutes: {len(out):,} total groups; "
        f"{(out['Minutes played'] > 0).sum():,} with minutes > 0  (expected 589,542)")

    # ---- 5. eligibility and position (§7, §8) -------------------------------------------------
    scr = out[out["Minutes played"] >= 450].copy()
    log(f"Screened player-seasons (>=450 min): {len(scr):,}  (expected 427,782)")
    log(f"Screened players: {scr['pid'].nunique():,}  (expected 112,159)")

    scr["position_group"] = scr["Primary position"].map(coarse_position)
    scr["position_source"] = np.where(scr["position_group"] != "", "primary", "")
    log(f"Unresolved from Primary position: {(scr['position_group'] == '').sum():,}  (doc: 587)")
    m = scr["position_group"] == ""
    scr.loc[m, "position_group"] = scr.loc[m, "Position"].map(position_from_list)
    scr.loc[m & (scr["position_group"] != ""), "position_source"] = "position_list"
    log(f"Unresolved after Position list: {(scr['position_group'] == '').sum():,}  (doc: 587)")
    # career-carry: the player's latest resolved group across his other seasons
    res = scr[scr["position_group"] != ""].sort_values("season")
    latest = res.groupby("pid")["position_group"].last()
    m = scr["position_group"] == ""
    scr.loc[m, "position_group"] = scr.loc[m, "pid"].map(latest).fillna("")
    scr.loc[m & (scr["position_group"] != ""), "position_source"] = "career_carry"
    scr["scoreable"] = scr["position_group"] != ""
    log(f"Unresolved after career-carry: {(~scr['scoreable']).sum():,}  (expected 224)")

    sc = scr[scr["scoreable"]]
    log(f"Scoreable player-seasons: {len(sc):,}  (expected 427,558)")
    log(f"Scoreable players: {sc['pid'].nunique():,}  (expected 111,935)")
    log(f"Competitions represented: {sc['competition'].nunique()}  (expected 131)")
    log("")
    log("Scoreable by tier     " + str(sc["tier"].value_counts().sort_index().to_dict()))
    log("  expected            {1: 20462, 2: 25650, 3: 30072, 4: 59181, 5: 55318, 6: 92037, 7: 83010, 8: 61828}")
    log("Scoreable by position " + str(sc["position_group"].value_counts().to_dict()))
    log("  expected            {'DEF': 160806, 'MID': 125738, 'FWD': 107232, 'GK': 33782}")
    log("Scoreable by season   " + str(sc["season"].value_counts().sort_index().to_dict()))
    log("  expected            {2015: 21282, 2016: 29023, 2017: 33296, 2018: 35290, 2019: 38138, "
        "2020: 40757, 2021: 45711, 2022: 46453, 2023: 45987, 2024: 45796, 2025: 45825}")

    # ---- 6. write ------------------------------------------------------------------------------
    OUT.mkdir(parents=True, exist_ok=True)
    front = ["pid", "season", "competition", "country", "tier", "position_group", "position_source",
             "scoreable", "n_spells", "n_competitions", "club_top", "Wyscout id", "tm_id", "sofa_id"]
    metric_cols = list(FAMILY)                     # 81 approved metrics, in metric_sets.md order
    rest = [c for c in scr.columns if c not in front + metric_cols]
    scr = scr[front + rest + metric_cols].sort_values(["pid", "season"]).reset_index(drop=True)
    scr["tm_id"] = scr["tm_id"].astype("Int64")
    scr["sofa_id"] = scr["sofa_id"].astype("Int64")
    for c in scr.columns:
        if scr[c].dtype == object:
            scr[c] = scr[c].astype("string")
    scr.to_parquet(OUT / "POPULATION.parquet", index=False)
    log("")
    log(f"Wrote {OUT / 'POPULATION.parquet'}: {len(scr):,} rows x {scr.shape[1]} columns")
    (OUT / "BUILD_REPORT.txt").write_text("\n".join(report), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
