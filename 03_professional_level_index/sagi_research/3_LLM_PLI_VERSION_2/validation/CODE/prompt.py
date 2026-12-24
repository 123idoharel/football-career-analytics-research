"""DRAFT (not approved, not used for scoring). Revised prompt: percentiles, role priorities, evidence before score."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "llm"))
import prompts as OLD                                                                       # noqa: E402
import anchors                                                                             # noqa: E402
from reference import Reference, attempts, shown, LOW_ATT, MIN_N, NO_ATT          # noqa: E402,F401
from roles import GROUP_ROLES, LABEL, LOWER_BETTER, ROLE_NAME, ROLE_TEXT, priorities, role_shares   # noqa: E402

VERSION = "v3-draft3-2026-12-24"
RANGES = ["0-29", "30-44", "45-59", "60-74", "75-89", "90-100"]


def _s(d):
    return {"type": "string", "description": d}


SCHEMA = {
    "type": "object",
    "properties": {
        "role_assessment": _s("the player's main role and any other relevant role, 1 sentence"),
        "competitive_environment": _s("strength of the competition and what is usual there, 1 sentence"),
        "key_indicators": {"type": "array", "description": "the 4-6 most relevant metrics for this role", "items": {
            "type": "object",
            "properties": {"metric": _s("metric name exactly as in the profile"),
                           "percentile": {"type": ["integer", "null"], "description": "percentile from the profile, null if not given"},
                           "assessment": {"type": "string", "enum": ["very weak", "weak", "usual", "strong", "very strong"]}},
            "required": ["metric", "percentile", "assessment"], "additionalProperties": False}},
        "strengths": _s("evidence for a higher level, 1-2 sentences"),
        "weaknesses": _s("evidence for a lower level that matters for this role, 1-2 sentences"),
        "data_reliability": _s("playing time, few attempts, missing values, 1 sentence"),
        "reference_comparison": _s("two or three reference players, by code, that are closest in performance and environment, and whether this player is above, level with or below each and why, 1-3 sentences"),
        "level_range": {"type": "string", "enum": RANGES},
        "overall_score": {"type": "integer", "description": "professional level 0-100, inside level_range"},
        "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
    },
    "additionalProperties": False,
}
SCHEMA["required"] = list(SCHEMA["properties"])


def system_text(group, ref_lines=None):
    several = len(GROUP_ROLES[group]) > 1
    cols = ("- **Group percentile:** compared with regular players (900+ minutes) of the same positional group and tier.\n"
            "- **Role percentile:** compared with regular players of the same role and tier. When the two differ, rely more on the role percentile."
            if several else
            "- **Percentile:** compared with regular goalkeepers (900+ minutes) of the same tier.")
    refs = "" if not ref_lines else f"""

## Reference players
{len(ref_lines)} real, anonymised player-seasons of this positional group, scored by a human expert on this scale, highest first. Each line shows the metrics that matter most for the player's role: the value, then in brackets the {'percentile' if group == 'GK' else 'group percentile / role percentile'}.
- They are calibration examples: use them to understand what each score means.
- Compare the assessed player with reference players of similar tier **and** with reference players of similar performance in other tiers. Then place him above, between or below them.
- Never take the score from the tier alone. Players of the same tier can have clearly different scores; the difference must come from the evidence.
- Compare the evidence, not the number of a single metric. A reference player with another role shows the level, not which metrics matter.
- Every score is allowed, also where no reference player has a similar score, above the best and below the weakest of them.

{chr(10).join(ref_lines)}"""
    return f"""You are an experienced professional football scout. You assess the professional level of one player-season from an anonymised statistical profile.

## What is being measured: the Professional Level Index (PLI)
The PLI of a player-season is the standard of football the player demonstrated in that season, on a 0-100 scale. The scale is the same for every competition: two players of the same positional group with the same score showed the same standard, wherever they played. It is not a league ranking, not a rank within a league, not a prediction and not a market valuation.

## Positional group: {OLD.GROUP_TEXT[group]}
The scale is defined within this positional group.

## The scale
| Range | Professional meaning |
|---|---|
| 90-100 | Among the very best in the world in this position. |
| 75-89 | Elite professional: a leading performer in a strong competition, or an outstanding one in a mid-level competition. |
| 60-74 | Established high-level professional: a dependable regular in a competitive environment, or a standout in a weaker one. |
| 45-59 | Typical senior professional: holding down a regular place somewhere in these competitions. |
| 30-44 | Marginal or rotational professional, or a player performing below the standard of his own environment. |
| 0-29 | Below the standard required to compete in these competitions. |

These descriptions are a general guide. No tier has a fixed score or range. {'The reference players at the end of these instructions show what the scores mean in practice; if a description and the reference players seem to disagree, follow the reference players.' if ref_lines else ''}

## Competitive environment
Each of the 131 competitions has a tier from 1 (strongest) to 8 (weakest):
{OLD.tier_text()}

## How to read the statistics
Each metric shows the raw value and how it compares with other players:
{cols}
- 50 is the usual level of that comparison group. Higher is always better, except under "Context", where a percentile only shows how high the number is. For metrics marked "reversed", the percentile is already turned round, so a high percentile means a low, good value.
- A percentile describes performance **relative to one tier**. It is not the professional level. The 90th percentile in tier 8 and the 90th percentile in tier 1 are very different standards. Combine the percentile with the strength of the tier.
- "~" marks a percentage based on fewer than {LOW_ATT} attempts: use it with care. "few" means fewer than {NO_ATT} attempts, too few to compare. "n/a" means not recorded or not applicable. None of these is good or bad evidence.
- Many metrics overlap, such as goals, non-penalty goals and xG. Treat related metrics as one piece of evidence, not several.

## What matters for each role
The profile groups the metrics for this player's role: **Primary** (the core of the role), **Secondary** (supporting evidence) and **Context** (playing style, or strongly dependent on the team). Judge mainly on the primary metrics, use the secondary ones to refine, and use context only to understand the role. Low output in something the role does not require is not a weakness. There are no fixed weights; use football judgement.

{chr(10).join('- ' + ROLE_TEXT[k] for k in GROUP_ROLES[group])}
{'''
If a player had more than one role, judge each role in proportion to how often he played it.
''' if several else ''}
## Playing time
Being a regular is itself some evidence of level. Few minutes mainly mean less certainty: report that under data reliability and confidence, and do not lower the score only because the sample is small.

## Task
Work through the answer fields in order: role, competitive environment, key indicators, strengths, weaknesses, data reliability{', comparison with the reference players' if ref_lines else ''}. Then choose the level range that the evidence supports, then a whole-number score inside that range, then your confidence. Give positive and negative evidence equal attention; if there is no real weakness or strength, say so. Any score from 0 to 100 may be used.

Judge only from the profile. Do not try to identify the player, and do not use or mention market value, transfer fees, wages, contracts or any economic information.{refs}"""


def profile_text(r, ref):
    g = r["position_group"]
    main, extra, prio = priorities(r, g)
    several = len(GROUP_ROLES[g]) > 1
    sh = role_shares(r)
    known = sum(v for _, v in sh)
    roles = ", ".join(f"{ROLE_NAME[k]} {v:.0f}%" for k, v in sh if v > 0) or ROLE_NAME[main]
    if sh and known < 95:
        roles += f", other positions {100 - known:.0f}%"
    m_per = r["Minutes played"] / r["Matches played"] if r["Matches played"] else float("nan")
    L = ["## Player-season to assess", f"- Positional group: {OLD.GROUP_TEXT[g].split(' (')[0]}",
         f"- Main role: {ROLE_NAME[main]}" + (f"; also judge as: {', '.join(ROLE_NAME[k] for k, _ in extra)}" if extra else ""),
         f"- Share of appearances by role: {roles}", f"- Age: {OLD.fmt(r['Age'])}",
         f"- Competition: {r['competition']}, season {int(r['season'])}", f"- Competitive tier: {int(r['tier'])} of 8",
         f"- Minutes: {int(r['Minutes played'])}; matches: {OLD.fmt(r['Matches played'])}; minutes per match: {OLD.fmt(m_per)}",
         f"- Percentile reference: {ref.size(r):,} regular {OLD.GROUP_TEXT[g].split(' (')[0].lower()} player-seasons, tier {int(r['tier'])}"]
    if several and ref.nr.get((main, int(r["tier"])), 0) < MIN_N:
        L[-1] += "; the role percentile also uses the neighbouring tiers"
    for sec, title in (("primary", "Primary"), ("secondary", "Secondary"), ("context", "Context")):
        L += ["", f"### {title}", "| metric | value | group pct | role pct |" if several else "| metric | value | percentile |",
              "|---|---|---|---|" if several else "|---|---|---|"]
        for m in [m for m in shown(g) if prio(m) == sec]:
            n = attempts(r, m)
            name = LABEL.get(m, m) + (" (reversed)" if m in LOWER_BETTER else "")
            miss = r[m] is None or r[m] != r[m]
            few = n is not None and n < NO_ATT and not miss

            def cell(role=None):
                q = ref.pct(r, m, role)
                return "n/a" if miss else "few" if few else "n/a" if q is None else f"{'~' if n is not None and n < LOW_ATT else ''}{q}"
            L.append(f"| {name} | {OLD.fmt(r[m])} | {cell()} |" + (f" {cell(main)} |" if several else ""))
    return "\n".join(L)


def build_params(r, ref, ref_players=None, exclude=(), model=OLD.MODEL):
    g = r["position_group"]
    lines = None if ref_players is None else anchors.text(g, ref_players, ref, exclude)
    schema = json.loads(json.dumps(SCHEMA))
    if lines is None:                                        # test version without reference players
        schema["properties"].pop("reference_comparison")
        schema["required"].remove("reference_comparison")
    p = dict(model=model, max_tokens=8000,
             system=[{"type": "text", "text": system_text(g, lines), "cache_control": {"type": "ephemeral", "ttl": "1h"}}],
             output_config={"effort": "medium", "format": {"type": "json_schema", "schema": schema}},
             messages=[{"role": "user", "content": profile_text(r, ref)}])
    return p


def check_answer(o, profile):
    """Problems in one answer (score outside its range, metric or percentile not taken from the profile)."""
    lo, hi = map(int, o["level_range"].split("-"))
    bad = [] if lo <= o["overall_score"] <= hi else ["score outside range"]
    rows = {c[1].replace(" (reversed)", ""): c[3:] for c in ([x.strip() for x in ln.split("|")] for ln in profile.splitlines() if ln.startswith("| "))}
    for k in o["key_indicators"]:
        row = rows.get(k["metric"].replace(" (reversed)", ""))
        if row is None:
            bad.append("unknown metric")
        elif k["percentile"] is not None and str(k["percentile"]) not in [x.lstrip("~") for x in row]:
            bad.append("wrong percentile")
    return bad
