import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aigc_lite_casepacks.conversation_slice_v0 import create_slice, identity  # noqa: E402
from aigc_lite_casepacks.conversation_slice_v0.demo import example  # noqa: E402


@pytest.fixture
def inputs():
    return example()


@pytest.fixture
def expected(inputs):
    return {"expected_history_sha256": identity("history", inputs["history"]),
            "expected_contract_sha256": identity("contract", inputs["contract"])}


@pytest.fixture
def candidate(inputs, expected):
    return create_slice(inputs["history"], inputs["contract"], cut=8, **expected)


def reseal(candidate):
    candidate["slice_sha256"] = identity("slice", {key: value for key, value in candidate.items() if key != "slice_sha256"})
    return candidate
