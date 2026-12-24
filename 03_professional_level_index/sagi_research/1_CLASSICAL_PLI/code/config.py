"""Shared, pre-specified research constants for the PLI pipeline.

Everything here is fixed BEFORE any index is built. Changing a value after scoring has started
invalidates the hashes recorded in data/MANIFEST.json.
"""
from pathlib import Path

PLI = Path(__file__).resolve().parent
DATA = PLI / "data"
REF = PLI.parent / "reference"

SALT = "PLI-2026-12-18"          # partition / sampling seed material (methodology §8.4)
SEED = 20261218

POSITIONS = ["GK", "DEF", "MID", "FWD"]
TIERS = list(range(1, 9))

# ---- partitions (§8.4, with the tier-1 GK fix approved 2026-12-18) ------------------------------
BASE_EVAL_SHARE = 0.20           # default evaluation share of players
DEV_SHARE_OF_REST = 0.75         # remaining players split development : calibration = 60 : 20
EVAL_HEADROOM = 1.5              # every (position, tier) cell gets an evaluation pool >= 1.5x its need
MAX_EVAL_SHARE = 0.50

# ---- cross-sectional core (§8.1) ---------------------------------------------------------------
CORE_PER_POSITION = {"GK": 900, "DEF": 1200, "MID": 1200, "FWD": 1200}
SEASON_FLOOR = 250               # per season, scaled for smaller samples
LEAGUE_CAP = 0.25                # no league above 25% of its tier's allocation
AGE_BANDS = [(-1, 21, "<=21"), (22, 25, "22-25"), (26, 29, "26-29"), (30, 99, "30+")]
EXPOSURE_BANDS = [(450, 900, "450-900"), (900, 1800, "900-1800"), (1800, 2700, "1800-2700"),
                  (2700, 10 ** 6, "2700+")]

# development-partition samples (§6.7, §10.1)
CONFIG_DEV_SIZE = 1200
PILOT_SIZE = 400

# ---- longitudinal supplement (§8.2) ------------------------------------------------------------
TRAJ_PER_POSITION = 75
RUN_MIN, RUN_MAX = 4, 5          # trajectory window: 4-5 consecutive eligible seasons
PATTERN_DELTA = 10               # composite-percentile change (first -> last) for improving/declining
PATTERN_SWING = 20               # any single season-to-season move >= this => "variable"

# ---- within-(league, season, position) percentiles (§6.5) ----------------------------------------
PCTL_REF_MINUTES = 900
PCTL_MIN_CELL = 20

# ---- position-core raw indicators (PROVISIONAL — confirm before pre-registration) ----------------
# A small, football-reasoned set per position, all oriented "higher is better". Used ONLY for
# descriptive purposes: trajectory change patterns (§8.2), the §9.4 equal-weight raw ranking and the
# reference-profile shortlist (§7.2.2). Never an index, never fitted.
CORE_INDICATORS = {
    "GK":  ["Prevented goals per 90", "Save rate, %", "Exits per 90", "Accurate passes, %",
            "Accurate long passes, %"],
    "DEF": ["Defensive duels won, %", "Aerial duels won, %", "PAdj Interceptions",
            "Accurate passes, %", "Progressive passes per 90"],
    "MID": ["Progressive passes per 90", "Passes to final third per 90", "Accurate passes, %",
            "xA per 90", "Defensive duels won, %"],
    "FWD": ["Non-penalty goals per 90", "xG per 90", "xA per 90", "Touches in box per 90",
            "Offensive duels won, %"],
}
