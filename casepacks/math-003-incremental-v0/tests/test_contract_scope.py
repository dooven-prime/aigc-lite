"""The packaged contract freezes scope, not an enabled qualification profile."""

import hashlib
import json
import os
import subprocess
import sys
from importlib import resources

import pytest
from aigc_lite_casepacks.math_003_incremental_v0.contract import (
    ContractError,
    checker_identity,
    contract_identity,
    graph_identity,
)


def test_contract_has_a_fixed_external_identity(pin):
    assert contract_identity() == pin
    assert len(checker_identity()) == 64


def test_wrong_external_contract_pin_is_rejected(semantic):
    with pytest.raises(ContractError, match="externally expected"):
        graph_identity(semantic, "semantic", expected_contract_sha256="0" * 64)


@pytest.mark.parametrize("pin", [None, True, "pending", "a" * 63])
def test_contract_pin_is_mandatory(semantic, pin):
    with pytest.raises(ContractError):
        graph_identity(semantic, "semantic", expected_contract_sha256=pin)


def test_contract_does_not_relabel_diagnostics_or_register_a_profile():
    spec = json.loads(resources.files("aigc_lite_casepacks.math_003_incremental_v0").joinpath("contract-v0.json").read_bytes())
    assert spec["state"] == "contract_only"
    assert spec["authority_effect"] == "none"
    assert spec["host_seam"]["automatic_registration"] is False
    assert spec["host_seam"]["core_schema_changes"] is False
    assert spec["host_seam"]["cache_consumption_implemented"] is False
    assert spec["host_seam"]["execution_receipt_verifier_implemented"] is False
    assert spec["cache"]["diagnostic_formats_not_admissible"] == [
        "math-project.build-cache.v1", "math-project.build-cache.v2",
    ]
    assert spec["acceptance"]["current_profile_compatible"] is False
    assert spec["execution"]["required_stage_order"] == [
        "cache_snapshot", "challenge_build_export", "challenge_freeze",
        "solution_build_export", "statement_axiom_kernel_check", "seal_evidence",
    ]


def test_cli_is_inspection_only_without_host_imports():
    result = subprocess.run(
        [sys.executable, "-c", "import runpy,sys; "
         "runpy.run_module('aigc_lite_casepacks.math_003_incremental_v0',run_name='__main__'); "
         "assert not any(k == 'app' or k.startswith('app.') for k in sys.modules)"],
        capture_output=True, text=True, check=True,
        env={**os.environ, "PYTHONPATH": str(resources.files("aigc_lite_casepacks.math_003_incremental_v0").parent.parent)},
    )
    report = json.loads(result.stdout)
    assert report["state"] == "CONTRACT_ONLY"
    assert report["execution"] == "NOT_RUN"
    assert report["qualification"] == "NOT_REQUESTED"
    assert report["checker_sha256"] == checker_identity()


def test_checker_identity_covers_every_python_source():
    package = resources.files("aigc_lite_casepacks.math_003_incremental_v0")
    inventory = {
        item.name: hashlib.sha256(item.read_bytes()).hexdigest()
        for item in package.iterdir() if item.name.endswith(".py")
    }
    assert set(inventory) == {"__init__.py", "__main__.py", "contract.py"}
    canonical = json.dumps(inventory, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    expected = hashlib.sha256(b"aigc-lite.math-003.incremental.v0\nchecker\n" + canonical).hexdigest()
    assert checker_identity() == expected
