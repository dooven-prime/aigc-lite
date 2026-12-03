# Incremental Qualification v0

2026-12-02 planning baseline; Gate 00/01 delivery prepared on 2026-12-03.
**This delivery contains the reviewed baseline and contract helpers, not the
separate Gate 02 production implementation. No cache-assisted qualification
profile or full mathematical replay path is enabled.**

## Objective and Completion

First complete one real, trusted-cache-assisted Math Project 003 verification.
Then establish, on a declared change matrix, that subsequent queries reuse,
revalidate, or rebuild only work whose omission is justified by that contract.

The target remains the frozen zeta `7/8` subclaim, not another statement from
the same paper family. A real rejection is retained as rejection evidence;
the target, permitted axioms, checker, and acceptance predicate are not weakened
to obtain a pass. Until a passing run exists, the first objective is incomplete.

There are two distinct acceptance results:

- **Complete formal replay:** the admitted cache, exact Challenge and Solution,
  statement comparison, permitted-axiom check, and kernel replay all satisfy
  the frozen contract in an actual bounded execution.
- **Incremental qualification:** the existing Gate receives sufficient current
  evidence, including exact semantic-alignment review. Subsequent incremental
  results agree with a separately executed reference qualification on the
  declared fixtures. A Comparator pass alone does not complete this result.

Neither result automatically creates Knowledge Admission, a CurrentUseBinding,
or execution authorization. Those remain separate existing authority actions.

## Baseline and Historical Boundaries

| Input | Identity and present scope |
|---|---|
| Planning base | `origin/main` at `54dc92fb93d5f55411961091f1bb4b8b7f7953df`; local `main` fast-forwarded to this commit on 2026-12-02 |
| Math replay candidate | `codex/math-003-replay-sidecars` at `060d82c7329edd0b319b8634980dfcb5394bed7c`; four commits remain outside this main baseline |
| Frozen external source | OpenAI/math `adc7f1241b42e322a6451854ab7e4b4c146bf78a`, the existing 31-file source allowlist, Challenge/configuration and solution declaration |
| Existing cold profile | `math.formal.project.v2`; preserve its clean-build preconditions, saved receipts, source pins and authority semantics |
| Diagnostic cache | Existing `math-project.build-cache.v1` records, including the reported 3,303-file snapshot, retain `qualification_use="forbidden"` |
| Historical attempts | Main records the 3,600-second limit; the candidate additionally records 7,200-second attempts and file-only widget-output policy work. None establishes a successful full replay |

The candidate commits to review, in order, are:

```text
5d7794bc506d693dd8fccfa35c81e8c3f55a7e81  Isolate Lake outputs and record replay handoff
f17947fdf9133d890f341b5504c471f74182dae5  Record bounded replay and cache integrity
1d9ead428f222ca1c7e0a500f8a70eaeb0113dc9  Record cross-host replay limit
060d82c7329edd0b319b8634980dfcb5394bed7c  Distinguish local and external sandbox policies
```

Review and integrate the necessary Math 003 changes on the current main base;
do not replace current main files with the older branch wholesale. Preserve
main's newer shared-proof invalidation, authority and historical replay fixes.
The unrelated dirty RIME-consumer/Broker work in the original checkout is not
an input to this plan. No stash, reset, branch switch or source integration in
that checkout is required to start planning.

The untracked `scripts/diagnose_math_case_003_cached.py` in that checkout is a
diagnostic-only local helper, not an accepted populated-cache execution path.
It is not copied or admitted by this plan.

No cache, raw receipt, build log, database, credential, or machine-specific
configuration is committed. Historical observations are context, not a new
execution acceptance or authority grant.

## Ownership and Implementation Surface

Gate 01 selects the separately installable
[Math 003 casepack](../casepacks/math-003-incremental-v0/README.md), module
`aigc_lite_casepacks.math_003_incremental_v0`. It has no core dependency,
automatic registration or executor. Its helpers check structural identities
and work-level previews only. Future explicit orchestration uses existing
application/port/adapter and immutable Artifact/Attempt/Receipt boundaries;
no core authority primitive is introduced for this single case.

The separate Gate 02 producer, authenticated-observation verifier and
protected-copy lease remain local work, outside this Gate 00/01 delivery.
The [bootstrap runbook](MATH_PROJECT_003_BOOTSTRAP_RUNBOOK_V0.md) defines the
bounded recovery decision, host prerequisites and stage measurements required
before operational acceptance. It does not register a profile or grant cache use.

| Existing surface | Intended use |
|---|---|
| [Math project service](../app/services/math_project.py) | Existing snapshot, ClaimRevision and verification orchestration |
| [Project backend](../app/adapters/kernel_verification/math_project.py) | Frozen replay boundary; keep the existing cold path unchanged |
| [Sandbox adapter](../app/adapters/kernel_verification/math_project_sandbox.py) | Audited read-only inputs and explicitly bounded writable build outputs |
| [Cache capture](../scripts/math_case_003_build_cache.py) | Historical diagnostic capture/integrity checks, not a cache-admission authority |
| [Qualification service](../app/services/qualification.py) | EvidenceClosure, deterministic Gate, selected-proof invalidation and current-use refresh |
| [Qualification guide](QUALIFICATION.md) | Existing receipt, knowledge-admission and authorization separation |

`sof-runtime` remains a source of small control cases and methodological
comparisons, not a runtime dependency or a source of qualification authority.
Rust/Solana contracts, a generic plugin ABI, a coordinate-tracker UI and a
general-purpose receipt platform are outside this milestone.

## Two Separate Dependency Graphs

Incremental mathematical verification is not incremental software compilation.
Keep the following as separate, versioned graph snapshots. They answer different
questions and must not be replaced by an untyped union of their edges. These
diagrams specify required views, not a semantic extractor already implemented.

### Graph A: Mathematical and Semantic Dependencies

Question: **after a mathematical claim changes, which conclusions may lose
their justification or current-use eligibility?**

```mermaid
flowchart TD
    definitions["Definitions and hypotheses: exact revisions"] --> obligations["Proof obligations and declared assumptions"]
    observations["Observation contracts: exact revisions"] --> obligations
    obligations --> theorems["Theorem ClaimRevisions"]
    theorems --> consequences["Dependent theorems and corollaries"]
    consequences --> cases["Application-case claims"]
    cases --> bindings["Existing knowledge CurrentUseBindings"]
```

Arrows mark declared mathematical prerequisites or support requirements, not
automatic proof success. Revisioned statements, scope, definitions, assumptions
and observation contracts determine the affected semantic closure. An affected
conclusion is not thereby false: its old justification may no longer apply.
Refreshing a binding still uses the existing Qualification/Knowledge Admission
rules; a graph traversal grants no qualification or use.

### Graph B: Build and Verification Dependencies

Question: **which computations must execute to obtain current evidence?**

```mermaid
flowchart TD
    sources["Source-file inventory"] --> build["Required compilation"]
    tools["Lean/Lake toolchain"] --> build
    locks["Lockfiles and patched dependency closure"] --> build
    flags["Build configuration and compiler parameters"] --> build
    build --> artifacts["Compiled artifacts"]
    artifacts --> exports["Challenge and proof exports"]
    exports --> checks["Statement, axiom and kernel checks"]
    verifier["Exporter/checker identities and execution policy"] --> checks
    checks --> attempts["Verification Attempts"]
    attempts --> receipts["Execution/verification evidence and receipts"]
```

This graph determines rebuild, re-export and recheck work. Its terminal receipt
is not automatically a QualificationReceipt. File membership and successful
compilation establish neither paper-to-declaration alignment nor preservation
of mathematical meaning. The Math 003 Challenge-before-Solution constraint is
an additional execution-order obligation, not a property of topological graph
traversal or compiler output.

### Cross-Graph Correspondence

Join decisions use an explicit correspondence record, not an inferred identity
between the graphs:

| Correspondence | Required binding |
|---|---|
| Mathematical subject to declaration | Exact ClaimRevision/semantic hash, statement, scope, definition/assumption and observation-contract revisions; named declaration and elaborated type/context |
| Declaration to computation | Exact source/patch/dependency inventory, toolchain, parameters, exporter/checker and policy identities |
| Computation to evidence | Actual Attempt/run/stage identities, observed inputs/outputs and bounded execution outcome |
| Evidence to current eligibility | Exact profile/policy, current evidence closure and selected-proof status, followed by the existing Gate and explicit admission rules |

The correspondence is versioned case data over existing artifacts, not a new
core authority primitive. A semantic hash identifies declared claim fields; it
does not prove semantic equivalence or automatically discover every dependency.
Unknown mappings or dependency effects require conservative revalidation.

A proof-script edit can dirty Graph B without changing the theorem statement
in Graph A. Establish that separation by checking the elaborated statement and
its definition/assumption context; matching printed text alone is insufficient.
Conversely, changing a definition or observation contract affects Graph A even
if every file compiles. Rebuilding establishes a result for the new context,
not an unchanged interpretation of the old paper. Only a separately checked
equivalence/transport certificate may justify narrower semantic propagation.

## Validation Levels and Cost

These are planned work classes, not registered profiles, trust scores or fixed
time limits. Ordinary research uses L0/L1; obtaining or updating formal
qualification requires the applicable L2 evidence and L3 acceptance; release
uses L4. A higher level need not repeat a lower-level execution whose exact,
current evidence is already reusable under the frozen contract.

| Level | Work and output | Acceptance boundary |
|---|---|---|
| L0: Identity and impact | Compare both graph snapshots and the correspondence; classify changed subjects, dependencies and candidate treatments | Planning/consistency result only; no mathematical verdict or qualification |
| L1: Local research checks | Compile affected modules and run bounded local/finite controls; retain exact scope and diagnostics | Useful development feedback; diagnostic cache hits and compilation are not proof replay or semantic alignment |
| L2: Scoped formal evidence | Execute the required statement/assumption/kernel checks for each declared affected obligation under pinned inputs and policy, with actual Attempts and receipts | Formal evidence only for its checked scope; partial replay cannot satisfy a profile requiring a complete project replay |
| L3: Qualification acceptance | Validate or legitimately reuse every required evidence item, including semantic alignment and both current closures; evaluate the existing deterministic Gate | Only the existing profile may issue a QualificationReceipt; Knowledge Admission, CurrentUseBinding and authorization remain separate |
| L4: Release acceptance | Bind publication/source/environment and evidence manifests to an immutable source identity; perform the declared clean-environment or independently executed replay and release controls | Archive/reproducibility acceptance only for the stated scope; tag, DOI or CI success cannot replace L3 or admit a diagnostic cache |

For the present `math.formal.project.v2`, naming a local run L2 does not relax
its clean-build or full-replay requirements. Trusted-cache consumption needs
the separately reviewed contract at Gate 01. L4 must distinguish fully cold
replay from cache-assisted replay with an independently accepted cache; report
an unfinished replay as unfinished, not as a release pass. Full-reference
comparisons run on the declared acceptance fixtures, not on every query.

Each treatment records affected semantic obligations separately from dirty
build/check nodes, executed and omitted work, the receipt basis for omission,
level-specific budgets and the actual result. Escalation is driven by the
change and evidence contract, not by a caller choosing a cheap level. If a
required level exceeds its budget, retain diagnostics/history and withhold the
new eligibility; a successful L1 is not a fallback L3 verdict.

## Frozen Gate 01 Contract

The [normative contract](../casepacks/math-003-incremental-v0/CONTRACT.md) and
[packaged specification](../casepacks/math-003-incremental-v0/src/aigc_lite_casepacks/math_003_incremental_v0/contract-v0.json)
fix the initial v0 scope, identities and acceptance predicate. Contract and
checker hashes are recorded there and checked by local controls. Actual
executor/binary/environment and host-admission pins are instantiated at Gate 02,
not filled with placeholders or inferred from package versions.

The working name is not a registered profile ID. Cache-assisted qualification
requires an explicitly reviewed profile/policy version; it must not silently
relax `math.formal.project.v2` or its rejection of pre-existing compiled output.

Freeze the subject and Challenge/configuration identities, source/patch and
dependency closure, actual Lean/Lake/Comparator/exporter binaries, sandbox
policy, cache admission policy, and result/evidence projection. Record the
versions actually loaded, not merely compatible dependency ranges. A change
of toolchain requires new compatibility acceptance, not rewritten old pins.

Separate three dependency roles:

1. Build/execution dependencies, including Lake configuration, plugins,
   code generation and permitted sidecar outputs.
2. Proof/statement dependencies of the checked declarations.
3. Qualification dependencies, including review, profile, policy, verifier
   selection and the evidence/receipt bindings consumed by the Gate.

A file can have multiple roles. Unknown effects require conservative
invalidation or bounded full revalidation, not an inferred exemption.
Execution-only budgets are not mathematical inputs unless the concrete
verification contract includes them in its request binding.

Domain-specific payloads over existing immutable Artifacts/Receipts must cover:

| Record | Minimum obligation |
|---|---|
| Obligation snapshot | Exact subject, contract, dependency roles, checker/policy and required evidence |
| Cache admission | Cache bytes and complete file set, source/build closure, trusted production or independent reconstruction basis, permitted consumers and invalidation rules |
| Execution observation | Deployer-controlled executable/invocation, input snapshot, actual policy, stage identity/order, exit/timeout/cleanup and sealed output hashes |
| Treatment basis | Recomputed old/current identities, affected obligations, required work and the receipt basis for every omission |

These are proposed payload responsibilities, not new core authority types.
Recomputed hashes establish consistency, not authentic production or closure
completeness. A signature authenticates its configured signer and bytes, not
arbitrary computation, kernel correctness or isolation.

## Trusted Bootstrap and Consumption

The first admissible cache needs a trust root outside the submitted cache.
The initial v0 route is a deployer-controlled build of pinned dependencies in
a fresh, audited environment before running any untrusted Solution. Admit
only the output subset whose production and source linkage were established.
A partial diagnostic snapshot cannot become admissible by changing a flag,
resealing its manifest, or retrospectively signing its self-description.

The executor, not the caller, derives the actual approved sandbox-policy
identity. The existing cache script's operator-supplied policy digest is not
an execution attestation. Admit exact file membership and reject substitution,
path aliases, unlisted output, symlinks/special files and incompatible artifacts.
Verification and consumption must refer to the same protected snapshot;
checking mutable paths and reopening them later is insufficient.

Use separate trust compartments for admitted dependency output, Challenge
construction/export, and Solution construction/export. Freeze the Challenge
result before admitting the Solution stage. Solution work cannot rewrite the
Challenge, its dependencies, the verifier, the policy or accepted cache objects.
Do not preload unadmitted Challenge/Solution artifacts into a shared build
directory and infer ordering from Comparator stdout markers.

The approved runner must enforce stage transitions, not just emit timestamps
or chain hashes supplied by a worker. Receipt verification must bind request,
run/stage identity, actual inputs, policy and outputs. A remote execution
boundary additionally needs authenticated issuer and replay prevention; do not
treat a contract-only or disabled Broker as an available Math 003 executor.

Bounded execution must kill/reap its owned process group on cancellation or
timeout and retain partial work as non-qualifying diagnostic output. Completed
historical results survive evidence failure; current eligibility does not.

## Planned Control Flow

```text
admit exact obligation and execution policy
  -> verify prior receipts, current closure and selected-proof validity
  -> recompute affected obligations and required treatment
  -> verify cache admission and acquire its immutable consumption snapshot
  -> perform the required bounded build/Challenge/Solution/checker work
  -> verify new execution and mathematical evidence
  -> evaluate the existing deterministic Qualification Gate
  -> return the contract projection
```

A dependency-cache hit can avoid building admitted dependencies. It is not by
itself permission to skip statement comparison, kernel replay or qualification.
Skipping those later checks requires separately current accepted evidence for
the exact obligation and a reviewed reuse rule. Ordinary queries do not run a
full reference oracle merely to certify that they are incremental.

## Work Gates

| Gate | Delivery | Exit condition | Status |
|---|---|---|---|
| 00. Baseline | Review the four candidate commits; integrate required file-only sidecar/replay seams and regressions without unrelated work | Clean main-based source; current authority regressions still pass; old cache/receipt identities remain historical | Locally accepted; remote CI acceptance tracked separately |
| 01. Contract | Freeze casepack seam, identities, cache trust basis, stage order, verifier/policy and host/resource admission | Reviewed acceptance predicate and negative fixtures; no new core authority primitive or implicit toolchain upgrade | Locally accepted, contract-only; operational acceptance pending Gate 02/03 |
| 02. Bootstrap | Produce and admit a narrowly scoped dependency cache and trusted execution observations | Independent consumer rejects self-certified, incompatible, mutable or improperly ordered input | Separate local fixture work, not delivered here; real Math 003 bootstrap and consumer-policy admission pending |
| 03. Hostile controls | Run the matrix below on small actual executions and deterministic fixtures | No forged reuse, false stage completion, silent qualification or current-use grant | Pending |
| 04. Math 003 | Run a fresh complete Comparator verification using admitted cache, then the Gate with exact alignment evidence | Actual formal pass and all required qualification criteria met; otherwise retain the correct blocked/unresolved result | Pending |
| 05. Incremental changes | Compare reuse/revalidation/rebuild with a separately executed reference on declared changes | Same normative qualification result/current-use restrictions, with exact omitted and executed work accounted for | Pending |
| 06. Structural necessity | Certify a small contract-relative sufficient dependency/support subset | Omission justified by checked dependencies or a domain certificate, not citation count or finite ablation alone | Deferred until 04-05 |

Planning bootstrap completed: local main synchronized, isolated branch created,
source/candidate divergence inspected. Scoped local acceptance is recorded below.
Dependency-role classification is required from Gate 01. Gate 06 concerns
further structural reduction, not permission to ignore unclassified inputs
while implementing the earlier gates.

### Gate 00 Review, 2026-12-02

The four candidate commits combine cleanly with the planning base. Review used
the temporary mechanical merge tree `303352bef78a403a215a75e40dadca0c72029b27`;
no implementation was integrated into this planning branch and no historical
source, manifest or cache was rewritten.

Two reproducible P2 findings prevent accepting the candidate unchanged:

1. The new `sidecars` root is not checked for being a symlink before `_tree`
   follows it. Both cache capture and verification accept a link to an external
   directory; the sealing traversal can also act on that target. Reject linked
   sidecar roots before hashing/sealing and preserve the no-external-target
   invariant during verification.
2. The existing v1 cache contract is reused while `_outputs` now always adds
   `sidecars`, including `null` when absent. A valid pre-sidecar v1 record passes
   the main reader but is rejected by the candidate as changed bytes. Version
   the new shape with a preserved v1 reader, or explicitly support the old
   shape without rewriting its manifest or content address.

Both findings concern the
[candidate cache implementation](https://github.com/dooven-prime/aigc-lite/blob/060d82c7329edd0b319b8634980dfcb5394bed7c/scripts/math_case_003_build_cache.py).
They do not demonstrate a qualification grant: the diagnostic caches remain
explicitly forbidden for that purpose.

Existing targeted Windows tests: 17 passed, 9 POSIX cases skipped. Existing
Linux closure/sandbox unit controls: 9 passed. Three additional review controls
fail on Linux: old-v1 compatibility, linked-sidecar capture, and linked-sidecar
verification. The old-v1 comparison also passed the main reader on Windows
before failing the candidate reader. Two selected qualification staleness/
dependency regressions passed; Ruff and candidate whitespace checks passed.
These are small fixture tests, not a real Bubblewrap policy or Comparator
acceptance, and not a large Lean build.

Integration should first carry the corrected file-only sidecar/cache handling,
CLI closure/build-work wiring, conservative failure-receipt semantics and their
regressions. Keep the handoff's target/provenance and nonqualification limits.
The fixed `11/12` RTheta review importer and `review-candidate` command are not
prerequisites of the frozen `7/8` replay; defer that separate candidate-import
surface. The scoped integration below applies this recommendation.

### Gate 00 Cache Fixes, 2026-12-02

The isolated `codex/math-003-cache-review-fixes` branch fixes both review
findings. Output hashing rejects linked roots (including dangling sidecar
links) and non-directory sidecars before sealing can publish a manifest or
change an external target. New captures use `math-project.build-cache.v2`.
The reader preserves both historical v1 shapes, with and without `sidecars`,
without rewriting their manifests or content addresses; an old manifest cannot
hide an added sidecar tree. Every supported version remains diagnostic-only,
with `qualification_use="forbidden"`.

Regression tests cover historical identity preservation, changed bytes and
environment, explicit v2 inventories, unsupported versions, linked directory/
file/dangling roots, and v2 capture/verify round trips. Linux cache/closure/
sandbox unit tests: 34 passed. Two disjoint Windows selections: 47 passed,
15 POSIX cases skipped, including CLI, handoff, qualification and release-import
regressions. Ruff, byte compilation and whitespace checks passed. These remain
fixture tests, not trusted-cache admission, real Comparator replay, or a large
Lean build. At that checkpoint the fixes had not been committed, pushed or
integrated into the planning branch or main; the original dirty checkout
remained untouched.

### Gate 00 Local Integration, 2026-12-02

`codex/incremental-qualification-v0` now carries the reviewed sidecar sandbox,
CLI closure/build-work options, conservative failure/diagnostic receipts,
proposition correspondence and fixed-source handoff, plus both cache fixes.
The `11/12` review importer/command is omitted; a parser regression fixes that
boundary. Core authority rules, qualification profiles, original source pins
and historical cache/receipt identities remain unchanged.

On this integrated tree, the eight selected Windows cache/CLI/handoff/closure/
sandbox/project/qualification/release-import modules pass 46 tests, with 15
POSIX cases skipped. Linux cache/closure/sandbox tests pass all 34 cases. Ruff,
byte compilation and whitespace checks pass. This closes local baseline
acceptance only, not trusted-cache admission or a real Math 003 replay.
At that local checkpoint changes were uncommitted and unpushed; main and the
dirty original checkout were unchanged. Gate 01 must freeze the two graph/correspondence identities,
L0-L4 coverage and escalation rules, cache-production/admission trust basis,
and Challenge/Solution stage receipts before a populated-cache run is eligible.

### Gate 01 Local Acceptance, 2026-12-02

The independent casepack fixes separate graph/correspondence hash domains,
the one-claim declaration/context mapping, L0-L4 purpose floors and escalation,
numeric resource admission, and the full request identity including budgets.
Its pure helpers never perform execution, approve evidence reuse or issue a
qualification. Unchanged printed statement text is not enough to classify a
proof-only change; unknown impact remains unresolved even at a requested L4.

Historical diagnostic caches v1/v2 cannot be relabelled. The new reserved
dependency-cache/admission formats require fresh dependency-only production,
an independently authenticated producer/invocation and the same protected
consumption snapshot. The stage contract fixes Challenge export/freeze before
Solution and separates actual executor receipts from stdout milestones.
Cache-assisted profile/policy identifiers remain reserved and unregistered;
the existing cold profile and its hash are unchanged.

Windows casepack controls: 72 passed. Root compatibility plus existing targeted
host regressions: 48 passed, 15 POSIX cases skipped. A fresh Python 3.12 Linux
venv built/installed the wheel without core dependencies; wheel inventory,
outside-checkout installed smoke, optimized `-O` smoke and all 72 casepack
controls passed. Ruff, byte compilation and whitespace checks passed. A CI
job covers these optional-package tests and installed smoke. At that local
checkpoint remote CI had not run. The Gate 00/01 delivery branch runs that job
and the ordinary host suite on push; their GitHub run/commit identities, not
this historical local acceptance record, establish remote execution.

The 14 operational negative controls are specified, not executed. No producer,
receipt authenticator, trusted cache consumer or full Math 003 replay has been
accepted. Gate 02 must implement and bind those trust/consumption boundaries;
Gate 03 must exercise the actual executor and independent receipt verifier.

### Gate 02 Handoff and Recovery Decision, 2026-12-03

The local production/receipt/lease fixture implementation is not included in
this delivery and is not covered by its remote CI. A matching Lean/Lake 4.34.1
host, real Math 003 production, consumer-policy admission and Challenge/Solution
stage orchestration remain unaccepted. No prepared host is currently confirmed;
the previously suggested SSH target was not reconfigured or used for a build.

The [bootstrap runbook](MATH_PROJECT_003_BOOTSTRAP_RUNBOOK_V0.md) caps a host
recovery decision at 1,800 seconds, with an early stop when the matching setup is
absent. Provisioning a different host needs a new approved, bounded attempt;
there is no automatic installation, budget extension or diagnostic-cache fallback.

Before a real bootstrap, instantiate its separate production budget and the
query's stage caps. Measure cache admission, Challenge export/freeze, Solution
construction and kernel replay separately, while retaining one end-to-end query
deadline. These are executor observations, not durations inferred from stdout.
The current cold replay command does not implement this new stage protocol.
Ordinary CI retains only baseline regressions and Gate 01 structural/package
controls, with the optional real Lean smoke disabled. CI success cannot complete
Gate 02 or substitute for an authenticated actual stage receipt.

## Acceptance Matrix

| Case | Required behavior |
|---|---|
| Same obligation, current prior qualification and unchanged admitted closure | Reuse only on the verified receipt basis; no new automatic knowledge admission |
| Dependency-cache hit without prior accepted verification | Skip only admitted dependency build; still perform required formal verification |
| Change outside all certified normative closures | Preserve the result and omit irrelevant work; membership outside the closure must itself be justified |
| Changed proof source with unchanged checked statement and definition/assumption context | Dirty the affected Graph B nodes and recheck exact proof evidence; do not invent a new theorem statement merely because compilation is required |
| Changed mathematical definition, assumption or observation contract despite successful compilation | Traverse Graph A's affected semantic closure; require current revisions/alignment and L2/L3 evidence as applicable; compilation cannot transport old qualification |
| Changed proof candidate or transitive build/proof dependency | Invalidate affected evidence and selected-proof descendants under existing rules; rebuild/recheck as required without equating file dependencies with semantic entailment |
| Changed verifier, review or qualification policy | Recompute eligibility and required verification; preserve old history, not its current-use entitlement |
| Requested L0/L1 while affected obligations require L2/L3 | Report the unmet required level and withhold updated eligibility; never promote a successful local compile into a qualification receipt |
| Changed toolchain, patch closure, Lake configuration or sandbox policy | Reject incompatible cache admission; use a newly accepted context or remain unresolved |
| Changed statement or Challenge/configuration | Open the corresponding new obligation; never substitute another half-plane claim |
| Poisoned artifact plus coherently rewritten manifest/key | Reject without an independently valid cache-admission basis |
| Early Solution, Challenge overwrite or contaminated shared output | Refuse the transition and withhold qualifying evidence |
| Foreign/replayed receipt, changed output or post-check cache mutation | Reject the binding/consumption; no cached success fallback |
| Timeout, cancellation, missing cleanup or interrupted publication | Preserve history; record unfinished/indeterminate execution; issue no successful qualification |
| Changed or invalidated proof attempt shared by several receipts | Propagate the existing selected-proof/current-use invalidation to every affected consumer |

## Reference Runs, Budgets and Stop Rules

Keep trusted-cache preparation, cache admission/consumption checks, complete
reference verification and incremental runs separately timed. A fresh reference
uses a new writable work directory, the declared admitted dependency cache and
actual checking; it never copies the retained qualification verdict. This is
cache-assisted reference validation, not a successful entirely cold build.

Retain the existing default 3,600-second replay budget and explicit timeout
configuration. Declare preparation and execution budgets before each attempt;
do not hide bootstrap cost, extend a timed-out run into a pass, or assume that
caching guarantees completion within the default budget. Record actual binary
versions, host resources, elapsed time, bytes checked, modules rebuilt, checker
invocations, and cache admission cost. Callback counters alone are not evidence
that a domain process ran or that end-to-end time improved.

Stop at an unresolved trust, source-alignment, ordering, isolation or budget
condition. Rebuilding or rehashing everything is an acceptable conservative
fallback within budget; weakening the evidence contract is not. Do not optimize
cache-hit latency, prune structural dependencies, add a tracker UI or extract
a general platform before Gates 04-05 close.

The next operational task follows the bounded recovery and stage-timing runbook:
confirm or explicitly reprovision a matching host, freeze its actual image,
dependency-only recipe, issuer enrollment and resource budgets, then separately
accept the real Gate 02 bootstrap and consumer policy. Contract or shell fixtures
cannot substitute for these. This delivery starts no long build, enables no cache
reuse, changes no core package version and publishes no qualification milestone.
