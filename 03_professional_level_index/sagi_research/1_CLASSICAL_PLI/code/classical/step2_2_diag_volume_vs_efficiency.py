"""Step 2.2 diagnostic — is the outfield CFA misfit driven by mixing volume and efficiency in a block?

Re-fits the block CFA (D9 method, same data) twice per position: rate/volume indicators only, and
percentage/efficiency indicators only. Diagnostic only: the blocks are not re-drawn from it.
Writes PL_CLASSICAL_DEVELOPMENT_STEP/2.2/CFA_DIAG_VOLUME_EFFICIENCY.csv
"""
import numpy as np
import pandas as pd

from step2_2_blocks import (IN, OUT, REF_MIN, cell_standardise, nearest_pd_corr, cfa)


def main():
    T = pd.read_parquet(IN / "INDICATORS_T.parquet")
    blocks = pd.read_csv(OUT / "BLOCKS.csv")
    spec = pd.read_csv(IN / "INDICATORS_SPEC.csv")
    caps = pd.read_csv(OUT / "CAPS.csv")
    rows = []
    for pos in ["GK", "DEF", "MID", "FWD"]:
        sub = T[(T.position_group == pos) & (T.partition == "development")]
        ref = (sub["Minutes played"] >= REF_MIN).to_numpy()
        bl = blocks[(blocks.position_group == pos) & (blocks.block != "(descriptor)")].reset_index(drop=True)
        fam = spec[spec.position_group == pos].set_index("metric")["transform"]
        cp = caps[caps.position_group == pos].set_index("metric")
        V = np.column_stack([np.clip(sub[f"T:{m}"].to_numpy(float) * d, cp.loc[m, "cap_low"], cp.loc[m, "cap_high"])
                             for m, d in zip(bl.metric, bl.direction)])
        Z, _ = cell_standardise(V, sub.competition.to_numpy(), sub.season.to_numpy(), ref, bl.metric.tolist(), pos, "x")
        is_pct = (fam.reindex(bl.metric) == "empirical_logit").to_numpy()
        for label, keep in (("all", np.ones(len(bl), bool)), ("volume_only", ~is_pct), ("efficiency_only", is_pct)):
            b = bl[keep]
            names = list(dict.fromkeys(b.block))
            assign = np.array([names.index(x) for x in b.block])
            R = pd.DataFrame(Z[ref][:, keep]).corr(min_periods=50).to_numpy()
            R = np.where(np.isnan(R), 0, R)
            np.fill_diagonal(R, 1)
            R, _ = nearest_pd_corr(R)
            r = cfa(R, assign, int(ref.sum()))
            rows.append(dict(position_group=pos, indicators=label, n_indicators=int(keep.sum()),
                             n_blocks=len(names), CFI=round(r["CFI"], 3), RMSEA=round(r["RMSEA"], 3),
                             SRMR=round(r["SRMR"], 3),
                             share_loadings_lt_030=round(float((np.abs(r["loadings"]) < 0.3).mean()), 3)))
            print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(OUT / "CFA_DIAG_VOLUME_EFFICIENCY.csv", index=False)


if __name__ == "__main__":
    main()
