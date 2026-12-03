# Follow-Up Distinguishing Witness Matrix

Plan recorded on 2026-12-03. Initially `PROPOSED_NOT_EXECUTED`; one restricted
[finite revision instance](research/README.md) now has an offline control.
This does not change the frozen v0 baseline, the executed v1 pilot, or v2's
restricted same-snapshot task registry. No additional model calls are authorized
by this plan. The table describes proposed families; the remaining families and
all additional model comparisons remain unexecuted.

## Common Question, Different Obligations

For each case, fix a consumer and a versioned observation contract Q. Construct
histories that agree on Q, then exhibit a task q* that observes a difference.
Check the original histories before testing compressed views; otherwise a bad
annotation or an undefined observer could be mistaken for compression loss.

There are two different comparisons:

- **Information sufficiency:** on a fixed source universe, does adding q* expose
  a distinction omitted by Q? With unchanged deterministic observers, Q+ refines
  Q as described in the README.
- **Evolution compatibility:** after a source, definition, policy, order or
  branch change, can a previous view or result still be used? This needs an
  explicit transport/revalidation rule. It does not follow from task expansion
  on an unchanged snapshot.

The same case may involve both. A common record format does not establish a
common preservation theorem, and agreement on a finite Q does not establish a
right congruence for arbitrary future continuations.

Information partitions may refine as tasks are added, while the current
applicability of historical evidence may shrink after a revision. Historical
registration and original-scope validity must remain separate from use in a
new target environment. These are horizontal refinement and vertical transport,
not a single monotone operation.

## Proposed Pairs and Distinguishing Tasks

| Family | Paired histories and coarse agreement | Task q* and expected distinction | Necessary information |
|---|---|---|---|
| Revision invalidation | Both retain a proof under definition B/v1; only the second supersedes B/v1 with a meaning-changing B/v2. A lookup of the historical proof still agrees. | Is that proof supported for the current definition? The first retains its declared review support; the second requires revalidation or an explicit transport certificate. | Dependency revision IDs, supersession edges, source scopes and the intended current-use target. |
| Constraint conflict | Both contain a confirmed permission for an operation. The second also contains a same-scope prohibition of equal authority, with no resolution. The selected historical permission lookup agrees. | What is the current constraint status? The first has a unique permission under the fixture policy; the second reports an unresolved conflict and withholds a positive decision. | All applicable constraints, scopes, authority/priority policy and conflict-resolution records. |
| History-order sensitivity | Two histories contain the same unordered assignment events, setting option A and setting option B, but in opposite order. A bag-of-events observation agrees. | What is the current option under ordered last-assignment semantics? One returns B and the other A. | Event order and the explicit transition semantics, not just the event multiset. |
| Cross-branch dependency | Both contain the same proof text from a left branch. One continues that branch under its declared assumption; the other is a right-branch continuation lacking the assumption and any valid import. A text lookup agrees. | Is the proof supported in the target branch's declared environment? The first has the declared support; the second lacks a branch-valid dependency/import. | Branch/parent identities, assumption scopes, import rules and the target branch binding. |

These are observations about evidence or constraint status, not mathematical
truth judgments or tool-execution permissions. For conflicts, last-message-wins
must not be assumed unless the declared policy actually specifies it. For
branches, copying text or reusing a record key is not a valid import certificate.

## Existing Controls Versus New Work

v2 already refuses positive coverage for references to superseded dependency
revisions. That is a useful negative control for the first family, not a general
revision-transport result. Its restored views refer to the same approved source
snapshot; source changes are refused rather than silently rebased.

v0 checks chronological records, explicit revision links and linear message
parentage. These are structural guards. They do not implement a constraint
conflict solver, an order-sensitive task family, or cross-branch proof imports.
The remaining fixture observers, review bases and expected outcomes must be
defined independently before any new compression or model test is graded.

## Shared Candidate Experiment Record

Each future case should bind:

- Original source snapshots, message anchors and branch/parent identities.
- Typed annotation and review versions, including the review's trust scope.
- Declared dependency, revision, event-order and branch-import relations.
- Consumer/task definitions, Q, q*, expected observations and relevant scopes.
- Compression boundary, parent/child views, retention trace and restored closure.
- The first observed mismatch or refusal, with the implicated source/record IDs
  and compression/revision/transport operation, without asserting unique cause.
- Deterministic control results separately from actual model requests,
  observations, sampling settings and budget outcomes.

This is a proposed research record, not a new accepted runtime schema. Unsupported
task mappings or missing review/transport evidence must withhold positive
coverage; a model's assertion of understanding cannot supply the missing basis.

## Evaluation Order

1. Establish each original-history distinction with explicit fixture semantics
   and an independently specified annotation review oracle.
2. Compare the coarse views and locate what was omitted, conflicted, reordered or
   imported without support. Separate annotation error from selection error and
   from an out-of-contract task.
3. Test recovery, conflict resolution or transport with new version identities.
   Preserve old views and results as historical facts, not current-use grants.
4. Only with a separately approved model protocol and budget, compare model
   continuations against both the supplied-context and original-history tasks.

A shared dependency-sensitive observation interface is the hypothesis to test.
Different families may require different policies or transport conditions; if
they cannot be unified without losing those premises, retain separate contracts.
