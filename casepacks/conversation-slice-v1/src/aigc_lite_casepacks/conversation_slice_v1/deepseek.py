"""Opt-in bounded DeepSeek pilot; no credential fallback, retries or tool loop."""

from __future__ import annotations

import asyncio
import hashlib
import importlib.metadata
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from aigc_lite_casepacks.conversation_slice_v0.model import canonical, require

from .baseline import BASELINE_SHA256, verify_baseline
from .experiment import digest, grade_observation, make_plan


def configuration(env_file: Path):
    from dotenv import dotenv_values

    values = dotenv_values(env_file, interpolate=False)
    base_url = values.get("AIGC_LITE_LLM_BASE_URL")
    model = values.get("AIGC_LITE_LLM_MODEL")
    key = values.get("AIGC_LITE_LLM_API_KEY")
    require(
        type(base_url) is str,
        "configuration",
        "endpoint",
        "An explicitly paired DeepSeek endpoint is required",
    )
    parsed = urlsplit(base_url)
    require(
        parsed.scheme == "https"
        and parsed.hostname == "api.deepseek.com"
        and parsed.port in {None, 443}
        and parsed.username is None
        and parsed.password is None
        and not parsed.query
        and not parsed.fragment
        and parsed.path in {"", "/", "/v1", "/v1/"},
        "configuration",
        "endpoint",
        "Refusing a non-DeepSeek or noncanonical credential destination",
    )
    require(
        model == "deepseek-v4-pro",
        "configuration",
        "model",
        "No implicit model substitution is allowed",
    )
    require(
        type(key) is str and bool(key) and key == key.strip(),
        "configuration",
        "credential",
        "Active paired credential is absent",
    )
    return {"endpoint": base_url.rstrip("/") + "/chat/completions", "model": model}, key


def _write(path: Path, value):
    with path.open("xb") as output:
        output.write(canonical(value) + b"\n")


def _outside_checkout(output: Path):
    for parent in (Path.cwd(), *Path.cwd().parents, Path(__file__).parent, *Path(__file__).parents):
        if (parent / ".git").exists():
            require(
                not output.resolve().is_relative_to(parent.resolve()),
                "output",
                str(output),
                "Runtime observations must stay outside Git checkouts",
            )


async def _fetch(endpoint, payload, key, timeout, limits, transport):
    import httpx

    async with httpx.AsyncClient(
        follow_redirects=False, transport=transport, timeout=timeout
    ) as client:
        async with client.stream(
            "POST", endpoint, json=payload, headers={"Authorization": "Bearer " + key}
        ) as response:
            if response.status_code != 200:
                return response.status_code, None
            raw = bytearray()
            async for chunk in response.aiter_bytes():
                raw.extend(chunk)
                require(
                    len(raw) <= limits["max_response_bytes"],
                    "resource",
                    "response",
                    "Response byte cap exceeded",
                )
            return response.status_code, json.loads(raw)


async def _bounded_fetch(*args):
    return await asyncio.wait_for(_fetch(*args), timeout=args[3])


def run(plan: dict, *, expected_plan_sha256: str, env_file: Path, output: Path, transport=None):
    import httpx

    verify_baseline()
    require(
        canonical(plan) == canonical(make_plan()) and plan["plan_sha256"] == expected_plan_sha256,
        "plan",
        "plan",
        "Unreviewed or changed model plan",
    )
    public, key = configuration(env_file)
    _outside_checkout(output)
    limits = plan["limits"]
    require(
        len(plan["requests"]) <= limits["max_calls"] == 8, "resource", "plan", "Call cap differs"
    )
    output.mkdir(parents=True, mode=0o700, exist_ok=False)
    started = time.monotonic()
    attempt = {
        "version": "conversation.slice.attempt.v1",
        "attempt_id": uuid4().hex,
        "plan_sha256": expected_plan_sha256,
        "baseline_sha256": BASELINE_SHA256,
        "started_at": datetime.now(UTC).isoformat(),
        "provider": public,
        "execution_scope": "MOCK_TRANSPORT_CONTROL"
        if transport is not None
        else "LOCAL_REAL_HTTP_OBSERVATION",
        "python_loaded": sys.version.split()[0],
        "httpx_loaded": importlib.metadata.version("httpx"),
        "dotenv_loaded": importlib.metadata.version("python-dotenv"),
        "limits": limits,
        "independent_execution_attestation": "NOT_PROVIDED",
        "C": "NOT_EVALUATED",
        "qualification": "NOT_REQUESTED",
    }
    _write(output / "plan.json", plan)
    _write(output / "attempt.json", attempt)
    observations, grades = [], []
    for index, request in enumerate(plan["requests"]):
        remaining = limits["total_wall_seconds"] - (time.monotonic() - started)
        if remaining <= 0:
            break
        payload = {
            "model": public["model"],
            "messages": request["messages"],
            "stream": False,
            "max_tokens": limits["max_tokens"],
            **plan["sampling"],
        }
        require(
            len(canonical(payload)) <= limits["max_input_bytes"],
            "resource",
            request["id"],
            "Request exceeds input-byte cap",
        )
        call_start = time.monotonic()
        item = {
            "version": "conversation.slice.model-observation.v1",
            "request_id": request["id"],
            "request_sha256": digest("planned-request", request),
            "wire_request_sha256": digest("wire-request", payload),
            "plan_sha256": expected_plan_sha256,
            "attempt_id": attempt["attempt_id"],
            "started_at": datetime.now(UTC).isoformat(),
            "requested_model": public["model"],
            "execution_scope": attempt["execution_scope"],
            "lineage": request["lineage"],
            "outcome": "not-completed",
            "content": None,
            "finish_reason": None,
            "usage": None,
            "reported_model": None,
            "http_status": None,
        }
        try:
            status, data = asyncio.run(
                _bounded_fetch(
                    public["endpoint"],
                    payload,
                    key,
                    min(limits["per_call_seconds"], remaining),
                    limits,
                    transport,
                )
            )
            item["http_status"] = status
            if status != 200:
                item["outcome"] = "http-error"
            else:
                choice = data["choices"][0]
                content = choice["message"]["content"]
                require(
                    type(content) is str and not choice["message"].get("tool_calls"),
                    "response",
                    request["id"],
                    "Expected text-only final output",
                )
                item.update(
                    content=content,
                    content_sha256=hashlib.sha256(content.encode()).hexdigest(),
                    finish_reason=choice.get("finish_reason"),
                    usage=data.get("usage"),
                    reported_model=data.get("model"),
                    provider_response_id=data.get("id"),
                )
                item["outcome"] = "completed" if item["finish_reason"] == "stop" else "incomplete"
                if item["reported_model"] != public["model"]:
                    item["outcome"] = "unconfirmed-model-identity"
                usage = item["usage"]
                if (
                    type(usage) is dict
                    and type(usage.get("completion_tokens")) is int
                    and usage["completion_tokens"] > limits["max_tokens"]
                ):
                    item["outcome"] = "resource"
        except (TimeoutError, httpx.TimeoutException):
            item["outcome"] = "resource"
        except httpx.HTTPError:
            item["outcome"] = "transport-error"
        except (ValueError, KeyError, IndexError, TypeError):
            item["outcome"] = "invalid-or-over-budget-response"
        item["elapsed_seconds"] = time.monotonic() - call_start
        if time.monotonic() - started > limits["total_wall_seconds"]:
            item["outcome"] = "resource"
        item["model_identity_strength"] = "PROVIDER_REPORTED_ALIAS_ONLY_NOT_IMMUTABLE_WEIGHTS"
        item["observation_sha256"] = digest("model-observation", item)
        _write(output / f"{index:02d}-{request['id']}.json", item)
        observations.append(item)
        grades.append(grade_observation(request, item))
        if item["outcome"] != "completed":
            break
    summary = {
        "status": "PILOT_OBSERVATIONS_RECORDED"
        if len(observations) == 8 and all(item["outcome"] == "completed" for item in observations)
        else "INCOMPLETE_PILOT",
        "attempt_id": attempt["attempt_id"],
        "plan_sha256": expected_plan_sha256,
        "call_count": len(observations),
        "elapsed_seconds": time.monotonic() - started,
        "observations": [
            {
                key: item.get(key)
                for key in (
                    "request_id",
                    "outcome",
                    "reported_model",
                    "http_status",
                    "finish_reason",
                    "observation_sha256",
                    "wire_request_sha256",
                )
            }
            for item in observations
        ],
        "grades": grades,
        "execution_scope": attempt["execution_scope"],
        "distribution_distance": "NOT_ESTIMATED",
        "causal_attribution": "NOT_ESTABLISHED_BY_SINGLE_SAMPLES",
        "C": "NOT_EVALUATED",
        "qualification": "NOT_REQUESTED",
    }
    _write(output / "summary.json", summary)
    return summary
