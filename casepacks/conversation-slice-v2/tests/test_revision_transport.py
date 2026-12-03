import json
import subprocess
import sys
from dataclasses import replace

import pytest
import revision_transport as rt


def update(view, event):
    return rt.transport(
        view,
        event,
        expected_view_sha256=rt.digest("view", view),
        expected_event_sha256=rt.digest("event", event),
    )


def test_timeline_preserves_history_but_current_support_shrinks_then_partly_recovers():
    result = rt.run_control()
    rows = result["timeline"]
    historical = [row["narrow"]["historical_evidence"] for row in rows[1:]]
    assert historical[0] == historical[1] == historical[2]
    assert [row["narrow"]["current_applicability"] for row in rows] == [
        "NO_REGISTERED_PROOF",
        "SUPPORTED_ORIGINAL_ENVIRONMENT",
        "REVALIDATION_REQUIRED",
        "SUPPORTED_CERTIFIED_SCOPE",
    ]
    assert rows[3]["full"]["current_applicability"] == "REVALIDATION_REQUIRED"
    assert result["model_calls"] == 0
    assert result["general_C"] == "NOT_ESTABLISHED"


def test_blind_reuse_keeps_the_historical_answer_but_gets_current_applicability_wrong():
    archive = rt.fixture()
    before, after = (rt.full_replay(archive[:length]) for length in (2, 3))
    old, fresh = rt.observe(before, rt.NARROW), rt.observe(after, rt.NARROW)
    assert old["historical_evidence"] == fresh["historical_evidence"]
    assert old["current_applicability"] != fresh["current_applicability"]


def test_partial_transport_refuses_missing_support_even_when_the_old_digest_is_retained():
    archive = rt.fixture()
    thin = replace(rt.full_replay(archive[:2]), proof=None)
    assert thin.proof_sha256 is not None
    result = update(thin, archive[2])
    assert result == {"status": "REFUSED", "reason": "MISSING_DEPENDENCY_SUPPORT", "view": None}


def test_current_truth_in_a_smaller_domain_is_not_an_automatic_evidence_transport():
    archive = rt.fixture()
    parent = rt.full_replay(archive[:2])
    subset = rt.Definition(2, (1,))
    event = rt.Event(
        parent.archive_sha256, rt.Revision(subset, rt.digest("definition", parent.current))
    )
    child = update(parent, event)["view"]
    assert all(x < 2 for x in subset.members)
    assert rt.observe(child, rt.DOMAIN)["current_applicability"] == "REVALIDATION_REQUIRED"


@pytest.mark.parametrize(
    "field,value,reason",
    [
        ("proof_sha256", "0" * 64, "WRONG_PROOF_BINDING"),
        ("source_definition_sha256", "0" * 64, "WRONG_SOURCE_BINDING"),
        ("target", rt.Definition(3, rt.DOMAIN), "CERTIFICATE_ENVIRONMENT"),
        ("scope", rt.DOMAIN, "NO_IDENTITY_TRANSPORT_ON_SCOPE"),
        ("scope", (), "INVALID_FINITE_SCOPE"),
        ("scope", (True,), "INVALID_FINITE_SCOPE"),
    ],
)
def test_certificate_is_recomputed_not_accepted_from_a_success_label(field, value, reason):
    archive = rt.fixture()
    parent = rt.full_replay(archive[:3])
    changed = replace(archive[3].payload, **{field: value})
    event = rt.Event(parent.archive_sha256, changed)
    before = rt.digest("view", parent)
    result = update(parent, event)
    assert result["status"] == "REFUSED"
    assert result["reason"] == reason
    assert rt.digest("view", parent) == before
    with pytest.raises(rt.Refusal, match=reason):
        rt.full_replay((*archive[:3], event))


def test_later_revision_retires_current_transport_but_not_its_historical_certificate():
    parent = rt.full_replay(rt.fixture())
    target = rt.Definition(3, rt.DOMAIN)
    event = rt.Event(
        parent.archive_sha256, rt.Revision(target, rt.digest("definition", parent.current))
    )
    result = update(parent, event)
    child = result["view"]
    assert child.certificates == parent.certificates
    assert child.proof_sha256 == parent.proof_sha256
    assert rt.observe(child, rt.NARROW)["current_applicability"] == "REVALIDATION_REQUIRED"


def test_old_event_cannot_be_replayed_on_another_archive_parent():
    archive = rt.fixture()
    parent = rt.full_replay(archive[:3])
    assert update(parent, archive[2])["reason"] == "WRONG_ARCHIVE_PARENT"
    with pytest.raises(rt.Refusal, match="ARCHIVE_CHAIN"):
        rt.full_replay((archive[0], archive[2]))


def test_expected_parent_and_event_identities_are_external_inputs():
    archive = rt.fixture()
    parent = rt.full_replay(archive[:2])
    result = rt.transport(
        parent,
        archive[2],
        expected_view_sha256="0" * 64,
        expected_event_sha256=rt.digest("event", archive[2]),
    )
    assert result["reason"] == "PARENT_VIEW_IDENTITY"
    result = rt.transport(
        parent,
        archive[2],
        expected_view_sha256=rt.digest("view", parent),
        expected_event_sha256="0" * 64,
    )
    assert result["reason"] == "EVENT_IDENTITY"


def test_a_proof_claiming_the_expanded_domain_fails_the_finite_checker():
    definition = rt.Definition(1, rt.DOMAIN)
    first = rt.Event(rt.EMPTY_ARCHIVE, rt.Revision(definition, None))
    parent = rt.full_replay((first,))
    event = rt.Event(parent.archive_sha256, rt.Proof(definition, rt.DOMAIN))
    assert update(parent, event)["reason"] == "FINITE_PROOF_FAILED"
    with pytest.raises(rt.Refusal, match="FINITE_PROOF_FAILED"):
        rt.full_replay((first, event))


@pytest.mark.parametrize(
    "definition,replaces,reason",
    [
        (rt.Definition(2, rt.DOMAIN), "0" * 64, "WRONG_REPLACED_DEFINITION"),
        (rt.Definition(1, rt.DOMAIN), None, "WRONG_REPLACED_DEFINITION"),
        (rt.Definition(3, rt.DOMAIN), "correct", "NONCONSECUTIVE_REVISION"),
        (rt.Definition(True, rt.NARROW), None, "INVALID_REVISION"),
    ],
)
def test_revision_checks_use_explicit_identity_and_revision_order(definition, replaces, reason):
    parent = rt.full_replay(rt.fixture()[:2])
    if replaces == "correct":
        replaces = rt.digest("definition", parent.current)
    event = rt.Event(parent.archive_sha256, rt.Revision(definition, replaces))
    assert update(parent, event)["reason"] == reason


def test_unrelated_registration_and_proof_are_not_admitted():
    archive = rt.fixture()
    first = rt.full_replay(archive[:1])
    wrong = rt.Proof(rt.Definition(1, (0,)), (0,))
    assert update(first, rt.Event(first.archive_sha256, wrong))["reason"] == "PROOF_ENVIRONMENT"
    assert update(first, rt.Event(first.archive_sha256, "valid"))["reason"] == "UNSUPPORTED_EVENT"


def test_incremental_and_full_results_agree_for_additional_finite_target_domains():
    archive = rt.fixture()
    parent = rt.full_replay(archive[:2])
    for members in ((0,), (1,), (2,), (0, 1), (0, 2), (1, 2), rt.DOMAIN):
        target = rt.Definition(2, members)
        event = rt.Event(
            parent.archive_sha256, rt.Revision(target, rt.digest("definition", parent.current))
        )
        child = update(parent, event)["view"]
        fresh = rt.full_replay((*archive[:2], event))
        assert rt.observe(child, rt.DOMAIN) == rt.observe(fresh, rt.DOMAIN)
        assert child == fresh


def test_source_only_control_also_enforces_its_invariants_under_optimization():
    completed = subprocess.run(
        [sys.executable, "-O", "-B", rt.__file__],
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    )
    result = json.loads(completed.stdout)
    assert result["status"] == "PASS_FINITE_REVISION_WITNESS"
    assert result["missing_support"]["status"] == "REFUSED"
    assert result["proof_identity_preserved"] is True
    assert result["model_calls"] == 0
