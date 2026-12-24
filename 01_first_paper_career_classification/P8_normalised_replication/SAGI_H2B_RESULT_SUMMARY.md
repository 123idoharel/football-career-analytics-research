# SAGI H2B RESULT SUMMARY - NORMALIZED (Phase 3, declared extension)

```
Representation: NORMALIZED          Researcher: Sagi Horowitz
Run started / completed (UTC): 2026-10-17T17:46:35Z / 2026-10-20T08:51:14Z
COMPLETE_RESEARCH_PLAN.md sha256: 32b20e5ee506e4b365779704f12fec68fe651ba707bafc585a78ba595a4732b5
EXECUTION_FROM_POOLS.md sha256:   41eaacdd1418799398156690b484fc28e588d61c864741be7c6293629eab25d3
frozen spec sha256: 0b99a8d73e6df6a9f204bd659c538bc3f6b60139e3cfbbc218ae1e05b117e610

H2B: PASS

--- inputs and framework
E15 cells read:                         48 / 48
focal family members eligible in every position: 5 / 5   (position level; 3 at RS1 and 4 at RS1_2 in the per-dataset pools - the two change features cannot exist in one season)
framework identity check vs your E15 family summary: 30 shared cells, 0 mismatches · tolerance 1e-9

--- coverage
member-observations (cell x member):    177
per-cell summary rows:                  48 / 48
level rows:                             12 / 12
topk rows:                              10 / 10
selection rows:                         20 / 20
member x scope rows:                    60 / 60
member x position rows:                 20 / 20   (including empty)
contrast rows, each contrast:           60 / 60, 60 / 60
consistency rows:                       16 / 16
family landscape rows:                  30 / 30
prominence components:                  5 / 5

--- the two named means
mean_observation_weighted:  0.6263        mean_cell_weighted:  0.6287
(both named; neither reported as "the overall mean")

--- consistency, kept separate
agg_all_positive:            True
strict_subgroup_uniform:     False
subgroup_exceptions:         ['DEF algorithm=XGB: -']

--- the verdict
Component-by-component: 5 of 5 consistent
H2B label:              consistent evidence supporting H2B
secondary comparison vs ADVANCED_PERFORMANCE, in full:
    overall mean +0.1965 median +0.1925 · per position GK +0.1083, DEF +0.0979, MID +0.3121, FWD +0.2677 · positive cells 41 / 48
    direction uniform False · the qualification: MARKET_VALUATION vs ADVANCED_PERFORMANCE: overall mean_diff +0.1965 (median +0.1925), 41 of 48 cells positive; positive in all four positions. Not a necessary condition for the H2B label.
target-overlap limitation stated beside the verdict:  YES
target-overlap limitation has its own section:        YES

--- integrity
models refitted:            0        SHAP recomputed:   0
TEST rows read:             0
E18 frozen set: n_artefacts before 168 after 168 · root_sha256 unchanged: YES
H2B files inside e18_freeze/results/: 0 (must be 0)

--- assertions
31-assertion ledger: 31 recorded, 0 failing (must be 0)
self-audit: 10 CONFIRMED, 0 NOT CONFIRMED

--- validator
spec/validate_h2b.py exit code: 0   gates PASS / FAIL: 93 / 0

DEVIATIONS FROM THE FROZEN METHODOLOGY
    NONE. Note: assertion 3 ('same 5 members eligible in every position') is evaluated at the position level (the union of the position's four horizon pools), which is how no position is structurally excluded; the per-dataset pool counts are recorded beside it.
WARNINGS / ANOMALIES
    NONE
OPEN QUESTIONS FOR US
    NONE
```
