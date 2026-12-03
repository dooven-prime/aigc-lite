"""Inspect the packaged contract identity without executing a verification."""

import json
import platform

from .contract import checker_identity, contract_identity

print(json.dumps({
    "contract_sha256": contract_identity(),
    "checker_sha256": checker_identity(),
    "state": "CONTRACT_ONLY",
    "python_observed": platform.python_version(),
    "execution": "NOT_RUN",
    "qualification": "NOT_REQUESTED",
    "current_use": "NOT_REQUESTED",
    "authorization": "NOT_REQUESTED",
}, sort_keys=True))
