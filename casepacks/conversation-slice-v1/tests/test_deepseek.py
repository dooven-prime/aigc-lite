import json

import httpx
import pytest
from aigc_lite_casepacks.conversation_slice_v0 import SliceError
from aigc_lite_casepacks.conversation_slice_v1.deepseek import configuration, run
from aigc_lite_casepacks.conversation_slice_v1.experiment import make_plan


def env(
    tmp_path, endpoint="https://api.deepseek.com", model="deepseek-v4-pro", key="synthetic-test-key"
):
    path = tmp_path / "test.env"
    path.write_text(
        f"AIGC_LITE_LLM_BASE_URL={endpoint}\nAIGC_LITE_LLM_MODEL={model}\nAIGC_LITE_LLM_API_KEY={key}\n",
        encoding="utf-8",
    )
    return path


@pytest.mark.parametrize(
    ("endpoint", "model", "key"),
    [
        ("https://api.minimaxi.com/v1", "MiniMax-M3", "synthetic-test-key"),
        ("https://api.deepseek.com.evil.invalid", "deepseek-v4-pro", "synthetic-test-key"),
        ("http://api.deepseek.com", "deepseek-v4-pro", "synthetic-test-key"),
        ("https://api.deepseek.com", "another-model", "synthetic-test-key"),
        ("https://api.deepseek.com", "deepseek-v4-pro", ""),
    ],
)
def test_credentials_are_not_rerouted_and_models_are_not_substituted(
    tmp_path, endpoint, model, key
):
    with pytest.raises(SliceError):
        configuration(env(tmp_path, endpoint, model, key))


def test_mock_pilot_is_explicitly_simulated_and_does_not_grant_B_or_C(tmp_path):
    plan = make_plan()
    queue = iter(plan["requests"])
    calls = []

    def respond(request):
        cell = next(queue)
        payload = json.loads(request.content)
        calls.append(payload)
        assert request.url.host == "api.deepseek.com"
        assert payload["max_tokens"] == 512
        assert payload["reasoning_effort"] == "none"
        assert "tools" not in payload
        # A Q-only state genuinely lacks the counterexample; no fake oracle recovery.
        answer = "UNRESOLVED" if cell["arm"] == "slice-Q" else cell["expected_answer"]
        return httpx.Response(
            200,
            json={
                "id": "synthetic-response",
                "model": "deepseek-v4-pro",
                "usage": {"completion_tokens": 20},
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps({"answer": answer})},
                    }
                ],
            },
        )

    result = run(
        plan,
        expected_plan_sha256=plan["plan_sha256"],
        env_file=env(tmp_path),
        output=tmp_path / "observations",
        transport=httpx.MockTransport(respond),
    )
    assert result["status"] == "PILOT_OBSERVATIONS_RECORDED"
    assert result["execution_scope"] == "MOCK_TRANSPORT_CONTROL"
    assert len(calls) == 8
    assert result["qualification"] == "NOT_REQUESTED"
    assert result["C"] == "NOT_EVALUATED"
    assert result["causal_attribution"] == "NOT_ESTABLISHED_BY_SINGLE_SAMPLES"
    assert (
        next(item for item in result["grades"] if item["request_id"] == "h2-slice-Q")["status"]
        == "DEVIATION_OBSERVED"
    )
    assert "synthetic-test-key" not in (tmp_path / "observations/summary.json").read_text()


@pytest.mark.parametrize("status", [401, 429, 500, 302])
def test_http_failure_stops_without_retry_or_provider_fallback(tmp_path, status):
    calls = []

    def respond(request):
        calls.append(request)
        return httpx.Response(
            status,
            headers={"location": "https://other.invalid"},
            text="Do not persist raw error bodies",
        )

    plan = make_plan()
    result = run(
        plan,
        expected_plan_sha256=plan["plan_sha256"],
        env_file=env(tmp_path),
        output=tmp_path / "observations",
        transport=httpx.MockTransport(respond),
    )
    assert len(calls) == 1
    assert result["status"] == "INCOMPLETE_PILOT"
    assert result["observations"][0]["http_status"] == status
    assert result["grades"][0]["status"] == "UNRESOLVED"
    assert "Do not persist" not in (tmp_path / "observations/00-annotation-good.json").read_text()


def test_unapproved_plan_is_rejected_before_network_or_output_creation(tmp_path):
    plan = make_plan()
    plan["limits"]["max_calls"] = 100
    with pytest.raises(SliceError):
        run(
            plan,
            expected_plan_sha256=plan["plan_sha256"],
            env_file=env(tmp_path),
            output=tmp_path / "observations",
        )
    assert not (tmp_path / "observations").exists()
