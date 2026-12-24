# -*- coding: utf-8 -*-
"""E19 stage 07 (SUPPLEMENTARY, NOT PART OF E19) - paired H2B cross-representation comparison.

Boundary, taken verbatim from the frozen spec `h2b.e19_relation`:

    "H2B is NOT an E19 input under the current protocol. The paired RAW-vs-NORMALIZED H2B
     comparison is made separately, after E19, from the two h2b_market_valuation/
     directories."

This script therefore runs AFTER the E19 comparison and writes into supplementary/, outside
the E19 result tables. Nothing it produces enters Table J or the H3 decision rule, and
neither arm's H2B verdict is recomputed or changed.

Usage:  python -I e19_07_h2b_supplementary.py "<Final Data root>"
"""
import io, json, os, sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
RH = os.path.join(ROOT, "research", "academic_research", "05_raw_H2B_market_valuation")
NH = os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18", "h2b_market_valuation")
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED", "supplementary")
os.makedirs(OUT, exist_ok=True)

DIRECTION = "DELTA = NORMALIZED - RAW"
LABEL = ("SUPPLEMENTARY cross-representation interpretation; NOT part of the pre-registered H3 "
         "decision rule. H2B is not an E19 input (frozen spec h2b.e19_relation).")
POS = ["GK", "DEF", "MID", "FWD"]
MEMBERS = ["mv_log_last_horizon", "mv_recent_change_horizon", "mv_vs_prior_peak_horizon",
           "prior_paid_transfers_horizon", "prior_max_paid_transfer_fee_log_horizon"]


def sgn(x):
    if pd.isna(x):
        return "NA"
    return "+" if x > 0 else ("-" if x < 0 else "0")


def load(side, name):
    return pd.read_csv(os.path.join(side, "tables", name))


# Three coordinate/label harmonizations are needed before these two sets of tables can be
# joined. All three are deterministic renames that alter no value, and all three are recorded
# here rather than applied silently:
#   (1) cross-position pooled scope: RAW "POOLED" == NORMALIZED "ALL".
#   (2) contrast labels: RAW "vs ADVANCED_PERFORMANCE" == NORMALIZED "vs_ADVANCED_PERFORMANCE"
#       (space versus underscore), likewise for TRADITIONAL_OUTPUT.
#   (3) the family-rank column: the RAW frozen artefact still carries the version-1 column NAME
#       `family_rank_of_7` while the NORMALIZED artefact carries `family_rank_of_6`. Both values
#       are ranks within the SAME six-family taxonomy version 2 landscape; only the RAW column
#       name is stale, which the RAW article master already records in its Appendix C.2
#       no-stale-results audit. Both are read as `family_rank`.
HARMONIZATIONS = [
    "scope label: RAW 'POOLED' == NORMALIZED 'ALL' (cross-position pooled scope; rename only)",
    "contrast label: RAW 'vs <FAMILY>' == NORMALIZED 'vs_<FAMILY>' (separator only)",
    "column name: RAW 'family_rank_of_7' (stale version-1 NAME) == NORMALIZED 'family_rank_of_6'; "
    "both are ranks in the same six-family taxonomy v2 landscape, read as 'family_rank'",
]

out = {}
for tag, name in [("prominence", "TABLE_H2B1_market_valuation_prominence.csv"),
                  ("contrasts", "TABLE_H2B2_market_valuation_contrasts.csv"),
                  ("members", "TABLE_H2B3_member_drivers.csv")]:
    a, b = load(RH, name), load(NH, name)
    for d in (a, b):
        if "scope" in d.columns:
            d["scope"] = d.scope.astype(str).replace({"ALL": "POOLED"})
        if "contrast" in d.columns:
            d["contrast"] = d.contrast.astype(str).str.replace("vs ", "vs_", regex=False)
        for c in list(d.columns):
            if c.startswith("family_rank_of_"):
                d.rename(columns={c: "family_rank"}, inplace=True)
    print("%-11s RAW rows=%-4d cols=%s" % (tag, len(a), list(a.columns)))
    print("%-11s NRM rows=%-4d cols=%s" % ("", len(b), list(b.columns)))
    out[tag] = (a, b)

# --------------------------------------------------------------- 1. family landscape
a, b = out["prominence"]
key = [c for c in ["scope", "position", "family", "level", "key"] if c in a.columns and c in b.columns]
val = [c for c in a.columns if c in b.columns and c not in key
       and pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c])]
m = a[key + val].merge(b[key + val], on=key, how="outer", suffixes=("_raw", "_nrm"))
for c in val:
    m["delta_" + c] = m[c + "_nrm"] - m[c + "_raw"]
m["supplementary_label"] = LABEL
m["direction_definition"] = DIRECTION
m.to_csv(os.path.join(OUT, "H2B_S1_family_landscape_comparison.csv"), index=False, encoding='utf-8')
print("\nH2B_S1 %d rows on key %s; compared value columns %s" % (len(m), key, val))

# --------------------------------------------------------------- 2. contrasts
a, b = out["contrasts"]
key = [c for c in ["scope", "position", "comparator", "contrast", "level", "key", "against"] if c in a.columns and c in b.columns]
val = [c for c in a.columns if c in b.columns and c not in key
       and pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c])]
m2 = a[key + val].merge(b[key + val], on=key, how="outer", suffixes=("_raw", "_nrm"))
for c in val:
    m2["delta_" + c] = m2[c + "_nrm"] - m2[c + "_raw"]
first = val[0] if val else None
if first:
    m2["raw_sign"] = m2[first + "_raw"].map(sgn)
    m2["normalized_sign"] = m2[first + "_nrm"].map(sgn)
    m2["direction_stable"] = m2.raw_sign == m2.normalized_sign
m2["supplementary_label"] = LABEL
m2["direction_definition"] = DIRECTION
m2.to_csv(os.path.join(OUT, "H2B_S2_contrast_comparison.csv"), index=False, encoding='utf-8')
print("H2B_S2 %d rows on key %s; direction stable in %s"
      % (len(m2), key, int(m2.direction_stable.sum()) if first else "n/a"))

# --------------------------------------------------------------- 3. the five members
a, b = out["members"]
key = [c for c in ["feature", "member", "position", "scope", "key"] if c in a.columns and c in b.columns]
val = [c for c in a.columns if c in b.columns and c not in key
       and pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c])]
m3 = a[key + val].merge(b[key + val], on=key, how="outer", suffixes=("_raw", "_nrm"))
for c in val:
    m3["delta_" + c] = m3[c + "_nrm"] - m3[c + "_raw"]
m3["supplementary_label"] = LABEL
m3["direction_definition"] = DIRECTION
m3.to_csv(os.path.join(OUT, "H2B_S3_member_driver_comparison.csv"), index=False, encoding='utf-8')
print("H2B_S3 %d rows on key %s" % (len(m3), key))

summary = {
    "boundary": LABEL,
    "frozen_spec_h2b_e19_relation": ("H2B is NOT an E19 input under the current protocol. The paired "
                                     "RAW-vs-NORMALIZED H2B comparison is made separately, after E19, "
                                     "from the two h2b_market_valuation/ directories."),
    "executed_after_e19": True,
    "affects_h3_verdict": False,
    "representation_specific_h2b_verdicts_unchanged": {
        "RAW": "consistent evidence supporting H2B",
        "NORMALIZED": "consistent evidence supporting H2B",
    },
    "target_overlap_caveat": ("MARKET_VALUATION is partially overlapping with the target construct "
                              "(MV_STANDING, MV_ELITE and the Elite route-2 market-value rank conditions "
                              "are measured inside the outcome window). Market value is also itself a "
                              "market forecast of the outcome. This caveat applies identically in both "
                              "arms and must stay beside any H2B statement."),
    "coordinate_and_label_harmonizations_applied": HARMONIZATIONS,
    "tables": ["H2B_S1_family_landscape_comparison.csv", "H2B_S2_contrast_comparison.csv",
               "H2B_S3_member_driver_comparison.csv"],
    "direction_definition": DIRECTION,
}
io.open(os.path.join(OUT, "H2B_SUPPLEMENTARY_SUMMARY.json"), 'w', encoding='utf-8').write(
    json.dumps(summary, indent=2, ensure_ascii=False))
print("\nstage 07 complete (supplementary, outside E19)")
