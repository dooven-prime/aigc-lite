"""Offline installed experiment inspection, including under -O."""

import importlib.metadata
import json
import sys
from pathlib import Path

from aigc_lite_casepacks.conversation_slice_v1 import experiment

if importlib.metadata.version("aigc-lite-conversation-slice-experiments") != "0.1.0.dev0":
    raise SystemExit("Unexpected experiment distribution")
if not Path(experiment.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()):
    raise SystemExit("Experiment was not loaded from the isolated environment")
result = experiment.offline_controls()
if result["contract_witness"]["status"] != "VALID_FINITE_CONTRACT_WITNESS":
    raise SystemExit("Finite contract witness failed")
if result["annotation_experiment"]["B1"]["status"] != "ANNOTATION_MISMATCH":
    raise SystemExit("Scope-overstatement control failed")
if any(name == "app" or name.startswith("app.") for name in sys.modules):
    raise SystemExit("Experiment imported host authority modules")
print(json.dumps({"status": "PASS_INSTALLED_EXPERIMENT_CONTROLS", "model_calls": 0,
                  "B2": "NOT_RUN", "C": "NOT_EVALUATED", "qualification": "NOT_REQUESTED"}))
