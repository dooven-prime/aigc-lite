"""Exact source baseline, independent of later experiment results."""

import hashlib
import json
from importlib import resources
from pathlib import Path

from aigc_lite_casepacks.conversation_slice_v0 import engine
from aigc_lite_casepacks.conversation_slice_v0.model import canonical, require

BASELINE_SHA256 = "70f953b8a11483d80311ff9eb1315ccb013368a637ca9737ae19014f7345a176"


def manifest():
    data = json.loads(resources.files(__package__).joinpath("baseline-v0.json").read_bytes())
    require(
        hashlib.sha256(canonical(data)).hexdigest() == BASELINE_SHA256,
        "baseline",
        "baseline-v0.json",
        "Baseline manifest identity differs",
    )
    return data


def verify_baseline(source_root: Path | None = None):
    data = manifest()
    if source_root is None:
        root = Path(engine.__file__).parent
        prefix = "src/aigc_lite_casepacks/conversation_slice_v0/"
        expected = {
            item["path"].removeprefix(prefix): item
            for item in data["files"]
            if item["path"].startswith(prefix)
        }
        actual = {path.relative_to(root).as_posix() for path in root.rglob("*.py")}
    else:
        root = source_root
        expected = {item["path"]: item for item in data["files"]}
        actual = set()
        for path in root.rglob("*"):
            relative = path.relative_to(root)
            if any(
                part in {"__pycache__", ".pytest_cache", "build", "dist"}
                or part.endswith(".egg-info")
                for part in relative.parts
            ):
                continue
            require(
                not path.is_symlink(), "baseline", str(relative), "Source baseline contains a link"
            )
            if path.is_file():
                actual.add(relative.as_posix())
    require(actual == set(expected), "baseline", str(root), "Baseline source file set differs")
    for name, item in expected.items():
        path = root / name
        require(not path.is_symlink(), "baseline", name, "Baseline source is linked")
        raw = path.read_bytes()
        require(
            len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() == item["sha256"],
            "baseline",
            name,
            "Frozen v0 byte drift",
        )
    return {
        "status": "STRUCTURAL_BASELINE_MATCH",
        "baseline_sha256": BASELINE_SHA256,
        "files_checked": len(expected),
        "scope": "SOURCE_IDENTITY_ONLY",
        "A": "STRUCTURAL_BASELINE",
        "B1": "NOT_IMPLIED",
        "B2": "NOT_IMPLIED",
        "C": "NOT_IMPLIED",
    }
