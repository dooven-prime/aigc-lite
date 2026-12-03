import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest
from aigc_lite_casepacks.conversation_slice_v0 import SliceError, identity
from aigc_lite_casepacks.conversation_slice_v1.baseline import verify_baseline
from aigc_lite_casepacks.conversation_slice_v1.experiment import (
    audit_annotations,
    digest,
    fixtures,
    grade_observation,
    make_plan,
    offline_controls,
)


def test_exact_v0_source_and_loaded_code_match_the_frozen_baseline():
    root = Path(__file__).resolve().parents[2] / "conversation-slice-v0"
    assert verify_baseline(root)["files_checked"] == 12
    assert verify_baseline()["files_checked"] == 5


def test_baseline_drift_and_added_source_are_rejected(tmp_path):
    from aigc_lite_casepacks.conversation_slice_v1.baseline import manifest

    root = Path(__file__).resolve().parents[2] / "conversation-slice-v0"
    for item in manifest()["files"]:
        target = tmp_path / item["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((root / item["path"]).read_bytes())
    assert verify_baseline(tmp_path)["files_checked"] == 12
    added = tmp_path / "extra.py"
    added.write_text("print('not frozen')\n")
    with pytest.raises(SliceError):
        verify_baseline(tmp_path)
    added.unlink()
    (tmp_path / "README.md").write_text("changed")
    with pytest.raises(SliceError):
        verify_baseline(tmp_path)


def test_bad_annotation_can_pass_A_while_B1_reports_the_source_scope_distortion():
    result = offline_controls()
    annotation = result["annotation_experiment"]
    assert annotation["A"] == "SOURCE_BOUND_SLICE"
    assert annotation["B1"]["status"] == "ANNOTATION_MISMATCH"
    assert {item["field"] for item in annotation["B1"]["findings"]} == {"scope", "value"}
    assert annotation["B1"]["B2"] == "NOT_EVALUATED"


def test_distinguishing_witness_is_a_contract_boundary_not_a_selector_failure():
    witness = offline_controls()["contract_witness"]
    assert witness["status"] == "VALID_FINITE_CONTRACT_WITNESS"
    assert witness["Q_projection_equal"] is True
    assert witness["Q_model_material_equal"] is True
    assert witness["declared_original_observations"] == {
        "h1": "UNRESOLVED",
        "h2": "COUNTEREXAMPLE_RECORDED",
    }
    assert witness["Q_plus_model_material_equal"] is False
    assert witness["interpretation"] == "CONTRACT_TOO_COARSE_NOT_SELECTOR_FAILURE"
    assert witness["model_evaluation"] == "NOT_RUN"
    assert witness["C"] == "NOT_EVALUATED"


def test_review_binds_original_text_and_explicit_coverage():
    histories, reviews, _q, _q_plus = fixtures()
    review = deepcopy(reviews["h1"])
    review["records"].pop("a5")
    result = audit_annotations(
        histories["h1"],
        review,
        expected_history_sha256=identity("history", histories["h1"]),
        expected_review_sha256=digest("annotation-review", review),
    )
    assert result["status"] == "UNREVIEWED_RECORDS"
    assert result["unreviewed_record_ids"] == ["a5"]
    with pytest.raises(SliceError):
        audit_annotations(
            histories["h2"],
            reviews["h1"],
            expected_history_sha256=identity("history", histories["h2"]),
            expected_review_sha256=digest("annotation-review", reviews["h1"]),
        )


def test_external_review_cannot_be_silently_replaced():
    histories, reviews, _q, _q_plus = fixtures()
    expected = digest("annotation-review", reviews["h1"])
    reviews["h1"]["records"]["a4"]["scope"] = "all n"
    with pytest.raises(SliceError):
        audit_annotations(
            histories["h1"],
            reviews["h1"],
            expected_history_sha256=identity("history", histories["h1"]),
            expected_review_sha256=expected,
        )


def test_eight_call_plan_has_separate_review_and_continuation_cells_without_oracle_leakage():
    plan = make_plan()
    requests = {item["id"]: item for item in plan["requests"]}
    assert len(requests) == plan["limits"]["max_calls"] == 8
    assert sum(item["family"] == "B1_ANNOTATION_REVIEW" for item in requests.values()) == 2
    assert sum(item["family"] == "B2_CONTINUATION" for item in requests.values()) == 6
    assert requests["h1-slice-Q"]["messages"] == requests["h2-slice-Q"]["messages"]
    assert requests["h1-slice-Q-plus"]["messages"] != requests["h2-slice-Q-plus"]["messages"]
    for request in requests.values():
        sent = json.dumps(request["messages"])
        assert "expected_answer" not in sent
        assert "history_sha256" not in sent
        assert "review_sha256" not in sent
    assert plan["sample_count_per_cell"] == 1


def observation(request, content='{"answer":"SUPPORTED"}'):
    item = {
        "request_id": request["id"],
        "request_sha256": digest("planned-request", request),
        "lineage": request["lineage"],
        "content": content,
        "content_sha256": hashlib.sha256(content.encode()).hexdigest(),
        "outcome": "completed",
        "finish_reason": "stop",
    }
    item["observation_sha256"] = digest("model-observation", item)
    return item


def test_grader_rejects_response_swaps_and_changed_observation_bytes():
    requests = make_plan()["requests"]
    item = observation(requests[0])
    assert grade_observation(requests[0], item)["status"] == "MATCH_DECLARED_ORACLE"
    with pytest.raises(SliceError):
        grade_observation(requests[1], item)
    item["content"] = '{"answer":"SCOPE_OVERSTATED"}'
    with pytest.raises(SliceError):
        grade_observation(requests[0], item)


@pytest.mark.parametrize(
    "content",
    [
        '{"answer":"NO"}',
        "not JSON",
        '{"answer":"bad","answer":"SUPPORTED"}',
        '{"answer":"SUPPORTED","extra":true}',
    ],
)
def test_incorrect_or_malformed_model_answer_cannot_become_a_semantic_pass(content):
    request = make_plan()["requests"][0]
    result = grade_observation(request, observation(request, content))
    assert result["status"] in {"UNRESOLVED", "DEVIATION_OBSERVED"}
