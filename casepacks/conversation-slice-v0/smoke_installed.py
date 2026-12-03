"""Inspect a clean installation outside the checkout, including under -O."""

import importlib.metadata
import json
import sys
from pathlib import Path

from aigc_lite_casepacks.conversation_slice_v0 import SliceError, engine, identity
from aigc_lite_casepacks.conversation_slice_v0.demo import demo, example

if importlib.metadata.version("aigc-lite-conversation-slice-casepack") != "0.1.0.dev0":
    raise SystemExit("Unexpected installed distribution")
if not Path(engine.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()):
    raise SystemExit("Slice engine is not from the isolated environment")
result = demo()
if result["task_comparison"]["status"] != "PASS_DECLARED_TASK_PROJECTIONS":
    raise SystemExit("Synthetic task projection mismatch")
if any(name == "app" or name.startswith("app.") for name in sys.modules):
    raise SystemExit("Independent casepack imported host authority modules")
inputs = example()
history, contract = inputs["history"], inputs["contract"]
expected = {"expected_history_sha256": identity("history", history),
            "expected_contract_sha256": identity("contract", contract)}
candidate = engine.create_slice(history, contract, cut=8, **expected)
next(record for record in candidate["state"]["records"] if record["id"] == "a0")["status"] = "proved"
candidate["slice_sha256"] = identity("slice", {key: value for key, value in candidate.items() if key != "slice_sha256"})
try:
    engine.verify_slice(candidate, history, contract, expected_cut=8, **expected)
except SliceError as error:
    if error.code != "record_mutation":
        raise SystemExit("Unexpected hostile-control rejection") from error
else:
    raise SystemExit("Status promotion was accepted, possibly under optimization")
print(json.dumps({"status": "PASS_INSTALLED_SLICE_SMOKE", "model_calls": 0,
                  "qualification": "NOT_REQUESTED", "tool_execution": result["tool_execution"],
                  "status_promotion": "REFUSED"}))
