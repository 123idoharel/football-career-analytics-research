"""Step 4.6 — exceptional-player recognition, supplementary sanity check (§9.6; decision E10).

Supplementary only: a check at the extreme upper end of tiers 1–2, saying nothing about the rest of the scale;
never validation, never used for construction, calibration or configuration selection (both indices are frozen).
Outputs: PL_EVALUATION_STEP/4.6/  AWARD_ROWS.csv, AWARD_SUMMARY.csv, STEP_4_6_REPORT.md
"""
import numpy as np
import pandas as pd

from common import C, PROJ, header, load_classical, load_eval, md, outdir, verify_freezes

AW = PROJ / "awards"


def season_of(r, kind):
    if kind == "golden_shoe":
        return int(str(r.Season)[:4])
    if kind == "fifpro" and pd.notna(getattr(r, "Maps_To_Season", np.nan)) and str(r.Maps_To_Season).strip():
        return int(str(r.Maps_To_Season)[:4])
    return int(r.Award_Year) - 1


def load_awards():
    rows = []
    bd = pd.read_csv(AW / "06_ballon_dor.csv", encoding="utf-8-sig")
    for r in bd.itertuples():
        kind = "yashin" if "yashin" in str(r.Award).lower() else "ballon_dor"
        rows.append(dict(award=kind, edition=int(r.Award_Year), rank=r.Rank, player=r.Player,
                         wyscout_id=r.Wyscout_id, season=season_of(r, kind)))
    ff = pd.read_csv(AW / "10_fifpro_world_11.csv", encoding="utf-8-sig")
    for r in ff.itertuples():
        rows.append(dict(award="fifpro_world_11", edition=int(r.Award_Year), rank=np.nan, player=r.Player,
                         wyscout_id=r.Wyscout_id, season=season_of(r, "fifpro")))
    gs = pd.read_csv(AW / "05_european_golden_shoe.csv", encoding="utf-8-sig")
    for r in gs.itertuples():
        rows.append(dict(award="golden_shoe", edition=int(str(r.Season)[:4]), rank=r.Rank, player=r.Player,
                         wyscout_id=r.Wyscout_id, season=season_of(r, "golden_shoe")))
    A = pd.DataFrame(rows)
    A["rank"] = pd.to_numeric(A["rank"], errors="coerce")
    pop = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "Wyscout id"]).drop_duplicates()
    wy2pid = pop.drop_duplicates("Wyscout id").set_index("Wyscout id").pid
    A["pid"] = pd.to_numeric(A.wyscout_id, errors="coerce").map(wy2pid)
    return A


def main():
    fz = verify_freezes()
    out = outdir("4.6")
    A = load_awards()

    # classical, full population: percentile within position × season, and among tier-1 regulars (>= 1,800 min)
    pop = load_classical(("pid", "season", "position_group", "tier", "Minutes played", "score")).dropna(
        subset=["score"])
    pop["pct_pos_season"] = pop.groupby(["position_group", "season"]).score.rank(pct=True) * 100
    t1 = pop[(pop.tier == 1) & (pop["Minutes played"] >= 1800)]
    ref = {k: np.sort(g.score.to_numpy()) for k, g in t1.groupby(["position_group", "season"])}
    pop["pct_t1_regulars"] = [np.searchsorted(ref.get((p, s), np.array([np.inf])), v, side="right")
                              / max(len(ref.get((p, s), [])), 1) * 100
                              for p, s, v in zip(pop.position_group, pop.season, pop.score)]
    A = A.merge(pop[["pid", "season", "position_group", "tier", "score", "pct_pos_season", "pct_t1_regulars"]]
                .rename(columns={"score": "classical_score"}), on=["pid", "season"], how="left")

    # both approaches on the evaluation sample: percentile within position across the evaluation core
    d = load_eval(metrics=False)
    core = d[d.component == "core"]
    ev = []
    for r in d.itertuples():
        g = core[core.position_group == r.position_group]
        ev.append(dict(pid=r.pid, season=r.season, in_eval=True, eval_llm=r.score_llm,
                       eval_pct_llm=(g.score_llm <= r.score_llm).mean() * 100,
                       eval_classical=r.score_classical,
                       eval_pct_classical=(g.score_classical <= r.score_classical).mean() * 100
                       if pd.notna(r.score_classical) else np.nan,
                       llm_recognised=r.llm_recognition_correct))
    A = A.merge(pd.DataFrame(ev), on=["pid", "season"], how="left")
    A["in_eval"] = A.in_eval.fillna(False).astype(bool)
    A.to_csv(out / "AWARD_ROWS.csv", index=False)

    S = []
    for aw, g in A.groupby("award"):
        s = g[g.classical_score.notna()]
        e = g[g.in_eval]
        S.append(dict(award=aw, rows=len(g), matched_pid=int(g.pid.notna().sum()), scored_classical=len(s),
                      cl_median_pct_pos_season=s.pct_pos_season.median(),
                      cl_share_top10=(s.pct_pos_season >= 90).mean(), cl_share_top1=(s.pct_pos_season >= 99).mean(),
                      cl_median_pct_t1_regulars=s.pct_t1_regulars.median(),
                      cl_share_top25_t1_regulars=(s.pct_t1_regulars >= 75).mean(),
                      in_eval_sample=len(e), eval_median_pct_classical=e.eval_pct_classical.median(),
                      eval_median_pct_llm=e.eval_pct_llm.median(),
                      eval_share_top10_classical=(e.eval_pct_classical >= 90).mean() if len(e) else np.nan,
                      eval_share_top10_llm=(e.eval_pct_llm >= 90).mean() if len(e) else np.nan,
                      eval_llm_recognised=int(e.llm_recognised.fillna(False).sum()) if len(e) else 0))
    S = pd.DataFrame(S)
    S.to_csv(out / "AWARD_SUMMARY.csv", index=False)

    E = A[A.in_eval].sort_values(["award", "edition", "rank"])[
        ["award", "edition", "rank", "player", "season", "position_group", "tier", "eval_classical",
         "eval_pct_classical", "eval_llm", "eval_pct_llm", "llm_recognised", "pct_pos_season"]]
    rep = header("Step 4.6 — exceptional-player recognition (§9.6, supplementary)", fz)
    rep += ["**Supplementary only.** Three global lists (Ballon d'Or incl. Yashin, FIFPRO World 11, European "
            "Golden Shoe); award season = award year − 1 (Golden Shoe: season start; FIFPRO: mapped season where "
            "given). A sanity check at the extreme upper end of tiers 1–2 that says nothing about the rest of the "
            "scale; not validation.", "",
            "## Summary", "", md(S.round(3)), "",
            "- `cl_*`: classical index on the full population — percentile within position × season, and among "
            "tier-1 regulars (≥ 1,800 min) of the same position and season.",
            "- `eval_*`: both indices for award rows that fall in the evaluation sample — percentile within "
            "position across the evaluation core.", "",
            "## Award rows in the evaluation sample", "",
            md(E.round(1)) if len(E) else "_none_", "",
            "Full rows: `AWARD_ROWS.csv`."]
    (out / "STEP_4_6_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
