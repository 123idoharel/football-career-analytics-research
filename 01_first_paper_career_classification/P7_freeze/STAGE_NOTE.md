# P7 — freeze

**Purpose.** Freeze the deliverable: fix the final result set, record checksums, and produce
the frozen findings that the manuscript cites, so that later work cannot silently change a
reported number.

**Implementation.** This stage has no `implementation/` directory of its own. It is produced by
[`../P6_hypothesis_tests/implementation/e18_freeze.py`](../P6_hypothesis_tests/implementation/e18_freeze.py),
which runs after the hypothesis tests complete.

**Inputs** ← [`../P6_hypothesis_tests/outputs/`](../P6_hypothesis_tests/outputs/)
**Outputs** → [`../P9_paper/`](../P9_paper/) — the manuscript cites the frozen set

**Documentation.** The markdown files in this directory and under
[`outputs/findings/`](outputs/findings/) state what was frozen and when.
