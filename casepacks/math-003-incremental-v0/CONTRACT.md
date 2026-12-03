# Math 003 Incremental Qualification Contract v0

2026-12-02. Gate 01 contract specification, not an enabled qualification path.
Normative contract version: `math-003.incremental-qualification.v0`.

Canonical domain-separated contract SHA-256:
`f93e74d6d6bfb48f5510f531307f7909e12d3178b870d46b2f21cc59903b39c4`.
The Gate 01 checker-source SHA-256 is
`780ecaef8f9ff8ca4d80280f766325993043d4608fd60414bd43438ba6f0e6fe`.
These identify this local contract/checker, not an authenticated executor or a
published source commit. Subsequent changes require explicit new identities;
never rebind historical receipts to later code.

## Scope and Host Seam

The initial reference is exactly `OAI-MATH-003-ZETA-7-8`, the 31-file source
inventory at OpenAI/math `adc7f1241b42e322a6451854ab7e4b4c146bf78a`, and
`OAI.riemannZeta_ne_zero_of_seven_eighths_lt_re`. Neither the `11/12` route nor
later source revisions replace it. The original handoff, source hashes,
permitted-axiom configuration and `math.formal.project.v2` remain unchanged.
The strict half-plane, definitions and pole convention require exact non-model
paper-to-Challenge review; compiling the declaration cannot supply that review.

The optional package owns this contract, identity helpers and planning previews.
Future orchestration explicitly supplies immutable Artifact/Attempt/Receipt
payloads; candidate reports may be stored through existing ArtifactService only
after comparing stored bytes. It has no automatic discovery, profile registry,
schema migration or authority transition. The main application never imports it.

`math.formal.project.cache-assisted.v0` and
`math.formal.project.cache-assisted.policy.v0` are reserved identifiers. They
must remain unregistered until operational admission and negative controls are
accepted. Old project receipts are not reinterpreted as cache-assisted receipts.
New result payloads cannot be disguised as `math.project-verification.v1` to
bypass that registration boundary.

## Identities and the Two Graphs

Canonical records use UTF-8 JSON, sorted object keys, compact separators,
`ensure_ascii=false`, `allow_nan=false`. For identity kind `k`:

```text
SHA256("aigc-lite.math-003.incremental.v0\n" || k || "\n" || canonical(record))
```

Kinds are `contract`, `checker`, `graph:semantic`, `graph:build`, and
`correspondence`. The checker identity includes every packaged Python source
by filename and raw-file SHA-256; it is separate from the declarative contract.
The historical source-inventory hash intentionally retains its existing plain
canonical-JSON convention. Never rehash an old identity under the new domain.

Graph envelope fields are `contract_version`, `graph_kind`, `nodes`, `edges`.
Nodes have exactly `id`, `kind`, `revision_sha256`; edges have exactly `source`,
`target`, `relation`. Node revisions refer to independently retrievable payloads,
not a claimed `trusted` flag. Normalize nodes by id, edges by their three fields;
reject duplicate ids/edges, unknown kinds, dangling references and cycles.
Limits are 2,048 nodes and 8,192 edges per graph.

Graph A's domain is `math-003.semantic-graph.v0`: definitions, hypotheses,
observation contracts, obligations, the subject ClaimRevision and dependent
current-use references. Graph B's domain is `math-003.build-graph.v0`: source,
tools, locks, parameters, compilation/export, checkers, Attempts and verification
receipts. Their relation vocabularies remain separate. They must not be merged.

The `math-003.correspondence.v0` envelope binds both normalized graph hashes and
exactly one mapping for each declared claim/proof obligation. This v0 has one
subject claim. Each mapping binds build-node ids, the exact declaration,
elaborated statement, definition context, assumptions and mapping-evidence hash.
Matching printed types is insufficient. The helper checks structural coverage
of supplied nodes, not the completeness of the actual mathematical dependency
closure or the validity of evidence. Those need independent domain verification.

The approved invocation pins contract, checker, source, graph/correspondence,
policy and environment identities outside candidate payloads. A full execution
request hash includes resource budgets, coverage, purpose and nonce. A changed
budget creates a new execution request, not a new mathematical ClaimRevision.
Machine-specific binary hashes, policies and host observations are instantiated
and accepted at Gate 02; Gate 01 does not invent substitute values for them.

## Work Levels and Omission Rules

| Level | Scope | Normative effect |
|---|---|---|
| L0 | Identity/delta and impact classification | Planning only |
| L1 | Affected compilation and finite/local controls | Research diagnostics only |
| L2 | Scoped statement, assumption and kernel checks | Evidence for the exact checked obligation |
| L3 | Current evidence closure, exact semantic review and deterministic Gate | Qualification only under an accepted registered profile |
| L4 | Frozen source/publication/environment/evidence and declared independent or clean-environment replay | Release acceptance, not an alternative to L3 |

The purpose floor is L0 for research, L3 for qualification, L4 for release.
Non-metadata changes require at least L1 research work. A lower requested level
reports unmet work; it cannot alter the required level. An unknown impact stays
unresolved even if L4 is requested. These are scope classes, not trust scores or
guaranteed execution times. The existing cold profile still requires full replay.

`proof_source` is admissible as an impact classification only after the current
elaborated statement, definition context and assumptions are checked unchanged.
Then Graph B can change while Graph A's subject remains unchanged. A definition
or observation change dirties the semantic closure despite successful compilation.
Unknown mapping or dependency effects cannot receive an exemption.

Default reuse is **not evaluated**. An omitted computation needs exact current
prior evidence, its independently verified production and closure, an approved
per-obligation reuse rule, and proof that no relevant invalidation applies.
Reference re-execution is used on the declared change fixtures, not every query.
Changes to the reference subject in later fixtures get explicit new identities;
they never mutate the original frozen source snapshot.

## Cache Production and Admission

The reserved new format is `math-003.dependency-cache.v0`, with a separate
`math-003.cache-admission.v0` record. Historical diagnostic
`math-project.build-cache.v1/v2` records are not admissible inputs, even after
coherent rehashing, permission changes or retrospective signing. Their historical
results and `qualification_use="forbidden"` remain intact.

The first production basis is a fresh deployer-controlled dependency-only build
under a reviewed, pinned recipe. Its source view excludes Challenge/Solution
source and outputs. No untrusted Solution is executed before or inside this
production compartment. Record exact source/patch/build closure, actual loaded
tools and versions, producer invocation/policy, output inventory and receipt.
Only the explicitly inventoried dependency compiler output is a cache candidate.
No subject output, source, caller-selected plugin or verifier replacement enters.

Admission requires independently verified executor/issuer and approved invocation
from a trust root outside the cache. Verifier results, content hashes, a worker's
`status=passed`, or a signature with no approved production scope are insufficient.
The complete inventory binds normalized relative path, file kind, size, executable
bit and SHA-256. Reject links, special files, aliases, missing or unlisted files.
The consumer policy must authorize this exact output subset and environment.

Check and consume the same protected read-only snapshot. Solution cannot mutate
its storage, dependency source, verifier or policy. Hashing a mutable path and
later reopening it, or merely checking Unix mode bits, does not establish this
property. Admission authenticity and immutable consumption are Gate 02 work,
not behavior implemented by these contract helpers.

## Execution Stages and Receipts

The executor enforces this order under one approved invocation:

```text
cache_snapshot -> challenge_build_export -> challenge_freeze
  -> solution_build_export -> statement_axiom_kernel_check -> seal_evidence
```

Dependency production has its own separately bounded invocation and admission.
Every stage binds contract/request/subject, both graphs and correspondence,
run id, invocation nonce, stage id/sequence/predecessor receipt, actual executor,
tools/environment/policy, exact input/output inventories, exit/abort, timing
and cleanup. Preserve stage evidence from partial failures as non-qualifying.

Only an authenticated approved executor observation establishes that a stage
ran. Increasing timestamps, hash chains and Comparator stdout milestones supplied
by a worker are not enough. Remote execution also requires issuer authentication
and nonce/run replay prevention. The consumer recomputes bindings and checks the
approved invocation; it never trusts a receipt's self-described eligibility.

The Challenge export is sealed before Solution launch. Writable Challenge and
Solution output are separate; any required Challenge input to Solution is frozen
read-only. Solution cannot rewrite prior exports, source/patch closure, cache or
checker. Linux isolation confines the whole build invocation, disables network
and host-home access, pins tools read-only and bounds permitted sidecar outputs.
An opaque Comparator success does not alone certify these new stage/isolation
requirements, even though the old cold profile has its own success semantics.

## Acceptance Predicate and Failures

For this cache-assisted contract, complete formal replay requires all of:

1. Exact frozen subject/source and approved toolchain/environment.
2. Independently accepted fresh cache production and protected consumption.
3. Authenticated Challenge-first execution and correct input/output closure.
4. Actual statement/axiom/kernel acceptance under the frozen configuration.

Qualification additionally requires current independently checked graph/mapping
and evidence closure, exact non-model semantic alignment, an accepted registered
profile/policy and the existing deterministic Gate. Qualification does not imply
Knowledge Admission, CurrentUseBinding or AuthorizationGrant.

Verified contradiction or formal rejection remains rejection. Missing, ambiguous,
unauthenticated or unfinished required evidence is unresolved, never a pass from
a cheaper tier. A completed historical result and its identity survive later
evidence failure; that history grants no new current-use eligibility. New evidence
does not change an already completed domain decision merely because its generation
or verification process fails. An independently invalidated result still follows
the existing invalidation rules.

## Resources and Operational Controls

The approved request contains positive finite integers for wall time, memory,
scratch space, CPU count, process count and output size. Compare them with actual
available host capacity before launch. The helper performs only numeric checks;
it does not authenticate host observations or enforce a sandbox.

The reference default remains 3,600 seconds, maximum 7,200 on explicit approved
configuration. Bootstrap has a separately declared finite budget and recorded
cost. The query has one end-to-end deadline across identity/cache checks, stages
and Gate work; stage transitions do not reset it. Cancellation/timeout must kill
and reap the owned process group. No receipt issued before verified cleanup may
claim successful completion of an aborted execution.

Gate 03 must exercise every `operational_negative_controls` entry in the JSON
against actual bounded execution and its independent receipt verifier. This
includes coherent cache poisoning, snapshot mutation, false issuers/run replay,
early Solution, Challenge overwrite, stdout-only stages, budget resets, failed
cleanup, stale alignment and false promotion from L1. The present unit tests
exercise only graph/binding/level/resource contract consistency. They do not
satisfy the operational matrix or complete the Math 003 objective.
