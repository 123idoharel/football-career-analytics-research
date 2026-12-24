# SPLIT_README - the realized RAW split

Descriptive only. It restates no rule; PLAN 8.1 is the authority on the split and EXEC E04 on its execution.

```
created once, at E04, from the canonical player order
granularity        PLAYER level
test_size          0.20   (float)
random_state       42
stratify           RS1 pos_horizon + "|" + final_class   -> 12 strata

realized population      2101
realized TRAIN           1680
realized TEST            421
TEST fraction realized   0.200381
```

The TRAIN/TEST label is projected onto all four horizons. The TEST player set is identical at every horizon, so the primary H1 comparison compares the same individuals. **From the completion of E04 the TEST rows are sealed until E10.**
