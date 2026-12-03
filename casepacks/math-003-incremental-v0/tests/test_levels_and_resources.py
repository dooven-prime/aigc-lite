"""Cheap research work cannot be silently promoted into qualification."""

import pytest
from aigc_lite_casepacks.math_003_incremental_v0.contract import (
    ContractError,
    check_resource_limits,
    level_plan,
)


@pytest.mark.parametrize(("purpose", "changes", "requested", "required", "status"), [
    ("research", [], "L0", "L0", "PLAN_ONLY"),
    ("research", ["metadata"], "L0", "L0", "PLAN_ONLY"),
    ("research", ["proof_source"], "L0", "L1", "WORK_LEVEL_REQUIRED"),
    ("research", ["proof_source"], "L1", "L1", "PLAN_ONLY"),
    ("research", ["definition_or_observation"], "L1", "L1", "PLAN_ONLY"),
    ("qualification", [], "L1", "L3", "WORK_LEVEL_REQUIRED"),
    ("qualification", ["proof_source"], "L2", "L3", "WORK_LEVEL_REQUIRED"),
    ("qualification", ["definition_or_observation"], "L3", "L3", "PLAN_ONLY"),
    ("release", [], "L3", "L4", "WORK_LEVEL_REQUIRED"),
    ("release", [], "L4", "L4", "PLAN_ONLY"),
    ("qualification", ["unknown"], "L4", "L3", "IMPACT_UNRESOLVED"),
])
def test_level_plan_never_issues_evidence_or_authority(pin, purpose, changes, requested, required, status):
    result = level_plan(purpose, changes, requested, expected_contract_sha256=pin)
    assert result["required_level"] == required
    assert result["status"] == status
    assert result["reuse"] == "NOT_EVALUATED"
    assert result["execution"] == "NOT_RUN"
    assert result["qualification"] == "NOT_EVALUATED"
    assert result["current_use"] == "NOT_REQUESTED"
    assert result["authorization"] == "NOT_REQUESTED"


def test_proof_and_definition_changes_have_different_impacts(pin):
    proof = level_plan("research", ["proof_source"], "L1", expected_contract_sha256=pin)
    semantic = level_plan("research", ["definition_or_observation"], "L1", expected_contract_sha256=pin)
    assert proof["dirty_graphs"] == ["build"]
    assert proof["semantic_alignment_recheck"] is False
    assert semantic["dirty_graphs"] == ["build", "semantic"]
    assert semantic["semantic_alignment_recheck"] is True


@pytest.mark.parametrize(("purpose", "changes", "requested"), [
    ("anything", [], "L0"), ("research", [], "L5"),
    ("research", ["proof_source", "proof_source"], "L1"),
    ("research", ["unclassified_but_safe"], "L1"),
    ("research", [True], "L1"), ("research", "metadata", "L1"),
])
def test_unknown_or_ambiguous_classifications_are_not_exemptions(pin, purpose, changes, requested):
    with pytest.raises(ContractError):
        level_plan(purpose, changes, requested, expected_contract_sha256=pin)


@pytest.fixture
def limits():
    return {
        "wall_seconds": 3600, "memory_bytes": 1024, "scratch_bytes": 4096,
        "cpu_count": 2, "max_processes": 8, "output_bytes": 1024,
    }


@pytest.fixture
def capacity():
    return {"memory_bytes": 2048, "scratch_bytes": 8192, "cpu_count": 4, "max_processes": 16}


def test_declared_resources_are_checked_without_claiming_host_authenticity(pin, limits, capacity):
    assert check_resource_limits(limits, capacity, expected_contract_sha256=pin) is None


@pytest.mark.parametrize("value", [True, False, 0, -1, None, 1.5, "unlimited"])
def test_resource_limits_reject_missing_or_unbounded_numeric_values(pin, limits, capacity, value):
    limits["wall_seconds"] = value
    with pytest.raises(ContractError):
        check_resource_limits(limits, capacity, expected_contract_sha256=pin)


@pytest.mark.parametrize("fault", ["missing", "extra", "wall", "memory", "cpu", "output", "bad_capacity"])
def test_numeric_admission_has_no_implicit_resource_fallback(pin, limits, capacity, fault):
    if fault == "missing":
        limits.pop("scratch_bytes")
    elif fault == "extra":
        limits["reset_deadline_per_stage"] = True
    elif fault == "wall":
        limits["wall_seconds"] = 7201
    elif fault == "memory":
        limits["memory_bytes"] = 2049
    elif fault == "cpu":
        limits["cpu_count"] = 5
    elif fault == "output":
        limits["output_bytes"] = 4097
    else:
        capacity["memory_bytes"] = True
    with pytest.raises(ContractError):
        check_resource_limits(limits, capacity, expected_contract_sha256=pin)
