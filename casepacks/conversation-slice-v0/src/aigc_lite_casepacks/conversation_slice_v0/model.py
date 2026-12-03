"""Bounded explicit history, typed revision ledger and task contracts."""

from __future__ import annotations

import hashlib
import json
import math

MAX_BYTES = 8 * 1024**2
MAX_MESSAGES = 10_000
MAX_RECORDS = 20_000
HISTORY_VERSION = "conversation.slice.history.v0"
TASK_VERSION = "conversation.slice.tasks.v0"
SLICE_VERSION = "conversation.slice.v0"
STATUSES = {
    "definition": {"proposed", "declared", "withdrawn"},
    "claim": {"conjectured", "partial", "proved", "refuted", "unresolved"},
    "constraint": {"proposed", "confirmed", "withdrawn"},
    "decision": {"proposed", "confirmed", "reversed"},
    "experiment": {"planned", "succeeded", "failed", "inconclusive"},
    "open_issue": {"open", "blocked", "resolved"},
    "artifact": {"referenced", "missing", "unverified"},
    "tool_result": {"pending", "completed", "failed", "unknown"},
}
PROTECTED_KINDS = {"constraint", "decision", "open_issue"}
RECORD_FIELDS = {"id", "key", "kind", "status", "scope", "value", "message_id", "sources", "depends_on", "supersedes"}


class SliceError(ValueError):
    """A localized input/invariant failure, not a mathematical rejection."""

    def __init__(self, code: str, path: str, message: str):
        super().__init__(message)
        self.code, self.path = code, path

    def as_dict(self) -> dict:
        return {"code": self.code, "path": self.path, "message": str(self)}


def require(condition: bool, code: str, path: str, message: str) -> None:
    if not condition:
        raise SliceError(code, path, message)


def canonical(value: object) -> bytes:
    count = 0
    ancestors = set()

    def check(item, depth):
        nonlocal count
        count += 1
        require(depth <= 40 and count <= 250_000, "resource", "$", "JSON nesting/node limit exceeded")
        if type(item) in (dict, list):
            require(id(item) not in ancestors, "json", "$", "Cyclic input is not JSON")
            ancestors.add(id(item))
            if type(item) is dict:
                require(all(type(key) is str for key in item), "json", "$", "JSON keys must be strings")
                children = item.values()
            else:
                children = item
            for child in children:
                check(child, depth + 1)
            ancestors.remove(id(item))
        else:
            require(type(item) in (str, int, float, bool, type(None)), "json", "$", "Non-JSON value")
            require(type(item) is not float or math.isfinite(item), "json", "$", "Nonfinite JSON number")

    check(value, 0)
    try:
        raw = json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    except (ValueError, UnicodeError) as exc:
        raise SliceError("json", "$", "Input is not finite UTF-8 JSON") from exc
    require(len(raw) <= MAX_BYTES, "resource", "$", "JSON byte limit exceeded")
    return raw


def clone(value):
    return json.loads(canonical(value))


def identity(kind: str, value: object) -> str:
    require(kind in {"history", "contract", "slice", "message"}, "identity", "$", "Unknown hash domain")
    return hashlib.sha256(b"aigc-lite.conversation-slice.v0\n" + kind.encode() + b"\n" + canonical(value)).hexdigest()


def fields(value, expected: set[str], path: str):
    require(type(value) is dict and set(value) == expected, "fields", path, "Unexpected record fields")
    return value


def name(value, path: str):
    require(type(value) is str and bool(value.strip()) and len(value) <= 256, "type", path, "Expected a nonempty bounded name")
    return value


def names(value, path: str):
    require(type(value) is list and len(value) <= MAX_RECORDS, "type", path, "Expected a bounded name list")
    for item in value:
        name(item, path)
    require(len(set(value)) == len(value), "duplicate", path, "Duplicate name")
    return value


def sha(value, path: str):
    require(type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value),
            "identity", path, "Expected a SHA-256 identity")
    return value


def cite(message: dict, start: int = 0, end: int | None = None) -> dict:
    """Offsets are Unicode code points in the exact message content string."""
    require(type(message) is dict and type(message.get("id")) is str and type(message.get("content")) is str,
            "source", "message", "A source span needs an identified text message")
    content = message["content"]
    end = len(content) if end is None else end
    require(type(start) is int and type(end) is int and 0 <= start < end <= len(content),
            "source", message["id"], "Invalid source span")
    return {"message_id": message["id"], "start": start, "end": end,
            "quote_sha256": hashlib.sha256(content[start:end].encode("utf-8")).hexdigest()}


def validate_history(history: dict) -> None:
    fields(history, {"version", "id", "messages", "records"}, "history")
    require(history["version"] == HISTORY_VERSION, "version", "history.version", "Unsupported history version")
    name(history["id"], "history.id")
    messages, records = history["messages"], history["records"]
    require(type(messages) is list and len(messages) <= MAX_MESSAGES, "resource", "messages", "Invalid message list")
    require(type(records) is list and len(records) <= MAX_RECORDS, "resource", "records", "Invalid record list")
    positions, by_message = {}, {}
    calls, results = {}, {}
    for index, message in enumerate(messages):
        path = f"messages[{index}]"
        require(type(message) is dict and {"id", "role", "content"} <= set(message), "fields", path, "Message needs id, role and text content")
        key = name(message["id"], path + ".id")
        require(key not in positions, "duplicate", path, "Duplicate message id")
        require(type(message["role"]) is str and message["role"] in {"system", "developer", "user", "assistant", "tool"},
                "type", path + ".role", "Unknown role")
        require(type(message["content"]) is str, "type", path + ".content", "v0 requires text content; attachments remain explicit metadata")
        if "parent_id" in message:
            expected = messages[index - 1]["id"] if index else None
            require(message["parent_id"] == expected, "branch", path + ".parent_id", "Select one explicit linear branch before slicing")
        names(message.get("requires", []), path + ".requires")
        tool_calls = message.get("tool_calls", [])
        require(type(tool_calls) is list and (not tool_calls or message["role"] == "assistant"), "tool", path, "Tool calls need an assistant message")
        for call in tool_calls:
            require(type(call) is dict and "id" in call, "tool", path, "Tool call needs an explicit id")
            call_id = name(call["id"], path + ".tool_calls.id")
            require(call_id not in calls, "tool", path, "Duplicate tool call id")
            calls[call_id] = index
        if message["role"] == "tool":
            call_id = name(message.get("tool_call_id"), path + ".tool_call_id")
            require(call_id in calls and calls[call_id] < index and call_id not in results,
                    "tool", path, "Tool result lacks a unique preceding call")
            results[call_id] = index
        positions[key], by_message[key] = index, message
    by_id, active = {}, {}
    previous_position = -1
    for index, record in enumerate(records):
        path = f"records[{index}]"
        fields(record, RECORD_FIELDS, path)
        record_id, key = name(record["id"], path + ".id"), name(record["key"], path + ".key")
        require(record_id not in by_id, "duplicate", path, "Duplicate record id")
        kind, status = record["kind"], record["status"]
        require(type(kind) is str and kind in STATUSES, "type", path + ".kind", "Unknown record kind")
        require(type(status) is str and status in STATUSES[kind], "status", path + ".status", "Invalid status for record kind")
        require(type(record["scope"]) is str and bool(record["scope"].strip()), "scope", path + ".scope", "Explicit scope is required")
        event = record["message_id"]
        require(type(event) is str and event in positions, "source", path + ".message_id", "Missing event message")
        position = positions[event]
        require(position >= previous_position, "order", path, "Ledger must follow message chronology")
        previous_position = position
        if key in active:
            prior = active[key]
            require(record["supersedes"] == prior["id"] and prior["kind"] == kind,
                    "revision", path, "Revision must explicitly supersede the latest same-kind record")
        else:
            require(record["supersedes"] is None, "revision", path, "First revision cannot supersede an absent record")
        for dependency in names(record["depends_on"], path + ".depends_on"):
            require(dependency in by_id, "dependency", path, "Dependency must be an earlier explicit record")
        sources = record["sources"]
        require(type(sources) is list and 0 < len(sources) <= 128, "source", path, "Source spans are required")
        seen = set()
        for source in sources:
            fields(source, {"message_id", "start", "end", "quote_sha256"}, path + ".sources")
            message_id = source["message_id"]
            require(type(message_id) is str and message_id in positions and positions[message_id] <= position,
                    "source", path, "Source must exist no later than the ledger event")
            expected = cite(by_message[message_id], source["start"], source["end"])
            require(canonical(source) == canonical(expected), "source", path, "Source span digest differs from original text")
            raw = canonical(source)
            require(raw not in seen, "duplicate", path, "Duplicate source span")
            seen.add(raw)
        require(any(source["message_id"] == event for source in sources), "source", path, "Revision must cite its own event message")
        by_id[record_id], active[key] = record, record
    for message in messages:
        for dependency in message.get("requires", []):
            require(dependency in by_id and positions[by_id[dependency]["message_id"]] <= positions[message["id"]],
                    "dependency", f"message:{message['id']}", "Declared context dependency is absent or from the future")


def validate_contract(contract: dict) -> None:
    fields(contract, {"version", "id", "tasks", "protected_keys", "max_state_bytes"}, "contract")
    require(contract["version"] == TASK_VERSION, "version", "contract.version", "Unsupported task version")
    name(contract["id"], "contract.id")
    names(contract["protected_keys"], "contract.protected_keys")
    require(type(contract["max_state_bytes"]) is int and 0 < contract["max_state_bytes"] <= MAX_BYTES,
            "resource", "contract.max_state_bytes", "Invalid state byte budget")
    tasks = contract["tasks"]
    require(type(tasks) is list and 0 < len(tasks) <= 1_000, "type", "contract.tasks", "Declare a bounded nonempty task set")
    ids = set()
    for task in tasks:
        require(type(task) is dict and type(task.get("operation")) is str, "fields", "contract.tasks", "Malformed task")
        operation = task["operation"]
        require(operation in {"lookup", "open_issues"}, "task", "contract.tasks", "Unsupported task operation")
        fields(task, {"id", "operation", "key"} if operation == "lookup" else {"id", "operation"}, "contract.tasks")
        key = name(task["id"], "task.id")
        require(key not in ids, "duplicate", "contract.tasks", "Duplicate task id")
        ids.add(key)
        if operation == "lookup":
            name(task["key"], "task.key")


def admit(history, contract, expected_history_sha256: str, expected_contract_sha256: str):
    history, contract = clone(history), clone(contract)
    require(identity("history", history) == sha(expected_history_sha256, "expected_history_sha256"),
            "identity", "history", "History differs from externally expected source")
    require(identity("contract", contract) == sha(expected_contract_sha256, "expected_contract_sha256"),
            "identity", "contract", "Task contract differs from externally expected contract")
    validate_history(history)
    validate_contract(contract)
    return history, contract
