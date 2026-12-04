import hashlib
from copy import deepcopy

import pytest
from aigc_lite_casepacks.conversation_slice_v0 import (
    SliceError,
    cite,
    compare_tasks,
    create_slice,
    identity,
    reconnect,
    verify_slice,
)
from aigc_lite_casepacks.conversation_slice_v0.demo import demo
from aigc_lite_casepacks.conversation_slice_v0.model import canonical
from conftest import reseal


@pytest.mark.parametrize("cut", range(11))
def test_all_cut_boundaries_preserve_the_exact_suffix_and_task_projections(inputs, expected, cut):
    history, contract = inputs["history"], inputs["contract"]
    original = deepcopy(inputs)
    candidate = create_slice(history, contract, cut=cut, **expected)
    connected = reconnect(candidate, history, contract, expected_cut=cut, **expected)
    assert canonical(connected["messages"]) == canonical(history["messages"][cut:])
    assert connected["tool_execution"] == "NEVER_REPLAY"
    assert connected["mode"] == "DATA_ONLY"
    assert connected["prompt_role_assignment"] == "NOT_PERFORMED"
    result = compare_tasks(candidate, history, contract, expected_cut=cut, **expected)
    assert result["status"] == "PASS_DECLARED_TASK_PROJECTIONS"
    assert result["task_count"] == 4
    assert result["model_behavior_equivalence"] == "NOT_EVALUATED"
    assert result["annotation_entailment"] == "NOT_CHECKED"
    assert result["qualification"] == "NOT_REQUESTED"
    assert inputs == original


def test_demo_keeps_partial_proof_failure_and_open_obligation_but_drops_irrelevant_record():
    result = demo()
    assert "z0" not in result["retained_record_ids"]
    assert result["suffix_message_ids"] == ["m8", "m9"]
    answers = {item["task_id"]: item["answer"] for item in result["task_comparison"]["answers"]}
    assert answers["proof-scope"]["status"] == "partial"
    assert answers["proof-scope"]["scope"] == "B and n = 4 only"
    assert answers["experiment-outcome"]["status"] == "failed"
    assert answers["file-status"]["status"] == "unverified"
    assert answers["remaining-work"][0]["status"] == "open"
    trace = result["structural_check"]["retention"]
    assert trace["policy"] == "DECLARED_DEPENDENCY_AND_REVISION_CLOSURE"
    retained = {item["record_id"]: item["reasons"] for item in trace["retained"]}
    assert "dependency_of:a0" in retained["c0"]
    assert "suffix_message:m8" in retained["a0"]
    assert trace["omitted_prefix_record_ids"] == ["z0"]


def test_generated_and_reconnected_data_do_not_alias_originals(inputs, expected, candidate):
    connected = reconnect(candidate, inputs["history"], inputs["contract"], expected_cut=8, **expected)
    connected["messages"][0]["content"] = "changed"
    assert candidate["suffix"][0]["content"] != "changed"
    candidate["state"]["records"][0]["value"]["order"] = [1, 0]
    assert inputs["history"]["records"][0]["value"]["order"] == [0, 1]


def test_explicit_suffix_dependency_keeps_otherwise_irrelevant_context(inputs):
    inputs["history"]["messages"][8]["requires"].append("z0")
    candidate = _create(inputs)
    assert "z0" in {record["id"] for record in candidate["state"]["records"]}


def _create(inputs, cut=8):
    return create_slice(inputs["history"], inputs["contract"], cut=cut,
                        expected_history_sha256=identity("history", inputs["history"]),
                        expected_contract_sha256=identity("contract", inputs["contract"]))


def _check(inputs, candidate, cut=8):
    return compare_tasks(candidate, inputs["history"], inputs["contract"],
                         expected_cut=cut,
                         expected_history_sha256=identity("history", inputs["history"]),
                         expected_contract_sha256=identity("contract", inputs["contract"]))


@pytest.mark.parametrize("cut", [8, 10])
def test_append_only_revision_keeps_original_lineage_and_current_scope(inputs, cut):
    history = inputs["history"]
    revision = deepcopy(history["records"][1])
    revision.update(id="a1", message_id="m9", status="unresolved", scope="B and n >= 5",
                    sources=[cite(history["messages"][9])], supersedes="a0")
    history["records"].append(revision)
    candidate = _create(inputs, cut)
    all_records = candidate["state"]["records"] + candidate["suffix_records"]
    assert {"a0", "a1"} <= {record["id"] for record in all_records}
    assert history["records"][1]["status"] == "partial"
    result = _check(inputs, candidate, cut)
    assert result["status"] == "PASS_DECLARED_TASK_PROJECTIONS"
    assert result["answers"][0]["answer"]["id"] == "a1"


def test_a_revised_dependency_is_preserved_and_explicitly_marked_for_review(inputs):
    history = inputs["history"]
    revision = deepcopy(history["records"][0])
    revision.update(id="c2", message_id="m9", status="withdrawn", sources=[cite(history["messages"][9])], supersedes="c0")
    history["records"].append(revision)
    candidate = _create(inputs, 10)
    assert {"c0", "c2"} <= {record["id"] for record in candidate["state"]["records"]}
    result = _check(inputs, candidate, 10)
    dependency = result["answers"][0]["answer"]["dependency_revisions"][0]
    assert dependency == {"record_id": "c0", "current_record_id": "c2", "alignment": "SUPERSEDED_REFERENCE"}


def test_unknown_task_key_is_explicitly_unrecorded_not_inferred_false(inputs):
    inputs["contract"]["tasks"].append({"id": "missing", "operation": "lookup", "key": "not-in-source"})
    result = _check(inputs, _create(inputs))
    assert result["answers"][-1]["answer"] == {"status": "UNRECORDED"}


def test_unicode_spans_hash_exact_code_points_without_newline_normalization(inputs):
    message = inputs["history"]["messages"][2]
    message["content"] = "局部结论：B 且 n=4\r\n尚未证明一般情形。"
    source = cite(message, 5, 14)
    assert source["quote_sha256"] == hashlib.sha256(message["content"][5:14].encode()).hexdigest()
    inputs["history"]["records"][1]["sources"] = [source]
    candidate = _create(inputs)
    assert _check(inputs, candidate)["status"] == "PASS_DECLARED_TASK_PROJECTIONS"


def test_provenance_verifies_quotes_not_the_truth_or_entailment_of_annotations(inputs):
    inputs["history"]["records"][1]["value"] = {"unreviewed_annotation": "This is not established by a quote hash"}
    checked = _check(inputs, _create(inputs))
    assert checked["annotation_entailment"] == "NOT_CHECKED"
    assert checked["model_behavior_equivalence"] == "NOT_EVALUATED"


def test_budget_exhaustion_refuses_instead_of_dropping_protected_state(inputs):
    inputs["contract"]["max_state_bytes"] = 1
    with pytest.raises(SliceError, match="no obligation was silently dropped"):
        _create(inputs)


@pytest.mark.parametrize("cut", [True, False, -1, 11, 0.5, "8"])
def test_invalid_cut_is_not_coerced(inputs, expected, cut):
    with pytest.raises(SliceError) as error:
        create_slice(inputs["history"], inputs["contract"], cut=cut, **expected)
    assert error.value.code == "cut"


def test_history_and_contract_must_match_external_expected_identities(inputs, expected, candidate):
    inputs["history"]["messages"][0]["content"] += " changed"
    with pytest.raises(SliceError) as error:
        verify_slice(candidate, inputs["history"], inputs["contract"], expected_cut=8, **expected)
    assert error.value.path == "history"


def test_another_valid_cut_cannot_replace_the_requested_suffix(inputs, expected):
    other = create_slice(inputs["history"], inputs["contract"], cut=9, **expected)
    with pytest.raises(SliceError) as error:
        verify_slice(other, inputs["history"], inputs["contract"], expected_cut=8, **expected)
    assert error.value.code == "cut_binding"
    assert error.value.path == "slice.cut"


def test_metadata_number_cannot_be_replaced_by_a_boolean(inputs):
    inputs["history"]["messages"][8]["metadata"] = {"count": 1}
    candidate = _create(inputs)
    candidate["suffix"][0]["metadata"]["count"] = True
    with pytest.raises(SliceError) as error:
        _check(inputs, reseal(candidate))
    assert error.value.code == "suffix_mutation"
