# Step 2.3 — exposure and measurement reliability (D12)

Fitted on dev-fit adjacent-season pairs (same player, same position). R(m) = m/(m+k) is the share of a block score's variance that is signal at m minutes; ρ is the year-to-year stability of the true score. Shrinkage: shrunk = μ_exposure + R(m)·(z − μ_exposure).

| position_group | block | rho | k | sigma2_true | R_450 | R_900 | R_1800 | R_2700 | n_pairs | n_cells | fit_rmse |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GK | Shot-stopping | 1.000 | 50946.017 | 0.042 | 0.009 | 0.017 | 0.034 | 0.050 | 8953 | 23 | 0.058 |
| GK | Command of area | 0.588 | 1867.328 | 0.552 | 0.194 | 0.325 | 0.491 | 0.591 | 8953 | 23 | 0.047 |
| GK | Distribution | 1.000 | 5227.956 | 0.296 | 0.079 | 0.147 | 0.256 | 0.341 | 8943 | 23 | 0.059 |
| DEF | Finishing | 0.584 | 1521.030 | 0.561 | 0.228 | 0.372 | 0.542 | 0.640 | 47389 | 36 | 0.026 |
| DEF | Chance creation | 0.856 | 350.312 | 0.846 | 0.562 | 0.720 | 0.837 | 0.885 | 47313 | 36 | 0.016 |
| DEF | Circulation | 0.803 | 609.641 | 0.761 | 0.425 | 0.596 | 0.747 | 0.816 | 47313 | 36 | 0.028 |
| DEF | Progression | 0.781 | 922.965 | 0.677 | 0.328 | 0.494 | 0.661 | 0.745 | 47313 | 36 | 0.026 |
| DEF | Carrying and 1v1 | 0.672 | 120.919 | 0.942 | 0.788 | 0.882 | 0.937 | 0.957 | 47313 | 36 | 0.016 |
| DEF | Defending | 0.850 | 854.180 | 0.697 | 0.345 | 0.513 | 0.678 | 0.760 | 47389 | 36 | 0.015 |
| DEF | Duelling | 0.967 | 1076.837 | 0.643 | 0.295 | 0.455 | 0.626 | 0.715 | 47271 | 36 | 0.015 |
| DEF | Discipline | 0.862 | 1481.712 | 0.570 | 0.233 | 0.378 | 0.548 | 0.646 | 47389 | 36 | 0.029 |
| MID | Finishing | 0.771 | 539.253 | 0.773 | 0.455 | 0.625 | 0.769 | 0.834 | 31552 | 36 | 0.024 |
| MID | Chance creation | 0.759 | 343.516 | 0.844 | 0.567 | 0.724 | 0.840 | 0.887 | 31524 | 36 | 0.020 |
| MID | Circulation | 0.791 | 295.285 | 0.861 | 0.604 | 0.753 | 0.859 | 0.901 | 31524 | 36 | 0.026 |
| MID | Progression | 0.797 | 484.585 | 0.790 | 0.481 | 0.650 | 0.788 | 0.848 | 31524 | 36 | 0.029 |
| MID | Carrying and 1v1 | 0.628 | 176.211 | 0.912 | 0.719 | 0.836 | 0.911 | 0.939 | 31524 | 36 | 0.020 |
| MID | Defending | 0.915 | 370.097 | 0.830 | 0.549 | 0.709 | 0.829 | 0.879 | 31552 | 36 | 0.016 |
| MID | Duelling | 0.920 | 1310.999 | 0.582 | 0.256 | 0.407 | 0.579 | 0.673 | 31487 | 36 | 0.024 |
| MID | Discipline | 0.847 | 736.326 | 0.712 | 0.379 | 0.550 | 0.710 | 0.786 | 31552 | 36 | 0.026 |
| FWD | Finishing | 1.000 | 1852.999 | 0.478 | 0.195 | 0.327 | 0.493 | 0.593 | 25898 | 36 | 0.032 |
| FWD | Chance creation | 0.821 | 769.613 | 0.685 | 0.369 | 0.539 | 0.700 | 0.778 | 25877 | 36 | 0.026 |
| FWD | Circulation | 0.833 | 259.664 | 0.862 | 0.634 | 0.776 | 0.874 | 0.912 | 25877 | 36 | 0.025 |
| FWD | Progression | 0.888 | 245.275 | 0.871 | 0.647 | 0.786 | 0.880 | 0.917 | 25877 | 36 | 0.021 |
| FWD | Carrying and 1v1 | 0.839 | 268.642 | 0.867 | 0.626 | 0.770 | 0.870 | 0.910 | 25877 | 36 | 0.026 |
| FWD | Defending | 0.890 | 722.198 | 0.702 | 0.384 | 0.555 | 0.714 | 0.789 | 25898 | 36 | 0.023 |
| FWD | Duelling | 0.747 | 1026.921 | 0.625 | 0.305 | 0.467 | 0.637 | 0.724 | 25855 | 36 | 0.032 |
| FWD | Discipline | 0.887 | 530.567 | 0.762 | 0.459 | 0.629 | 0.772 | 0.836 | 25877 | 36 | 0.019 |

## Empirical-Bayes prior means by exposure band (within-standardised units)

| position_group | block | 450-900 | 900-1800 | 1800-2700 | 2700+ |
|---|---|---|---|---|---|
| DEF | Carrying and 1v1 | -0.178 | -0.060 | 0.051 | 0.046 |
| DEF | Chance creation | -0.319 | -0.085 | 0.066 | 0.093 |
| DEF | Circulation | -0.280 | -0.113 | 0.041 | 0.193 |
| DEF | Defending | -0.068 | -0.016 | 0.008 | 0.013 |
| DEF | Discipline | -0.081 | -0.089 | 0.003 | 0.201 |
| DEF | Duelling | -0.287 | -0.129 | 0.037 | 0.215 |
| DEF | Finishing | -0.445 | -0.169 | 0.080 | 0.231 |
| DEF | Progression | -0.391 | -0.133 | 0.066 | 0.206 |
| FWD | Carrying and 1v1 | -0.263 | -0.083 | 0.069 | 0.114 |
| FWD | Chance creation | -0.562 | -0.159 | 0.134 | 0.330 |
| FWD | Circulation | -0.198 | -0.058 | 0.051 | 0.121 |
| FWD | Defending | 0.062 | 0.027 | -0.025 | -0.124 |
| FWD | Discipline | -0.201 | -0.086 | 0.077 | 0.215 |
| FWD | Duelling | -0.136 | -0.047 | 0.031 | 0.086 |
| FWD | Finishing | -0.575 | -0.158 | 0.136 | 0.371 |
| FWD | Progression | -0.267 | -0.091 | 0.075 | 0.175 |
| GK | Command of area | -0.227 | -0.037 | 0.022 | 0.012 |
| GK | Distribution | 0.342 | 0.037 | -0.054 | -0.002 |
| GK | Shot-stopping | -0.551 | -0.261 | 0.047 | 0.227 |
| MID | Carrying and 1v1 | -0.209 | -0.065 | 0.040 | 0.067 |
| MID | Chance creation | -0.432 | -0.118 | 0.069 | 0.197 |
| MID | Circulation | -0.321 | -0.124 | 0.058 | 0.243 |
| MID | Defending | -0.125 | -0.052 | 0.036 | 0.093 |
| MID | Discipline | -0.089 | -0.082 | 0.021 | 0.187 |
| MID | Duelling | -0.275 | -0.121 | 0.066 | 0.229 |
| MID | Finishing | -0.275 | -0.069 | 0.049 | 0.086 |
| MID | Progression | -0.439 | -0.153 | 0.067 | 0.293 |

## Reading

- Median R at 900 minutes across blocks: 0.55; at 1,800: 0.71.
- Least reliable blocks at 900 minutes: GK Shot-stopping (0.02), GK Distribution (0.15), GK Command of area (0.33), FWD Finishing (0.33), DEF Finishing (0.37)
- Most reliable: DEF Carrying and 1v1 (0.88), MID Carrying and 1v1 (0.84), FWD Progression (0.79), FWD Circulation (0.78), FWD Carrying and 1v1 (0.77)
- Prior means rise with exposure: low-minute player-seasons are below the regular-player reference on average, so shrinking toward the exposure-band mean rather than toward 0 avoids flattering them.