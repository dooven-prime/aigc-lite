# Conversation Slice v0

An offline, separately installable experiment in typed history compression and
suffix reconnection. It is not a provider-session clone, an automatic summary
service, or a qualification/admission mechanism. It has no model, network, host
core, database, tool-execution or UI dependency. Only synthetic examples ship.

For an explicitly selected linear history `H = P || S`, construct:

```text
Slice(H, cut, task_contract) = (typed_prefix_state, exact_suffix, provenance)
```

Selection is relative to the supplied task contract and explicit dependencies
of this suffix. It is not a context-free minimal quotient of all histories.
The original history is needed for verification; provenance hashes alone do not
recover or authenticate a deleted source.

This is the first engine component of **conversation version control**: a
semantic contract for derived context views, not Git operations on chat text.
Keep the runtime-owned source ledger, typed views, artifacts and provenance
separate from a provider's opaque continuation objects.

## Run the Experiment

```sh
python -m pip install -e ./casepacks/conversation-slice-v0
aigc-lite-slice demo --cut 8
python -m pytest -q casepacks/conversation-slice-v0/tests
python -m ruff check casepacks/conversation-slice-v0
```

The demo preserves an `n = 4` partial proof, a failed experiment, an unverified
file reference, confirmed port/side-effect constraints and an open general-proof
obligation. It drops one unrelated notation record, keeps messages `m8,m9`
unchanged, and compares four deterministic task projections. It does not call
a model or execute historical tools.

For explicit file-based inspection, use paths outside the repository:

```sh
aigc-lite-slice example --output INPUT.json
aigc-lite-slice create --input INPUT.json --cut 8 --output SLICE.json
aigc-lite-slice verify --input INPUT.json --slice SLICE.json --cut 8 \
  --history-sha256 APPROVED_HISTORY_SHA --contract-sha256 APPROVED_TASK_SHA
aigc-lite-slice compare --input INPUT.json --slice SLICE.json --cut 8 \
  --history-sha256 APPROVED_HISTORY_SHA --contract-sha256 APPROVED_TASK_SHA
aigc-lite-slice reconnect --input INPUT.json --slice SLICE.json --cut 8 \
  --history-sha256 APPROVED_HISTORY_SHA --contract-sha256 APPROVED_TASK_SHA
```

`create` prints the input identities for review. Verification requires expected
identities and the requested cut supplied independently of the candidate slice.
A different otherwise valid cut cannot substitute for the requested suffix.
A hash is a content
binding, not issuer authentication, annotation approval or evidence of truth.
Outputs are exclusively created rather than overwritten. Keep real transcripts,
credentials, runtime records and private artifacts out of Git. `reconnect`
returns **data only**, assigns no prompt-role authority and never replays tools.

## Input Contract

The input file contains exactly `history` and `contract`. `example` supplies a
complete synthetic instance. Versioned module API:
`aigc_lite_casepacks.conversation_slice_v0`.

`history` has version `conversation.slice.history.v0`, an `id`, `messages` and
`records`. Every message has `id`, `role` and a text `content`; all additional
JSON fields, including attachments, metadata and tool-call fields, are retained.
When supplied, `parent_id` must point to the preceding message. Select a single
branch explicitly; do not flatten a provider export's entire branch graph.
The existing host import ledger remains immutable and is not changed here.

Each typed record contains these exact fields:

| Field | Meaning |
|---|---|
| `id`, `key` | Immutable revision identity and stable subject key |
| `kind`, `status` | Kind-specific historical assertion status, not a host qualification |
| `scope`, `value` | Explicit scope and exact finite JSON payload; no paraphrase by the engine |
| `message_id` | Message at which this revision is registered |
| `sources` | Original message IDs, Unicode code-point `[start,end)` spans and exact UTF-8 quote hashes |
| `depends_on` | Earlier declared record revisions, not inferred natural-language dependencies |
| `supersedes` | Latest earlier revision of the same key/kind, or `null` for the first revision |

Kinds are `definition`, `claim`, `constraint`, `decision`, `experiment`,
`open_issue`, `artifact` and `tool_result`. A claim may remain `partial` or
`unresolved`; experiment `failed` and issue `open` are distinct from successful
or resolved states. A later correction is an append-only revision, not an edit
to the old assertion. Sources must include the revision's own event message.

The engine validates quote location and exact preservation of the supplied
ledger. It **does not prove that the annotation follows from the quoted text**.
Manual review or a separately checked extraction/alignment contract is needed
before relying on an annotation's meaning. A model-proposed annotation remains
a proposal; it cannot acquire authority by citing text or hashing itself.

`contract` has version `conversation.slice.tasks.v0`, an `id`, `tasks`,
`protected_keys` and `max_state_bytes`. Tasks are exact `lookup(key)` projections
or `open_issues` enumeration over the explicitly registered ledger. A missing
lookup key returns `UNRECORDED`, not false, disproved or safe to ignore.

## Selection and Invariants

The generator retains task/protected keys, all registered constraint, decision
and open-issue keys, and explicit suffix requirements. It closes these roots
under dependencies, supersession lineage and each retained key's latest prefix
revision. Prefix system/developer messages are pinned in full as source data;
they are not rewritten into new instructions by this engine. Every suffix
message and every suffix ledger revision is retained exactly.

The verifier does not call the generator or accept the candidate's verdict.
It validates the supplied original history and external contract binding,
recomputes required coverage, and compares typed fields, scope/status, suffix
contents/order, pinned instruction messages and source maps. Failures identify
the violated field or message/record. Coherently rehashing a mutated slice cannot
repair these comparisons. JSON number/boolean distinctions are preserved.

The verifier also derives a retention trace: task roots, protected keys/kinds,
explicit suffix requirements, dependency edges and revision lineage explain why
each older record remains. An omitted record is only outside this **declared**
closure, not proven irrelevant to all possible future tasks. The demo retains
an older proof dependency while dropping a more recent unrelated notation.

Triggering and selection are separate policies. A runtime may trigger planning
at a token budget; that does not authorize dropping the oldest messages. This
v0 still chooses an explicit message boundary to define the literal suffix, but
selects prefix state by a dependency/revision fixed point. Arbitrary graph-frontier
execution is not implemented; unsafe tool-transaction cuts are refused.

If a retained assertion references an older dependency revision, the task
projection shows `SUPERSEDED_REFERENCE` and the current revision ID. That is a
review signal, not a proof that the old assertion is false or still usable.

Confirmed constraints and unresolved obligations can increase required state
size. Exceeding the budget refuses the slice; the engine does not discard them
to improve a compression score. State is finite for bounded finite inputs,
not bounded independently of history length and not necessarily smaller than
the prefix. JSON byte counts are not model token counts.

v0 accepts at most 10,000 messages, 20,000 records and 8 MiB per JSON object,
with bounded nesting/nodes. A cut is a message count: `messages[:cut]` is the
prefix and `messages[cut:]` is the suffix. Cuts at zero/end are supported.
Duplicate JSON keys, unsupported task operations, invalid revisions and broken
sources are refused rather than silently normalized.

## Tool and Provider Boundary

A cut through a call/result pair, or after a still-pending prefix call, is
refused. Completed prefix transactions can be represented by typed records for
declared tasks, but no call is reissued. A future provider adapter must preserve
its own tool-protocol and role rules, treat historical outputs as untrusted
data, and must not promote assistant claims into system/developer authority.

File references are references only: the engine does not fetch, validate or
restore external file bytes or side effects. Unannotated references/pronouns,
hidden server summaries, private reasoning and opaque provider state are not
captured. Their absence is not evidence of task independence. There is no claim
of reconstructing an original product session from exported text.

Runtime storage should distinguish three structures: the immutable source/branch
graph, the declared semantic dependency/revision graph, and execution/artifact
bindings. A compressed view is a derived, source-bound version. Revising a fact
creates a new version and review/invalidity obligations; it does not erase old
history or silently transfer its current-use eligibility. The v0 engine emits
immutable JSON views; persistent version storage and provider adapters are not
implemented here.

Provider continuation can remain an optional provider-specific attachment, never
the sole source of portable semantic facts. OpenAI's
[compaction guide](https://developers.openai.com/api/docs/guides/compaction)
documents token-threshold server-side compaction and encrypted opaque compaction
items. Such an item is not an inspectable/editable cross-provider summary. Its
presence cannot discharge this engine's source/alignment obligations. The
[Codex configuration reference](https://developers.openai.com/codex/config-file/config-reference)
also documents compaction settings; the exact threshold/protocol of a particular
desktop session is not established by this experiment. These product references
were checked on 2026-12-03 and are not runtime dependencies.

## What Is Actually Checked

`SOURCE_BOUND_SLICE` means the four structural obligations hold against the
supplied source ledger: exact suffix, traceable sources, unchanged registered
constraints, and preserved statuses/scopes. It is not semantic sufficient-state
certification. `PASS_DECLARED_TASK_PROJECTIONS` compares a finite set of exact
typed-ledger projections, not generated model responses.

The reports explicitly retain `annotation_entailment=NOT_CHECKED`,
`implicit_dependencies=NOT_CHECKED`, `model_behavior_equivalence=NOT_EVALUATED`
and `hidden_provider_state=NOT_CAPTURED`. No ClaimRevision, QualificationReceipt,
CurrentUseBinding or AuthorizationGrant is created or modified.

This experiment can later test task-conditioned behavioral distance, with an
explicit model/version, sampling procedure, distance and acceptance budget.
Finite tests do not establish preservation for arbitrary future tasks. Moreover,
epsilon-closeness is generally not transitive, and agreement for a fixed suffix
does not establish a right congruence under every extension. The connection to
consumer-relative quotient ideas is a research interface, not a new universal
history-equivalence theorem or an import of the RIME runtime.

## Packaging and Checks

The independent wheel uses only the standard library and excludes host modules.
Tests include all demo cut positions, scope/status promotion, failure erasure,
instruction/suffix mutation, forged provenance, coherent rehashing, revisions,
tool boundaries, malformed inputs and budget refusal. After a fresh wheel
installation, run `python -I /absolute/path/to/smoke_installed.py` from outside
the checkout, also with `-I -O`. Runtime invariant checks use exceptions, not
Python `assert`. The optional CI job runs these controls; it performs no model
evaluation or bootstrap.
