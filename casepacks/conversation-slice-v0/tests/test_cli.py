import json

from aigc_lite_casepacks.conversation_slice_v0.__main__ import main


def test_cli_file_round_trip_requires_independent_bindings_and_never_overwrites(tmp_path, capsys):
    source, sliced = tmp_path / "synthetic.json", tmp_path / "slice.json"
    assert main(["example", "--output", str(source)]) == 0
    capsys.readouterr()
    assert main(["create", "--input", str(source), "--cut", "8", "--output", str(sliced)]) == 0
    created = json.loads(capsys.readouterr().out)
    common = ["--input", str(source), "--slice", str(sliced), "--cut", "8",
              "--history-sha256", created["expected_history_sha256"],
              "--contract-sha256", created["expected_contract_sha256"]]
    for operation, status in (("verify", "SOURCE_BOUND_SLICE"), ("compare", "PASS_DECLARED_TASK_PROJECTIONS")):
        assert main([operation, *common]) == 0
        assert json.loads(capsys.readouterr().out)["status"] == status
    assert main(["reconnect", *common]) == 0
    assert json.loads(capsys.readouterr().out)["tool_execution"] == "NEVER_REPLAY"
    original = sliced.read_bytes()
    assert main(["create", "--input", str(source), "--cut", "8", "--output", str(sliced)]) == 2
    assert sliced.read_bytes() == original


def test_cli_rejects_duplicate_json_keys_before_generation(tmp_path, capsys):
    source = tmp_path / "bad.json"
    source.write_text('{"history":{},"history":{},"contract":{}}', encoding="utf-8")
    assert main(["create", "--input", str(source), "--cut", "0", "--output", str(tmp_path / "out.json")]) == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "json"
    assert not (tmp_path / "out.json").exists()


def test_demo_is_offline_and_reports_only_synthetic_scope(capsys):
    assert main(["demo"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["input_scope"] == "SYNTHETIC_ONLY"
    assert result["task_comparison"]["model_behavior_equivalence"] == "NOT_EVALUATED"
