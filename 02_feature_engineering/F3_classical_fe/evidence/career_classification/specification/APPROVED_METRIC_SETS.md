# The approved professional metric sets — complete and verbatim

Source: `feature_engineering/measurement/revision9/p04_sets.json`. **Unchanged.** Reproduced in full so the raw-input specification is self-contained.

In the **single-season** setting each name below is one column, carrying that season's value. In the **multi-season** setting each is five columns, `<name>_s1` … `<name>_s5`, `s1` being the most recent slot. Every metric also carries an availability indicator — `avail_<name>` / `avail_<name>_s{k}`.

---

## GK — 21 metrics

1. `Save rate, %`
2. `Prevented goals per 90`
3. `Conceded goals per 90`
4. `xG against per 90`
5. `clean_sheet_rate`
6. `Shots against per 90`
7. `Exits per 90`
8. `Back passes received as GK per 90`
9. `Passes per 90`
10. `Accurate passes, %`
11. `Accurate short / medium passes, %`
12. `Long passes per 90`
13. `Accurate long passes, %`
14. `Forward passes per 90`
15. `Accurate vertical passes, %`
16. `Average long pass length, m`
17. `Successful defensive actions per 90`
18. `Aerial duels per 90`
19. `Aerial duels won, %`
20. `Short / medium passes per 90`
21. `Vertical passes per 90`

---

## DEF — 71 metrics

1. `Goals per 90`
2. `Non-penalty goals per 90`
3. `Head goals per 90`
4. `xG per 90`
5. `Shots per 90`
6. `Shots on target, %`
7. `Goal conversion, %`
8. `Touches in box per 90`
9. `xA per 90`
10. `Assists per 90`
11. `Key passes per 90`
12. `Shot assists per 90`
13. `Second assists per 90`
14. `Third assists per 90`
15. `Smart passes per 90`
16. `Accurate smart passes, %`
17. `Through passes per 90`
18. `Accurate through passes, %`
19. `Deep completions per 90`
20. `Passes to penalty area per 90`
21. `Accurate passes to penalty area, %`
22. `Crosses per 90`
23. `Accurate crosses, %`
24. `Crosses from left flank per 90`
25. `Accurate crosses from left flank, %`
26. `Crosses from right flank per 90`
27. `Accurate crosses from right flank, %`
28. `Crosses to goalie box per 90`
29. `Deep completed crosses per 90`
30. `Passes per 90`
31. `Accurate passes, %`
32. `Short / medium passes per 90`
33. `Accurate short / medium passes, %`
34. `Long passes per 90`
35. `Accurate long passes, %`
36. `Forward passes per 90`
37. `Accurate forward passes, %`
38. `Back passes per 90`
39. `Accurate back passes, %`
40. `Vertical passes per 90`
41. `Accurate vertical passes, %`
42. `Average pass length, m`
43. `Average long pass length, m`
44. `Received passes per 90`
45. `Received long passes per 90`
46. `Progressive passes per 90`
47. `Accurate progressive passes, %`
48. `Passes to final third per 90`
49. `Accurate passes to final third, %`
50. `Progressive runs per 90`
51. `Accelerations per 90`
52. `Dribbles per 90`
53. `Successful dribbles, %`
54. `PAdj Interceptions`
55. `PAdj Sliding tackles`
56. `Duels won, %`
57. `Defensive duels per 90`
58. `Defensive duels won, %`
59. `Offensive duels per 90`
60. `Offensive duels won, %`
61. `Aerial duels per 90`
62. `Aerial duels won, %`
63. `Fouls per 90`
64. `Fouls suffered per 90`
65. `Successful attacking actions per 90`
66. `Interceptions per 90`
67. `Sliding tackles per 90`
68. `Shots blocked per 90`
69. `Successful defensive actions per 90`
70. `Yellow cards per 90`
71. `Duels per 90`

---

## MID — 71 metrics

1. `Goals per 90`
2. `Non-penalty goals per 90`
3. `Head goals per 90`
4. `xG per 90`
5. `Shots per 90`
6. `Shots on target, %`
7. `Goal conversion, %`
8. `Touches in box per 90`
9. `xA per 90`
10. `Assists per 90`
11. `Key passes per 90`
12. `Shot assists per 90`
13. `Second assists per 90`
14. `Third assists per 90`
15. `Smart passes per 90`
16. `Accurate smart passes, %`
17. `Through passes per 90`
18. `Accurate through passes, %`
19. `Deep completions per 90`
20. `Passes to penalty area per 90`
21. `Accurate passes to penalty area, %`
22. `Crosses per 90`
23. `Accurate crosses, %`
24. `Crosses from left flank per 90`
25. `Accurate crosses from left flank, %`
26. `Crosses from right flank per 90`
27. `Accurate crosses from right flank, %`
28. `Crosses to goalie box per 90`
29. `Deep completed crosses per 90`
30. `Passes per 90`
31. `Accurate passes, %`
32. `Short / medium passes per 90`
33. `Accurate short / medium passes, %`
34. `Long passes per 90`
35. `Accurate long passes, %`
36. `Forward passes per 90`
37. `Accurate forward passes, %`
38. `Back passes per 90`
39. `Accurate back passes, %`
40. `Vertical passes per 90`
41. `Accurate vertical passes, %`
42. `Average pass length, m`
43. `Average long pass length, m`
44. `Received passes per 90`
45. `Received long passes per 90`
46. `Progressive passes per 90`
47. `Accurate progressive passes, %`
48. `Passes to final third per 90`
49. `Accurate passes to final third, %`
50. `Progressive runs per 90`
51. `Accelerations per 90`
52. `Dribbles per 90`
53. `Successful dribbles, %`
54. `PAdj Interceptions`
55. `PAdj Sliding tackles`
56. `Duels won, %`
57. `Defensive duels per 90`
58. `Defensive duels won, %`
59. `Offensive duels per 90`
60. `Offensive duels won, %`
61. `Aerial duels per 90`
62. `Aerial duels won, %`
63. `Fouls per 90`
64. `Fouls suffered per 90`
65. `Successful attacking actions per 90`
66. `Interceptions per 90`
67. `Sliding tackles per 90`
68. `Shots blocked per 90`
69. `Successful defensive actions per 90`
70. `Yellow cards per 90`
71. `Duels per 90`

---

## FWD — 68 metrics

1. `Goals per 90`
2. `Non-penalty goals per 90`
3. `Head goals per 90`
4. `xG per 90`
5. `Shots per 90`
6. `Shots on target, %`
7. `Goal conversion, %`
8. `Touches in box per 90`
9. `xA per 90`
10. `Assists per 90`
11. `Key passes per 90`
12. `Shot assists per 90`
13. `Second assists per 90`
14. `Third assists per 90`
15. `Smart passes per 90`
16. `Accurate smart passes, %`
17. `Through passes per 90`
18. `Accurate through passes, %`
19. `Deep completions per 90`
20. `Passes to penalty area per 90`
21. `Accurate passes to penalty area, %`
22. `Crosses per 90`
23. `Accurate crosses, %`
24. `Crosses from left flank per 90`
25. `Accurate crosses from left flank, %`
26. `Crosses from right flank per 90`
27. `Accurate crosses from right flank, %`
28. `Crosses to goalie box per 90`
29. `Deep completed crosses per 90`
30. `Passes per 90`
31. `Accurate passes, %`
32. `Short / medium passes per 90`
33. `Accurate short / medium passes, %`
34. `Long passes per 90`
35. `Accurate long passes, %`
36. `Forward passes per 90`
37. `Accurate forward passes, %`
38. `Back passes per 90`
39. `Accurate back passes, %`
40. `Vertical passes per 90`
41. `Accurate vertical passes, %`
42. `Average pass length, m`
43. `Average long pass length, m`
44. `Received passes per 90`
45. `Received long passes per 90`
46. `Progressive passes per 90`
47. `Accurate progressive passes, %`
48. `Passes to final third per 90`
49. `Accurate passes to final third, %`
50. `Progressive runs per 90`
51. `Accelerations per 90`
52. `Dribbles per 90`
53. `Successful dribbles, %`
54. `PAdj Interceptions`
55. `PAdj Sliding tackles`
56. `Duels won, %`
57. `Defensive duels per 90`
58. `Defensive duels won, %`
59. `Offensive duels per 90`
60. `Offensive duels won, %`
61. `Aerial duels per 90`
62. `Aerial duels won, %`
63. `Fouls per 90`
64. `Fouls suffered per 90`
65. `Successful attacking actions per 90`
66. `Penalty conversion, %`
67. `Duels per 90`
68. `Penalties taken`
