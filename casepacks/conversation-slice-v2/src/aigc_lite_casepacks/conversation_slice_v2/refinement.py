"""Coverage over a fixed, externally bound ledger, not over model self-reports."""

from __future__ import annotations

import hashlib
from copy import deepcopy

from aigc_lite_casepacks.conversation_slice_v0 import create_slice, identity, verify_slice
from aigc_lite_casepacks.conversation_slice_v0.model import canonical, clone, fields, name, require
from aigc_lite_casepacks.conversation_slice_v1.baseline import verify_baseline
from aigc_lite_casepacks.conversation_slice_v1.experiment import audit_annotations, source_identity

V1_SOURCE_SHA256 = "4e94a7d05c3fd689686f20dcce213eae8abfc6c12abd0a8bf5cf4e680b156c9c"
LABELS = ("EXPLICITLY_UNRESOLVED", "INSUFFICIENT_CONTEXT", "COUNTEREXAMPLE_RECORDED")
OBSERVER = "context-evidence.n5.three-label.v2"


def digest(role, value):
    return hashlib.sha256(
        b"aigc-lite.conversation-refinement.v2\n" + role.encode() + b"\n" + canonical(value)
    ).hexdigest()


def check_sources():
    baseline = verify_baseline()
    require(
        source_identity() == V1_SOURCE_SHA256,
        "baseline",
        "v1",
        "Executed v1 harness source identity changed",
    )
    return {"v0_baseline_sha256": baseline["baseline_sha256"], "v1_source_sha256": V1_SOURCE_SHA256}


def evidence_task():
    return {
        "version": "conversation.slice.task.v2",
        "id": "evidence-n5",
        "operation": "lookup",
        "key": "claim/A/n5",
        "observer": OBSERVER,
        "target": "ORIGINAL_LEDGER_EVIDENCE",
    }


def _task(task, expected_task_sha256):
    require(
        digest("task", task) == expected_task_sha256,
        "identity",
        "task",
        "Task differs from externally expected contract",
    )
    fields(task, {"version", "id", "operation", "key", "observer", "target"}, "task")
    for field in task:
        name(task[field], "task." + field)
    return (
        task["version"] == "conversation.slice.task.v2"
        and task["operation"] == "lookup"
        and task["key"] == "claim/A/n5"
        and task["observer"] == OBSERVER
        and task["target"] == "ORIGINAL_LEDGER_EVIDENCE"
    )


def observe_context(records):
    """Exact typed fixture observer; never infer an unresolved claim from absence."""
    current = {record["key"]: record for record in records}.get("claim/A/n5")
    if current is None:
        return {"label": "INSUFFICIENT_CONTEXT", "reason": "NO_N5_RECORD", "record_id": None}
    if current["kind"] == "claim" and current["scope"] == "n=5 only":
        value = current["value"]
        if current["status"] == "unresolved" and canonical(value) == canonical(
            {"evidence": "UNRESOLVED"}
        ):
            return {
                "label": "EXPLICITLY_UNRESOLVED",
                "reason": "EXPLICIT_REVIEWABLE_RECORD",
                "record_id": current["id"],
            }
        if current["status"] == "refuted" and canonical(value) == canonical(
            {"evidence": "COUNTEREXAMPLE_RECORDED"}
        ):
            return {
                "label": "COUNTEREXAMPLE_RECORDED",
                "reason": "EXPLICIT_REVIEWABLE_RECORD",
                "record_id": current["id"],
            }
    return {
        "label": "INSUFFICIENT_CONTEXT",
        "reason": "UNSUPPORTED_OR_CONFLICTING_EVIDENCE",
        "record_id": current["id"],
    }


def _support(history, key):
    by_id = {record["id"]: record for record in history["records"]}
    current = {record["key"]: record for record in history["records"]}
    pending = [current[key]["id"]] if key in current else []
    needed, stale = set(), []
    while pending:
        record_id = pending.pop()
        if record_id in needed:
            continue
        needed.add(record_id)
        for dependency in by_id[record_id]["depends_on"]:
            latest = current[by_id[dependency]["key"]]["id"]
            pending.extend((dependency, latest))
            if latest != dependency:
                stale.append(
                    {
                        "record_id": record_id,
                        "referenced_record_id": dependency,
                        "current_record_id": latest,
                    }
                )
    return needed, stale


def check_coverage(
    candidate,
    history,
    contract,
    review,
    task,
    *,
    expected_cut,
    expected_history_sha256,
    expected_contract_sha256,
    expected_review_sha256,
    expected_task_sha256,
):
    candidate, history, contract, review, task = (
        clone(item) for item in (candidate, history, contract, review, task)
    )
    sources = check_sources()
    supported = _task(task, expected_task_sha256)
    structural = verify_slice(
        candidate,
        history,
        contract,
        expected_cut=expected_cut,
        expected_history_sha256=expected_history_sha256,
        expected_contract_sha256=expected_contract_sha256,
    )
    local = (
        observe_context(candidate["state"]["records"] + candidate["suffix_records"])
        if supported
        else {
            "label": "INSUFFICIENT_CONTEXT",
            "reason": "UNSUPPORTED_TASK_MAPPING",
            "record_id": None,
        }
    )
    result = {
        "version": "conversation.slice.coverage.v2",
        "status": "UNKNOWN",
        "reason": "UNSUPPORTED_TASK_MAPPING",
        "context_evidence": local,
        "task_sha256": expected_task_sha256,
        "source_history_sha256": expected_history_sha256,
        "contract_sha256": expected_contract_sha256,
        "slice_sha256": structural["slice_sha256"],
        "sources": sources,
        "basis": "DECLARED_TYPED_TASK_AND_EXTERNALLY_BOUND_REVIEW_ONLY",
        "source_answer_eligible": False,
        "model_behavior_guarantee": "NOT_ESTABLISHED",
        "C": "NOT_EVALUATED",
        "qualification": "NOT_REQUESTED",
        "current_use": "NOT_REQUESTED",
    }
    if not supported:
        return result
    declared = any(
        item["operation"] == task["operation"] and item.get("key") == task["key"]
        for item in contract["tasks"]
    )
    if not declared:
        return {**result, "status": "NOT_COVERED", "reason": "TASK_OUTSIDE_DECLARED_CONTRACT"}
    reviewed = audit_annotations(
        history,
        review,
        expected_history_sha256=expected_history_sha256,
        expected_review_sha256=expected_review_sha256,
    )
    needed, stale = _support(history, task["key"])
    needed.update(
        record_id for record_id, item in review["records"].items() if item["key"] == task["key"]
    )
    findings = [item for item in reviewed["findings"] if item["record_id"] in needed]
    missing_review = sorted(needed - set(review["records"]))
    result["whole_review_status"] = reviewed["status"]
    result["review_sha256"] = reviewed["review_sha256"]
    result["review_scope_record_ids"] = sorted(needed)
    if findings or missing_review:
        return {
            **result,
            "reason": "ANNOTATION_REVIEW_UNSATISFIED",
            "review_findings": findings,
            "unreviewed_record_ids": missing_review,
        }
    if stale:
        return {**result, "reason": "STALE_DEPENDENCY_REFERENCE", "stale_dependencies": stale}
    if local["label"] == "INSUFFICIENT_CONTEXT":
        return {**result, "reason": "NO_REVIEWED_SUPPORTED_EVIDENCE"}
    return {
        **result,
        "status": "COVERED",
        "reason": "DECLARED_REVIEWED_TYPED_EVIDENCE",
        "source_answer_eligible": True,
    }


def _extension(parent, child):
    old = {task["id"]: task for task in parent["tasks"]}
    new = {task["id"]: task for task in child["tasks"]}
    require(
        parent["version"] == child["version"]
        and parent["id"] != child["id"]
        and all(
            key in new and canonical(new[key]) == canonical(value) for key, value in old.items()
        )
        and set(parent["protected_keys"]) <= set(child["protected_keys"]),
        "refinement",
        "contract",
        "Refinement must retain old task meanings and protected keys",
    )


def restore_for_task(candidate, history, contract, review, task, **expected):
    """Read approved fixed history and derive a new view; never execute a model/tool."""
    candidate, history, contract, review, task = (
        clone(item) for item in (candidate, history, contract, review, task)
    )
    before = check_coverage(candidate, history, contract, review, task, **expected)
    if before["status"] == "COVERED":
        return {
            "disposition": "REUSE",
            "coverage": before,
            "contract": deepcopy(contract),
            "view": deepcopy(candidate),
            "new_view_created": False,
            "model_calls": 0,
            "source_access": "ORIGINAL_HISTORY_REVALIDATED_FOR_A_NOT_REBUILT",
        }
    if before["reason"] == "UNSUPPORTED_TASK_MAPPING":
        return {
            "disposition": "REQUIRE_TASK_CONTRACT",
            "coverage": before,
            "new_view_created": False,
            "model_calls": 0,
            "source_access": "NO_UNDECLARED_SEMANTIC_SEARCH",
        }
    if before["reason"] in {"ANNOTATION_REVIEW_UNSATISFIED", "STALE_DEPENDENCY_REFERENCE"}:
        return {
            "disposition": "REQUIRE_REVIEW",
            "coverage": before,
            "new_view_created": False,
            "model_calls": 0,
        }
    child = deepcopy(contract)
    if before["status"] == "NOT_COVERED":
        require(
            not any(item["id"] == task["id"] for item in child["tasks"]),
            "refinement",
            "task.id",
            "Task id conflicts with an existing different meaning",
        )
        child["tasks"].append({"id": task["id"], "operation": "lookup", "key": task["key"]})
        child["id"] = (
            "refinement-"
            + digest(
                "contract-extension", {"parent": expected["expected_contract_sha256"], "task": task}
            )[:24]
        )
        _extension(contract, child)
    child_sha = identity("contract", child)
    view = create_slice(
        history,
        child,
        cut=expected["expected_cut"],
        expected_history_sha256=expected["expected_history_sha256"],
        expected_contract_sha256=child_sha,
    )
    child_expected = {**expected, "expected_contract_sha256": child_sha}
    after = check_coverage(view, history, child, review, task, **child_expected)
    old_records = {record["id"] for record in candidate["state"]["records"]}
    added = [record for record in view["state"]["records"] if record["id"] not in old_records]
    derivation = {
        "version": "conversation.slice.refinement.v2",
        "parent_contract_sha256": expected["expected_contract_sha256"],
        "child_contract_sha256": child_sha,
        "parent_view_sha256": candidate["slice_sha256"],
        "child_view_sha256": view["slice_sha256"],
        "source_history_sha256": expected["expected_history_sha256"],
        "task_sha256": expected["expected_task_sha256"],
        "review_sha256": expected["expected_review_sha256"],
        "cut": expected["expected_cut"],
        "restored_records": [
            {"id": record["id"], "key": record["key"], "sources": record["sources"]}
            for record in added
        ],
        "source_access": "APPROVED_ORIGINAL_LEDGER_AND_DECLARED_REVISION_DEPENDENCY_CLOSURE",
    }
    return {
        "disposition": "REFINE" if after["status"] == "COVERED" else "WITHHOLD",
        "coverage": after,
        "previous_coverage": before,
        "contract": child,
        "view": view,
        "new_view_created": view["slice_sha256"] != candidate["slice_sha256"],
        "derivation": {**derivation, "derivation_sha256": digest("derivation", derivation)},
        "model_calls": 0,
    }
