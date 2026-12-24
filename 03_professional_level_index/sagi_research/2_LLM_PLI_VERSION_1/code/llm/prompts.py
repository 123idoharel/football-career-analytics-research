"""Step 3.2 — prompt construction for the LLM index (methodology §6, decisions L11–L13).

Configurations: baseline, E1 (24 reference profiles), E2 (within-league percentiles), E1E2 (both).
`build_params(obs, config)` returns Messages-API params; `gate(...)` is the §5.3 build gate.
"""
import json
import re
import unicodedata

import numpy as np
import pandas as pd

from common import C, PLI, POSITIONS, metric_names, load_population

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 3000
EFFORT = "medium"
PROMPT_VERSION = "v2-2026-12-20"

GROUP_TEXT = {
    "GK": "Goalkeeper",
    "DEF": "Defender (centre-backs, full-backs and wing-backs)",
    "MID": "Midfielder (defensive, central, wide and attacking midfielders)",
    "FWD": "Forward (centre-forwards, second strikers and wide forwards / wingers)",
}

SCHEMA = {
    "type": "object",
    "properties": {
        "overall_score": {"type": "integer", "description": "professional level, 0-100"},
        "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
        "reasoning": {"type": "string", "description": "2-4 sentences"},
        "limiting_factor": {"type": "string",
                            "description": "the single piece of evidence that most constrained the score"},
    },
    "required": ["overall_score", "confidence", "reasoning", "limiting_factor"],
    "additionalProperties": False,
}

PROBE_SCHEMA = {
    "type": "object",
    "properties": {
        "believes_recognises": {"type": "boolean"},
        "guessed_name": {"type": "string", "description": "the player's name, or empty if not recognised"},
        "certainty": {"type": "string", "enum": ["low", "medium", "high"]},
    },
    "required": ["believes_recognises", "guessed_name", "certainty"],
    "additionalProperties": False,
}


def tier_text():
    lg = pd.read_csv(C.REF / "leagues.csv", usecols=["competition", "country", "tier", "screened_player_seasons"])
    lines = []
    for t, g in lg.groupby("tier"):
        ex = ", ".join(f"{r.competition} ({r.country})" for r in g.nlargest(6, "screened_player_seasons").itertuples())
        lines.append(f"- Tier {t} ({len(g)} competitions), e.g. {ex}")
    return "\n".join(lines)


SCALE = """| Range | Professional meaning |
|---|---|
| 90-100 | Among the very best in the world in this position. |
| 75-90 | Elite professional: a leading performer in a strong competition, or an outstanding one in a mid-level competition. |
| 60-75 | Established high-level professional: a dependable regular in a competitive environment, or a standout in a weaker one. |
| 45-60 | Typical senior professional: holding down a regular place somewhere in the eligible population. |
| 30-45 | Marginal or rotational professional, or a player performing below the standard of his own environment. |
| 0-30 | Below the standard required to compete in the eligible population. |"""


def system_text(pos, config):
    parts = [
        "You are an experienced professional football scout. You assess the professional level of one player-season "
        "from an anonymised statistical profile.",
        "",
        "## What is being measured",
        "The professional level of a player-season is the professional standard of football that player demonstrated "
        "in that season, on a 0-100 scale whose meaning does NOT depend on the competition he played in. Two players "
        "in the same positional group with the same score played to the same professional standard, whether in the "
        "Premier League or the Icelandic Besta-deild karla. It is not a league ranking, not a within-league "
        "percentile, not a prediction and not a market valuation.",
        "",
        f"## Positional group: {GROUP_TEXT[pos]}",
        "The scale is defined within this positional group.",
        "",
        "## The scale",
        SCALE,
        "",
        "## How to read the scale",
        "Read each band exactly as worded and use the whole range. The bands combine two things: the standard of the "
        "environment and how the player performed and featured in it.",
        "- Performing at about the typical level of one's own competition is NOT a reason to go below 45. The 30-45 "
        "band is for marginal or rotational players, or for players clearly below the standard of their own "
        "competition.",
        "- A dependable regular who performs at about the typical level of a strong competition fits the 60-75 "
        "description; one who performs at about the typical level of a mid-level competition fits the 45-60 "
        "description; a standout in a weaker competition can also reach 60-75.",
        "- Leading performers in strong competitions, and outstanding ones in mid-level competitions, belong in 75-90; "
        "90+ is reserved for the very best in the world.",
        "- Limited minutes, a small sample or weak metrics move a player down within or below these descriptions; "
        "strong metrics move him up.",
        "",
        "## Competitive environment",
        "Each of the 131 senior competitions in the study has a competitive tier from 1 (strongest) to 8 (weakest). "
        "The tier is a fixed, hand-assigned grouping of league strength:",
        tier_text(),
        "Statistics are produced against the opposition of the player's own competition: the same numbers mean more "
        "in a stronger environment. A strong performer in a weak competition and a modest one in a strong competition "
        "are not ranked by their environment alone.",
        "",
        "## Input",
        "The profile gives age, competition, season, tier, playing time, the positions played (share of the player's "
        "positional appearances) and the position-specific metrics (per 90 minutes and percentages) from event data.",
    ]
    if config in ("E2", "E1E2"):
        parts += ["Next to each raw value is its percentile (0-100) among regular players (>= 900 minutes) of the same "
                  "positional group in the same competition and season; the pooling level says whether the reference "
                  "group had to be widened to adjacent seasons or the competition's history. A percentile is relative "
                  "to that competition only; the raw value carries the absolute magnitude."]
    parts += [
        "",
        "## Task",
        "Assign one overall professional level score (integer 0-100) on the scale above, weighing the evidence as "
        "you judge best. Report your confidence, a 2-4 sentence justification and the single piece of evidence "
        "that most constrained the score. Judge only from the profile: do not try to identify the player, and do "
        "not use or mention market value, transfer fees, wages, contracts or any economic information.",
    ]
    return "\n".join(parts)


def fmt(v):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "n/a"
    v = float(v)
    return f"{v:.0f}" if abs(v) >= 100 else f"{v:.2f}".rstrip("0").rstrip(".") if v != 0 else "0"


def positions_text(r):
    parts = []
    for a, b in (("Primary position", "Primary position, %"), ("Secondary position", "Secondary position, %"),
                 ("Third position", "Third position, %")):
        if pd.notna(r.get(a)) and str(r.get(a)).strip():
            parts.append(f"{r[a]} {int(r[b])}%" if pd.notna(r.get(b)) else str(r[a]))
    return ", ".join(parts) or "n/a"


def references_text(pos, refs, n=24):
    """Compact table (§7.2.4): one row per reference profile, fixed order (tier, slot W/T/S)."""
    rs = [p for p in refs["profiles"] if p["position_group"] == pos]
    if n == 8:
        rs = [p for p in rs if p["provenance"]["slot"] == "T"]
    mets = metric_names(pos)
    head = ["ref", "score", "tier", "competition", "season", "age", "minutes", "matches", "positions"] + mets
    rows = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for i, p in enumerate(rs, 1):
        c = p["context"]
        rows.append("| " + " | ".join([f"R{i}", f"{p['rating']['final']:.0f}", str(p["tier"]), c["competition"],
                                         str(c["season"]), fmt(c["age"]), str(c["minutes"]), str(c["matches"]),
                                         c["positions"]] + [fmt(p["metrics"][m]) for m in mets]) + " |")
    return ("## Reference profiles\n"
            f"{len(rs)} real, anonymised {GROUP_TEXT[pos].split(' (')[0].lower()} player-seasons with professional level "
            "scores assigned on this scale. They illustrate how performance and competitive environment combine: "
            "they are examples of the intended scale, not exact targets. Use them as anchors for your own judgement.\n\n"
            + "\n".join(rows))


def profile_text(r, config, pct=None):
    pos = r["position_group"]
    m_per = r["Minutes played"] / r["Matches played"] if r["Matches played"] else np.nan
    lines = ["## Player-season to assess",
             f"- Positional group: {GROUP_TEXT[pos].split(' (')[0]}",
             f"- Age: {fmt(r['Age'])}",
             f"- Competition: {r['competition']}, season {int(r['season'])}",
             f"- Competitive tier: {int(r['tier'])} of 8",
             f"- Minutes: {int(r['Minutes played'])}; matches: {fmt(r['Matches played'])}; minutes per match: {fmt(m_per)}",
             f"- Positions played: {positions_text(r)}"]
    if config in ("E2", "E1E2"):
        lines.append(f"- Percentile reference: {pct['pooling_level']} ({int(pct['ref_n'])} regular players)")
        lines += ["", "| metric | value | percentile in competition-season |", "|---|---|---|"]
        for m in metric_names(pos):
            p = pct.get(f"{m} [pctl]")
            lines.append(f"| {m} | {fmt(r[m])} | {fmt(p)} |")
    else:
        lines += ["", "| metric | value |", "|---|---|"]
        for m in metric_names(pos):
            lines.append(f"| {m} | {fmt(r[m])} |")
    return "\n".join(lines)


def build_params(r, config, refs=None, pct=None, n_refs=24, model=MODEL):
    pos = r["position_group"]
    system = [{"type": "text", "text": system_text(pos, config)}]
    if config in ("E1", "E1E2"):
        system.append({"type": "text", "text": references_text(pos, refs, n_refs)})
    system[-1]["cache_control"] = {"type": "ephemeral"}
    return dict(model=model, max_tokens=MAX_TOKENS, system=system,
                output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}},
                messages=[{"role": "user", "content": profile_text(r, config, pct)}])


def probe_params(r, model=MODEL):
    return dict(model=model, max_tokens=MAX_TOKENS,
                system=[{"type": "text", "cache_control": {"type": "ephemeral"},
                         "text": "You will see an anonymised statistical profile of one football player-season. "
                                 "Say whether you believe you recognise which real player this is and, if so, give "
                                 "your best guess of his name."}],
                output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": PROBE_SCHEMA}},
                messages=[{"role": "user", "content": profile_text(r, "baseline")}])


# ---- build gate (§5.3, L13) ------------------------------------------------------------------------------
FORBIDDEN_TOKENS = ["mv_", "tm_prior", "market value", "transfer fee", "B61_", "sq_wmean", "LEVEL", "PLI_CLASSICAL",
                    "latent", "adjusted:"]


def norm(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()


def gate(params, ident):
    # data payload only: the player profile and the reference block (the fixed instruction text, which tells the
    # model NOT to use market value, is excluded from the scan and is version-controlled in this file)
    text = json.dumps(params["system"][1:], ensure_ascii=False) + json.dumps(params["messages"], ensure_ascii=False)
    for t in FORBIDDEN_TOKENS:
        assert t not in text, f"build gate: forbidden token {t!r}"
    user = params["messages"][0]["content"]
    for k in ("Player", "Full name"):
        v = ident.get(k)
        if isinstance(v, str) and len(v) > 3:
            assert norm(v) not in norm(user), f"build gate: player name in payload"
    club = ident.get("club_top")
    if isinstance(club, str) and len(club) > 3 and norm(club) not in norm(ident.get("competition", "")):
        # the first cell of each table row is a fixed metric label written by this code (identical for every player);
        # it is skipped so that a club called e.g. "Forward" does not match "forward passes per 90" (L20)
        body = "\n".join(re.sub(r"^\s*\|[^|]*\|", "|", ln) for ln in norm(user).splitlines())
        assert re.search(r"\b" + re.escape(norm(club)) + r"\b", body) is None, "build gate: club in payload"


ECON = re.compile(r"market value|transfer (?:fee|value|market|price|sum)|\bfees?\b|\bwages?\b|salar|\bcontract|"
                  r"\bprice|\bworth (?:€|£|\$|\d)|€|£|\$\s?\d|\bmillion|valuation|\bbuy-out|release clause", re.I)


def econ_leak(*texts):
    return any(ECON.search(t or "") for t in texts)
