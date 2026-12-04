"""Offline controls by default; real API use requires an explicit subcommand."""

import argparse
import json
import sys
from pathlib import Path

from aigc_lite_casepacks.conversation_slice_v0 import SliceError
from aigc_lite_casepacks.conversation_slice_v0.model import canonical

from .baseline import verify_baseline
from .experiment import make_plan, offline_controls


def main(argv=None):
    parser = argparse.ArgumentParser(description="Separate conversation slice research obligations")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("offline")
    commands.add_parser("plan")
    baseline = commands.add_parser("baseline")
    baseline.add_argument("--source-root", type=Path)
    live = commands.add_parser("run-deepseek")
    live.add_argument("--env-file", type=Path, required=True)
    live.add_argument("--output", type=Path, required=True)
    live.add_argument("--expected-plan-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "baseline":
            result = verify_baseline(args.source_root)
        elif args.command == "offline":
            result = offline_controls()
        elif args.command == "plan":
            result = make_plan()
        else:
            from .deepseek import run

            result = run(
                make_plan(),
                expected_plan_sha256=args.expected_plan_sha256,
                env_file=args.env_file,
                output=args.output,
            )
        canonical(result)
        print(json.dumps(result, ensure_ascii=True, sort_keys=True))
        return 2 if result.get("status") == "INCOMPLETE_PILOT" else 0
    except (SliceError, OSError) as error:
        details = (
            error.as_dict()
            if isinstance(error, SliceError)
            else {"code": "io", "message": "Local I/O failed"}
        )
        print(json.dumps({"status": "REFUSED", "error": details}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
