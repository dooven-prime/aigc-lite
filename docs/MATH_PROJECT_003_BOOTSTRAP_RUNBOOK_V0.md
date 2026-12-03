# Math 003 Bounded Bootstrap Runbook v0

2026-12-03. Operator procedure for a different, explicitly selected Linux host.
This is a run plan, not evidence that bootstrap or qualification has succeeded.
The [Gate 00/01 delivery](INCREMENTAL_QUALIFICATION_V0.md) contains baseline
regressions and a contract-only casepack. The Gate 02 producer and consumer
admission/stage orchestration are not delivered or enabled by that change.

## Fixed Scope and Entry Conditions

Keep the frozen zeta `7/8` subject and the
[31-file source manifest](../replay_packages/math-003-zeta-7-8-v1/manifest.json).
Do not substitute the separate RTheta `11/12` claim. The
[historical cold handoff](../replay_packages/math-003-zeta-7-8-v1/README.md)
remains a source/tool preparation reference, not a populated-cache invocation.

Before contacting a host, the operator records outside Git:

- A new recovery/attempt ID, selected host, operator and externally reviewed
  source commit. A different machine does not imply an independent trust domain.
- The Gate 01 contract identity, both dependency graphs and their correspondence,
  exact subject revision, source/patch inventories and dependency-only recipe.
- The intended Lean/Lake 4.34.1, Comparator and exporter source/binary identities,
  plus actual Python/dependency versions, image, kernel and sandbox policy.
- Separate bounded recovery, dependency-production and query requests, including
  memory, CPU, process, scratch and output limits. A version string or compatible
  package range cannot replace an approved complete runtime inventory.
- A reviewed producer deployment, externally enrolled receipt-verification key,
  nonce/replay policy, permitted consumer/output subset and immutable-consumption
  policy. These are prerequisites, not fields the cache can approve for itself.

No `.env`, private keys, host addresses, raw receipts, caches, logs or databases
belong in this repository. Do not copy the old workspace ledger or call a
historical run ID a new execution. Diagnostic caches v1/v2 remain forbidden for
qualification regardless of intact hashes or a later signature.

## 1. Make a Bounded Recovery Decision

Start one monotonic recovery deadline before the first host operation. The
initial planning cap is **1,800 seconds**; changing it requires a new explicit
operator decision and attempt, not an extension of the running timer.

| Recovery task | Maximum within the same deadline | Required observation |
|---|---|---|
| Access and bounded inventory | 300 seconds | Correct selected host, non-root controller, declared directories and available capacity |
| Verify an existing matching setup | 900 seconds | Exact tools, pinned source/patch closure and image inventories; no Mathlib build |
| Check isolation and capacity | 600 seconds | Actual sandbox boundary/resource probes and the declared small negative controls |

The task cap is always clipped to the remaining recovery budget. Stop early if
the first inventory finds no matching setup; do not search unrelated machines
or recursively scan the filesystem until the deadline. In particular, Lean
4.33.0 is not a fallback for the required 4.34.1.

Record one of these operational decisions, with supporting observations:

| Decision | Meaning and next action |
|---|---|
| `READY_FOR_BOOTSTRAP` | Every entry condition, including reviewed producer and consumer policy, is satisfied within budget; only the separately approved dependency-production request may start |
| `REPROVISION_REQUIRED` | The selected host is usable but the matching setup is absent; stop recovery and prepare a fresh installation/image under a new bounded provisioning request |
| `DEFERRED` | Host, capacity, trust, source, stage-executor or policy requirements remain unknown/unsatisfied, or the recovery deadline expired; no bootstrap starts |

These labels are runbook decisions, not registered core statuses or authority
grants. The present Gate 00/01 checkout alone cannot yield
`READY_FOR_BOOTSTRAP`. Reprovisioning is not permission to run an unbounded build
or import the old diagnostic snapshot. Retain the failed/incomplete decision
before selecting a different host or making another attempt.

## 2. Freeze the Timing Plan Before Production

Dependency production and verification are different invocations. Set a finite
production budget before launch; **7,200 seconds** is an example planning cap,
not an approved job or an observed performance bound. Include image/input
snapshot checks, recipe execution, output sealing, authentication and verified
cleanup in its cost. Record any separately budgeted provisioning cost as well.

For the later verification query, retain the contract's **3,600-second default
end-to-end deadline**. A 7,200-second query requires an explicitly approved new
configuration before launch, not continuation of a timed-out query. One initial
3,600-second allocation is:

| Query stage | Local cap | Measurements required from the executor |
|---|---|---|
| Cache admission and protected snapshot | 300 seconds | Authentication, inventory/closure/policy checks, immutable copy/mount and bytes checked |
| Challenge construction, export and freeze | 900 seconds | Separate construction, export and freeze durations; sealed Challenge identity before any Solution launch |
| Solution construction and export | 1,800 seconds | Actual process duration, rebuilt modules, exit/abort and sealed outputs |
| Statement, axiom and kernel checks | 450 seconds | Individual statement-comparison, axiom-check and **kernel-replay** durations and observed verdicts |
| Common orchestration, evidence sealing and cleanup | 150 seconds | Unattributed gaps/queueing, final checks and owned-process cleanup |

These allocations are declared stop limits, not predictions or relaxed
acceptance criteria. A stage may use only the lesser of its local cap and the
remaining query time. No stage transition, retry, revalidation or cache miss
resets the global deadline. A changed allocation is part of a new full request
identity. Record bootstrap, admission and query costs separately; a cache-hit
query must not hide its initial production cost.

Measure stage time with the controller's monotonic clock, retain wall-clock
start/end observations, and verify their consistency. Record the complete
query elapsed time too; it need not equal the sum of the work stages because
common overhead must remain visible. A completed stage remains historical
evidence if a later stage aborts, but cannot qualify the unfinished query.

## 3. Establish the Real Stage Boundary

The executor must enforce this order:

```text
admit cache and acquire protected snapshot
  -> build/export Challenge -> freeze Challenge
  -> build/export Solution
  -> compare statement -> check axioms -> replay kernel
  -> verify evidence and cleanup -> evaluate existing qualification rules
```

Bind every stage observation to the approved request/nonce, run and predecessor
stage, exact subject/graph/correspondence identities, actual executor/tool/policy,
input/output inventories, monotonic duration, process exit and cleanup outcome.
The independently configured verifier recomputes these bindings; a worker's
stage name, timestamps, `PASS` string or chain of hashes is insufficient.

Freeze Challenge before Solution starts. Solution receives only the admitted
dependency view and frozen Challenge inputs, not writable prior outputs or
policy/verifier/key storage. Verification and use must refer to the same
protected read-only cache snapshot for the whole stage, not a mutable path
reopened after hashing.

**Readiness gate:** if the available Comparator is only an opaque single
invocation, its total duration and stdout markers cannot supply these four
stage measurements or enforce their transitions. Publish/review an actual
stage adapter and its independent receipt checks first. Mark unavailable
measurements as unobserved, not zero or guessed. The existing
`math-case-003 replay` cold command is not this cache-assisted stage executor;
wrapping it in `/usr/bin/time` does not change that fact.

Run the operational negative controls on small actual executions before the
costly Math 003 job. Include coherent cache poisoning, post-check mutation,
wrong issuer/request/nonce, early Solution, Challenge overwrite, stdout-only
completion, deadline resets, cancellation/cleanup failure and false promotion
from compilation. Contract-only unit tests cannot satisfy this gate.

## 4. Procedure on the Selected New Host

1. Retrieve the externally reviewed Git commit into a fresh checkout and install
   in a new environment. Verify its commit and a clean worktree. Run the Gate 01
   controls and outside-checkout installed smoke; neither grants production use.
2. Execute the bounded recovery decision above. If reprovisioning is needed,
   finish a separately budgeted provisioning attempt, verify the pinned release
   archive **before** extraction, and record actual loaded tool/image identities.
   Never run `lake update` to repair a frozen lock mismatch.
3. Independently retrieve and verify the frozen source and patched dependency
   closure using the historical handoff's preparation/audit procedures. They
   are preparation only; no precompiled Challenge or Solution enters the
   dependency-production input view.
4. Admit the reviewed Gate 02 producer, enrolled issuer, dependency-only recipe,
   exact resource request and consumer policy. Enforce the real stage boundary
   and negative controls in section 3. Stop here if those deliveries are absent.
5. Run one fresh bounded dependency-production invocation, with a new nonce and
   private output store. Independently verify its signed observation, complete
   output set and approved production basis. Issue the separate cache-admission
   record for the exact allowed subset/consumer; production success alone is
   not that admission.
6. Begin a new cache-assisted query with a fresh workspace ledger and the frozen
   timing plan. Acquire the protected snapshot, run each enforced stage and
   verify its receipt before advancing. Do not promote a local cache into the
   unchanged cold profile or reuse its qualification receipt schema as a shortcut.
7. Verify all actual mathematical evidence and the exact paper-to-declaration
   alignment required by the reviewed registered profile/policy. Evaluate the
   existing Gate only when that contract is available. Record formal replay
   and qualification separately; neither creates knowledge admission, current
   use or execution authorization automatically.

For Gate 00/01, the following repository commands are implemented. They do not
start dependency production or Mathlib:

```sh
git rev-parse HEAD
git status --porcelain
python -m pytest -q casepacks/math-003-incremental-v0/tests
python -m app.cli math-case-003 replay --help
```

The Gate 02 production/admission/stage commands deliberately have no placeholder
invocation here: they need a reviewed, independently retrievable implementation
and approved host request first. Do not turn this runbook into an executable
claim by substituting an unrelated cached-replay helper.

## 5. Stop and Report

On timeout/cancellation, kill and reap the owned process group, verify cleanup,
and retain stage observations as non-qualifying. Missing cleanup or an
unauthenticated/unfinished stage prevents advancement. Distinguish a completed
mathematical rejection from resource exhaustion or missing evidence; an
unfinished build is not a theorem counterexample. There is no cached-success
fallback, weaker theorem, automatic budget increase or L1-to-L3 promotion.

The private report records the recovery decision, reviewed source/environment
and request identities, production/admission costs, each stage's separate
measurements and verified outcomes, total elapsed time and any unobserved
stage. Include executed/omitted work and the receipt basis for omission. Keep
host/operator/trust-domain identities distinct and export no signing secrets.

Only after one complete accepted Math 003 run should Gate 05 measure subsequent
changes against separately executed reference qualifications on the declared
fixtures. Remote Gate 00/01 CI is software/contract acceptance, not that result.
