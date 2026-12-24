"""DRAFT. Reference distributions for the percentiles, from DEVELOPMENT players only.

Group percentile: same positional group and tier. Role percentile: same role (sub-position) and tier. All seasons together.
Rows: regular players (900+ minutes). Percentages: only rows with 30+ attempts. At least 150 player-seasons are needed
(largest sampling error of a percentile then is about 4 points). Fallbacks are in `sample()`.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "llm"))
from common import load_population, metric_names          # noqa: E402
from roles import ATTEMPTS, HIDDEN, LOWER_BETTER, main_role   # noqa: E402

MIN_N, REGULAR, REF_ATT, LOW_ATT, NO_ATT = 150, 900, 30, 30, 10


def attempts(d, m):
    v = ATTEMPTS.get(m)
    return None if v is None else d[v] if v == "Penalties taken" else d[v] * d["Minutes played"] / 90


class Reference:
    def __init__(self, pop=None):
        p = load_population() if pop is None else pop
        d = p[(p.partition == "development") & (p["Minutes played"] >= REGULAR)].copy()
        assert set(d.partition) == {"development"}
        cols = [c for a in ("Primary position", "Secondary position", "Third position") for c in (a, f"{a}, %")]
        d["role"] = [main_role(dict(zip(cols, v)), g) for v, g in zip(d[cols].itertuples(index=False, name=None), d.position_group)]
        self.d = {g: x for g, x in d.groupby("position_group")}
        self.n = d.groupby(["position_group", "tier"]).size().to_dict()
        self.nr = d.groupby(["role", "tier"]).size().to_dict()
        self.col = {}                                        # (group, metric): arrays, so wide tables are never copied
        self.key = {g: {c: x[c].to_numpy() for c in ("tier", "role")} for g, x in self.d.items()}
        self.cache = {}

    def sample(self, group, tier, m, role=None):
        """Sorted reference values and a note on the fallback used; None when no large enough group exists."""
        key = (group, tier, m, role)
        if key not in self.cache:
            if (group, m) not in self.col:
                x = self.d[group]
                a = attempts(x, m)
                self.col[group, m] = (x[m].to_numpy(float), None if a is None else a.to_numpy(float))
            val, att = self.col[group, m]
            c = self.key[group]
            base = ~np.isnan(val) if role is None else ~np.isnan(val) & (c["role"] == role)
            same = c["tier"] == tier
            steps = [("", same)]
            if role:
                steps.append(("neighbouring tiers", abs(c["tier"] - tier) <= 1))
            out = None
            for note, k in steps:
                for least in ((REF_ATT, NO_ATT) if att is not None else (None,)):
                    v = val[base & k] if least is None else val[base & k & (att >= least)]
                    if len(v) >= MIN_N:
                        out = (np.sort(v), note)
                        break
                if out:
                    break
            self.cache[key] = out
        return self.cache[key]

    def pct(self, r, m, role=None):
        """Whole-number percentile 1-99, reversed for lower-is-better metrics; None if it cannot be given."""
        v = r[m]
        if v is None or v != v:
            return None
        a = attempts(r, m)
        if a is not None and a < NO_ATT:
            return None
        s = self.sample(r["position_group"], int(r["tier"]), m, role)
        if s is None:
            return None
        s = s[0]
        q = (np.searchsorted(s, v, "left") + np.searchsorted(s, v, "right")) / 2 / len(s) * 100      # ties share the middle
        q = 100 - q if m in LOWER_BETTER else q
        return int(min(99, max(1, round(q))))

    def size(self, r):
        return self.n[r["position_group"], int(r["tier"])]


def shown(group):
    return [m for m in metric_names(group) if m not in HIDDEN]
