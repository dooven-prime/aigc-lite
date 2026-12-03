"""Structural identity and work-level previews, never execution or qualification."""

from __future__ import annotations

import hashlib
import json
import re
from collections import deque
from importlib import resources
from typing import Any

_DOMAIN = b"aigc-lite.math-003.incremental.v0\n"
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_LEVELS = ("L0", "L1", "L2", "L3", "L4")
_CHECKER_FILES = {"__init__.py", "__main__.py", "contract.py"}


class ContractError(ValueError):
    """A supplied identity, graph, preview or resource bound is inconsistent."""


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")


def _digest(kind: str, value: object) -> str:
    return hashlib.sha256(_DOMAIN + kind.encode("ascii") + b"\n" + _canonical(value)).hexdigest()


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError(f"Duplicate contract key: {key}")
        result[key] = value
    return result


def _packaged_contract() -> dict:
    raw = resources.files(__package__).joinpath("contract-v0.json").read_bytes()
    if not raw or len(raw) > 64 * 1024:
        raise ContractError("Packaged contract exceeds its byte bound")
    return json.loads(raw, object_pairs_hook=_no_duplicates)


def contract_identity() -> str:
    """Report a digest for external pinning, not authentication of this checker."""
    return _digest("contract", _packaged_contract())


def checker_identity() -> str:
    """Bind all packaged Python sources, separately from the declarative contract."""
    package = resources.files(__package__)
    names = {entry.name for entry in package.iterdir() if entry.name.endswith(".py")}
    if names != _CHECKER_FILES:
        raise ContractError("Checker source inventory differs")
    files = {}
    for name in sorted(names):
        raw = package.joinpath(name).read_bytes()
        if not raw or len(raw) > 128 * 1024:
            raise ContractError("Checker source exceeds its byte bound")
        files[name] = hashlib.sha256(raw).hexdigest()
    return _digest("checker", files)


def _spec(expected: str) -> dict:
    _sha(expected)
    spec = _packaged_contract()
    if _digest("contract", spec) != expected:
        raise ContractError("Contract differs from the externally expected identity")
    return spec


def _keys(value: object, fields: set[str]) -> dict:
    if type(value) is not dict or set(value) != fields:
        raise ContractError(f"Expected exactly these fields: {sorted(fields)}")
    return value


def _text(value: object) -> str:
    if (type(value) is not str or not value or len(value) > 512
            or value.strip() != value or any(ord(char) < 32 for char in value)):
        raise ContractError("Expected bounded, nonempty text without control characters")
    return value


def _sha(value: object) -> str:
    if type(value) is not str or not _SHA256.fullmatch(value):
        raise ContractError("Expected a SHA-256 identity")
    return value


def _graph(graph: dict, kind: str, spec: dict) -> dict:
    if type(kind) is not str or kind not in spec["graphs"]:
        raise ContractError("Graph kind must be semantic or build, not a merged graph")
    _keys(graph, {"contract_version", "graph_kind", "nodes", "edges"})
    schema = spec["graphs"][kind]
    if graph["contract_version"] != schema["version"] or graph["graph_kind"] != kind:
        raise ContractError("Graph type/version differs from its separate identity domain")
    nodes, edges = graph["nodes"], graph["edges"]
    if (type(nodes) is not list or not nodes
            or len(nodes) > spec["identities"]["maximum_graph_nodes"]
            or type(edges) is not list
            or len(edges) > spec["identities"]["maximum_graph_edges"]):
        raise ContractError("Graph inventory exceeds its bounds")
    ids = set()
    for node in nodes:
        _keys(node, {"id", "kind", "revision_sha256"})
        node_id = _text(node["id"])
        _sha(node["revision_sha256"])
        if node["kind"] not in schema["node_kinds"] or node_id in ids:
            raise ContractError("Duplicate id or node kind from the wrong graph")
        ids.add(node_id)
    seen = set()
    successors = {node_id: [] for node_id in ids}
    incoming = dict.fromkeys(ids, 0)
    for edge in edges:
        _keys(edge, {"source", "target", "relation"})
        source, target, relation = (_text(edge[name]) for name in ("source", "target", "relation"))
        key = source, target, relation
        if (source not in ids or target not in ids or key in seen
                or relation not in schema["relations"]):
            raise ContractError("Dangling/duplicate edge or wrong relation kind")
        seen.add(key)
        successors[source].append(target)
        incoming[target] += 1
    ready = deque(node_id for node_id, count in incoming.items() if count == 0)
    visited = 0
    while ready:
        visited += 1
        for target in successors[ready.popleft()]:
            incoming[target] -= 1
            if incoming[target] == 0:
                ready.append(target)
    if visited != len(ids):
        raise ContractError("Dependency graph contains a cycle")
    return {
        "contract_version": graph["contract_version"], "graph_kind": kind,
        "nodes": sorted(nodes, key=lambda item: item["id"]),
        "edges": sorted(edges, key=lambda item: (item["source"], item["target"], item["relation"])),
    }


def graph_identity(graph: dict, kind: str, *, expected_contract_sha256: str) -> str:
    """Hash one structurally checked graph, without certifying its completeness."""
    spec = _spec(expected_contract_sha256)
    return _digest(f"graph:{kind}", _graph(graph, kind, spec))


def correspondence_identity(
    record: dict, semantic: dict, build: dict, *, expected_contract_sha256: str,
) -> str:
    """Check declared references only; mapping evidence is not authenticated here."""
    spec = _spec(expected_contract_sha256)
    semantic = _graph(semantic, "semantic", spec)
    build = _graph(build, "build", spec)
    _keys(record, {"contract_version", "semantic_graph_sha256", "build_graph_sha256", "bindings"})
    if (record["contract_version"] != spec["correspondence"]["version"]
            or record["semantic_graph_sha256"] != _digest("graph:semantic", semantic)
            or record["build_graph_sha256"] != _digest("graph:build", build)):
        raise ContractError("Correspondence does not bind both current graph identities")
    required = {
        node["id"] for node in semantic["nodes"]
        if node["kind"] in spec["correspondence"]["required_semantic_kinds"]
    }
    if sum(node["kind"] == "claim" for node in semantic["nodes"]) != spec["correspondence"]["subject_claim_count"]:
        raise ContractError("This v0 correspondence requires exactly one subject claim")
    build_ids = {node["id"] for node in build["nodes"]}
    bindings = record["bindings"]
    if type(bindings) is not list or len(bindings) != len(required):
        raise ContractError("Missing or extra obligation correspondence")
    seen = set()
    normalized = []
    for binding in bindings:
        _keys(binding, set(spec["correspondence"]["binding_fields"]))
        node_id = _text(binding["semantic_node_id"])
        targets = binding["build_node_ids"]
        if node_id not in required or node_id in seen:
            raise ContractError("Wrong or duplicate semantic subject")
        seen.add(node_id)
        if (type(targets) is not list or not targets or len(targets) > len(build_ids)
                or any(type(item) is not str or item not in build_ids for item in targets)
                or len(targets) != len(set(targets))):
            raise ContractError("Missing, duplicate or foreign build reference")
        if binding["declaration"] != spec["subject"]["declaration"]:
            raise ContractError("This v0 correspondence is restricted to the frozen declaration")
        for name in (
            "elaborated_statement_sha256", "definition_context_sha256", "assumptions_sha256",
            "mapping_evidence_sha256",
        ):
            _sha(binding[name])
        normalized.append({**binding, "build_node_ids": sorted(targets)})
    if seen != required:
        raise ContractError("Incomplete obligation correspondence")
    return _digest("correspondence", {
        **record, "bindings": sorted(normalized, key=lambda item: item["semantic_node_id"]),
    })


def level_plan(
    purpose: str, changes: list[str], requested_level: str, *, expected_contract_sha256: str,
) -> dict:
    """Preview work from externally classified changes; never authorize omissions."""
    spec = _spec(expected_contract_sha256)
    if type(purpose) is not str or purpose not in spec["levels"] or requested_level not in _LEVELS:
        raise ContractError("Unknown purpose or work level")
    if (type(changes) is not list or len(changes) > len(spec["change_rules"])
            or any(type(item) is not str or item not in spec["change_rules"] for item in changes)
            or len(set(changes)) != len(changes)):
        raise ContractError("Unknown or duplicate change classification")
    rules = [spec["change_rules"][name] for name in changes]
    required = max(
        [spec["levels"][purpose], *(item["research_level"] for item in rules)],
        key=_LEVELS.index,
    )
    sufficient = _LEVELS.index(requested_level) >= _LEVELS.index(required)
    return {
        "contract_sha256": expected_contract_sha256,
        "status": (
            "IMPACT_UNRESOLVED" if "unknown" in changes else
            "PLAN_ONLY" if sufficient else "WORK_LEVEL_REQUIRED"
        ),
        "required_level": required, "requested_level": requested_level,
        "requested_level_sufficient": sufficient,
        "dirty_graphs": sorted({kind for rule in rules for kind in rule["dirty_graphs"]}),
        "semantic_alignment_recheck": any(rule["semantic_alignment_recheck"] for rule in rules),
        "impact_unresolved": "unknown" in changes,
        "reuse": "NOT_EVALUATED", "execution": "NOT_RUN",
        "qualification": "NOT_EVALUATED", "current_use": "NOT_REQUESTED",
        "authorization": "NOT_REQUESTED",
    }


def check_resource_limits(limits: dict, capacity: dict, *, expected_contract_sha256: str) -> None:
    """Compare declared numeric bounds only, not host authenticity or availability."""
    spec = _spec(expected_contract_sha256)
    fields = set(spec["resources"]["required_positive_integer_fields"])
    _keys(limits, fields)
    capacity_fields = fields - {"wall_seconds", "output_bytes"}
    _keys(capacity, capacity_fields)
    if any(type(value) is not int or value <= 0 for value in (*limits.values(), *capacity.values())):
        raise ContractError("Resource bounds must be positive integers, not booleans or unlimited")
    if (limits["wall_seconds"] > spec["resources"]["maximum_wall_seconds"]
            or limits["output_bytes"] > limits["scratch_bytes"]
            or any(limits[name] > capacity[name] for name in capacity_fields)):
        raise ContractError("Requested resource bound exceeds declared capacity or policy")
