# P2 — pre-model datasets

**Purpose.** Turn the 16 position/history pools from P1 into the pre-model datasets the
modelling stages consume: column selection per the specification's Table B, type coercion, and
the manifest that records what each dataset contains.

**Implementation.** This stage has no `implementation/` directory of its own. Its scripts are
filed with the stage that produced its inputs:

| script | location |
|---|---|
| `build_pre_model_raw_datasets.py` | [`../P1_pool_construction/implementation/`](../P1_pool_construction/implementation/) |
| `verify_pre_model_raw_datasets.py` | [`../P1_pool_construction/implementation/`](../P1_pool_construction/implementation/) |

The verifier re-derives all 16 datasets from the specification without importing or trusting
the build script, and compares the result against the generated files.

**Inputs** ← [`../P1_pool_construction/outputs/`](../P1_pool_construction/outputs/)
**Outputs** → [`../P3_split_folds_machinery/`](../P3_split_folds_machinery/)

**Documentation.** [`evidence/BUILD_AUDIT.md`](evidence/BUILD_AUDIT.md) records the purpose,
the decisions and the verification; `evidence/DATASET_MANIFEST.csv` lists the 16 datasets.
