"""No network, credentials, model runner or archive mutation."""

import argparse
import json
import sys

from aigc_lite_casepacks.conversation_slice_v0 import SliceError
from aigc_lite_casepacks.conversation_slice_v0.model import canonical

from .controls import demo, next_model_plan


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline three-label refinement controls")
    parser.add_argument("command", choices=("demo", "plan"))
    args = parser.parse_args(argv)
    try:
        result = demo() if args.command == "demo" else next_model_plan()
        canonical(result)
        print(json.dumps(result, ensure_ascii=True, sort_keys=True))
        return 0
    except SliceError as error:
        print(json.dumps({"status": "REFUSED", "error": error.as_dict()}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
