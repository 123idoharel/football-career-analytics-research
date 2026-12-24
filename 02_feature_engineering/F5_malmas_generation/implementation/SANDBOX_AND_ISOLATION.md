# Sandbox hardening and what it is NOT

2026-12-20. Written after four escape routes were found open by measurement,
closed, and re-tested. It separates two things that are easy to conflate:
**closing the routes we found** and **process-level isolation**. Only the
first has been done.

---

## 1. What was actually open, measured

All four were measured on the real restricted path (`CompiledCandidate._execute`,
which installs the `SAFE_BUILTINS` namespace), not on a reconstruction:

| route | before | why the existing guard missed it |
|---|---|---|
| `pd.read_csv("<any path>")` | **ran** | not a dunder, not a forbidden builtin, not an import |
| `pd.read_pickle("<any path>")` | **ran** | same -- and pickle deserialisation *is* code execution |
| `getattr(x, "__cla" + "ss__")` ... | **ran**, 811 subclasses of `object` | the AST guard inspects `ast.Attribute` nodes; a computed string is not one |
| the same walk, searching for `Popen` | **ran**, found it | as above |

The `object` builtin had been withheld from `SAFE_BUILTINS` as a security
measure. It was not one: the third row above reaches `object` **without it**,
from an empty tuple literal and `getattr` alone. Withholding it blocked no
escape and did break real candidates -- two of the fourteen definitions in the
paid `p1c` run used `pd.Series(..., dtype=object)` and died with
`NameError: name 'object' is not defined`. It is now available again.

## 2. What closes them now -- four layers

1. **Static, on the AST.** `FORBIDDEN_ATTRS` rejects every pandas/numpy reader
   and writer (`read_csv`, `read_pickle`, `to_csv`, `np.load`, `memmap`, ...)
   wherever the name appears as an identifier or attribute. The existing dunder
   and forbidden-builtin checks are unchanged.
2. **Dynamic, at the call.** `getattr`, `hasattr` and `setattr` in the
   restricted namespace are guarded: they inspect the string that actually
   arrives, so `"read_" + "csv"` and `"__cla" + "ss__"` are refused. This is the
   layer a literal-string blocklist cannot provide.
3. **Module proxy.** `pd` and `np` are `_SafeModule` wrappers that refuse the
   same names. Generated code always writes its own `import pandas as pd`, which
   would shadow a proxy placed only in the globals -- so the *import itself* is
   guarded and hands back the proxy. `from pandas import read_csv` therefore
   also fails.
4. **Restricted builtins.** Unchanged: no `open`, `eval`, `exec`, `compile`,
   `globals`, `locals`, `vars`, `input`; imports limited to pandas, numpy, math.

Re-tested: all seven payloads blocked, `dtype=object` runs again, and **all 17
definitions from the live run still compile, 0 rejected**. The point of that
last number is that the hardening did not buy safety by breaking real work.

---

## 3. This is NOT process-level isolation

Say plainly what the mechanism is: **a language-level denylist plus a restricted
namespace, inside the same interpreter that runs the pilot.**

- Candidates execute **in-process** by default (`CompiledCandidate._execute`),
  in the interpreter that holds the Anthropic client object in memory.
- There is **no OS-level boundary**: no separate user account, no container, no
  seccomp filter, no chroot or filesystem jail, no network namespace, no
  resource cgroup. A candidate that achieved arbitrary code execution would hold
  the privileges of the user running the pilot.
- **`execute_isolated()` -- CORRECTED 2026-12-20.** It previously ran the
  candidate as an ordinary module with the **full builtins**, so `open`,
  `__import__` and the whole introspection surface were available on that path.
  Two facts about it, both now verified:
  - **Nothing in production ever routed there.** Upstream invokes the compiled
    candidate inside its own control flow, so `CompiledCandidate.__call__` is
    the only route a real candidate takes. The sole caller is `t03`, for the
    wall-clock timeout test. The old docstring claimed it also served
    "candidates whose static analysis flags them as expensive"; that was never
    true and has been corrected in place.
  - It is fixed regardless, because **a second execution route with weaker
    rules is a hole whether or not anything currently walks through it.**

  Both paths now build their namespace from **one function**,
  `build_restricted_namespace()`, so they cannot drift apart. The isolated path
  additionally runs the static checks on the source first, compiles into the
  restricted namespace instead of importing the candidate as a module, and
  gives the child a scrubbed environment plus `-I`. Verified: `open()`,
  `pd.read_csv` and a computed dunder are all blocked there, and legitimate
  code still runs.

**The remaining limitation, stated exactly.** Every execution path now enforces
the same language-level rules, but a language-level boundary is what they are.
A candidate that found a way to arbitrary execution would run as the user, with
their filesystem and network. What is NOT present, and would be the structural
answer: a separate OS user or container, a read-only filesystem view, a network
namespace, a seccomp filter, and a resource cgroup. The in-process path also
shares an address space with the API client object (section 4).

The honest summary: the routes that were found are closed, the classes they
belong to are closed with them, and the two paths now agree. That is not the same as a proof that no route
exists, and a denylist never is.

---

## 4. Credentials

This part is structural rather than best-effort, and it is the strongest of the
three protections.

- The key is supplied as `MALMAS_ANTHROPIC_API_KEY` (a dedicated variable) or
  through a hidden prompt. `resolve_api_key()` **pops** it from `os.environ`
  the moment it is read, so it is **not in the environment while any candidate
  executes**. Asserted in `t03`, not assumed.
- It is passed explicitly to `anthropic.Anthropic(api_key=...)`. The SDK's own
  environment fallback is never relied on.
- `ANTHROPIC_API_KEY` is never read, set or modified, so Claude Code's own
  authentication is untouched. A startup assertion
  (`no_global_anthropic_key_set`) checks this before a run begins.
- Child processes receive `scrubbed_env()`, with every credential removed.
- Logs and manifests record a key *fingerprint* only. `t12` asserts the key
  never appears in a request body.

**Residual:** the key necessarily lives in process memory, inside the client
object, for the duration of the run. In-process code achieving arbitrary
execution could in principle reach it. The routes that would allow that are
closed; **process isolation is the structural answer and has not been built.**

## 5. Prohibited data

- Upstream is handed a frame containing **only permitted inputs** plus one
  designated placeholder target, so no real target is reachable by name.
- `InputBoundary` enforces permission per column at execution;
  `RecordingFrame` logs every read; `_enforce_boundary` refuses a prohibited
  column after the fact as well.
- Test rows are never present in the development frame -- `t08` asserts this
  for all 32 cells.

**Residual:** the underlying datasets exist on disk, and the protection against
reading them directly is the filesystem denylist in section 2, not a filesystem
boundary.

## 6. Filesystem

- Every pandas and numpy reader/writer is refused statically, dynamically and
  on the module proxy (section 2). `open` is a forbidden builtin.
- Verified: `pd.read_csv`, `pd.read_pickle`, `df.to_csv`, `np.load`, the
  re-imported-pandas route and `from pandas import read_csv` are all blocked.

**Residual, stated plainly:** this is a **denylist**. `FORBIDDEN_ATTRS`
enumerates the I/O entry points of pandas and numpy that are known and
plausible; a function that touches the filesystem and is not on that list would
not be caught by layers 1-3. An allowlist of permitted pandas attributes would
be stronger and would also be far more likely to break legitimate feature code;
it was not attempted, and changing it now would be a methodological change.

---

## 7. What would actually close the residuals

Not proposed, not built -- recorded so the limitation is not mistaken for a
plan:

1. Run every candidate in a subprocess **with** the restricted namespace, a
   scrubbed environment, a read-only working directory and no network.
2. Drop privileges or use an OS sandbox for that subprocess.
3. Replace the I/O denylist with an allowlist of permitted pandas/numpy names.

Each is a methodological change to an approved mechanism and none is required
to run the pilot, whose generated code comes from a non-adversarial model and
is recorded in full for review.


## The I/O blocklist and local variable names (2026-12-21)

A name in `FORBIDDEN_ATTRS` is rejected when it is an **attribute**
(`np.save`, `df.to_csv`), when it was **imported**
(`from pandas import read_csv`), or when it is **not locally bound**. A name
the module bound itself is allowed.

The reason is concrete: `save` is the central goalkeeping statistic in this
study, and `save = _slot_matrix(df, "Save rate, %")` was being rejected as
though it were `np.save`. `load` has the same problem for workload. Of the 53
blocked names, four are plausible football identifiers.

Nothing was weakened. The bare-name check was load-bearing for the import
route, so imported names are still rejected -- including
`from numpy import save as save` and an import that is later shadowed. 17/17
probes cover both directions.

## Population statistics refuse rather than leak (2026-12-21)

An operation that cannot be replayed against the fit rows alone now raises
`PopulationLeakRefused`. Previously it fell through to pandas, which pools
every row in the frame -- during fold evaluation, the validation rows included.
Measured: 46 columns across the 9 affected pilot definitions differ between the
replayed and the pooled computation.
