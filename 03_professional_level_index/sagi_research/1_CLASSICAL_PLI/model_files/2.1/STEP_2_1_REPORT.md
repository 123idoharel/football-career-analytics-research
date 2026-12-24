# Step 2.1 — indicator transformation

Rows transformed: 340,507 (development 254,923, calibration 85,584); evaluation rows locked.
Parameters fitted on development rows only (254,923).

## Transform choices (231 assignments)

| position_group | empirical_logit | identity | log | sqrt |
|---|---|---|---|---|
| DEF | 21 | 3 | 32 | 15 |
| FWD | 22 | 3 | 30 | 13 |
| GK | 7 | 2 | 11 | 1 |
| MID | 21 | 2 | 31 | 17 |

## Direction proposal — needs sign-off

| position_group | -1 | 0 | 1 |
|---|---|---|---|
| DEF | 2 | 15 | 54 |
| FWD | 1 | 16 | 51 |
| GK | 1 | 9 | 11 |
| MID | 2 | 15 | 54 |

Neutral (0) assignments:

- **GK**: xG against per 90 (team exposure); Shots against per 90 (team exposure); Back passes received as GK per 90 (team style); Passes per 90 (team style); Short / medium passes per 90 (style); Long passes per 90 (style); Forward passes per 90 (team style); Vertical passes per 90 (team style); Average long pass length, m (style)
- **DEF**: Crosses per 90 (role/style volume); Crosses from left flank per 90 (role/side); Crosses from right flank per 90 (role/side); Crosses to goalie box per 90 (role/style); Short / medium passes per 90 (style); Long passes per 90 (style); Back passes per 90 (style); Average pass length, m (style); Average long pass length, m (style); Received long passes per 90 (style/role); Duels per 90 (involvement/exposure); Defensive duels per 90 (team-exposure dependent); Offensive duels per 90 (role); Aerial duels per 90 (role/style); Fouls suffered per 90 (partly skill, partly role)
- **MID**: Crosses per 90 (role/style volume); Crosses from left flank per 90 (role/side); Crosses from right flank per 90 (role/side); Crosses to goalie box per 90 (role/style); Short / medium passes per 90 (style); Long passes per 90 (style); Back passes per 90 (style); Average pass length, m (style); Average long pass length, m (style); Received long passes per 90 (style/role); Duels per 90 (involvement/exposure); Defensive duels per 90 (team-exposure dependent); Offensive duels per 90 (role); Aerial duels per 90 (role/style); Fouls suffered per 90 (partly skill, partly role)
- **FWD**: Crosses per 90 (role/style volume); Crosses from left flank per 90 (role/side); Crosses from right flank per 90 (role/side); Crosses to goalie box per 90 (role/style); Short / medium passes per 90 (style); Long passes per 90 (style); Back passes per 90 (style); Average pass length, m (style); Average long pass length, m (style); Received long passes per 90 (style/role); Duels per 90 (involvement/exposure); Defensive duels per 90 (team-exposure dependent); Offensive duels per 90 (role); Aerial duels per 90 (role/style); Fouls suffered per 90 (partly skill, partly role); Penalties taken (role (designated taker))

Lower-is-better (-1): Conceded goals per 90; Fouls per 90; Yellow cards per 90

## Largest remaining |skewness| after transformation

| position_group | metric | transform | skew_raw | skew_transformed |
|---|---|---|---|---|
| GK | Back passes received as GK per 90 | log | 18.751 | 4.333 |
| GK | Average long pass length, m | identity | -2.381 | -2.381 |
| MID | Head goals per 90 | sqrt | 6.402 | 2.292 |
| GK | Accurate short / medium passes, % | empirical_logit | -3.063 | 1.943 |
| DEF | Head goals per 90 | sqrt | 3.829 | 1.884 |
| MID | Accurate back passes, % | empirical_logit | -1.922 | 1.586 |
| DEF | Third assists per 90 | sqrt | 3.242 | 1.469 |
| FWD | Penalties taken | sqrt | 2.763 | 1.438 |
| FWD | Accurate back passes, % | empirical_logit | -1.252 | 1.437 |
| GK | Accurate vertical passes, % | empirical_logit | -4.012 | 1.435 |

## Undefined percentages on development rows (kept NaN, weight 0 downstream)

| position_group | metric | share_undefined_dev |
|---|---|---|
| FWD | Penalty conversion, % | 0.7231 |
| DEF | Accurate crosses from left flank, % | 0.3634 |
| DEF | Accurate crosses from right flank, % | 0.3131 |
| DEF | Accurate smart passes, % | 0.2925 |
| MID | Accurate crosses from left flank, % | 0.1116 |
| DEF | Accurate crosses, % | 0.105 |
| FWD | Accurate smart passes, % | 0.1036 |
| MID | Accurate smart passes, % | 0.0856 |
| FWD | Accurate through passes, % | 0.0762 |
| FWD | Accurate crosses from left flank, % | 0.0708 |
| MID | Accurate crosses from right flank, % | 0.0594 |