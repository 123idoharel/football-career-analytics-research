# E05 assignment-hash exchange - RAW side

representation_id : RAW

## Serialization rules (frozen, EXEC E05 f)

```
rows joined by "\n", NO trailing newline, UTF-8;
wyscout_id as a decimal signed-integer string.

H_SPLIT        "{dataset_id}|{wyscout_id}|{split}"
               dataset order, then ascending int id
H_OUTER        "{dataset_id}|{fold_index}|{wyscout_id}|{role}"
               role in {OUTER_TRAIN, OUTER_VAL}
               dataset order, then fold_index, then ascending int id
H_INNERCV      "{dataset_id}|{fold_index}|{wyscout_id}|{role}"
               role in {INNER_TRAIN, INNER_VAL}
H_INNERFINAL   "{dataset_id}|{wyscout_id}|{role}"
H_PLAN         "{dataset_id}|{K_D}|{k_D}"   dataset order

fold_index is 0-BASED, both in storage and in the inner-CV seed 42+fold_index
```

## The five values to exchange

```
H_SPLIT      = f4bde01741e1cdc545be1bee3b085cd07ba23212ec9481f33756bf25ede1d2e3
H_OUTER      = 3e201d012a12bc11ebffe2c0577164c28d63f353e27c78ced2c62a47b672ac30
H_INNERCV    = 64284fdaf09ffbb1f0075ec9149269b0cbff5add8f22cbd020ec4bea2469e1d3
H_INNERFINAL = 7ae98adc7a931cd4a007b437f01526389d6f5e740a30f5cbce8b14bc74fd6e32
H_PLAN       = 476eeb4693eb989535fb0aad434b82740ffcc9751fc9e63dc10b4679e8425317
```

## Status

```
RAW HASH GENERATED
PARTNER COMPARISON = PENDING
```

No PASS is claimed for the cross-researcher comparison. Equality is not inferred from matching K values or matching counts. If any of the five differs on receipt: STOP, and diagnose - this is where a library difference would reveal itself.

---

# Addendum - partner comparison COMPLETED

```
appended_utc                2026-10-11T13:11:57Z
original record above       UNCHANGED
```

## Received from

```
representation_id   NORMALIZED
researcher          Sagi Horowitz
package             sagi_pool/SAGI_NORMALIZED_E00_E07/
sources read        SAGI_SYNC_HASHES.json
                    e05_folds/assignment_hashes.txt
                    e04_split/H_SPLIT.txt
independent recompute from  e04_split/SPLIT_MANIFEST.csv          8,404 rows
                            e05_folds/OUTER_FOLDS.csv            66,336 rows
                            e05_folds/INNER_SPLITS_CV.csv        59,616 rows
                            e05_folds/INNER_SPLIT_FINAL.csv       6,720 rows
                            e05_folds/cv_plan.csv + smote_neighborhood.csv
                            using the frozen E05(f) serializations
```

## The comparison - all five values

| # | hash | RAW (this run) | NORMALIZED (received) | verdict |
|---:|---|---|---|:-:|
| 1 | `H_SPLIT` | `f4bde01741e1cdc545be1bee3b085cd07ba23212ec9481f33756bf25ede1d2e3` | `f4bde01741e1cdc545be1bee3b085cd07ba23212ec9481f33756bf25ede1d2e3` | MATCH |
| 2 | `H_OUTER` | `3e201d012a12bc11ebffe2c0577164c28d63f353e27c78ced2c62a47b672ac30` | `3e201d012a12bc11ebffe2c0577164c28d63f353e27c78ced2c62a47b672ac30` | MATCH |
| 3 | `H_INNERCV` | `64284fdaf09ffbb1f0075ec9149269b0cbff5add8f22cbd020ec4bea2469e1d3` | `64284fdaf09ffbb1f0075ec9149269b0cbff5add8f22cbd020ec4bea2469e1d3` | MATCH |
| 4 | `H_INNERFINAL` | `7ae98adc7a931cd4a007b437f01526389d6f5e740a30f5cbce8b14bc74fd6e32` | `7ae98adc7a931cd4a007b437f01526389d6f5e740a30f5cbce8b14bc74fd6e32` | MATCH |
| 5 | `H_PLAN` | `476eeb4693eb989535fb0aad434b82740ffcc9751fc9e63dc10b4679e8425317` | `476eeb4693eb989535fb0aad434b82740ffcc9751fc9e63dc10b4679e8425317` | MATCH |

```
E05 TOTAL                       5 / 5 identical

verified FOUR independent ways:
  1. his SAGI_SYNC_HASHES.json envelope                      5 / 5
  2. his e05_folds/assignment_hashes.txt frozen artefact      5 / 5  (envelope == artefact)
     his e04_split/H_SPLIT.txt == his e05 H_SPLIT             OK
  3. OUR recomputation from his assignment FILES              5 / 5
  4. OUR independent RE-DERIVATION from the frozen rules      see below
```

## Re-derivation from the frozen rules

The assignments were not merely re-hashed - they were regenerated from scratch on the auditing
machine (`scikit-learn 1.8.0`, `numpy 2.4.2`) from his `player_order.csv` and `y` files, using
only the frozen rules, and compared set-for-set against his stored assignments:

```
E04  train_test_split(players, test_size=0.20, random_state=42, stratify=stratum)
     re-derived TEST set == his TEST set                      IDENTICAL
     realized TRAIN / TEST                                    1,680 / 421

E05a K_D = min(10, smallest TRAIN class count), all 16         IDENTICAL
E05b StratifiedKFold(K_D, shuffle=True, random_state=42)
     re-derived outer folds, all 16 datasets, every fold       IDENTICAL
E05c train_test_split(otr, 0.20, random_state=42+fold_index)
     re-derived inner CV splits, every (dataset, fold)         IDENTICAL
E05d re-derived final inner split, all 16 datasets            IDENTICAL
E05e k_D = min(5, smallest inner-train minority - 1), all 16   IDENTICAL

K plan        GK 8 - DEF/MID/FWD 10        derived, not assumed, on both sides
SMOTE k plan  GK 4 - DEF/MID/FWD 5         derived, not assumed, on both sides
```

This is the step at which a library difference would have revealed itself. The partner ran
`scikit-learn 1.7.2 / numpy 2.2.6 / Python 3.10.11`; this run used `1.8.0 / 2.4.2 / 3.11.9`; the
auditing re-derivation used `1.8.0 / 2.4.2`. **Three different environments, one identical set of
assignments.** Versions were recorded, never matched, exactly as PLAN 21.2 directs - and the
hashes are what proves the determinism held.

## TEST sealing, verified on the partner package

```
TRAIN 1,680 · TEST 421 · union 2,101 · overlap 0
TEST player set identical across all four horizons             CONFIRMED (421 each)
TEST ids present in OUTER_FOLDS.csv                           0
TEST ids present in INNER_SPLITS_CV.csv                        0
TEST ids present in INNER_SPLIT_FINAL.csv                      0
TEST id tokens reachable from any e07_feature_sets/ artefact    0
no E08/E09 artefact of any kind present in his package          CONFIRMED
```

## Status

```
RAW HASH GENERATED
PARTNER COMPARISON = PASS        5 / 5
compared_utc       = 2026-10-11T13:11:57Z
```

```
COMBINED SYNCHRONIZATION RESULT

    E03    17 / 17
    E05     5 / 5
    ------------------
    TOTAL  22 / 22        PASS
```
