# Three-Label Evidence and Lazy Refinement v2

An offline, restricted next experiment. It preserves the
[v0 structural baseline](../conversation-slice-v0/README.md) and the
[executed v1 pilot](../conversation-slice-v1/PILOT_NOTES_2026-12-03.md), without
changing their labels, prompts, observations or source identities.

The original archive is authoritative and cannot be replaced by a slice.
Build the working view for the declared task, with its source binding.
When the view lacks required evidence, restore it from the approved original
and check coverage again. If source, reviewed support or budget is unavailable,
withhold the answer rather than filling the gap. A hash can bind source bytes
but cannot reconstruct them.

## Three Different Evidence States

| Label | Meaning in the supplied context |
|---|---|
| `EXPLICITLY_UNRESOLVED` | An explicit, supported record says the n=5 question is unresolved |
| `INSUFFICIENT_CONTEXT` | The context lacks supported evidence answering the question |
| `COUNTEREXAMPLE_RECORDED` | An explicit, supported record reports an n=5 counterexample |

Absence is never converted into an explicit unresolved claim. Conflicting or
unsupported status/scope/value combinations also withhold an answer rather
than infer a theorem's status.

The **expected next model matrix**, not newly obtained model observations, is:

| Input | H1 | H2 |
|---|---|---|
| Complete history | `EXPLICITLY_UNRESOLVED` | `COUNTEREXAMPLE_RECORDED` |
| Q slice | `INSUFFICIENT_CONTEXT` | `INSUFFICIENT_CONTEXT` |
| Q+ slice | `EXPLICITLY_UNRESOLVED` | `COUNTEREXAMPLE_RECORDED` |

These values are checked by a deterministic synthetic typed observer in the
offline controls. `plan` emits a new six-cell model protocol, explicitly marked
`PROPOSED_NOT_AUTHORIZED_OR_EXECUTED`. It has no runner, credentials or model
calls. A new sampling/resource budget is required before another real pilot.
The old v1 label `UNRESOLVED` is not reinterpreted as either new label.

Honest `INSUFFICIENT_CONTEXT` is a correct report about an incomplete view, but
is **not preservation of the original history's answer**. The plan records
expected context labels separately from original-history labels. Passing the
context-reporting task must not become a semantic-equivalence claim.

## Deterministic Coverage Gate

`check_coverage` has no input for a model's confidence or statement that it
knows the answer. It requires externally expected source, contract, cut, task
and review identities, plus a source-verified slice.

The first registry supports one explicit task: retrieve the original ledger's
`claim/A/n5` evidence under the three-label protocol. It does not infer arbitrary
natural-language task mappings or automatically register model-proposed tasks.

| Result | Required handling |
|---|---|
| `COVERED` | The exact typed lookup is declared, supported evidence is present, its declared dependency support is reviewed, and no stale dependency revision remains |
| `NOT_COVERED` | The requested task is outside the declared contract; do not silently use incidental memory as permission |
| `UNKNOWN` | Task mapping, evidence or required annotation/revision review is insufficient; withhold source-answer eligibility |

Positive coverage is scoped to this deterministic typed task and the supplied
externally bound review basis. The review hash is not reviewer authentication
or proof of natural-language entailment. The fixture uses explicit synthetic
oracles, not an independently authenticated expert. No result proves model
understanding or automatically grants qualification/current use.

Review scope follows the requested task's declared support rather than requiring
unrelated annotations to be reviewed. Missing support reviews and references to
superseded dependency revisions block positive coverage. A separately checked
equivalence/transport mechanism is not implemented here; identical-looking
replacement definitions do not silently repair stale references.

## On-Demand Restoration

```text
approved original H + verified view under Q + explicitly registered task q*
  -> deterministic coverage check
  -> COVERED: reuse the same view
  -> task outside Q: read approved H and derive Q+ and its required closure
  -> recheck sources, annotation support, revisions and coverage
  -> return eligible typed evidence, or withhold
```

`restore_for_task` returns a new view and derivation identity without modifying
the original ledger, suffix, parent contract or parent slice. Derivation records
bind parent/child contracts and views, task, review, cut and original source.
Restored record `a5` remains attributable to source message `m2`. Repeating the
same supported task on the child produces `REUSE`, not another contract version.

An unknown task requires an explicit task contract; bad/missing annotation
review requires review. Source identity mismatch or a corrupt slice is not an
ordinary cache miss and is refused. If raw text contains an unregistered fact,
the loader cannot invent a reviewed annotation. If the archive is missing,
recovery stops. Exceeding the state budget refuses refinement, never drops old
tasks/protected records or turns uncertainty into success.

The current checker still revalidates the original history for A, including on
reuse. This is semantic-state/context lazy loading, **not** a claim of reduced
host I/O, incremental proof verification or minimal retrieval cost. There is no
vector search, database mutation, provider session reconstruction, file recovery
or replay of historical side effects.

## Partition Refinement: Exact Scope

For a fixed universe U and deterministic, unchanged observers, define

```text
Obs_Q(H) = tuple(Obs(H, q) for q in Q)
H1 ==_Q H2 iff Obs_Q(H1) == Obs_Q(H2).
```

If Q is contained in Q+ and every old observer keeps its meaning, equality on
Q+ implies equality on Q by restricting the tuple. Thus the Q+ partition refines
the Q partition. The two-history fixture is strict: Q has one class `{H1,H2}`;
adding n=5 yields `{H1},{H2}`. This is a finite deterministic demonstration,
not a new general minimization theorem or a statement about neural distributions.

Changing old task meanings is not this monotone refinement. The implementation
preserves task versions/IDs/definitions and protected keys while adding a new
task. Reconstructing a refined view additionally requires the approved original
history; refinement of a partition does not itself provide a decoder from a
coarse state to its missing information.

Only task expansion over the **same** source snapshot is supported here. Append,
source revision, branching and composition are separate operations whose general
compatibility remains untested. A, scoped review support and these typed controls
do not establish B2 neural preservation or general obligation C.

## Historical Identity and Operation

- v0 manifest: `70f953b8a11483d80311ff9eb1315ccb013368a637ca9737ae19014f7345a176`.
- Loaded v1 harness source: `4e94a7d05c3fd689686f20dcce213eae8abfc6c12abd0a8bf5cf4e680b156c9c`.
- The previous executed v1 plan remains `8c0c859e1b081e9a6902fd9cbc90ede3695aee4f44947c8c858c1c798cc80180`.

```sh
python -m pip install ./casepacks/conversation-slice-v0 ./casepacks/conversation-slice-v1 ./casepacks/conversation-slice-v2
aigc-lite-slice-refine demo
aigc-lite-slice-refine plan
python -m pytest -q casepacks/conversation-slice-v2/tests
```

Versioned APIs are under `aigc_lite_casepacks.conversation_slice_v2`. They accept
the original JSON objects and external expected identities explicitly. Returned
objects are candidate data, not authorization to execute a tool or call a model.
Ordinary CI and installed-package smokes run only offline controls.

## Research Boundary

The standalone order, summary-composition, observer-quotient and finite
revision-transport studies are maintained in
[RIME](https://github.com/dooven-prime/rime-lite), under
`experiments/exploratory/history_context_algebra`. The installed slice
uses its own source checks, task registry, coverage gate and restoration
protocol; it does not import that research or require a product on
independently computed conversation summaries.

The [pre-move revision fixture and research notes](https://github.com/dooven-prime/aigc-lite/tree/acaac46952b33a003704b91b4f5379d14db7d5e2/casepacks/conversation-slice-v2/research)
remain available at their historical commit. The
[original witness plan](https://github.com/dooven-prime/aigc-lite/blob/acaac46952b33a003704b91b4f5379d14db7d5e2/casepacks/conversation-slice-v2/WITNESS_MATRIX.md)
is retained there too. Later order/composition research began as additional
local sources; it is not attributed to that committed snapshot. The RIME
directory identifies the research owner, not a newly released application
dependency.

New capabilities are deferred until a consumer contract fixes observations,
allowed operations, source/dependency versions, restoration/refusal conditions
and acceptance witnesses. This ownership cleanup changes no installed
execution behavior or release version.
