"""Step 2.7 — freeze, hash and score every scoreable player-season (§11.1 step 13).

1. Re-implements the whole chain (2.1 -> 2.6) as a pure function of the frozen parameter files.
2. Validates it reproduces the development + calibration results of steps 2.2 and 2.6.
3. Hashes parameters + code into PL_CLASSICAL_DEVELOPMENT_STEP/FREEZE.json (this unlocks evaluation rows).
4. Scores all 427,558 scoreable player-seasons -> 2.7/PLI_CLASSICAL.parquet, plus a report.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from common import ROOT, POSITIONS, blocks_of, period_of, exposure_of, md
from composite import map_scores, position_contexts

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_population import SETS, FAMILY, PARTNER  # noqa: E402
import data_access as D                             # noqa: E402

OUT = ROOT / "2.7"
PARAM_FILES = ["2.1/INDICATORS_SPEC.csv", "2.2/BLOCKS.csv", "2.2/CAPS.csv", "2.2/STANDARDISATION_CELLS.parquet",
               "2.3/RELIABILITY.csv", "2.3/PRIOR_MEANS.csv", "2.4/CONTEXT_EFFECTS.csv", "2.5/WEIGHTS.csv",
               "2.5/SELECTED.json", "2.6/MAPPING.csv"]
CODE = Path(__file__).resolve().parent
CODE_FILES = sorted(CODE.glob("*.py")) + [CODE.parent / "build_population.py", CODE.parent / "config.py"]


class Frozen:
    def __init__(self):
        self.spec = pd.read_csv(ROOT / "2.1/INDICATORS_SPEC.csv").set_index(["position_group", "metric"])
        self.blocks = pd.read_csv(ROOT / "2.2/BLOCKS.csv")
        self.caps = pd.read_csv(ROOT / "2.2/CAPS.csv").set_index(["position_group", "metric"])
        self.cells = pd.read_parquet(ROOT / "2.2/STANDARDISATION_CELLS.parquet")
        self.rel = pd.read_csv(ROOT / "2.3/RELIABILITY.csv").set_index(["position_group", "block"])
        self.prior = pd.read_csv(ROOT / "2.3/PRIOR_MEANS.csv").set_index(["position_group", "block", "exposure"]).prior_mean
        self.sel = json.loads((ROOT / "2.5/SELECTED.json").read_text(encoding="utf-8"))
        eff = pd.read_csv(ROOT / "2.4/CONTEXT_EFFECTS.csv")
        sec = {"C1": "C1_se", "C2": "C3_se", "C3": "C3_se", "C4": "C4_se"}
        eff = eff.set_index(["position_group", "block", "competition", "period"])
        self.ctx = {p: None if c == "C0" else eff[[c, sec[c]]] for p, c in position_contexts(self.sel).items()}
        W = pd.read_csv(ROOT / "2.5/WEIGHTS.csv")
        self.w = W[W.scheme == self.sel["scheme"]].set_index(["position_group", "block"]).weight
        self.mapping = pd.read_csv(ROOT / "2.6/MAPPING.csv")

    def cell_params(self, pos, kind, name, comp, season):
        c = self.cells[(self.cells.position_group == pos) & (self.cells.kind == kind) & (self.cells.name == name)]
        c = c.set_index(["competition", "season"])
        key = pd.MultiIndex.from_arrays([comp, season])
        return c["mean"].reindex(key).to_numpy(float), c["sd"].reindex(key).to_numpy(float)

    def score(self, pop):
        """pop: scoreable rows of POPULATION (any partition). Returns DataFrame of results + block columns."""
        pop = pop.reset_index(drop=True)
        n = len(pop)
        out = dict(latent=np.full(n, np.nan), latent_se=np.full(n, np.nan), score=np.full(n, np.nan),
                   score_lo90=np.full(n, np.nan), score_hi90=np.full(n, np.nan))
        blk = {}
        mins = pop["Minutes played"].to_numpy(float)
        period = period_of(pop.season)
        expo = exposure_of(mins)
        for pos in POSITIONS:
            r = np.where(pop.position_group.to_numpy() == pos)[0]
            if not len(r):
                continue
            sub = pop.iloc[r]
            m = mins[r]
            comp, season = sub.competition.to_numpy(), sub.season.to_numpy()
            bl = self.blocks[(self.blocks.position_group == pos) & (self.blocks.block != "(descriptor)")]
            Z, Wt = {}, {}
            for met, d in zip(bl.metric, bl.direction):
                sp = self.spec.loc[(pos, met)]
                if sp["transform"] == "empirical_logit":
                    if met == "clean_sheet_rate":
                        nn = sub["Matches played"].to_numpy(float)
                        ss = sub["Clean sheets"].to_numpy(float)
                    else:
                        part = PARTNER[met]
                        nn = sub[part].to_numpy(float) if FAMILY.get(part) == "ACC" else sub[part].to_numpy(float) * m / 90
                        ss = sub[met].to_numpy(float) / 100 * nn
                    p0 = sp["param"]
                    with np.errstate(invalid="ignore", divide="ignore"):
                        t = np.log((ss + 2 * p0) / (nn - ss + 2 * (1 - p0)))
                    t = np.where((nn > 0) & ~np.isnan(ss), t, np.nan)
                    med = self.caps.loc[(pos, met), "median_attempts_dev"]
                    w = np.where(np.isnan(nn) | (nn <= 0), 0.0, np.minimum(1.0, nn / med))
                else:
                    x = sub["Penalties taken"].to_numpy(float) * 90 / m if met == "Penalties taken" else sub[met].to_numpy(float)
                    c = sp["param"] if pd.notna(sp["param"]) else 0.0
                    t = {"identity": x, "sqrt": np.sqrt(np.clip(x, 0, None)),
                         "log": np.log(np.clip(x, 0, None) + c)}[sp["transform"]]
                    w = np.ones(len(r))
                cp = self.caps.loc[(pos, met)]
                v = np.clip(t * d, cp.cap_low, cp.cap_high)
                mu, sd = self.cell_params(pos, "indicator", met, comp, season)
                mu = np.where(np.isnan(mu), cp.global_ref_mean, mu)
                sd = np.where(np.isnan(sd), cp.global_ref_sd, sd)
                z = (v - mu) / sd
                Z[met], Wt[met] = z, np.where(np.isnan(z), 0.0, w)
            num_l = np.zeros(len(r))
            w_l = np.zeros(len(r))
            var_l = np.zeros(len(r))
            for b in blocks_of(pos):
                mets = bl[bl.block == b].metric
                sw = sum(Wt[x] for x in mets)
                with np.errstate(invalid="ignore", divide="ignore"):
                    raw = np.where(sw >= 0.5, sum(Wt[x] * np.nan_to_num(Z[x]) for x in mets) / sw, np.nan)
                mu, sd = self.cell_params(pos, "block", b, comp, season)
                zb = (raw - np.nan_to_num(mu, nan=0.0)) / np.where(np.isnan(sd), 1.0, sd)
                rr = self.rel.loc[(pos, b)]
                R = m / (m + rr.k)
                pm = pd.Series(expo[r]).map(self.prior.loc[(pos, b)]).to_numpy(float)
                shr = pm + R * (zb - pm)
                psd = np.sqrt(rr.sigma2_true * (1 - R))
                if self.ctx[pos] is None:
                    dlt = np.zeros(len(r))
                    dse = np.zeros(len(r))
                else:
                    e = self.ctx[pos].loc[(pos, b)].reindex(pd.MultiIndex.from_arrays([comp, period[r]]))
                    dlt = np.nan_to_num(e.iloc[:, 0].to_numpy(float))
                    dse = np.nan_to_num(e.iloc[:, 1].to_numpy(float))
                wb = self.w.loc[(pos, b)]
                ok = ~np.isnan(shr)
                num_l += np.where(ok, wb * (shr + dlt), 0)
                w_l += np.where(ok, wb, 0)
                var_l += np.where(ok, wb ** 2 * (psd ** 2 + dse ** 2), 0)
                for nm, val in ((f"B_within:{b}", zb), (f"adjusted:{b}", shr + dlt)):
                    blk.setdefault(nm, np.full(n, np.nan))[r] = val
            with np.errstate(invalid="ignore", divide="ignore"):
                lat = np.where(w_l > 0, num_l / w_l, np.nan)
                se = np.where(w_l > 0, np.sqrt(var_l) / w_l, np.nan)
            a = self.mapping[self.mapping.position_group == pos].sort_values("score").latent.to_numpy()
            out["latent"][r], out["latent_se"][r] = lat, se
            out["score"][r] = map_scores(lat, a)
            out["score_lo90"][r] = map_scores(lat - 1.645 * se, a)
            out["score_hi90"][r] = map_scores(lat + 1.645 * se, a)
        res = pd.concat([pop[["pid", "season", "partition", "position_group", "competition", "tier",
                              "Minutes played"]], pd.DataFrame(out)], axis=1)
        return res, pd.DataFrame(blk)


def sha(paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(str(p.name).encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fz = Frozen()
    rep = [f"# Step 2.7 — freeze and score ({date.today().isoformat()})", "",
           f"Configuration: context **{position_contexts(fz.sel)}**, weights **{fz.sel['scheme']}**.", ""]

    # ---- 1-2. validate on development + calibration ----------------------------------------------------
    devcal = D.load(("development", "calibration"))
    res, blk = fz.score(devcal)
    ref = pd.read_parquet(ROOT / "2.6/DEV_CAL_SCORES.parquet")
    bs = pd.read_parquet(ROOT / "2.2/BLOCK_SCORES.parquet")
    chk = res.merge(ref, on=["pid", "season"], suffixes=("", "_ref"))
    b_cols = [c for c in blk.columns if c.startswith("B_within:")]
    bchk = pd.concat([res[["pid", "season"]], blk[b_cols]], axis=1).merge(bs[["pid", "season"] + b_cols],
                                                                          on=["pid", "season"], suffixes=("", "_ref"))
    d_block = max(float(np.nanmax(np.abs(bchk[c] - bchk[c + "_ref"]))) for c in b_cols)
    d_lat = float(np.nanmax(np.abs(chk.latent - chk.latent_ref)))
    d_score = float(np.nanmax(np.abs(chk.score - chk.score_ref)))
    rep += ["## Validation — frozen re-implementation vs steps 2.2 / 2.6 (development + calibration)", "",
            f"- rows compared: {len(chk):,}",
            f"- max |Δ| block score: {d_block:.2e}", f"- max |Δ| latent: {d_lat:.2e}",
            f"- max |Δ| 0-100 score: {d_score:.2e}", ""]
    print("\n".join(rep[-6:]), flush=True)
    assert len(chk) == len(devcal) and d_block < 1e-3 and d_lat < 1e-3 and d_score < 1e-2, "validation failed"

    # ---- 3. freeze ---------------------------------------------------------------------------------
    params = [ROOT / f for f in PARAM_FILES]
    freeze = dict(frozen_on=date.today().isoformat(), configuration=fz.sel,
                  params_sha256=sha(params), code_sha256=sha(CODE_FILES),
                  files={f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in PARAM_FILES},
                  code_files=[str(p.name) for p in CODE_FILES])
    freeze["classical_sha256"] = hashlib.sha256((freeze["params_sha256"] + freeze["code_sha256"]).encode()).hexdigest()
    D.FREEZE_FILE.write_text(json.dumps(freeze, indent=2), encoding="utf-8")
    rep += ["## Freeze", "", f"- classical_sha256: `{freeze['classical_sha256']}`",
            f"- parameters: `{freeze['params_sha256']}`", f"- code: `{freeze['code_sha256']}`", ""]

    # ---- 4. score everything --------------------------------------------------------------------------
    allrows = D.load(("development", "calibration", "evaluation"))
    res, blk = fz.score(allrows)
    adj = blk[[c for c in blk.columns if c.startswith("adjusted:")]].astype("float32")
    final = pd.concat([res, adj], axis=1)
    final["frozen_sha256"] = freeze["classical_sha256"]
    final.to_parquet(OUT / "PLI_CLASSICAL.parquet", index=False)
    freeze["output_sha256"] = hashlib.sha256((OUT / "PLI_CLASSICAL.parquet").read_bytes()).hexdigest()
    D.FREEZE_FILE.write_text(json.dumps(freeze, indent=2), encoding="utf-8")

    pc = final.partition.value_counts().to_dict()
    rep += ["## Scored", "",
            f"- rows: {len(final):,} (expected 427,558); players {final.pid.nunique():,}",
            f"- by partition: {pc}", f"- missing scores: {int(final.score.isna().sum())}",
            f"- PLI_CLASSICAL.parquet sha256: `{freeze['output_sha256']}`", "",
            "Descriptive summaries below use development + calibration rows only; evaluation rows are scored but "
            "not inspected here (they belong to Phase 4).", ""]
    dc = final[final.partition != "evaluation"]
    rep += ["### Median score by position and tier (development + calibration)", "",
            md(dc.pivot_table(index="position_group", columns="tier", values="score", aggfunc="median").round(1)), "",
            "### Score quantiles by position (development + calibration)", "",
            md(dc.groupby("position_group").score.quantile([.01, .1, .25, .5, .75, .9, .99]).unstack().round(1))]
    (OUT / "STEP_2_7_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep[-20:]))


if __name__ == "__main__":
    main()
