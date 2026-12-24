"""Writes the files and the report of the revised evaluation sample (called by build_evaluation_sample_v3.py)."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import build_evaluation_sample_v2 as v2

INFO = ["pid", "Player", "Full name", "season", "club", "competition", "country", "tier", "position", "age", "age_band", "minutes",
        "exposure_band", "market_value_eur", "market_value_range", "partition", "from_calibration", "player_in_first_study",
        "was_in_version_2_main", "how_selected", "in_main_sample", "in_longitudinal", "is_history_season", "in_ballon_dor",
        "longitudinal_main_season", "ballon_dor_year", "ballon_dor_rank", "ballon_dor_winner", "weight_all", "weight_valued"]


def excel(a):
    path, g, metrics = a
    with pd.ExcelWriter(path) as x:
        g[INFO].to_excel(x, sheet_name="players", index=False, freeze_panes=(1, 2))
        g[["pid", "Player", "position"] + metrics].to_excel(x, sheet_name="metrics", index=False, freeze_panes=(1, 3))


def write(A, aw, second, s, st, checks, dist, tabs, core, OUT, SETS):
    (OUT / "BY_SEASON").mkdir(parents=True, exist_ok=True)
    save = lambda d, f: d.to_csv(OUT / f, index=False, encoding="utf-8-sig", lineterminator="\n")
    save(A[INFO], "ALL_PLAYER_SEASONS.csv")
    save(A.loc[A.in_main_sample, INFO], "MAIN_SAMPLE.csv")
    save(A.loc[A.in_longitudinal, INFO].sort_values(["pid", "season"]), "LONGITUDINAL_SAMPLE.csv")
    save(aw.drop(columns="usable").sort_values(["award_year", "final_rank"]), "BALLON_DOR_SAMPLE.csv")
    save(A[["pid", "season"]], "SCORING_KEYS_NO_NAMES.csv")
    metrics = list(dict.fromkeys(x for q in v2.POS for x, _ in SETS[q]))
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(excel, [(OUT / "BY_SEASON" / f"PLAYERS_{y}.xlsx", A[A.season == y], metrics) for y in v2.SEASONS]))
    M = A[A.in_main_sample]
    md = lambda t, name: v2.md(t.rename(index=str).rename_axis(name), True)
    five, V = M.market_value_eur > 5e6, dist["market_value_range"]
    hi = V.index[6:11]
    low = V.loc[["500K-1M", "1-2.5M"], "version 3 main"].sum()
    ci = pd.DataFrame({"players": V.loc[V.index[:11], "version 3 main"]})
    ci["95% margin of a correlation of 0.5"] = [f"±{1.96 * .75 * 1.06 / np.sqrt(max(n - 3, 1)):.2f}" for n in ci.players]
    worst = core.reindex(core.abs().max(axis=1).sort_values(ascending=False).index)[:8].round(3).reset_index()
    worst.columns = ["position", "measure", "unweighted", "weight_all", "weight_valued"]
    n = len(A)
    R = ["# Revised evaluation sample, version 3 (proposal)", "",
         "Built 2026-12-24. **Waiting for approval. No model was run, no API call was made, and version 2 was not changed.** "
         "Market value steers this selection but is never given to either model.", "", "## 1. Size", "",
         v2.md(pd.DataFrame([("Main sample", st["main"], st["main"]), ("Four-season players (inside the main sample)", st["long_players"], st["long_players"]),
                             ("Their extra history seasons", st["history"], st["long_players"]), ("Ballon d'Or", st["ballon"], int(A[A.in_ballon_dor].pid.nunique())),
                             ("**Total to score, duplicates merged**", n, st["players"])], columns=["dataset", "player-seasons", "players"])), "",
         f"{st['merged']} player-seasons belong to more than one dataset and are scored once.", "",
         f"Compared with version 2: {st['kept_v2_players']:,} of 4,597 players stay ({st['season_moved']} of them with a different main season) and "
         f"{st['new_players']:,} are new. {st['swapped']} players without a value were replaced by comparable players with one "
         f"({st['same_age']:.0%} same age group, {st['within1']:.0%} within one season, {st['same_minutes']:.0%} same playing-time band; always same position and tier). "
         f"{st['dropped_500K_2.5M']} players worth EUR 500K-2.5M in tiers 1-4 were removed to make room.", "",
         "## 2. Checks", ""] + [f"- {'PASS' if v else '**FAIL**'}: {k}" for k, v in checks.items()] + ["",
         "## 3. Market value", "", f"Known value: {(M.market_value_range != 'missing').mean():.1%} of the main sample. Above EUR 5M: {five.sum()} players. "
         f"EUR 500K-2.5M: {low} players ({low / len(M):.1%}).", "", md(V, "range"), "",
         "How precise can results be within one range?", "", md(ci, "range"), "",
         "By position:", "", md(tabs["range x position"], "range"), "", "By tier:", "", md(tabs["range x tier"], "range"), "",
         "Known value by tier:", "", md(tabs["coverage by tier"], ""), "", "Where the players come from:", "", md(tabs["source by range"], "range"), "",
         "## 4. Other distributions", ""]
    for k in ("position", "tier", "season", "age_group", "exposure_band"):
        R += [f"### {k.replace('_', ' ').capitalize()}", "", md(dist[k], k.replace("_", " ")), ""]
    for k in ("position x tier", "position x age", "four-season players: position x tier", "four-season players: range (main season)"):
        R += [f"### {k.capitalize()}", "", md(tabs[k], ""), ""]
    R += ["## 5. Weights and interpretation", "",
          "The sample deliberately contains too many expensive players and too few without a value. Each main-sample row therefore has two weights, "
          "adjusted repeatedly until the sample matches the population on value range, value by position and tier, season, position by tier, age, "
          "playing time, number of seasons per player, and four-season eligibility. Extreme weights are limited to 15 times the median.", "",
          f"- `weight_all`: represents every eligible player-season, including those without a value. Effective size {st['neff_all']:,.0f}.",
          f"- `weight_valued`: represents only player-seasons with a known value. Effective size {st['neff_valued']:,.0f}.",
          "- History seasons and Ballon d'Or rows have no weight. Ballon d'Or stays a separate analysis.", "",
          "| question | use |", "|---|---|", "| Overall agreement between the two indices, average scores | `weight_all` |",
          "| Any relation with market value, over all ranges | `weight_valued` |", "| Results inside one value range | report by range; weights change little |",
          "| Unweighted overall results | describe this sample only; never the population. Report next to the weighted result, labelled |", "",
          "Confidence intervals should come from resampling players with their weights. See `BIAS_CHECK.md` for a test of the weights.", "",
          "Largest remaining differences from the population, in standard deviations (`weight_valued` is compared with valued players):", "", v2.md(worst), "",
          "## 6. Compromises", "",
          f"1. **{st['calibration_main']} calibration players** are in the main sample (320 in version 2). They set the anchors of the classical 0-100 scale. This cannot change rankings inside a position. "
          "Repeat the main results without them.",
          f"2. **{st['first_main']} players were already in the first study:** all with a season above EUR 50M, plus goalkeepers above EUR 5M. Unused players ran out there. All are flagged; repeat the results without them.",
          f"3. **Above EUR 100M there are only {int(V.loc['>100M', 'version 3 main'])} players.** That is every suitable player outside the development group. It is enough to describe, not for statistics; merge with EUR 50-100M. "
          f"EUR 25-50M has {int(V.loc['25-50M', 'version 3 main'])}, below the target of 200, for the same reason.",
          "4. **Tier 1 grew**, because expensive players are there. Value and tier are therefore mixed: above EUR 25M almost everyone is in tier 1.",
          "5. **Missing values are thin:** " f"{int(V.loc['missing', 'version 3 main'])} players now stand for 22.6% of the population, so `weight_all` results are less precise than in version 2.",
          "6. **Players with a value are not a random part of each tier.** Weights correct the characteristics listed above, not unknown ones.",
          "7. **Market value is no longer independent of who was sampled.** Unweighted correlations with market value will be too high and must not be headline results.",
          "8. **Values up to EUR 500K rose from 48.7% to 57.5% of the main sample.** Players without a value are mostly in low tiers, so their comparable replacements are cheap. The reduction is in EUR 500K-2.5M (20.8% to 14.9%).",
          f"9. **Four-season players** rose from 1,134 to {st['long_players']:,} and keep the same share.", "",
          "## 7. Cost and time (estimates)", "",
          v2.md(pd.DataFrame([("Five calls per player-season", f"{st['calls']:,}", f"${st['cost'][0]:.2f}", f"${st['cost'][1]:.2f}"),
                              ("Optional recognition question", f"{n:,}", f"${st['probe']:.2f}", f"${st['probe']:.2f}"),
                              ("**Total**", f"{st['calls'] + n:,}", f"${st['cost'][0] + st['probe']:.2f}", f"${st['cost'][1] + st['probe']:.2f}")],
                             columns=["item", "calls", "with caching", "without caching"])), "",
          "Based on measured cost per call. Time: likely 15-50 minutes, about 2 hours if batches run one after another, 24 hours at most per batch.", "",
          "## 8. Files", "", "Same layout as version 2: `BY_SEASON/PLAYERS_<year>.xlsx`, `MAIN_SAMPLE.csv`, `LONGITUDINAL_SAMPLE.csv`, `BALLON_DOR_SAMPLE.csv`, "
          "`ALL_PLAYER_SEASONS.csv`, `SCORING_KEYS_NO_NAMES.csv`. Only the last one may be used to select rows for the LLM. Reproduce with `python pli/build_evaluation_sample_v3.py`."]
    (OUT / "SAMPLING_REPORT_V3.md").write_text("\n".join(R), encoding="utf-8")
    sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    (OUT / "MANIFEST.json").write_text(json.dumps(dict(status="proposal, not approved", salt="PLI-EVAL3-2026-12-24", stats=st, checks={k: bool(v) for k, v in checks.items()},
                                                       files={f.name: sha(f) for f in sorted(OUT.glob("*.csv"))}), indent=1), encoding="utf-8")
    print(json.dumps(st), [k for k, v in checks.items() if not v] or "ALL CHECKS PASS")
