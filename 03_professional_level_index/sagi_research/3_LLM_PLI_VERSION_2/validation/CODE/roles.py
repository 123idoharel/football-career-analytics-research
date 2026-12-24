"""DRAFT (not approved, not used for scoring). Roles and qualitative metric priorities for the revised LLM prompt.

Source: general football knowledge about what each role is asked to do. Nothing is read from the classical index
(weights, ability blocks, scores). Every approved metric of a group is primary, secondary or context for each role.
"""
ROLE_OF = {"GK": "GK", "CB": "CB", "LCB": "CB", "RCB": "CB", "LCB3": "CB", "RCB3": "CB", "LB": "FB", "RB": "FB",
           "LWB": "WB", "RWB": "WB", "LB5": "WB", "RB5": "WB", "DMF": "DM", "LDMF": "DM", "RDMF": "DM",
           "LCMF": "CM", "RCMF": "CM", "LCMF3": "CM", "RCMF3": "CM", "AMF": "AM", "LAMF": "WM", "RAMF": "WM",
           "LW": "WI", "RW": "WI", "LWF": "WI", "RWF": "WI", "CF": "CF"}
ROLE_NAME = {"GK": "goalkeeper", "CB": "centre-back", "FB": "full-back", "WB": "wing-back", "DM": "defensive midfielder",
             "CM": "central midfielder", "AM": "attacking midfielder", "WM": "wide attacking midfielder",
             "WI": "winger", "CF": "centre-forward"}
GROUP_ROLES = {"GK": ["GK"], "DEF": ["CB", "FB", "WB"], "MID": ["DM", "CM", "AM", "WM"], "FWD": ["WI", "CF"]}

_WIDE = (["Successful dribbles, %", "Dribbles per 90", "Progressive runs per 90", "xA per 90", "Key passes per 90",
          "Shot assists per 90", "Accurate crosses, %", "Non-penalty goals per 90", "xG per 90"],
         ["Assists per 90", "Goals per 90", "Touches in box per 90", "Passes to penalty area per 90",
          "Accurate passes to penalty area, %", "Deep completions per 90", "Offensive duels won, %",
          "Accelerations per 90", "Shots per 90", "Shots on target, %", "Goal conversion, %",
          "Successful attacking actions per 90", "Second assists per 90", "Fouls suffered per 90", "Accurate passes, %"])
PRIORITY = {   # role: (primary, secondary); everything else is context
    "GK": (["Prevented goals per 90", "Save rate, %"],
           ["Exits per 90", "Aerial duels won, %", "Accurate passes, %", "Accurate short / medium passes, %",
            "Accurate long passes, %"]),
    "CB": (["Defensive duels won, %", "Aerial duels won, %", "PAdj Interceptions", "Accurate passes, %",
            "Progressive passes per 90"],
           ["Shots blocked per 90", "PAdj Sliding tackles", "Successful defensive actions per 90",
            "Accurate progressive passes, %", "Accurate forward passes, %", "Accurate long passes, %",
            "Passes to final third per 90", "Accurate passes to final third, %", "Progressive runs per 90",
            "Fouls per 90", "Yellow cards per 90"]),
    "FB": (["Defensive duels won, %", "PAdj Interceptions", "Accurate passes, %", "Progressive passes per 90",
            "Progressive runs per 90", "xA per 90"],
           ["Accurate crosses, %", "Key passes per 90", "Shot assists per 90", "Assists per 90",
            "Deep completions per 90", "Passes to penalty area per 90", "Accurate progressive passes, %",
            "Passes to final third per 90", "Accurate passes to final third, %", "Successful dribbles, %",
            "Aerial duels won, %", "PAdj Sliding tackles", "Successful defensive actions per 90", "Fouls per 90",
            "Yellow cards per 90"]),
    "WB": (["Progressive runs per 90", "xA per 90", "Accurate crosses, %", "Key passes per 90",
            "Defensive duels won, %", "PAdj Interceptions", "Progressive passes per 90"],
           ["Shot assists per 90", "Assists per 90", "Deep completions per 90", "Passes to penalty area per 90",
            "Accurate passes to penalty area, %", "Dribbles per 90", "Successful dribbles, %", "Accelerations per 90",
            "Touches in box per 90", "Accurate passes, %", "Accurate progressive passes, %", "Aerial duels won, %",
            "Successful defensive actions per 90", "Fouls per 90", "Yellow cards per 90"]),
    "DM": (["Defensive duels won, %", "PAdj Interceptions", "Accurate passes, %", "Progressive passes per 90",
            "Passes to final third per 90"],
           ["Accurate progressive passes, %", "Accurate forward passes, %", "Accurate passes to final third, %",
            "Accurate long passes, %", "Received passes per 90", "PAdj Sliding tackles", "Aerial duels won, %",
            "Successful defensive actions per 90", "Shots blocked per 90", "Progressive runs per 90",
            "Key passes per 90", "xA per 90", "Fouls per 90", "Yellow cards per 90"]),
    "CM": (["Progressive passes per 90", "Passes to final third per 90", "Accurate passes, %",
            "Progressive runs per 90", "Key passes per 90", "xA per 90", "Defensive duels won, %",
            "PAdj Interceptions"],
           ["Shot assists per 90", "Assists per 90", "Second assists per 90", "Accurate progressive passes, %",
            "Accurate passes to final third, %", "Through passes per 90", "Deep completions per 90",
            "Passes to penalty area per 90", "Received passes per 90", "Successful dribbles, %", "Duels won, %",
            "Non-penalty goals per 90", "xG per 90", "Touches in box per 90", "Successful defensive actions per 90"]),
    "AM": (["xA per 90", "Key passes per 90", "Shot assists per 90", "Passes to penalty area per 90",
            "Progressive passes per 90", "Non-penalty goals per 90", "xG per 90"],
           ["Assists per 90", "Goals per 90", "Second assists per 90", "Smart passes per 90", "Through passes per 90",
            "Accurate passes to penalty area, %", "Deep completions per 90", "Touches in box per 90",
            "Progressive runs per 90", "Dribbles per 90", "Successful dribbles, %", "Shots per 90",
            "Shots on target, %", "Accurate passes, %", "Successful attacking actions per 90", "Fouls suffered per 90"]),
    "WM": _WIDE,
    "WI": _WIDE,
    "CF": (["Non-penalty goals per 90", "Goals per 90", "xG per 90", "Shots per 90", "Goal conversion, %",
            "Touches in box per 90"],
           ["Shots on target, %", "Head goals per 90", "xA per 90", "Assists per 90", "Key passes per 90",
            "Shot assists per 90", "Offensive duels won, %", "Aerial duels won, %", "Deep completions per 90",
            "Received long passes per 90", "Progressive runs per 90", "Successful dribbles, %", "Accurate passes, %",
            "Successful attacking actions per 90", "Fouls suffered per 90"]),
}

ROLE_TEXT = {
    "GK": "**Goalkeeper.** First: shot-stopping, meaning goals prevented against the quality of shots faced, and save rate. "
          "Then: command of the area (exits, aerial duels) and passing quality. Goals conceded, clean sheets, shots faced and "
          "xG against depend mostly on the team in front of him.",
    "CB": "**Centre-back.** First: winning defensive and aerial duels, reading the game (interceptions adjusted for possession) and "
          "secure, progressive passing. Then: blocks, tackles, discipline and longer distribution. Goals, assists, crosses "
          "and dribbles are not expected; low values are no weakness.",
    "FB": "**Full-back.** First: defensive duels and interceptions, together with moving the ball forward by pass or run and "
          "creating chances. Then: crossing quality, support near the box and aerial duels. Some full-backs mainly defend and "
          "others mainly attack: strong evidence in one part can balance ordinary evidence in the other. Goals are not expected.",
    "WB": "**Wing-back.** First: carrying the ball forward, creating chances and crossing well, plus holding up in defensive duels and "
          "interceptions. Then: dribbling, presence near the box and passing security. More attacking output is expected than "
          "from a full-back, less than from a winger.",
    "DM": "**Defensive midfielder.** First: defensive duels, interceptions, keeping the ball and progressing it. Then: longer "
          "distribution, tackling, aerial duels and availability for passes. Goals, assists, shots and dribbles are not "
          "expected; low values are no weakness.",
    "CM": "**Central midfielder.** First: progressing the ball by pass or run, secure passing, chance creation and defensive "
          "contribution. Players specialise: a strong creator with ordinary defending, or the reverse, can be equally good. "
          "Then: arriving in the box and goal threat.",
    "AM": "**Attacking midfielder.** First: creating chances (xA, key passes, shot assists, passes into the box), progressive passing "
          "and goal threat. Then: dribbling, final-ball quality and finishing. Defensive and aerial numbers describe the role, not quality.",
    "WM": "**Wide attacking midfielder** (left or right in a line of three; plays much like a winger). First: beating opponents, "
          "carrying the ball, creating chances, crossing quality and goal threat. Then: presence in the box and finishing. "
          "A creator and a goal-scoring type can be equally good. Defensive and aerial numbers describe the role.",
    "WI": "**Winger.** First: beating opponents, carrying the ball, creating chances, crossing quality and goal threat. Then: "
          "presence in the box and finishing. A creator and a goal-scoring type can be equally good. Defensive and aerial "
          "numbers describe the role, not quality.",
    "CF": "**Centre-forward.** First: non-penalty goals, xG, shots, finishing and touches in the box (evidence of movement into "
          "scoring positions). Then: link play, chance creation, aerial and offensive duels. A target man, a poacher and a "
          "link-up forward show different secondary numbers. Few passes, crosses or dribbles are no weakness.",
}
LOWER_BETTER = {"Conceded goals per 90", "Fouls per 90", "Yellow cards per 90"}
LABEL = {"clean_sheet_rate": "Clean sheet rate"}
HIDDEN = {"Back passes received as GK per 90"}      # 0 for 90% of regular goalkeepers: looks like missing data
ATTEMPTS = {                                          # percentage: the metric that counts its attempts
    "Shots on target, %": "Shots per 90", "Goal conversion, %": "Shots per 90", "Save rate, %": "Shots against per 90",
    "Accurate smart passes, %": "Smart passes per 90", "Accurate through passes, %": "Through passes per 90",
    "Accurate passes to penalty area, %": "Passes to penalty area per 90", "Accurate crosses, %": "Crosses per 90",
    "Accurate crosses from left flank, %": "Crosses from left flank per 90",
    "Accurate crosses from right flank, %": "Crosses from right flank per 90", "Accurate passes, %": "Passes per 90",
    "Accurate short / medium passes, %": "Short / medium passes per 90", "Accurate long passes, %": "Long passes per 90",
    "Accurate forward passes, %": "Forward passes per 90", "Accurate back passes, %": "Back passes per 90",
    "Accurate vertical passes, %": "Vertical passes per 90", "Accurate progressive passes, %": "Progressive passes per 90",
    "Accurate passes to final third, %": "Passes to final third per 90", "Successful dribbles, %": "Dribbles per 90",
    "Duels won, %": "Duels per 90", "Defensive duels won, %": "Defensive duels per 90",
    "Offensive duels won, %": "Offensive duels per 90", "Aerial duels won, %": "Aerial duels per 90",
    "Penalty conversion, %": "Penalties taken"}


def role_shares(r):
    """[(role, share %)] over the up to three listed positions, largest first; same-role positions are added together."""
    s = {}
    for a in ("Primary position", "Secondary position", "Third position"):
        k = ROLE_OF.get(str(r.get(a)).strip())
        v = r.get(f"{a}, %")
        if k:
            s[k] = s.get(k, 0) + (float(v) if v == v and v is not None else 0)
    return sorted(s.items(), key=lambda x: -x[1])


def main_role(r, group):
    own = [k for k, _ in role_shares(r) if k in GROUP_ROLES[group]]
    return own[0] if own else GROUP_ROLES[group][0]


def priorities(r, group):
    """(main role, other relevant roles, {metric: primary|secondary|context}).

    A second role of the same group counts from 25% of appearances. At 40% or more its primary metrics are primary too;
    between 25% and 40% they are at least secondary. A role of another group is named in the profile but adds no metrics
    (the reference group has to stay one positional group)."""
    own = [(k, v) for k, v in role_shares(r) if k in GROUP_ROLES[group]]
    main = own[0][0] if own else GROUP_ROLES[group][0]
    pri, sec = set(PRIORITY[main][0]), set(PRIORITY[main][1])
    extra = [(k, v) for k, v in own[1:] if v >= 25]
    for k, v in extra:
        (pri if v >= 40 else sec).update(PRIORITY[k][0])
        sec.update(PRIORITY[k][1] if v >= 40 else ())
    return main, extra, lambda m: "primary" if m in pri else "secondary" if m in sec else "context"
