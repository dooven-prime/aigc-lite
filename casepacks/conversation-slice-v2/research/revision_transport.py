"""Finite revision witness, not a conversation runtime or a general transport API."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, replace

DOMAIN = (0, 1, 2)
NARROW = (0, 1)


class Refusal(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


def digest(role, value):
    body = asdict(value) if hasattr(value, "__dataclass_fields__") else value
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(
        b"aigc-lite.revision-witness.v0\n" + role.encode() + b"\n" + raw
    ).hexdigest()


@dataclass(frozen=True)
class Definition:
    revision: int
    members: tuple[int, ...]


@dataclass(frozen=True)
class Revision:
    definition: Definition
    replaces: str | None


@dataclass(frozen=True)
class Proof:
    definition: Definition
    enumerated: tuple[int, ...]
    claim: str = "x < 2"


@dataclass(frozen=True)
class Certificate:
    proof_sha256: str
    source_definition_sha256: str
    target: Definition
    scope: tuple[int, ...]


@dataclass(frozen=True)
class Event:
    parent_archive_sha256: str
    payload: Revision | Proof | Certificate


@dataclass(frozen=True)
class View:
    archive_sha256: str
    event_count: int = 0
    current: Definition | None = None
    proof_sha256: str | None = None
    proof: Proof | None = None
    certificates: tuple[Certificate, ...] = ()


EMPTY_ARCHIVE = digest("archive", [])


def points(value):
    require(
        type(value) is tuple
        and bool(value)
        and all(type(x) is int and x in DOMAIN for x in value)
        and value == tuple(sorted(set(value))),
        "INVALID_FINITE_SCOPE",
    )
    return set(value)


def check_definition(value):
    require(type(value) is Definition, "INVALID_DEFINITION")
    require(type(value.revision) is int and value.revision > 0, "INVALID_REVISION")
    points(value.members)


def check_proof(proof):
    require(type(proof) is Proof, "INVALID_PROOF")
    check_definition(proof.definition)
    require(proof.claim == "x < 2", "UNSUPPORTED_CLAIM")
    points(proof.enumerated)
    require(proof.enumerated == proof.definition.members, "INCOMPLETE_ENUMERATION")
    require(all(x < 2 for x in proof.enumerated), "FINITE_PROOF_FAILED")


def check_certificate(certificate, proof):
    require(type(certificate) is Certificate, "INVALID_CERTIFICATE")
    check_proof(proof)
    check_definition(certificate.target)
    scope = points(certificate.scope)
    require(certificate.proof_sha256 == digest("proof", proof), "WRONG_PROOF_BINDING")
    require(
        certificate.source_definition_sha256 == digest("definition", proof.definition),
        "WRONG_SOURCE_BINDING",
    )
    require(scope <= set(certificate.target.members), "SCOPE_OUTSIDE_TARGET")
    require(scope <= set(proof.definition.members), "NO_IDENTITY_TRANSPORT_ON_SCOPE")


def check_support(view):
    require(type(view) is View, "INVALID_VIEW")
    if view.current is not None:
        check_definition(view.current)
    require(
        (view.proof_sha256 is None) == (view.proof is None),
        "MISSING_DEPENDENCY_SUPPORT",
    )
    if view.proof is not None:
        check_proof(view.proof)
        require(view.proof_sha256 == digest("proof", view.proof), "PROOF_IDENTITY_MISMATCH")
    require(type(view.certificates) is tuple, "INVALID_CERTIFICATE_LIST")
    for certificate in view.certificates:
        check_certificate(certificate, view.proof)


def check_revision(change, current):
    check_definition(change.definition)
    expected_parent = None if current is None else digest("definition", current)
    require(change.replaces == expected_parent, "WRONG_REPLACED_DEFINITION")
    require(
        change.definition.revision == (1 if current is None else current.revision + 1),
        "NONCONSECUTIVE_REVISION",
    )


def full_replay(archive):
    """Reference computation over the full admitted synthetic event sequence."""
    require(type(archive) is tuple and len(archive) <= 64, "INVALID_ARCHIVE")
    head, current, proof, certificates = EMPTY_ARCHIVE, None, None, []
    for event in archive:
        require(type(event) is Event and event.parent_archive_sha256 == head, "ARCHIVE_CHAIN")
        payload = event.payload
        if type(payload) is Revision:
            check_revision(payload, current)
            current = payload.definition
        elif type(payload) is Proof:
            require(proof is None and payload.definition == current, "PROOF_ENVIRONMENT")
            check_proof(payload)
            proof = payload
        elif type(payload) is Certificate:
            require(proof is not None and payload.target == current, "CERTIFICATE_ENVIRONMENT")
            check_certificate(payload, proof)
            certificates.append(payload)
        else:
            raise Refusal("UNSUPPORTED_EVENT")
        head = digest("archive-step", event)
    return View(
        head,
        len(archive),
        current,
        None if proof is None else digest("proof", proof),
        proof,
        tuple(certificates),
    )


def transport(view, event, *, expected_view_sha256, expected_event_sha256):
    """A partial update of a previously verified parent; no archive argument or fetch."""
    try:
        require(type(view) is View and type(event) is Event, "INVALID_UPDATE")
        require(digest("view", view) == expected_view_sha256, "PARENT_VIEW_IDENTITY")
        require(digest("event", event) == expected_event_sha256, "EVENT_IDENTITY")
        check_support(view)
        require(event.parent_archive_sha256 == view.archive_sha256, "WRONG_ARCHIVE_PARENT")
        require(view.event_count < 64, "ARCHIVE_BUDGET")
        payload = event.payload
        current, proof, certificates = view.current, view.proof, view.certificates
        if type(payload) is Revision:
            check_revision(payload, current)
            current = payload.definition
        elif type(payload) is Proof:
            require(proof is None and payload.definition == current, "PROOF_ENVIRONMENT")
            check_proof(payload)
            proof = payload
        elif type(payload) is Certificate:
            require(proof is not None and payload.target == current, "CERTIFICATE_ENVIRONMENT")
            check_certificate(payload, proof)
            certificates = (*certificates, payload)
        else:
            raise Refusal("UNSUPPORTED_EVENT")
        child = View(
            digest("archive-step", event),
            view.event_count + 1,
            current,
            None if proof is None else digest("proof", proof),
            proof,
            certificates,
        )
        return {"status": "TRANSPORTED", "view": child, "events_read": 1}
    except Refusal as exc:
        return {"status": "REFUSED", "reason": str(exc), "view": None}


def observe(view, scope):
    """Current applicability of this evidence, not truth discovery or authorization."""
    check_support(view)
    requested = points(scope)
    history = {"proof_sha256": view.proof_sha256, "valid_in_original_scope": view.proof is not None}
    if view.proof is None:
        return {"historical_evidence": history, "current_applicability": "NO_REGISTERED_PROOF"}
    require(view.current is not None, "MISSING_CURRENT_DEFINITION")
    effective_scope = requested & set(view.current.members)
    if not effective_scope:
        status = "EMPTY_TARGET_SCOPE"
    elif view.current == view.proof.definition:
        status = "SUPPORTED_ORIGINAL_ENVIRONMENT"
    elif any(
        c.target == view.current and effective_scope <= set(c.scope) for c in view.certificates
    ):
        status = "SUPPORTED_CERTIFIED_SCOPE"
    else:
        status = "REVALIDATION_REQUIRED"
    return {
        "historical_evidence": history,
        "current_applicability": status,
        "target_definition_sha256": digest("definition", view.current),
        "effective_scope": sorted(effective_scope),
    }


def fixture():
    original, revised = Definition(1, NARROW), Definition(2, DOMAIN)
    proof = Proof(original, NARROW)
    certificate = Certificate(
        digest("proof", proof), digest("definition", original), revised, NARROW
    )
    archive, head = (), EMPTY_ARCHIVE
    for payload in (
        Revision(original, None),
        proof,
        Revision(revised, digest("definition", original)),
        certificate,
    ):
        event = Event(head, payload)
        archive = (*archive, event)
        head = digest("archive-step", event)
    return archive


def run_control():
    archive, parent, timeline = fixture(), View(EMPTY_ARCHIVE), []
    for index, event in enumerate(archive):
        result = transport(
            parent,
            event,
            expected_view_sha256=digest("view", parent),
            expected_event_sha256=digest("event", event),
        )
        require(result["status"] == "TRANSPORTED", "UNEXPECTED_FIXTURE_REFUSAL")
        fresh = full_replay(archive[: index + 1])
        parent = result["view"]
        require(observe(parent, NARROW) == observe(fresh, NARROW), "NARROW_OBSERVATION_MISMATCH")
        require(observe(parent, DOMAIN) == observe(fresh, DOMAIN), "FULL_OBSERVATION_MISMATCH")
        require(parent == fresh, "STATE_MISMATCH")
        timeline.append(
            {
                "time": f"t{index}",
                "narrow": observe(parent, NARROW),
                "full": observe(parent, DOMAIN),
                "incremental_events_read": 1,
                "reference_events_read": index + 1,
            }
        )
    require(
        [row["narrow"]["current_applicability"] for row in timeline]
        == [
            "NO_REGISTERED_PROOF",
            "SUPPORTED_ORIGINAL_ENVIRONMENT",
            "REVALIDATION_REQUIRED",
            "SUPPORTED_CERTIFIED_SCOPE",
        ],
        "TIMELINE_MISMATCH",
    )
    require(
        timeline[3]["full"]["current_applicability"] == "REVALIDATION_REQUIRED", "SCOPE_WIDENING"
    )
    historical = [row["narrow"]["historical_evidence"] for row in timeline[1:]]
    require(historical[0] == historical[1] == historical[2], "HISTORICAL_EVIDENCE_MUTATION")
    before = full_replay(archive[:2])
    thin = replace(before, proof=None)
    refused = transport(
        thin,
        archive[2],
        expected_view_sha256=digest("view", thin),
        expected_event_sha256=digest("event", archive[2]),
    )
    require(refused["status"] == "REFUSED", "THIN_VIEW_SHOULD_REFUSE")
    return {
        "status": "PASS_FINITE_REVISION_WITNESS",
        "model_calls": 0,
        "timeline": timeline,
        "missing_support": refused,
        "proof_identity_preserved": True,
        "scope": "FINITE_IDENTITY_TRANSPORT_ONLY",
        "general_C": "NOT_ESTABLISHED",
        "qualification": "NOT_GRANTED",
        "current_use": "NOT_GRANTED",
        "execution_authorization": "NOT_GRANTED",
    }


if __name__ == "__main__":
    print(json.dumps(run_control(), indent=2, sort_keys=True))
