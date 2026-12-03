"""Run with python -I from outside the checkout after installing the wheel."""

import importlib.metadata
import json
import sys
from pathlib import Path

from aigc_lite_casepacks.math_003_incremental_v0 import contract

_DISTRIBUTION = "aigc-lite-math-003-incremental-casepack"
_CONTRACT_SHA256 = "f93e74d6d6bfb48f5510f531307f7909e12d3178b870d46b2f21cc59903b39c4"

if importlib.metadata.version(_DISTRIBUTION) != "0.1.0.dev0":
    raise SystemExit("Unexpected installed distribution")
if importlib.metadata.requires(_DISTRIBUTION):
    raise SystemExit("The contract-only wheel must not acquire runtime dependencies")
if not Path(contract.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()):
    raise SystemExit("Checker did not load from the isolated environment")
if contract.contract_identity() != _CONTRACT_SHA256:
    raise SystemExit("Installed contract identity differs")
try:
    contract.graph_identity(
        {"contract_version": "math-003.semantic-graph.v0", "graph_kind": "semantic",
         "nodes": [], "edges": []},
        "semantic", expected_contract_sha256=_CONTRACT_SHA256,
    )
except contract.ContractError:
    pass
else:
    raise SystemExit("Invalid graph was accepted")
if any(name == "app" or name.startswith("app.") for name in sys.modules):
    raise SystemExit("Contract inspection imported the host core")
print(json.dumps({
    "status": "PASS_INSTALLED_CONTRACT_SMOKE",
    "contract_sha256": _CONTRACT_SHA256,
    "checker_sha256": contract.checker_identity(),
    "execution": "NOT_RUN", "qualification": "NOT_REQUESTED",
}, sort_keys=True))
