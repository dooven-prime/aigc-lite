from copy import deepcopy

import pytest
from aigc_lite_casepacks.conversation_slice_v0 import (
    SliceError,
    create_slice,
    identity,
    verify_slice,
)
from aigc_lite_casepacks.conversation_slice_v0.model import HISTORY_VERSION, canonical
from conftest import reseal


def _verify(inputs, expected, candidate):
    return verify_slice(candidate, inputs["history"], inputs["contract"], expected_cut=8, **expected)


@pytest.mark.parametrize(("record_id", "field", "value"), [
    ("a0", "status", "proved"), ("a0", "scope", "B and all n"),
    ("a0", "value", {"statement": "A", "general_case": "proved"}),
    ("e0", "status", "succeeded"), ("o0", "status", "resolved"),
    ("f0", "status", "referenced"), ("c0", "value", {"order": [1, 0]}),
])
def test_coherent_rehash_cannot_promote_results_or_widen_scope(inputs, expected, candidate, record_id, field, value):
    record = next(item for item in candidate["state"]["records"] if item["id"] == record_id)
    record[field] = value
    with pytest.raises(SliceError) as error:
        _verify(inputs, expected, reseal(candidate))
    assert error.value.code == "record_mutation"
    assert error.value.path.endswith("." + field)


@pytest.mark.parametrize("fault", ["text", "order", "missing", "role", "metadata_type", "extra_field"])
def test_suffix_is_exact_even_after_candidate_rehash(inputs, expected, candidate, fault):
    if fault == "text":
        candidate["suffix"][0]["content"] += " changed"
    elif fault == "order":
        candidate["suffix"].reverse()
    elif fault == "missing":
        candidate["suffix"].pop()
    elif fault == "role":
        candidate["suffix"][0]["role"] = "developer"
    elif fault == "metadata_type":
        candidate["suffix"][0]["metadata"] = {"count": True}
    else:
        candidate["suffix"][0]["silent_rewrite"] = True
    with pytest.raises(SliceError) as error:
        _verify(inputs, expected, reseal(candidate))
    assert error.value.code == "suffix_mutation"


@pytest.mark.parametrize("fault", ["source", "delete_constraint", "delete_instruction", "self_status", "wrong_contract", "suffix_ledger"])
def test_source_coverage_and_instruction_mutations_fail_closed(inputs, expected, candidate, fault):
    if fault == "source":
        candidate["provenance"]["records"]["a0"][0]["message_sha256"] = "0" * 64
    elif fault == "delete_constraint":
        candidate["state"]["records"] = [item for item in candidate["state"]["records"] if item["id"] != "c1"]
    elif fault == "delete_instruction":
        candidate["state"]["instructions"] = []
    elif fault == "self_status":
        candidate["qualified"] = True
    elif fault == "wrong_contract":
        candidate["contract_sha256"] = "0" * 64
    else:
        candidate["suffix_records"].append(deepcopy(candidate["state"]["records"][0]))
    with pytest.raises(SliceError):
        _verify(inputs, expected, reseal(candidate))


@pytest.mark.parametrize("fault", ["duplicate_message", "branch", "bad_status", "scope_missing", "quote", "unknown_dependency", "forward_dependency", "ambiguous_revision", "unknown_requirement", "unknown_protected", "boolean_budget", "unsupported_task"])
def test_malformed_source_or_contract_is_not_repaired_implicitly(inputs, fault):
    history, contract = inputs["history"], inputs["contract"]
    if fault == "duplicate_message":
        history["messages"][1]["id"] = history["messages"][0]["id"]
    elif fault == "branch":
        history["messages"][8]["parent_id"] = "m2"
    elif fault == "bad_status":
        history["records"][1]["status"] = "succeeded"
    elif fault == "scope_missing":
        history["records"][1]["scope"] = ""
    elif fault == "quote":
        history["records"][1]["sources"][0]["quote_sha256"] = "0" * 64
    elif fault == "unknown_dependency":
        history["records"][1]["depends_on"] = ["absent"]
    elif fault == "forward_dependency":
        history["records"][1]["depends_on"] = ["z0"]
    elif fault == "ambiguous_revision":
        history["records"][-1]["key"] = "claim/A"
    elif fault == "unknown_requirement":
        history["messages"][8]["requires"] = ["absent"]
    elif fault == "unknown_protected":
        contract["protected_keys"] = ["absent"]
    elif fault == "boolean_budget":
        contract["max_state_bytes"] = True
    else:
        contract["tasks"][0]["operation"] = "prove_arbitrary_future_equivalence"
    with pytest.raises(SliceError):
        create_slice(history, contract, cut=8, expected_history_sha256=identity("history", history),
                     expected_contract_sha256=identity("contract", contract))


def tool_history():
    return {"version": HISTORY_VERSION, "id": "synthetic-tool-transaction", "records": [],
            "messages": [
                {"id": "t0", "role": "assistant", "content": "", "tool_calls": [{"id": "call0", "function": {"name": "write_file"}}]},
                {"id": "t1", "role": "tool", "tool_call_id": "call0", "content": "completed"},
                {"id": "t2", "role": "user", "content": "Continue without repeating the write."},
            ]}


@pytest.mark.parametrize(("cut", "allowed"), [(0, True), (1, False), (2, True), (3, True)])
def test_cut_cannot_split_a_tool_transaction(inputs, cut, allowed):
    history = tool_history()
    expected = {"expected_history_sha256": identity("history", history),
                "expected_contract_sha256": identity("contract", inputs["contract"])}
    if allowed:
        candidate = create_slice(history, inputs["contract"], cut=cut, **expected)
        assert candidate["suffix"] == history["messages"][cut:]
    else:
        with pytest.raises(SliceError) as error:
            create_slice(history, inputs["contract"], cut=cut, **expected)
        assert error.value.code == "tool_boundary"


def test_pending_prefix_tool_call_blocks_slicing(inputs):
    history = tool_history()
    history["messages"] = history["messages"][:1]
    with pytest.raises(SliceError) as error:
        create_slice(history, inputs["contract"], cut=1, expected_history_sha256=identity("history", history),
                     expected_contract_sha256=identity("contract", inputs["contract"]))
    assert error.value.code == "tool_boundary"


@pytest.mark.parametrize("value", [float("nan"), float("inf"), {1: "non-string key"}, {"x": object()}])
def test_non_json_inputs_are_rejected(value):
    with pytest.raises(SliceError):
        canonical(value)


def test_cycles_are_rejected_without_recursing_forever():
    value = []
    value.append(value)
    with pytest.raises(SliceError):
        canonical(value)
