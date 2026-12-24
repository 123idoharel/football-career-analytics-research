# E03 fingerprint exchange - RAW side

representation_id : RAW
generated_utc     : 2026-10-07T00:22:14Z

## Serialization rule (frozen, EXEC E03)

```
per dataset, in canonical row order (ascending signed-integer wyscout_id):
    line = "{wyscout_id}|{pos_horizon}|{final_class}"
           wyscout_id as a decimal signed-integer string,
                      no padding, no plus sign
           final_class as the LABEL STRING (Regular/Elite/Superstar)
    payload = lines joined by "\n", NO trailing newline, UTF-8
    FP(dataset) = sha256(payload).hexdigest()

package, over the 16 datasets in the frozen order
(position outer GK,DEF,MID,FWD; horizon inner RS1,RS1_2,RS1_3,RS1_5):
    line = "{dataset_id}:{FP(dataset)}"
    payload = the 16 lines joined by "\n", NO trailing newline
    FP_PACKAGE = sha256(payload).hexdigest()
```

## The 17 values to exchange

```
GK_RS1       d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc
GK_RS1_2     d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc
GK_RS1_3     d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc
GK_RS1_5     d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc
DEF_RS1      6a8304d3ebf5997215719ea5821c9aed220c4bf3366d3dec07419bfab50f91ed
DEF_RS1_2    8931b18f9ee8a02cfba54d382d0ca6e81fd4a13b8f1882f42b9d08e2c2611280
DEF_RS1_3    fb5c6a99825e33e70572fa4c11aad147b9ac839159f37bc9d15f5375c08377ec
DEF_RS1_5    cd5dec8ec5ebd284b5a2be27851a537f86d74451d5702ee1c8d9cbb8f1cf0373
MID_RS1      c7638c3bd46216543f1eab35a73a4559a9a64855c093a6d1e913f5b46b8b7c81
MID_RS1_2    ee480d735ebeae142667cd179e1355a7a116d3e371e2985338d343c5caed6b03
MID_RS1_3    88be802b781cb0129068768a1da90ed25954ff50b6a70cec1e4f018239d625d5
MID_RS1_5    79f7e5a3961383cf8029f4225176fc34511dc08d0f7a5eb147f1889293910121
FWD_RS1      d12e48a3dc3b0aa5831ca1d13453e9dcdfa25991c2aaec7bdf9d9abdd5aa1e03
FWD_RS1_2    b4386568067e6fbe5e84bdfcf84957577ecf953e62d6c317193021d7567ac7be
FWD_RS1_3    d569fb87f320794036eed1255aa399d5fc0a13850791061442df9ac4aab7a6c9
FWD_RS1_5    c39b065c80d23648dd210393afca2aad321366f27897931b288781c6cdc01dd8

FP_PACKAGE   610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940
```

## Status

```
RAW HASH GENERATED
PARTNER COMPARISON = PENDING
```

The NORMALIZED researcher has not supplied his fingerprints, and no file matching a partner-hash pattern was found anywhere under `research/academic_research/` outside this run. **No PASS is claimed for the cross-researcher comparison.** Equality is NOT inferred from matching counts: identical N and identical class totals are necessary but not sufficient, because they do not prove the same individuals carry the same cohorts and the same labels. Only a digest comparison proves that.

On receipt, compare all 17 values. If any differs: STOP, do not regenerate, and diagnose per-dataset in this order - the id sets (symmetric difference), then `pos_horizon` for the shared ids, then `final_class` for the shared ids.

---

# Addendum - partner comparison COMPLETED

```
appended_utc                2026-10-11T13:11:26Z
original record above       UNCHANGED
```

The NORMALIZED researcher returned his independently generated checkpoint. The 17 values were
received, compared, and additionally **recomputed by us from his own E02 artefacts** rather than
read from his hash files alone.

## Received from

```
representation_id   NORMALIZED
researcher          Sagi Horowitz
package             sagi_pool/SAGI_NORMALIZED_E00_E07/
his generated_utc   2026-10-11T12:47:50Z
sources read        SAGI_SYNC_HASHES.json
                    e03_fingerprints/cohort_target_fingerprints.csv
                    e03_fingerprints/package_fingerprint.txt
independent recompute from  e02_modeling_data/modeling/<DATASET_ID>_keys.csv + _y.csv
                            using the frozen E03 serialization, 3 fields only
```

## The comparison - all 17 values

| # | dataset_id | RAW (this run) | NORMALIZED (received) | verdict |
|---:|---|---|---|:-:|
| 1 | `GK_RS1` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | MATCH |
| 2 | `GK_RS1_2` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | MATCH |
| 3 | `GK_RS1_3` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | MATCH |
| 4 | `GK_RS1_5` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` | MATCH |
| 5 | `DEF_RS1` | `6a8304d3ebf5997215719ea5821c9aed220c4bf3366d3dec07419bfab50f91ed` | `6a8304d3ebf5997215719ea5821c9aed220c4bf3366d3dec07419bfab50f91ed` | MATCH |
| 6 | `DEF_RS1_2` | `8931b18f9ee8a02cfba54d382d0ca6e81fd4a13b8f1882f42b9d08e2c2611280` | `8931b18f9ee8a02cfba54d382d0ca6e81fd4a13b8f1882f42b9d08e2c2611280` | MATCH |
| 7 | `DEF_RS1_3` | `fb5c6a99825e33e70572fa4c11aad147b9ac839159f37bc9d15f5375c08377ec` | `fb5c6a99825e33e70572fa4c11aad147b9ac839159f37bc9d15f5375c08377ec` | MATCH |
| 8 | `DEF_RS1_5` | `cd5dec8ec5ebd284b5a2be27851a537f86d74451d5702ee1c8d9cbb8f1cf0373` | `cd5dec8ec5ebd284b5a2be27851a537f86d74451d5702ee1c8d9cbb8f1cf0373` | MATCH |
| 9 | `MID_RS1` | `c7638c3bd46216543f1eab35a73a4559a9a64855c093a6d1e913f5b46b8b7c81` | `c7638c3bd46216543f1eab35a73a4559a9a64855c093a6d1e913f5b46b8b7c81` | MATCH |
| 10 | `MID_RS1_2` | `ee480d735ebeae142667cd179e1355a7a116d3e371e2985338d343c5caed6b03` | `ee480d735ebeae142667cd179e1355a7a116d3e371e2985338d343c5caed6b03` | MATCH |
| 11 | `MID_RS1_3` | `88be802b781cb0129068768a1da90ed25954ff50b6a70cec1e4f018239d625d5` | `88be802b781cb0129068768a1da90ed25954ff50b6a70cec1e4f018239d625d5` | MATCH |
| 12 | `MID_RS1_5` | `79f7e5a3961383cf8029f4225176fc34511dc08d0f7a5eb147f1889293910121` | `79f7e5a3961383cf8029f4225176fc34511dc08d0f7a5eb147f1889293910121` | MATCH |
| 13 | `FWD_RS1` | `d12e48a3dc3b0aa5831ca1d13453e9dcdfa25991c2aaec7bdf9d9abdd5aa1e03` | `d12e48a3dc3b0aa5831ca1d13453e9dcdfa25991c2aaec7bdf9d9abdd5aa1e03` | MATCH |
| 14 | `FWD_RS1_2` | `b4386568067e6fbe5e84bdfcf84957577ecf953e62d6c317193021d7567ac7be` | `b4386568067e6fbe5e84bdfcf84957577ecf953e62d6c317193021d7567ac7be` | MATCH |
| 15 | `FWD_RS1_3` | `d569fb87f320794036eed1255aa399d5fc0a13850791061442df9ac4aab7a6c9` | `d569fb87f320794036eed1255aa399d5fc0a13850791061442df9ac4aab7a6c9` | MATCH |
| 16 | `FWD_RS1_5` | `c39b065c80d23648dd210393afca2aad321366f27897931b288781c6cdc01dd8` | `c39b065c80d23648dd210393afca2aad321366f27897931b288781c6cdc01dd8` | MATCH |
| 17 | `FP_PACKAGE` | `610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940` | `610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940` | MATCH |

```
E03 dataset fingerprints       16 / 16 identical
E03 package fingerprint         1 / 1  identical
                               -----------------
E03 TOTAL                      17 / 17 identical

verified three independent ways:
  1. his SAGI_SYNC_HASHES.json envelope                     17 / 17
  2. his e03_fingerprints/ frozen artefacts                 17 / 17  (envelope == artefacts)
  3. OUR recomputation from his keys + y files              17 / 17
     canonical row order re-asserted on his keys files      OK, all 16
```

## Status

```
RAW HASH GENERATED
PARTNER COMPARISON = PASS        17 / 17
compared_utc       = 2026-10-11T13:11:26Z
```

**What this establishes.** Both representations hold the same 2,101 players, distributed into the
same 16 datasets, with the same `pos_horizon` at every horizon and the same `final_class` per
player. Proven by digest over exactly the three CROSS_REPRESENTATION_INVARIANTS, not inferred
from matching counts. The precondition stated in PLAN 7.2 for the shared random structure, and
for every paired H3 comparison at E19, is satisfied.

## Correction of record - a prose defect this comparison exposed

The narrative above (and `report_sections/e03.md`, `CHECKPOINT_REPORT.md`, and the generating
script `scripts/e03_fingerprints.py`) carries the sentence:

> *"Note that the four GK datasets do **not** share a digest even though every horizon holds the
> same players."*

**That sentence is factually wrong, and it was wrong about this run's own output.** The partner
flagged it (his RESULT_SUMMARY, WARNINGS item 1) rather than altering anything to match it.
Verified on both sides:

```
GK_RS1 GK_RS1_2 GK_RS1_3 GK_RS1_5  all four digests, RAW side:
    d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc
    identical in all four                                        CONFIRMED

cause: GK membership is CONSTANT across the four horizons - 135 players at every
horizon, the same id set, and no player switches into or out of the GK cohort. The
frozen E03 line is "{wyscout_id}|{pos_horizon}|{final_class}" and contains NO
dataset_id, so four files with identical content MUST produce an identical digest.
An identical digest here is mathematically required, not an anomaly.

the reasoning the sentence gives is sound - pos_horizon IS per-horizon and a switcher
DOES change the line content - but it does not apply to GK, which has no switchers.
It applies to DEF, MID and FWD, whose digests do differ across horizons.

no hash, no gate, no PASS condition and no methodological rule is affected.
FP_PACKAGE still binds each dataset_id to its digest, so no identity is lost.
```

```
DISPOSITION   Documented here. The accepted E03 artefacts, the frozen documents and the
              generating script were NOT edited as part of this audit. The sentence should
              be corrected in scripts/e03_fingerprints.py, report_sections/e03.md and
              CHECKPOINT_REPORT.md under a separate authorised correction, together with
              the same sentence in sagi_pool/SAGI_E00_E07_EXECUTION_INSTRUCTIONS.md line 445.
```
