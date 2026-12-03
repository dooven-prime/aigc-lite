# Finite Revision and Partial Transport Witness

An offline, source-only research control recorded on 2026-12-03. It is not v3,
an addition to the installed v2 CLI, or a new core authority primitive. It makes
no model calls and does not change the v0/v1 identities or the v2 task registry.

## Two Axes

**Horizontal refinement** fixes a history and deterministic observer meanings,
then expands Q to Q+. Its information partition can only refine under those
premises. That fact alone supplies no transport across a source change.

**Vertical transport** evolves the history by a declared operation u. For a
fixed observation contract, ask when the following agrees:

```text
observe_Q(tau_u(C_Q(H))) = observe_Q(C_Q(u(H))).
```

Here tau is partial. A previously verified compressed parent, a bound evolution
event and the required dependency/certificate support are inputs. If required
support is absent, it refuses rather than invents a valid target state. Other
systems may require archived evidence to define tau at all.

Current applicability is target-environment-relative. It may shrink after a
definition revision and recover only partly after a certificate, even though
the old proof remains valid under its original assumptions. Neither increased
information nor retained historical registration automatically grants use.

## A Decidable Synthetic Instance

Fix D = {0,1,2}, B/v1 = {0,1}, and A(x) = (x < 2). The original proof artifact
enumerates every member of B/v1; a finite checker recomputes A at every member.
Then declare B/v2 = {0,1,2}, explicitly replacing the old definition identity.
Point 2 is a real counterexample to extending that proof to all of B/v2.

The contract observes both the historical proof identity/original-scope validity
and its current support for two queries: S = {0,1} and S = D. A scope query means
using the evidence for every x in the **current** B intersected with S.

The offline control produces this sequence:

| Time | Registered event | Historical proof | Current support on {0,1} | Current support on all of B |
|---|---|---|---|---|
| t0 | B/v1 | Absent | No registered proof | No registered proof |
| t1 | Finite proof of A under B/v1 | Registered and checked | Original environment | Original environment |
| t2 | B/v2 replaces B/v1 | Same identity, valid under B/v1 | Revalidation required | Revalidation required |
| t3 | Restricted identity-transport certificate | Same identity, valid under B/v1 | Certified scope | Revalidation required |

At t2 this is an evidence-applicability refusal, not a claim that A is false on
{0,1}. The protocol does not silently generate a new proof from scratch. At t3
the certificate binds the original proof, source definition, target definition
and exact scope. The checker recomputes the finite inclusion

```text
certificate.scope <= target.members
certificate.scope <= original_definition.members.
```

Together with the checked original proof, these inclusions justify identity
transport on the declared scope. There is no accepted `valid: true` assertion,
arbitrary logical equivalence certificate, authenticated external reviewer or
proof of execution. Expanding the certificate to include point 2 fails checking.
A later B/v3 requires fresh support, even if its membership list matches B/v2.
Old certificates remain historical records, not automatically current support.

## Local Update and Reference Replay

`full_replay` reads the complete admitted event tuple and checks chronological
registration, replacement identities, finite proofs and certificates.
`transport` takes only a previously verified `View` and one bound event; it has
no archive argument or retrieval operation. Both retain the original evidence
unchanged and project current support separately. Their outputs agree at each
of the four declared stages and on additional finite target domains in tests.

They have separate event-processing paths but share the finite proof and
certificate checkers. This is a bounded consistency check, not an independent
formal proof of the general transport equation. Hashes bind expected inputs;
they do not authenticate who approved a parent. Admission of a previously
verified parent remains a precondition, not something a self-recomputed hash
can establish.

Two negative controls expose different losses:

- Blindly reusing t1's support at t2 preserves the historical lookup but gives
  the wrong current-applicability observation.
- A view retaining only the proof digest lacks the original dependency witness.
  Local transport refuses with `MISSING_DEPENDENCY_SUPPORT`; a digest cannot
  reconstruct missing source. A separate retrieval/revalidation step would be
  needed, and is not hidden inside this operator.

The completed local update consumes one new event; reference replay consumes
the declared prefix. Carried finite support is still rechecked. These event
counts are algorithmic accounting, not a timing result, token saving or general
incremental-verification performance claim. Dependency invalidation over a
large graph, branching, policy conflicts and model continuation are not tested.

## Three Runtime Roles

The experiment keeps a small analogue of the proposed separation:

| Role | Responsibility | Boundary |
|---|---|---|
| Archive | Immutable event prefixes and explicit new events | Registration records what happened; it does not grant current applicability |
| Semantic State | Definition identities, historical proof dependencies, certificates and target-relative support | Facts and applicable evidence remain distinct; general annotation correctness is not inferred |
| Working Context | Finite task observations derived from that state | A replaceable consumer view, not the authoritative archive or an execution permission |

This is a role model for research, not a database, scheduler or deployment
design. Multiple model-specific views could consume the same semantic state,
but each consumer/observation contract still needs its own adequacy check.
No Flash/Pro routing policy or cross-model preservation result is implemented.

## Reproduce From a Source Checkout

```sh
python -B casepacks/conversation-slice-v2/research/revision_transport.py
python -O -B casepacks/conversation-slice-v2/research/revision_transport.py
python -m pytest -q casepacks/conversation-slice-v2/tests
```

The script uses only the standard library. Existing v2 test discovery includes
the new controls, without adding a CI profile. The four-family
[witness matrix](../WITNESS_MATRIX.md) remains a research plan, not a declaration
that all families reduce to this mechanism. Outputs grant no epistemic
qualification, current-use binding or execution authorization.
