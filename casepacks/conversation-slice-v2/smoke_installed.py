"""Offline inspection of the new protocol without reinterpreting the old pilot."""

import importlib.metadata
import json
import sys
from pathlib import Path

from aigc_lite_casepacks.conversation_slice_v2 import controls

if importlib.metadata.version("aigc-lite-conversation-slice-refinement") != "0.1.0.dev0":
    raise SystemExit("Unexpected refinement distribution")
if not Path(controls.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()):
    raise SystemExit("Refinement controls are not installed in the isolated environment")
result = controls.demo()
if result["typed_control_matrix"]["slice-Q"] != {
    "h1": "INSUFFICIENT_CONTEXT",
    "h2": "INSUFFICIENT_CONTEXT",
}:
    raise SystemExit("Missing evidence was confused with explicit unresolved status")
if any(item["after"]["status"] != "COVERED" for item in result["restorations"].values()):
    raise SystemExit("Restricted restoration failed")
if controls.next_model_plan()["observed_model_calls"] != 0:
    raise SystemExit("A proposed matrix was relabelled as observed data")
if any(name == "app" or name.startswith("app.") for name in sys.modules):
    raise SystemExit("Refinement experiment imported host authority modules")
print(
    json.dumps(
        {
            "status": "PASS_INSTALLED_REFINEMENT_CONTROLS",
            "model_calls": 0,
            "model_behavior_guarantee": "NOT_ESTABLISHED",
            "C": "NOT_EVALUATED",
        }
    )
)
