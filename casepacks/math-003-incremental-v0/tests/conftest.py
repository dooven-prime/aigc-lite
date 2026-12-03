"""Synthetic contract fixtures, not Lean execution or cache-production evidence."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aigc_lite_casepacks.math_003_incremental_v0.contract import graph_identity  # noqa: E402

CONTRACT_SHA256 = "f93e74d6d6bfb48f5510f531307f7909e12d3178b870d46b2f21cc59903b39c4"


@pytest.fixture
def pin():
    return CONTRACT_SHA256


@pytest.fixture
def semantic():
    return {
        "contract_version": "math-003.semantic-graph.v0", "graph_kind": "semantic",
        "nodes": [
            {"id": "definition", "kind": "definition", "revision_sha256": "1" * 64},
            {"id": "obligation", "kind": "proof_obligation", "revision_sha256": "2" * 64},
            {"id": "claim", "kind": "claim", "revision_sha256": "3" * 64},
        ],
        "edges": [
            {"source": "definition", "target": "obligation", "relation": "requires"},
            {"source": "obligation", "target": "claim", "relation": "supports"},
        ],
    }


@pytest.fixture
def build():
    return {
        "contract_version": "math-003.build-graph.v0", "graph_kind": "build",
        "nodes": [
            {"id": "source", "kind": "source_file", "revision_sha256": "4" * 64},
            {"id": "export", "kind": "proof_export", "revision_sha256": "5" * 64},
        ],
        "edges": [{"source": "source", "target": "export", "relation": "exports"}],
    }


@pytest.fixture
def correspondence(pin, semantic, build):
    return {
        "contract_version": "math-003.correspondence.v0",
        "semantic_graph_sha256": graph_identity(semantic, "semantic", expected_contract_sha256=pin),
        "build_graph_sha256": graph_identity(build, "build", expected_contract_sha256=pin),
        "bindings": [
            {
                "semantic_node_id": node_id, "build_node_ids": ["source", "export"],
                "declaration": "OAI.riemannZeta_ne_zero_of_seven_eighths_lt_re",
                "elaborated_statement_sha256": "6" * 64,
                "definition_context_sha256": "7" * 64,
                "assumptions_sha256": "8" * 64,
                "mapping_evidence_sha256": "9" * 64,
            }
            for node_id in ("claim", "obligation")
        ],
    }
