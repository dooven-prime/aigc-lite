"""Deterministic candidate generation and source-based invariant checking."""

from __future__ import annotations

from .model import (
    PROTECTED_KINDS,
    SLICE_VERSION,
    admit,
    canonical,
    clone,
    fields,
    identity,
    require,
)


def _plan(history: dict, contract: dict, cut: int):
    messages, records = history["messages"], history["records"]
    require(type(cut) is int and 0 <= cut <= len(messages), "cut", "cut", "Cut is a message count, not a fraction or boolean")
    positions = {message["id"]: index for index, message in enumerate(messages)}
    calls, results = {}, {}
    for index, message in enumerate(messages):
        for call in message.get("tool_calls", []):
            calls[call["id"]] = index
        if message["role"] == "tool":
            results[message["tool_call_id"]] = index
    for call_id, position in calls.items():
        require(not (position < cut and results.get(call_id, len(messages)) >= cut),
                "tool_boundary", f"tool_call:{call_id}", "Cut crosses an unfinished call/result transaction")
    prefix = [record for record in records if positions[record["message_id"]] < cut]
    suffix = [record for record in records if positions[record["message_id"]] >= cut]
    by_id = {record["id"]: record for record in prefix}
    active = {record["key"]: record for record in prefix}
    known = {record["key"] for record in records}
    for key in contract["protected_keys"]:
        require(key in known, "coverage", f"protected_key:{key}", "Protected key is not registered in the source ledger")
    pending = []

    def root(key, reason):
        if key in active:
            pending.append((active[key]["id"], reason))

    for key in contract["protected_keys"]:
        root(key, "protected_key:" + key)
    for task in contract["tasks"]:
        if task["operation"] == "lookup":
            root(task["key"], "task:" + task["id"])
    for record in prefix:
        if record["kind"] in PROTECTED_KINDS:
            root(record["key"], "protected_kind:" + record["kind"])
    # Preserve explicit suffix links and revision lineage, not guessed pronoun dependencies.
    for message in messages[cut:]:
        pending.extend((item, "suffix_message:" + message["id"])
                       for item in message.get("requires", []) if item in by_id)
    for record in suffix:
        pending.extend((item, "suffix_record:" + record["id"])
                       for item in [*record["depends_on"], record["supersedes"]] if item in by_id)
    selected = set()
    reasons = {}
    while pending:
        record_id, reason = pending.pop()
        reasons.setdefault(record_id, set()).add(reason)
        if record_id in selected:
            continue
        selected.add(record_id)
        record = by_id[record_id]
        pending.extend((item, "dependency_of:" + record_id) for item in record["depends_on"])
        if record["supersedes"] is not None:
            pending.append((record["supersedes"], "superseded_by:" + record_id))
        latest = active[record["key"]]["id"]
        if latest != record_id:
            pending.append((latest, "current_revision_for:" + record_id))
    retained = [record for record in prefix if record["id"] in selected]
    state = {
        "instructions": [message for message in messages[:cut] if message["role"] in {"system", "developer"}],
        "records": retained,
    }
    message_map = {message["id"]: message for message in messages}
    provenance = {
        "records": {record["id"]: [
            {**source, "message_sha256": identity("message", message_map[source["message_id"]])}
            for source in record["sources"]
        ] for record in retained},
        "instructions": {message["id"]: identity("message", message) for message in state["instructions"]},
    }
    state_bytes = len(canonical({"state": state, "provenance": provenance}))
    require(state_bytes <= contract["max_state_bytes"], "state_budget", "state", "Required state exceeds budget; no obligation was silently dropped")
    trace = {
        "policy": "DECLARED_DEPENDENCY_AND_REVISION_CLOSURE",
        "retained": [{"record_id": record["id"], "reasons": sorted(reasons[record["id"]])} for record in retained],
        "omitted_prefix_record_ids": [record["id"] for record in prefix if record["id"] not in selected],
        "omission_scope": "OUTSIDE_DECLARED_CLOSURE_ONLY_NOT_UNIVERSALLY_IRRELEVANT",
    }
    return state, messages[cut:], suffix, provenance, state_bytes, trace


def create_slice(history, contract, *, cut: int, expected_history_sha256: str, expected_contract_sha256: str) -> dict:
    """Construct C(P), the exact suffix and its source map from an explicit ledger."""
    history, contract = admit(history, contract, expected_history_sha256, expected_contract_sha256)
    state, messages, records, provenance, _size, _trace = _plan(history, contract, cut)
    body = {
        "version": SLICE_VERSION, "history_sha256": expected_history_sha256,
        "contract_sha256": expected_contract_sha256, "cut": cut, "state": state,
        "suffix": messages, "suffix_records": records, "provenance": provenance,
    }
    return clone({**body, "slice_sha256": identity("slice", body)})


def _equal(actual, expected, code: str, path: str):
    require(canonical(actual) == canonical(expected), code, path, "Candidate differs from the required original source/contract")


def verify_slice(candidate, history, contract, *, expected_cut: int, expected_history_sha256: str, expected_contract_sha256: str) -> dict:
    """Check the candidate against supplied original history, not its self-report."""
    history, contract = admit(history, contract, expected_history_sha256, expected_contract_sha256)
    candidate = clone(candidate)
    fields(candidate, {"version", "history_sha256", "contract_sha256", "cut", "state", "suffix", "suffix_records", "provenance", "slice_sha256"}, "slice")
    require(candidate["version"] == SLICE_VERSION, "version", "slice.version", "Unsupported slice version")
    require(candidate["history_sha256"] == expected_history_sha256 and candidate["contract_sha256"] == expected_contract_sha256,
            "identity", "slice", "Slice source/contract binding differs from external expectations")
    require(type(expected_cut) is int and candidate["cut"] == expected_cut,
            "cut_binding", "slice.cut", "Slice cut differs from the externally expected split")
    body = {key: value for key, value in candidate.items() if key != "slice_sha256"}
    require(candidate["slice_sha256"] == identity("slice", body), "identity", "slice.slice_sha256", "Slice content identity differs")
    state, suffix, suffix_records, provenance, size, trace = _plan(history, contract, candidate["cut"])
    fields(candidate["state"], {"instructions", "records"}, "state")
    _equal(candidate["state"]["instructions"], state["instructions"], "instruction_mutation", "state.instructions")
    supplied = candidate["state"]["records"]
    require(type(supplied) is list and len(supplied) == len(state["records"]), "coverage", "state.records", "Required record coverage differs")
    for index, (actual, expected) in enumerate(zip(supplied, state["records"], strict=True)):
        fields(actual, set(expected), f"state.records[{index}]")
        for field, value in expected.items():
            _equal(actual[field], value, "record_mutation", f"state.records[{index}].{field}")
    require(type(candidate["suffix"]) is list and len(candidate["suffix"]) == len(suffix), "suffix_mutation", "suffix", "Suffix message count differs")
    for index, (actual, expected) in enumerate(zip(candidate["suffix"], suffix, strict=True)):
        _equal(actual, expected, "suffix_mutation", f"suffix[{index}]")
    _equal(candidate["suffix_records"], suffix_records, "suffix_ledger_mutation", "suffix_records")
    _equal(candidate["provenance"], provenance, "provenance_mutation", "provenance")
    return {
        "status": "SOURCE_BOUND_SLICE", "slice_sha256": candidate["slice_sha256"],
        "retained_prefix_records": len(state["records"]), "suffix_messages": len(suffix),
        "state_and_provenance_json_bytes": size,
        "retention": trace,
        "annotation_entailment": "NOT_CHECKED", "implicit_dependencies": "NOT_CHECKED",
        "model_behavior_equivalence": "NOT_EVALUATED", "external_artifact_bytes": "NOT_VERIFIED",
        "hidden_provider_state": "NOT_CAPTURED", "qualification": "NOT_REQUESTED",
        "current_use": "NOT_REQUESTED", "execution_authorization": "NOT_REQUESTED",
    }


def _task_answers(records: list[dict], contract: dict):
    active = {record["key"]: record for record in records}
    by_id = {record["id"]: record for record in records}

    def projection(record):
        return {
            **{key: record[key] for key in ("id", "key", "kind", "status", "scope", "value")},
            "dependency_revisions": [
                {"record_id": item, "current_record_id": active[by_id[item]["key"]]["id"],
                 "alignment": "CURRENT" if active[by_id[item]["key"]]["id"] == item else "SUPERSEDED_REFERENCE"}
                for item in record["depends_on"]
            ],
        }

    answers = []
    for task in contract["tasks"]:
        if task["operation"] == "lookup":
            record = active.get(task["key"])
            answer = {"status": "UNRECORDED"} if record is None else projection(record)
        else:
            answer = [projection(record) for _key, record in sorted(active.items())
                      if record["kind"] == "open_issue" and record["status"] in {"open", "blocked"}]
        answers.append({"task_id": task["id"], "answer": answer})
    return answers


def compare_tasks(candidate, history, contract, *, expected_cut: int, expected_history_sha256: str, expected_contract_sha256: str) -> dict:
    """Exact finite ledger projections only, not a neural output-distribution test."""
    checked = verify_slice(candidate, history, contract, expected_cut=expected_cut, expected_history_sha256=expected_history_sha256,
                           expected_contract_sha256=expected_contract_sha256)
    history, contract = admit(history, contract, expected_history_sha256, expected_contract_sha256)
    candidate = clone(candidate)
    original = _task_answers(history["records"], contract)
    sliced = _task_answers(candidate["state"]["records"] + candidate["suffix_records"], contract)
    failures = [{"task_id": left["task_id"], "original": left["answer"], "sliced": right["answer"]}
                for left, right in zip(original, sliced, strict=True) if canonical(left) != canonical(right)]
    return {**checked, "status": "PASS_DECLARED_TASK_PROJECTIONS" if not failures else "FAIL_DECLARED_TASK_PROJECTIONS",
            "task_count": len(original), "answers": original, "counterexamples": failures,
            "comparison_scope": "FINITE_TYPED_LEDGER_PROJECTIONS_ONLY"}


def reconnect(candidate, history, contract, *, expected_cut: int, expected_history_sha256: str, expected_contract_sha256: str) -> dict:
    """Return data for a future harness adapter; never execute or assign prompt authority."""
    verify_slice(candidate, history, contract, expected_cut=expected_cut, expected_history_sha256=expected_history_sha256,
                 expected_contract_sha256=expected_contract_sha256)
    candidate = clone(candidate)
    return {"version": "conversation.slice.reconnection.v0", "slice_sha256": candidate["slice_sha256"],
            "prefix_state": candidate["state"], "messages": candidate["suffix"],
            "suffix_records": candidate["suffix_records"], "provenance": candidate["provenance"],
            "mode": "DATA_ONLY", "tool_execution": "NEVER_REPLAY", "prompt_role_assignment": "NOT_PERFORMED"}
