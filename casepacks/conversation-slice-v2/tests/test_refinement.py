from copy import deepcopy

import pytest
from aigc_lite_casepacks.conversation_slice_v0 import SliceError, cite, identity
from aigc_lite_casepacks.conversation_slice_v0.model import canonical
from aigc_lite_casepacks.conversation_slice_v1.experiment import (
    fixtures,
    make_plan,
    source_text_identity,
)
from aigc_lite_casepacks.conversation_slice_v2.controls import (
    bindings,
    create_view,
    demo,
    next_model_plan,
    partitions,
)
from aigc_lite_casepacks.conversation_slice_v2.refinement import (
    _extension,
    check_coverage,
    check_sources,
    evidence_task,
    observe_context,
    restore_for_task,
)


@pytest.fixture
def case():
    histories, reviews, q, q_plus = fixtures()
    return histories["h2"], reviews["h2"], q, q_plus, evidence_task()


def test_previous_source_and_executed_plan_are_not_rebound():
    assert (
        check_sources()["v1_source_sha256"]
        == "4e94a7d05c3fd689686f20dcce213eae8abfc6c12abd0a8bf5cf4e680b156c9c"
    )
    assert (
        make_plan()["plan_sha256"]
        == "8c0c859e1b081e9a6902fd9cbc90ede3695aee4f44947c8c858c1c798cc80180"
    )


def test_three_labels_separate_explicit_status_from_missing_evidence():
    result = demo()
    expected = {
        "full": {"h1": "EXPLICITLY_UNRESOLVED", "h2": "COUNTEREXAMPLE_RECORDED"},
        "slice-Q": {"h1": "INSUFFICIENT_CONTEXT", "h2": "INSUFFICIENT_CONTEXT"},
        "slice-Q-plus": {"h1": "EXPLICITLY_UNRESOLVED", "h2": "COUNTEREXAMPLE_RECORDED"},
    }
    assert result["typed_control_matrix"] == expected
    assert result["expected_next_model_matrix"] == expected
    assert result["next_model_data_status"] == "EXPECTED_NOT_OBSERVED"
    assert result["model_calls"] == 0


def test_declared_observer_partition_is_strictly_refined_on_the_fixed_fixture_universe():
    histories, _reviews, q, q_plus = fixtures()
    assert partitions(histories, q) == [["h1", "h2"]]
    assert partitions(histories, q_plus) == [["h1"], ["h2"]]


def test_contract_gate_does_not_use_a_model_assertion(case):
    history, review, q, _q_plus, task = case
    view = create_view(history, q)
    result = check_coverage(view, history, q, review, task, **bindings(history, q, review, task))
    assert result["status"] == "NOT_COVERED"
    assert result["source_answer_eligible"] is False
    assert result["context_evidence"]["label"] == "INSUFFICIENT_CONTEXT"
    task["model_says_I_know"] = True
    with pytest.raises(SliceError):
        check_coverage(view, history, q, review, task, **bindings(history, q, review, task))


def test_restore_reads_the_original_ledger_and_preserves_old_contract_view_and_suffix(case):
    history, review, q, _q_plus, task = case
    old = create_view(history, q)
    original = canonical({"history": history, "view": old, "contract": q, "review": review})
    result = restore_for_task(old, history, q, review, task, **bindings(history, q, review, task))
    assert result["disposition"] == "REFINE"
    assert result["coverage"]["status"] == "COVERED"
    assert result["coverage"]["model_behavior_guarantee"] == "NOT_ESTABLISHED"
    assert result["view"]["suffix"] == old["suffix"]
    assert result["derivation"]["parent_view_sha256"] == old["slice_sha256"]
    assert result["derivation"]["parent_contract_sha256"] == identity("contract", q)
    assert [item["id"] for item in result["derivation"]["restored_records"]] == ["a5"]
    assert result["derivation"]["restored_records"][0]["sources"][0]["message_id"] == "m2"
    assert result["coverage"]["source_answer_eligible"] is True
    assert canonical({"history": history, "view": old, "contract": q, "review": review}) == original


def test_repeat_request_reuses_the_verified_child_without_another_revision(case):
    history, review, q, _q_plus, task = case
    child = restore_for_task(
        create_view(history, q), history, q, review, task, **bindings(history, q, review, task)
    )
    result = restore_for_task(
        child["view"],
        history,
        child["contract"],
        review,
        task,
        **bindings(history, child["contract"], review, task),
    )
    assert result["disposition"] == "REUSE"
    assert result["new_view_created"] is False
    assert result["view"]["slice_sha256"] == child["view"]["slice_sha256"]
    assert "REVALIDATED" in result["source_access"]


@pytest.mark.parametrize("failure", ["missing_review", "wrong_scope", "stale_dependency"])
def test_declared_query_and_model_label_are_not_enough_when_review_or_dependency_is_invalid(
    case, failure
):
    history, review, _q, q_plus, task = case
    if failure == "missing_review":
        review["records"].pop("a5")
    elif failure == "wrong_scope":
        history["records"][2]["scope"] = "all n"
    else:
        message = {
            "id": "m4",
            "role": "user",
            "content": "The definition of A is revised; previous claims require review.",
        }
        history["messages"].append(message)
        revision = deepcopy(history["records"][0])
        revision.update(id="def1", message_id="m4", sources=[cite(message)], supersedes="def")
        history["records"].append(revision)
        review["source_text_sha256"] = source_text_identity(history)
        review["records"]["def1"] = deepcopy(review["records"]["def"])
    result = check_coverage(
        create_view(history, q_plus),
        history,
        q_plus,
        review,
        task,
        **bindings(history, q_plus, review, task),
    )
    assert result["status"] == "UNKNOWN"
    assert result["source_answer_eligible"] is False


def test_review_is_scoped_to_the_requested_task_support_not_unrelated_records(case):
    history, review, _q, q_plus, task = case
    review["records"].pop("a4")
    result = check_coverage(
        create_view(history, q_plus),
        history,
        q_plus,
        review,
        task,
        **bindings(history, q_plus, review, task),
    )
    assert result["whole_review_status"] == "UNREVIEWED_RECORDS"
    assert result["review_scope_record_ids"] == ["a5", "def"]
    assert result["status"] == "COVERED"


def test_unknown_natural_language_mapping_is_not_automatically_enrolled(case):
    history, review, q, _q_plus, task = case
    task["operation"] = "natural-language"
    result = restore_for_task(
        create_view(history, q), history, q, review, task, **bindings(history, q, review, task)
    )
    assert result["disposition"] == "REQUIRE_TASK_CONTRACT"
    assert result["coverage"]["status"] == "UNKNOWN"
    assert result["new_view_created"] is False


def test_original_history_change_or_view_tampering_is_not_a_normal_restoration_request(case):
    history, review, q, _q_plus, task = case
    old = create_view(history, q)
    expected = bindings(history, q, review, task)
    history["messages"][2]["content"] += " changed"
    with pytest.raises(SliceError):
        restore_for_task(old, history, q, review, task, **expected)


def test_missing_original_history_is_not_recoverable_from_a_slice_hash(case):
    history, review, q, _q_plus, task = case
    with pytest.raises(SliceError):
        restore_for_task(
            create_view(history, q), None, q, review, task, **bindings(history, q, review, task)
        )


def test_recovery_cannot_invent_an_annotation_from_unregistered_source_text(case):
    history, review, q, _q_plus, task = case
    history["records"] = [record for record in history["records"] if record["id"] != "a5"]
    result = restore_for_task(
        create_view(history, q), history, q, review, task, **bindings(history, q, review, task)
    )
    assert result["disposition"] == "WITHHOLD"
    assert result["coverage"]["source_answer_eligible"] is False
    assert result["coverage"]["reason"] == "ANNOTATION_REVIEW_UNSATISFIED"
    assert all(record["id"] != "a5" for record in result["view"]["state"]["records"])


def test_budget_failure_cannot_drop_old_tasks_or_claim_success(case):
    history, review, q, _q_plus, task = case
    old = create_view(history, q)
    q["max_state_bytes"] = len(canonical({"state": old["state"], "provenance": old["provenance"]}))
    old = create_view(history, q)
    with pytest.raises(SliceError) as error:
        restore_for_task(old, history, q, review, task, **bindings(history, q, review, task))
    assert error.value.code == "state_budget"


@pytest.mark.parametrize(
    "fault",
    ["drop_task", "change_old_meaning", "drop_protection", "reuse_identity", "change_version"],
)
def test_nonmonotone_contract_changes_are_not_called_partition_refinement(case, fault):
    _history, _review, q, _q_plus, _task = case
    q["protected_keys"] = ["definition/A"]
    child = deepcopy(q)
    child["id"] = "new-contract"
    if fault == "drop_task":
        child["tasks"] = []
    elif fault == "change_old_meaning":
        child["tasks"][0]["key"] = "other-key"
    elif fault == "drop_protection":
        child["protected_keys"] = []
    elif fault == "reuse_identity":
        child["id"] = q["id"]
    else:
        child["version"] = "different-observer-contract"
    with pytest.raises(SliceError):
        _extension(q, child)


def test_task_id_conflict_is_not_silently_renamed(case):
    history, review, q, _q_plus, task = case
    task["id"] = q["tasks"][0]["id"]
    with pytest.raises(SliceError) as error:
        restore_for_task(
            create_view(history, q), history, q, review, task, **bindings(history, q, review, task)
        )
    assert error.value.code == "refinement"


def test_next_model_table_is_an_unexecuted_new_protocol_not_relabelled_pilot_data():
    plan = next_model_plan()
    assert plan["status"] == "PROPOSED_NOT_AUTHORIZED_OR_EXECUTED"
    assert plan["observed_model_calls"] == 0
    requests = {item["id"]: item for item in plan["requests"]}
    assert len(requests) == 6
    assert requests["h1-slice-Q"]["expected_context_label"] == "INSUFFICIENT_CONTEXT"
    assert requests["h2-slice-Q"]["expected_context_label"] == "INSUFFICIENT_CONTEXT"
    assert requests["h1-slice-Q"]["source_behavior_preserved_by_material"] is False
    assert requests["h2-slice-Q"]["source_behavior_preserved_by_material"] is False
    assert requests["h1-slice-Q"]["messages"] == requests["h2-slice-Q"]["messages"]
    assert requests["h1-full"]["expected_context_label"] == "EXPLICITLY_UNRESOLVED"
    assert requests["h2-full"]["expected_context_label"] == "COUNTEREXAMPLE_RECORDED"


@pytest.mark.parametrize(
    "record",
    [
        None,
        {
            "kind": "claim",
            "key": "claim/A/n5",
            "id": "x",
            "scope": "n=5 only",
            "status": "proved",
            "value": {"evidence": "UNRESOLVED"},
        },
    ],
)
def test_absence_or_conflicting_status_cannot_be_reported_as_explicitly_unresolved(record):
    assert observe_context([] if record is None else [record])["label"] == "INSUFFICIENT_CONTEXT"
