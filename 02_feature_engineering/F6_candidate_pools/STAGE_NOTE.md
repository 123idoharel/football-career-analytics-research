# F6 — candidate pools

**Purpose.** Assemble the shared candidate pool for each experimental unit by combining the
classical candidates (F3) with the generated features (F5), de-duplicating, and authoring the
feature descriptions the selector is shown. The pool entering LLM SELECT (F7) and the pool
entering hybrid selection (F8) are **set-identical, name for name, in 32 of 32 units** — which
is what makes the two selection arms comparable.

**Implementation.** This stage has no `implementation/` directory of its own. The scope
definition that determines what each stage owns is
[`../F5_malmas_generation/implementation/selection_scope.py`](../F5_malmas_generation/implementation/selection_scope.py),
and the pool assembly runs from the same stage's implementation directory.

**Inputs** ← [`../F3_classical_fe/outputs/`](../F3_classical_fe/outputs/) and
[`../F5_malmas_generation/outputs/`](../F5_malmas_generation/outputs/)
**Outputs** → [`../F7_llm_select/`](../F7_llm_select/) and
[`../F8_hybrid_selection/`](../F8_hybrid_selection/) — both receive the same pool

**Documentation.** [`documentation/`](documentation/) — `DP_LLM_SELECT_PREPARATION.md` sets out
the preparation and the column descriptions given to the selector;
`LLM_SELECT_POOL_AUDIT.md` audits the pool contents.
