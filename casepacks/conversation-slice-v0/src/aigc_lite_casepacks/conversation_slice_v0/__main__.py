"""Explicit local files only: no model, provider-session access or tool replay."""

import argparse
import json
import os
import sys
from pathlib import Path

from .demo import demo, example
from .engine import compare_tasks, create_slice, reconnect, verify_slice
from .model import MAX_BYTES, SliceError, canonical, fields, identity


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SliceError("json", key, "Duplicate JSON object key")
        result[key] = value
    return result


def _read(path):
    with Path(path).open("rb") as source:
        raw = source.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise SliceError("resource", path, "Input file exceeds byte limit")
    try:
        result = json.loads(raw.decode("utf-8"), object_pairs_hook=_object)
    except (ValueError, UnicodeError, RecursionError) as exc:
        if isinstance(exc, SliceError):
            raise
        raise SliceError("json", path, "Invalid UTF-8 JSON") from exc
    canonical(result)
    return result


def _write(path, value):
    raw = canonical(value) + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as output:
        output.write(raw)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline typed conversation slice experiment")
    commands = parser.add_subparsers(dest="command", required=True)
    preview = commands.add_parser("demo", help="Run the synthetic proof-discussion example")
    preview.add_argument("--cut", type=int, default=8)
    fixture = commands.add_parser("example", help="Write synthetic input, never a real conversation")
    fixture.add_argument("--output", required=True)
    create = commands.add_parser("create", help="Generate a candidate from explicitly selected input")
    create.add_argument("--input", required=True)
    create.add_argument("--cut", required=True, type=int)
    create.add_argument("--output", required=True)
    for command in ("verify", "compare", "reconnect"):
        check = commands.add_parser(command)
        check.add_argument("--input", required=True)
        check.add_argument("--slice", required=True)
        check.add_argument("--cut", required=True, type=int)
        check.add_argument("--history-sha256", required=True)
        check.add_argument("--contract-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            result = demo(args.cut)
        elif args.command == "example":
            _write(args.output, example())
            result = {"status": "WROTE_SYNTHETIC_INPUT", "output": args.output}
        else:
            inputs = fields(_read(args.input), {"history", "contract"}, "input")
            history, contract = inputs["history"], inputs["contract"]
            if args.command == "create":
                expected = {"expected_history_sha256": identity("history", history),
                            "expected_contract_sha256": identity("contract", contract)}
                candidate = create_slice(history, contract, cut=args.cut, **expected)
                _write(args.output, candidate)
                result = {"status": "WROTE_CANDIDATE", "output": args.output, **expected,
                          "check": verify_slice(candidate, history, contract, expected_cut=args.cut, **expected)}
            else:
                operation = {"verify": verify_slice, "compare": compare_tasks, "reconnect": reconnect}[args.command]
                result = operation(_read(args.slice), history, contract, expected_cut=args.cut,
                                   expected_history_sha256=args.history_sha256,
                                   expected_contract_sha256=args.contract_sha256)
        canonical(result)
        print(json.dumps(result, ensure_ascii=True, sort_keys=True))
        return 1 if result.get("status") == "FAIL_DECLARED_TASK_PROJECTIONS" else 0
    except (SliceError, OSError) as exc:
        error = exc.as_dict() if isinstance(exc, SliceError) else {"code": "io", "message": str(exc)}
        print(json.dumps({"status": "REFUSED", "error": error}, ensure_ascii=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
