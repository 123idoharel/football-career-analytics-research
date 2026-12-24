> **[SUPERSEDED 2026-12-20 by `REVISED_CONFIGURATION.md`]** The v3.2 optimisation package changed the
> configuration this proposal assumes (`effort=low`, 200 trees, the per-field mandate removed, parallel
> fold fitting). **The revised pilot protocol, its three cells and the readiness criteria now live in
> `REVISED_CONFIGURATION.md` §5-§6.** The stage caps and the $2.00 / 200-call ceiling are unchanged.
> The cost figures below are superseded again: the current projection is **$5.41-$19.26 across 32
> runs**, the band being the unknown number of calls a complete cell takes -- a quantity no run has ever
> established. This document is kept for the reasoning behind the pilot's design.

> **[REVISED 2026-12-20, after pilot run 1]** Run 1 was interrupted at 10.6 minutes having spent
> $0.1725 and evaluated 30 candidates. It exposed seven defects (12-18) and answered pilot
> question 7b, which made plan §10.4 a requirement; all are now fixed and validated offline.
> **Two figures below are superseded:** the expected cost is **~$0.55, not $0.14** (thinking
> tokens bill as output and were 78% of output), and the 32-run projection is **~$8.60, not
> $2.33**. The **$2.00 ceiling and the per-stage caps are unchanged and still sufficient.**
> The corrected pilot writes to **`p1b`/`p2b`/`p3b`**, so run 1 is preserved untouched.
> See `PILOT_RUN_01_DIAGNOSIS.md`.

# The pilot — scope, consumption, compute and spending ceiling

**For approval before the API key is supplied.** Nothing in this document has been executed against the
API. Every figure is measured or derived from a measurement, and the basis of each is stated.

---

## 1. What the pilot runs

| | cell | dev rows | eval rows | targets | rounds × agents | candidates | role |
|---|---|---:|---:|---:|---|---:|---|
| **P1** | `classification_A / MID / single` | 553 | 553 | 1 | 4 × 6 | 48 | the closest thing in the study to an **unmodified** MALMAS run — one target, three classes, no slot axis. A divergence here points at the adapter, not at the data |
| **P2** | `destination_performance / GK / multi` | 3,461 | 3,461 | 6 | 4 × 6 | 48 | exercises **every adaptation at once** — multi-target, five slots with 28%–65% season absence, metric-level absence, the competitive context, real datetime columns — and is still cheap |
| **P3** | `market_value / DEF / multi` | 61,241 | **20,000** | 3 | 1 × 1 | 4 | the **bounded** benchmark on the largest cell in the study (plan §13.2): one round, one agent, fixed candidates, no memory or Router activity. **Its features are discarded**; it exists to measure runtime at scale and the realised stratum shares of the approved ~20,000 sample |

P1 and P2 run the full approved configuration: `Nround=4`, six agents, `min_effective=2`,
`long_memory_feature_num=4`, hybrid Router with `use_llm=False`, 5 folds, **uncapped candidates**,
complete development population, **Configuration B**.

---

## 2. Expected consumption

| | P1 | P2 | P3 | **total** |
|---|---:|---:|---:|---:|
| API calls | 76 | 76 | 4 | **156** |
| input tokens | ~351k | ~271k | ~67k | **~689k** |
| output tokens | 68,400 | 68,400 | 3,600 | **~140k** |
| **cost** | $0.072 | $0.064 | $0.004 | **$0.14** |
| model fits | 260 | 1,560 | 75 | **1,895** |
| **compute** | 0.36 h | 0.72 h | 0.38 h | **~1.5 h** |

**Basis.** Calls are `rounds × agents × 3` (one generation, one code, one memory) plus one global
summary per round. Input tokens are the **measured** payload bytes per cell at 4 bytes per token,
**inflated 30%** for this model's newer tokenizer. Output is budgeted at 900 tokens per call. Pricing is
the published **$0.10 / $0.50 per million tokens**; the largest payload is ~14k tokens, so the >100K
tier never applies. Compute is derived from a **measured** per-fit benchmark on these exact cells,
multiplied by an end-to-end overhead factor of **1.96×** that was itself measured on complete offline
runs: two full runs on the P1 cell took **415.8 s and 429.7 s for 130 model fits**, i.e. 3.20–3.31 s per
fit against 1.63 s predicted in isolation — **1.96× to 2.03×**. The lower end is used; at the upper end
every projection here rises by about 3.5%.

---

## 3. The spending ceiling I am asking you to approve

**Hard, enforced by the runner, and terminating — not advisory.** A run that reaches any of these stops;
it does not warn and continue.

| control | value | why that number |
|---|---:|---|
| `--max-calls` | **390** | 2.5× expected. Upstream may retry a code generation up to three times per agent-round, so the realistic worst case is well above the expected 156 |
| `--max-spend-usd` | **2.00** | **~14× expected.** The absolute worst case — every repair attempt firing on every call and every response running to the full 8,000-token output limit — is **$1.73**, so $2.00 cannot be exceeded by any behaviour of the loop |
| `--max-calls-per-agent-round` | **12** | 3 are expected (generation, code, memory). 12 bounds upstream's unbounded repair loop without rejecting legitimate retries |

**The run cannot spend more than $2.00.** The budget is checked **before** every request, the spend is
accumulated from each response's own reported token usage, and exhaustion raises an exception derived
from `BaseException` so that it passes upstream's three `except Exception` handlers rather than being
swallowed into an infinite retry.

---

## 4. The one-command launcher — `run_pilot.ps1`

**Approved 2026-12-19.** A single standalone PowerShell script runs the whole approved pilot: it asks for
the key once, runs P1, P2 and P3 in order, stops on the first failure without retrying anything paid,
runs the analysis only if all three completed, and clears the credential in a `finally` block that also
catches Ctrl-C.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\research\academic_research\full_research\feature_engineering\stage_03_advanced\implementation\run_pilot.ps1"
```

Add `-DryRunOnly` to prove readiness without being asked for a key and without spending anything.
`-MaxTotalSpendUsd` overrides the script-level aggregate cap, which defaults to **$2.00**.

**What it does, in order:**

| step | what | spends? |
|---|---|---|
| 1 | locates `python`, prints the model and the caps, notes whether `ANTHROPIC_API_KEY` is set (it is never read either way) | no |
| 2 | `--dry-run` for **all three stages** — binding, prompt staging and the 11 startup assertions. **Exits before asking for a key if any stage is not ready** | no |
| 3 | asks for the key once, hidden; rejects anything not starting `sk-`; sets it **process-scoped only** | no |
| 4 | P1, then P2, then P3 — each with its own ceiling. Before each stage it checks that the stage's ceiling cannot take the running total past the aggregate cap | **yes** |
| 5 | on a non-zero exit: prints where the partial manifest, spend and candidates are, and **stops**. Later stages are paid and are not started; nothing is retried | no |
| 6 | the analysis, only if all three completed | no |
| 7 | `finally`: clears `MALMAS_ANTHROPIC_API_KEY` and says so; warns if it could not | no |
| 8 | a summary: elapsed, total spend against the ceiling, per-stage status, and every output path | no |

**Three cells are hard-coded in the script.** Nothing in it enumerates the cell inventory, so it cannot
start a production run; editing that list would be a methodological change.

## 5. The same thing by hand, if you prefer

**Step 1 — set the key for this terminal session only.** Run this in PowerShell. It sets a
process-scoped variable, not a user or machine variable: closing the window discards it, and it is
never written to disk, to any profile, or to the project.

```powershell
$env:MALMAS_ANTHROPIC_API_KEY = (Read-Host -AsSecureString -Prompt "MALMAS Anthropic API key" |
    ForEach-Object { [Runtime.InteropServices.Marshal]::PtrToStringAuto(
        [Runtime.InteropServices.Marshal]::SecureStringToBSTR($_)) })
```

The key is typed hidden and never echoed. **It does not touch `ANTHROPIC_API_KEY`**, so Claude Code's
own authentication and billing are untouched.

**Precisely what is and is not guaranteed** — stated exactly, because an earlier draft of this document
overstated it:

- The runner **never reads `ANTHROPIC_API_KEY`**. It reads `MALMAS_ANTHROPIC_API_KEY`, or prompts.
- The key is **passed explicitly** as `anthropic.Anthropic(api_key=...)`, so the SDK's own environment
  fallback is never reached. A missing MALMAS key is an error, never a silent fallback to your key.
- `MALMAS_ANTHROPIC_API_KEY` is **deleted from the environment the moment it is read**, so no child
  process can inherit it, and any subprocess is launched with a scrubbed environment besides.
- The runner **refuses to run if the MALMAS key is also set as `ANTHROPIC_API_KEY`** — that is, if the
  same key would be funding both. It does **not** refuse merely because `ANTHROPIC_API_KEY` is set to
  something else, because your Claude Code authentication is legitimately separate and blocking on it
  would be wrong.
- Nothing is written anywhere. The manifest records only `sha256(key)[:8]`.

**Step 1b — confirm the key reached the process and nothing else did** (optional, no call, no cost):

```powershell
python -X utf8 -I -c "from malmas_adapter.llm import resolve_api_key, key_fingerprint, ENV_VAR; import os; k=resolve_api_key(allow_prompt=False); print('read', len(k), 'chars, fingerprint', key_fingerprint(), '| env var after read:', 'popped' if not os.environ.get(ENV_VAR) else 'STILL SET')"
```

Verified on 2026-12-19 with a fake key: the variable reaches the process, the key is read, **the
variable is popped immediately**, the fingerprint is recorded, `ANTHROPIC_API_KEY` is **not set at all
on this machine** (Claude Code does not authenticate through it), and a scrubbed child environment
carries nothing. Note that this consumes the variable, so run step 1 again before step 3.

**Step 2 — prove each command is ready, without spending anything.** Append `--dry-run` to any of the
commands below: it binds, stages the prompts, runs the 11 startup assertions and stops. It never asks
for a key and never makes a call. All three were verified this way on 2026-12-19 — 11 checks, 0 failed.

**Step 3 — run the three pilot stages.**

```powershell
Set-Location "C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\research\academic_research\full_research\feature_engineering\stage_03_advanced\implementation"

python -X utf8 -I run_malmas.py --cell classification_A/MID/single --tag p1 --live --rounds 4 --max-calls 100 --max-spend-usd 0.60
python -X utf8 -I run_malmas.py --cell destination_performance/GK/multi --tag p2 --live --rounds 4 --depth 5 --max-calls 100 --max-spend-usd 0.60
python -X utf8 -I run_malmas.py --cell market_value/DEF/multi --tag p3 --live --rounds 1 --depth 5 --agents unaryfeature --max-calls 20 --max-spend-usd 0.20
```

Each stage carries its own ceiling, so no single run can consume the whole budget. The three ceilings
sum to **$1.40**, inside the $2.00 total.

**Step 4 — clear the key when you are done.**

```powershell
Remove-Item Env:\MALMAS_ANTHROPIC_API_KEY
```

> **If you prefer not to set a variable at all**, omit step 1 entirely: each run will prompt for the key
> on its own hidden input line. The variable only saves retyping it three times.

**What the runner refuses to do.** `--live` will not start without **both** `--max-calls` and
`--max-spend-usd`. It will not start if any startup assertion fails — upstream digests, the eight
bindings, the input boundary, the dataset digest against the shared inventory, an empty run directory,
or the path-length check. It never writes the key anywhere; the manifest records only
`sha256(key)[:8]`.

---

## 5. What the pilot is expected to establish

The twelve questions are plan §13.3. Three have already been answered **offline**, so the live run is
confirmation rather than discovery:

| | question | status |
|---|---|---|
| 1 | integration — all eight bindings, our prompts, the zero-row test frame, the test rows never opened | **answered offline** (`t01`, `t02`, `t08`): 8/8 bindings, 12/12 short-circuits, 0 test rows read |
| 11 | memory, feedback and termination | **answered offline** (`t02`, `t05`): conceptual summaries from round 2, Router history moving, a budget of 1 abandoning agent-rounds cleanly with the run still completing |
| 7a | the seeded negative guards fire | **answered offline** (`t03`): 7/7 of the battery, including identity, structural metadata and outcome-period reads |
| 2 | do agents reference only real, permitted columns, and do they use the slot contract? | **needs the live model** |
| 3 | adaptive historical reductions, or slot-1 defaults? And does the §6.5 paragraph help or cause convergence? | **needs the live model** |
| 4 | does the multi-target aggregate collapse onto one target? | **needs the live model** (P2) |
| 5 | the relative versus sd-normalised regression gain | both are already computed and recorded per candidate; needs real candidates |
| 6 | Configuration A versus B on the same candidate set, and agent diversity | **needs the live model** (P2) |
| 7b | how many candidates depend on more than one row, and with which primitives | recorded per candidate from the first run; **needs real candidates** — this is what decides whether plan §10.4 is built at all |
| 8 | the candidate budget (**D14**) | from the realised yield and acceptance rate |
| 9 | runtime at scale and the realised stratum shares | P3 |
| 10 | calls, tokens and cost, with and without prompt caching | the per-call log |
| 12 | feasibility for all 32 | extrapolation against §6 below |

**One measurement from the offline work that the pilot should confirm or overturn.** On a 553-row cell,
a planted **pure-noise** candidate scored a positive gain and would have been *accepted* under the
preserved rule `gain > 0`. That is the published rule behaving as published — it has no threshold — and
it is not this plan's to change. But it means **acceptance is permissive on small cells, and the
downstream selection stage is what filters.** Pilot question 8 should report the acceptance rate against
this baseline expectation rather than treating a high rate as evidence of quality.

---

## 6. What this implies for the 32 production runs

Projected from the same measurements, for context only — **the production runs remain out of scope until
the pilot is approved.**

| | measured projection |
|---|---|
| API calls | **2,432** |
| input / output tokens | 12.3M / 2.2M |
| **total API cost** | **$2.33**, without prompt caching |
| **total compute** | **82.6 hours** (~3.4 days, one machine, sequential) |
| the same runs under **Configuration A** | **~481 hours** — Configuration A costs **4.2×–6.1× more per model fit**, measured on real cells |

That last row is worth recording: **D13 (Configuration B) was approved on an arithmetic argument about
input counts; it is now supported by a direct measurement of what the alternative would cost.**
