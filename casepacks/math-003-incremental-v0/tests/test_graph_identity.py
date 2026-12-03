"""Separate graph identities and correspondence do not certify domain semantics."""

from copy import deepcopy

import pytest
from aigc_lite_casepacks.math_003_incremental_v0.contract import (
    ContractError,
    correspondence_identity,
    graph_identity,
)


def test_graph_order_is_canonical_without_mutating_input(pin, semantic):
    before = deepcopy(semantic)
    expected = graph_identity(semantic, "semantic", expected_contract_sha256=pin)
    reordered = deepcopy(semantic)
    reordered["nodes"].reverse()
    reordered["edges"].reverse()
    assert graph_identity(reordered, "semantic", expected_contract_sha256=pin) == expected
    assert semantic == before


def test_proof_source_can_change_build_identity_without_changing_semantic_identity(pin, semantic, build):
    math_before = graph_identity(semantic, "semantic", expected_contract_sha256=pin)
    build_before = graph_identity(build, "build", expected_contract_sha256=pin)
    build["nodes"][0]["revision_sha256"] = "a" * 64
    assert graph_identity(build, "build", expected_contract_sha256=pin) != build_before
    assert graph_identity(semantic, "semantic", expected_contract_sha256=pin) == math_before


def test_definition_change_has_an_independent_semantic_identity(pin, semantic, build):
    math_before = graph_identity(semantic, "semantic", expected_contract_sha256=pin)
    build_before = graph_identity(build, "build", expected_contract_sha256=pin)
    semantic["nodes"][0]["revision_sha256"] = "a" * 64
    assert graph_identity(semantic, "semantic", expected_contract_sha256=pin) != math_before
    assert graph_identity(build, "build", expected_contract_sha256=pin) == build_before


@pytest.mark.parametrize("kind", ["build", "merged", None, []])
def test_semantic_graph_cannot_be_used_as_build_or_merged_graph(pin, semantic, kind):
    with pytest.raises(ContractError):
        graph_identity(semantic, kind, expected_contract_sha256=pin)


@pytest.mark.parametrize("fault", [
    "wrong_node_kind", "duplicate_node", "duplicate_edge", "dangling_edge", "cycle",
    "unknown_field", "bad_revision", "empty_nodes", "too_many_nodes", "self_digest",
])
def test_invalid_graph_inventories_fail_closed(pin, semantic, fault):
    if fault == "wrong_node_kind":
        semantic["nodes"][0]["kind"] = "source_file"
    elif fault == "duplicate_node":
        semantic["nodes"].append(deepcopy(semantic["nodes"][0]))
    elif fault == "duplicate_edge":
        semantic["edges"].append(deepcopy(semantic["edges"][0]))
    elif fault == "dangling_edge":
        semantic["edges"][0]["target"] = "foreign"
    elif fault == "cycle":
        semantic["edges"].append({"source": "claim", "target": "definition", "relation": "requires"})
    elif fault == "unknown_field":
        semantic["nodes"][0]["qualified"] = True
    elif fault == "bad_revision":
        semantic["nodes"][0]["revision_sha256"] = True
    elif fault == "empty_nodes":
        semantic["nodes"] = []
    elif fault == "too_many_nodes":
        semantic["nodes"] *= 1000
    else:
        semantic["sha256"] = "a" * 64
    with pytest.raises(ContractError):
        graph_identity(semantic, "semantic", expected_contract_sha256=pin)


def test_correspondence_order_is_canonical(pin, semantic, build, correspondence):
    expected = correspondence_identity(correspondence, semantic, build, expected_contract_sha256=pin)
    correspondence["bindings"].reverse()
    for binding in correspondence["bindings"]:
        binding["build_node_ids"].reverse()
    assert correspondence_identity(correspondence, semantic, build, expected_contract_sha256=pin) == expected


@pytest.mark.parametrize("fault", [
    "stale_semantic", "stale_build", "missing_mapping", "duplicate_mapping", "foreign_subject",
    "foreign_build", "duplicate_build", "missing_evidence", "wrong_declaration", "extra_flag",
])
def test_correspondence_requires_exact_graphs_and_obligations(pin, semantic, build, correspondence, fault):
    row = correspondence["bindings"][0]
    if fault == "stale_semantic":
        semantic["nodes"][0]["revision_sha256"] = "a" * 64
    elif fault == "stale_build":
        build["nodes"][0]["revision_sha256"] = "a" * 64
    elif fault == "missing_mapping":
        correspondence["bindings"].pop()
    elif fault == "duplicate_mapping":
        correspondence["bindings"][1] = deepcopy(row)
    elif fault == "foreign_subject":
        row["semantic_node_id"] = "foreign"
    elif fault == "foreign_build":
        row["build_node_ids"] = ["foreign"]
    elif fault == "duplicate_build":
        row["build_node_ids"] = ["source", "source"]
    elif fault == "missing_evidence":
        row["mapping_evidence_sha256"] = None
    elif fault == "wrong_declaration":
        row["declaration"] = "OAI.alternate_eleven_twelfths"
    else:
        row["mapping_verified"] = True
    with pytest.raises(ContractError):
        correspondence_identity(correspondence, semantic, build, expected_contract_sha256=pin)


def test_even_a_coherently_rebound_mapping_must_name_the_subject_claim(pin, semantic, build, correspondence):
    semantic["nodes"][2]["kind"] = "definition"
    correspondence["semantic_graph_sha256"] = graph_identity(semantic, "semantic", expected_contract_sha256=pin)
    correspondence["bindings"] = correspondence["bindings"][1:]
    with pytest.raises(ContractError, match="exactly one"):
        correspondence_identity(correspondence, semantic, build, expected_contract_sha256=pin)


def test_hashing_supplied_mapping_evidence_is_not_a_semantic_review(pin, semantic, build, correspondence):
    before = correspondence_identity(correspondence, semantic, build, expected_contract_sha256=pin)
    correspondence["bindings"][0]["mapping_evidence_sha256"] = "a" * 64
    after = correspondence_identity(correspondence, semantic, build, expected_contract_sha256=pin)
    assert before != after
    assert isinstance(after, str)  # An identity only, never a verification/qualification verdict.
