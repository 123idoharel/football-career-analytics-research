# Metric priorities by role (draft)

**Approved by the researcher on 2026-12-24.** Based on general football knowledge. No classical weight, ability block or score was read to make them.

## Positions in the data and their roles

| Role | Position codes | Group |
|---|---|---|
| Goalkeeper | GK | GK |
| Centre-back | CB, LCB, RCB, LCB3, RCB3 | DEF |
| Full-back | LB, RB | DEF |
| Wing-back | LWB, RWB, LB5, RB5 | DEF |
| Defensive midfielder | DMF, LDMF, RDMF | MID |
| Central midfielder | LCMF, RCMF, LCMF3, RCMF3 | MID |
| Attacking midfielder | AMF | MID |
| Wide attacking midfielder | LAMF, RAMF | MID |
| Winger | LW, RW, LWF, RWF | FWD |
| Centre-forward | CF | FWD |

`LAMF` and `RAMF` are officially attacking midfielders, but their numbers match wingers (5.1 and 4.7 dribbles per 90, against 3.2 for `AMF`). They get winger priorities and stay in the midfielder group.

## Priorities

Metrics not listed are **context**: playing style, volume or team-dependent numbers. Every approved metric is still shown, except the broken goalkeeper metric (see `03_PERCENTILE_METHOD.md`).

### Goalkeeper

- **Primary:** Prevented goals per 90; Save rate, %
- **Secondary:** Exits per 90; Aerial duels won, %; Accurate passes, %; Accurate short / medium passes, %; Accurate long passes, %
- **Context:** the remaining 13 metrics

### Centre-back

- **Primary:** Defensive duels won, %; Aerial duels won, %; PAdj Interceptions; Accurate passes, %; Progressive passes per 90
- **Secondary:** Shots blocked per 90; PAdj Sliding tackles; Successful defensive actions per 90; Accurate progressive passes, %; Accurate forward passes, %; Accurate long passes, %; Passes to final third per 90; Accurate passes to final third, %; Progressive runs per 90; Fouls per 90; Yellow cards per 90
- **Context:** the remaining 55 metrics

### Full-back

- **Primary:** Defensive duels won, %; PAdj Interceptions; Accurate passes, %; Progressive passes per 90; Progressive runs per 90; xA per 90
- **Secondary:** Accurate crosses, %; Key passes per 90; Shot assists per 90; Assists per 90; Deep completions per 90; Passes to penalty area per 90; Accurate progressive passes, %; Passes to final third per 90; Accurate passes to final third, %; Successful dribbles, %; Aerial duels won, %; PAdj Sliding tackles; Successful defensive actions per 90; Fouls per 90; Yellow cards per 90
- **Context:** the remaining 50 metrics

### Wing-back

- **Primary:** Progressive runs per 90; xA per 90; Accurate crosses, %; Key passes per 90; Defensive duels won, %; PAdj Interceptions; Progressive passes per 90
- **Secondary:** Shot assists per 90; Assists per 90; Deep completions per 90; Passes to penalty area per 90; Accurate passes to penalty area, %; Dribbles per 90; Successful dribbles, %; Accelerations per 90; Touches in box per 90; Accurate passes, %; Accurate progressive passes, %; Aerial duels won, %; Successful defensive actions per 90; Fouls per 90; Yellow cards per 90
- **Context:** the remaining 49 metrics

### Defensive midfielder

- **Primary:** Defensive duels won, %; PAdj Interceptions; Accurate passes, %; Progressive passes per 90; Passes to final third per 90
- **Secondary:** Accurate progressive passes, %; Accurate forward passes, %; Accurate passes to final third, %; Accurate long passes, %; Received passes per 90; PAdj Sliding tackles; Aerial duels won, %; Successful defensive actions per 90; Shots blocked per 90; Progressive runs per 90; Key passes per 90; xA per 90; Fouls per 90; Yellow cards per 90
- **Context:** the remaining 52 metrics

### Central midfielder

- **Primary:** Progressive passes per 90; Passes to final third per 90; Accurate passes, %; Progressive runs per 90; Key passes per 90; xA per 90; Defensive duels won, %; PAdj Interceptions
- **Secondary:** Shot assists per 90; Assists per 90; Second assists per 90; Accurate progressive passes, %; Accurate passes to final third, %; Through passes per 90; Deep completions per 90; Passes to penalty area per 90; Received passes per 90; Successful dribbles, %; Duels won, %; Non-penalty goals per 90; xG per 90; Touches in box per 90; Successful defensive actions per 90
- **Context:** the remaining 48 metrics

### Attacking midfielder

- **Primary:** xA per 90; Key passes per 90; Shot assists per 90; Passes to penalty area per 90; Progressive passes per 90; Non-penalty goals per 90; xG per 90
- **Secondary:** Assists per 90; Goals per 90; Second assists per 90; Smart passes per 90; Through passes per 90; Accurate passes to penalty area, %; Deep completions per 90; Touches in box per 90; Progressive runs per 90; Dribbles per 90; Successful dribbles, %; Shots per 90; Shots on target, %; Accurate passes, %; Successful attacking actions per 90; Fouls suffered per 90
- **Context:** the remaining 48 metrics

### Wide attacking midfielder

- **Primary:** Successful dribbles, %; Dribbles per 90; Progressive runs per 90; xA per 90; Key passes per 90; Shot assists per 90; Accurate crosses, %; Non-penalty goals per 90; xG per 90
- **Secondary:** Assists per 90; Goals per 90; Touches in box per 90; Passes to penalty area per 90; Accurate passes to penalty area, %; Deep completions per 90; Offensive duels won, %; Accelerations per 90; Shots per 90; Shots on target, %; Goal conversion, %; Successful attacking actions per 90; Second assists per 90; Fouls suffered per 90; Accurate passes, %
- **Context:** the remaining 47 metrics

### Winger

Same as wide attacking midfielder.

### Centre-forward

- **Primary:** Non-penalty goals per 90; Goals per 90; xG per 90; Shots per 90; Goal conversion, %; Touches in box per 90
- **Secondary:** Shots on target, %; Head goals per 90; xA per 90; Assists per 90; Key passes per 90; Shot assists per 90; Offensive duels won, %; Aerial duels won, %; Deep completions per 90; Received long passes per 90; Progressive runs per 90; Successful dribbles, %; Accurate passes, %; Successful attacking actions per 90; Fouls suffered per 90
- **Context:** the remaining 47 metrics

## Players with several roles

1. Positions with the same role are added together, for example left and right centre-back.
2. The role with the largest share is the main role.
3. A second role with **40% or more**: its primary metrics become primary too.
4. A second role with **25-39%**: its primary metrics count as at least secondary.
5. Below 25%, the role is only named.
6. A role from another positional group (for example a winger who also plays wing-back) is named but adds no metrics, because the scale is defined within one group.

The shares cover the up to three positions in the data. The 25% and 40% limits are judgement calls.

## Independence from the classical index

The lists partly overlap with the study's five core metrics per position. For centre-backs the five primary metrics are exactly the five core defender metrics. These are standard football choices, but I had seen the core metrics earlier in this project, so the choice was not blind. The researcher reviewed and approved the lists.