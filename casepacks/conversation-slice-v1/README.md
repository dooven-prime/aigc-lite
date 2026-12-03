# Conversation Slice Research v1

Two separate experiments follow the locally frozen
[v0 structural engine](../conversation-slice-v0/README.md). Compression ratio is
not the acceptance criterion. This package adds no host authority primitive,
session service, qualification profile or automatic model execution.

## Separate Obligations

| Obligation | Question | Current evidence and boundary |
|---|---|---|
| A. Source preservation | Does the slice preserve the exact source suffix, declared closure and revision/status data? | Frozen v0, 74 structural controls; not an annotation-truth check |
| B1. Annotation validity | Does the typed annotation correctly express the cited source? | Explicit synthetic review oracles and independently bound review scope; agreement is only relative to that supplied oracle |
| B2. Continuation sufficiency | Does a model receiving the correct state preserve the declared future-task behavior? | Separate paired model pilot; not implied by A or B1 |
| C. Evolution compatibility | What relations survive later append, revision, branch and composition operations? | Not evaluated; no unrestricted open-future guarantee |

Passing any row grants none of the later rows. B1 and B2 are different failure
modes within the broader semantic obligation B. An incomplete review, failed
request or unobserved model version cannot be silently promoted into a pass.

## v0 Content Freeze

The packaged `baseline-v0.json` binds all 12 original v0 source/document/test
files by exact LF bytes and SHA-256. The baseline's canonical manifest SHA-256 is
`70f953b8a11483d80311ff9eb1315ccb013368a637ca9737ae19014f7345a176`.
Loaded v0 runtime code is separately checked against its five source entries.
Generated directories excluded from the full source-set check are declared in
the manifest: `__pycache__`, `.pytest_cache`, `build`, `dist`, and `*.egg-info`.
No missing or extra non-excluded source is accepted.

The original v0 files are not edited or rebound by v1. The freeze is a **local
content baseline**, not an issued Git tag, public archive, signed execution
receipt or semantic certificate. The existing
`PASS_DECLARED_TASK_PROJECTIONS` name and deterministic meaning are unchanged.

## Experiment 1: Annotation Review

The negative control starts with correct original text saying that A was proved
only for `n=4`, but an initially incorrect ledger claiming `all n`. The original
quote anchors are intact. The v0 selector/verifier correctly preserves that
incorrect ledger and reports A's structural status.

`audit_annotations` compares the registered fields against a separately supplied,
externally expected review identity. Findings identify annotation revision,
field, expected/observed value and original source spans. Raw-text identity is
separate from annotated-history identity, so changing an annotation does not
masquerade as changing the original conversation.

The curated controls use **declared synthetic oracles**, not independent expert
review or an automatic natural-language entailment theorem. Listed-record-only
reviews expose unreviewed records. A model's review judgment is another observed
answer; it cannot rewrite the oracle or approve its own annotation.

## Experiment 2: Distinguishing Continuation

Two histories share the same `n=4` proof record and literal suffix:

- H1 records `n=5` as unresolved.
- H2 records an `n=5` counterexample in the synthetic example.

The original contract Q asks only for the `n=4` record. Both Q projections agree,
both A checks pass, and the model-visible Q-slice material is byte-identical.
The extension task `q*` asks which evidence is recorded for `n=5`. Its declared
source observations differ. Record `a5`, originating at `m2`, is the omitted
distinction. This is a **finite contract-insufficiency witness**, not a selector
regression or an observed neural behavior by itself.

Q+ adds the `n=5` lookup; the unchanged v0 algorithm then retains `a5` and its
dependency. The two model-visible contexts differ again. Old Q/Q+ identities
and the parent-contract link remain distinct; no result is retrospectively
rebound to the stronger contract.

Do not confuse full slice identity with model-visible observation. Provenance
and history hashes distinguish the archived slices but do not explain a missing
fact to a model without source retrieval. The renderer deliberately withholds
history labels, oracle answers and lineage metadata from model messages. Tools,
source retrieval, provider session objects and historical side effects are off.

## First Real Model Pilot

The reviewed plan has **eight fresh, stateless calls**:

| Family | Cells |
|---|---|
| B1 model-assisted review | Correct annotation and scope-overstated annotation, same original text |
| B2 continuation | H1/H2 each under full history, Q slice and Q+ slice |

The selected operator route is DeepSeek `deepseek-v4-pro`, following the user's
explicit provider change. A MiniMax route is not substituted or probed. Load
only the active credential paired with the explicitly supplied DeepSeek env
file; commented keys and ambient fallback credentials are not read. The runner
does not edit that file or record its secrets.

The request uses Chat Completions, `reasoning_effort="none"`, `temperature=0`,
JSON-object output and at most 512 output tokens, with no tools. These fields
were checked against the
[official DeepSeek API reference](https://api-docs.deepseek.com/api/create-chat-completion)
on 2026-12-03. Requested temperature zero is not an unconditional determinism
claim. Model identity is the provider-returned alias, not verified immutable
weights; actual reported identity is retained and a mismatch stops the pilot.

Limits are eight calls, 300 total seconds, 60 seconds per call, 16 KiB input
JSON per call and 256 KiB response bytes. Each request is clipped to the shared
remaining deadline using cancellable async I/O. There is no retry, alternate
provider/model, increased token budget or automatic continuation after an HTTP,
identity, truncation or resource failure. A 401/429 stops rather than interpreting
missing responses as evidence of semantic failure.

Plans, attempt metadata, responses and summaries are exclusively created in a
new directory **outside Git**. Only final content is retained, not private
reasoning. Records bind source text, annotation ledger, review, contract and
parent revision, cut, slice, renderer/harness source, request payload, model
metadata, runtime dependency versions and output identity. This is local
execution observation, not independent remote attestation or authorization.

Every cell initially has one sample. Such a pilot can exhibit a task-specific
deviation; it cannot estimate a distribution distance, establish causal blame,
prove a universal history quotient, or certify C. Identical input material can
still produce different sampled outputs. Full-history mistakes must be reported
before attributing differences to compression. Later replications need a new
declared budget/plan rather than selective retries of disappointing cells.

## Run

```sh
python -m pip install ./casepacks/conversation-slice-v0 "./casepacks/conversation-slice-v1[model]"
aigc-lite-slice-experiment baseline --source-root casepacks/conversation-slice-v0
aigc-lite-slice-experiment offline
aigc-lite-slice-experiment plan
python -m pytest -q casepacks/conversation-slice-v1/tests
```

After reviewing the plan identity and provider pairing, an explicit operator can
invoke the bounded pilot:

```sh
aigc-lite-slice-experiment run-deepseek --env-file PRIVATE_ENV \
  --output NEW_DIRECTORY_OUTSIDE_GIT --expected-plan-sha256 REVIEWED_PLAN_SHA
```

No network request happens on import, `offline`, `plan`, or ordinary CI. Tests
use `httpx.MockTransport`, are labeled simulated, and never read real credentials.
Source hash checks and installed-package controls do not stand in for real model
observations. No raw run is included in the source package.

The [first pilot note](PILOT_NOTES_2026-12-03.md) summarizes eight actual DeepSeek
observations under the fixed plan, including the H2/Q deviation and Q+ repair.
It is kept separate from the offline structural/review controls and makes no
distributional-equivalence or evolution-compatibility claim.
