"""The optional Gate 01 contract cannot silently alter the historical host profile."""

import json
import sys
from importlib import resources
from pathlib import Path

from app.adapters.research_import.math_case_003 import PINNED_FILES, SOURCE_COMMIT, THEOREM_NAME
from app.core.qualification import canonical_hash
from app.profiles.math_project import MATH_PROJECT_PROFILE
from app.services.qualification import create_default_verifier_registry

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "casepacks/math-003-incremental-v0/src"))

from aigc_lite_casepacks.math_003_incremental_v0.contract import contract_identity  # noqa: E402


def _contract():
    return json.loads(resources.files("aigc_lite_casepacks.math_003_incremental_v0").joinpath("contract-v0.json").read_bytes())


def test_casepack_subject_and_cold_profile_remain_exactly_historical():
    spec = _contract()
    assert contract_identity() == "f93e74d6d6bfb48f5510f531307f7909e12d3178b870d46b2f21cc59903b39c4"
    assert spec["subject"]["source_commit"] == SOURCE_COMMIT
    assert spec["subject"]["declaration"] == THEOREM_NAME
    assert spec["subject"]["source_file_count"] == len(PINNED_FILES) == 31
    assert spec["subject"]["source_inventory_sha256"] == canonical_hash(PINNED_FILES)
    assert spec["host_seam"]["existing_cold_profile"] == MATH_PROJECT_PROFILE.profile_id
    assert spec["host_seam"]["existing_cold_policy"] == MATH_PROJECT_PROFILE.policy_version
    assert spec["host_seam"]["existing_cold_profile_sha256"] == MATH_PROJECT_PROFILE.content_hash


def test_contract_only_profile_is_not_registered_in_host():
    spec = _contract()
    profiles = create_default_verifier_registry().list_profiles()
    assert spec["host_seam"]["reserved_cache_profile"] not in {item["profile_id"] for item in profiles}
