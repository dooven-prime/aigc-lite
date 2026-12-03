"""Cache integrity readers preserve historical identities and reject linked output."""

import hashlib
import json
import os
import shutil
import stat

import pytest

from scripts import math_case_003_build_cache as cache


def _inputs(tmp_path, monkeypatch):
    project = tmp_path / "source"
    project.mkdir()
    closure = tmp_path / "closure"
    closure.mkdir()
    binary = tmp_path / "lean"
    binary.write_bytes(b"fixed-tool")
    monkeypatch.setattr(cache, "_package_manifest", lambda _project: [{"name": "example"}])
    monkeypatch.setattr(
        cache, "verify_patched_closure", lambda _project, _closure: {"closure_sha256": "a" * 64}
    )
    work = tmp_path / "work"
    cache.prepare_work(project, work)
    (work / "packages" / "example" / "Example.olean").write_bytes(b"compiler-output")
    return project, closure, {"lean": binary}, work


def _manifest(project, closure, binaries, work, version, *, legacy=False, sidecars=None):
    outputs = {
        "project": cache._tree(work / "project"),
        "packages": {"example": cache._tree(work / "packages" / "example")},
    }
    if not legacy:
        outputs["sidecars"] = sidecars
    return {
        "contract_version": version,
        "environment": cache._environment(project, closure, binaries, "b" * 64),
        "outputs": outputs,
        "qualification_use": "forbidden",
    }


def _seal_record(tmp_path, manifest, work):
    address = hashlib.sha256(cache._canonical(manifest)).hexdigest()
    entry = tmp_path / "store" / address
    shutil.copytree(work, entry, symlinks=True)
    (entry / "manifest.json").write_bytes(cache._canonical(manifest) + b"\n")
    return entry


@pytest.mark.parametrize(("version", "legacy", "with_sidecars"), [
    ("math-project.build-cache.v1", True, False),
    ("math-project.build-cache.v1", False, False),
    ("math-project.build-cache.v1", False, True),
    ("math-project.build-cache.v2", False, False),
    ("math-project.build-cache.v2", False, True),
])
def test_supported_cache_records_keep_original_identity(
    tmp_path, monkeypatch, version, legacy, with_sidecars,
):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    sidecars = None
    if with_sidecars:
        (work / "sidecars").mkdir()
        (work / "sidecars" / "package-lock.json.hash").write_bytes(b"fixed-output")
        sidecars = cache._tree(work / "sidecars")
    manifest = _manifest(
        project, closure, binaries, work, version, legacy=legacy, sidecars=sidecars,
    )
    entry = _seal_record(tmp_path, manifest, work)
    before = (entry / "manifest.json").read_bytes()
    result = cache.verify(project, closure, entry, binaries, "b" * 64)
    assert result == {
        "qualification_use": "forbidden",
        "cache_sha256": hashlib.sha256(before.rstrip(b"\n")).hexdigest(),
        "file_count": 1 + int(with_sidecars),
    }
    assert (entry / "manifest.json").read_bytes() == before


@pytest.mark.parametrize("legacy", [True, False])
def test_v1_reader_still_rejects_tampering_and_changed_environment(tmp_path, monkeypatch, legacy):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    manifest = _manifest(
        project, closure, binaries, work, "math-project.build-cache.v1", legacy=legacy,
    )
    entry = _seal_record(tmp_path, manifest, work)
    with pytest.raises(RuntimeError, match="environment changed"):
        cache.verify(project, closure, entry, binaries, "c" * 64)
    (entry / "packages" / "example" / "Example.olean").write_bytes(b"changed-output")
    with pytest.raises(RuntimeError, match="bytes changed"):
        cache.verify(project, closure, entry, binaries, "b" * 64)


def test_legacy_v1_cannot_hide_an_unlisted_sidecar_tree(tmp_path, monkeypatch):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    manifest = _manifest(
        project, closure, binaries, work, "math-project.build-cache.v1", legacy=True,
    )
    (work / "sidecars").mkdir()
    entry = _seal_record(tmp_path, manifest, work)
    with pytest.raises(RuntimeError, match="bytes changed"):
        cache.verify(project, closure, entry, binaries, "b" * 64)


def test_v2_requires_explicit_sidecar_inventory(tmp_path, monkeypatch):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    manifest = _manifest(
        project, closure, binaries, work, "math-project.build-cache.v2", legacy=True,
    )
    entry = _seal_record(tmp_path, manifest, work)
    with pytest.raises(RuntimeError, match="bytes changed"):
        cache.verify(project, closure, entry, binaries, "b" * 64)


@pytest.mark.parametrize("version", [None, "math-project.build-cache.v3", ["math-project.build-cache.v1"]])
def test_reader_rejects_unsupported_contract_versions(tmp_path, monkeypatch, version):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    manifest = _manifest(project, closure, binaries, work, version)
    entry = _seal_record(tmp_path, manifest, work)
    with pytest.raises(RuntimeError, match="Unsupported build cache contract"):
        cache.verify(project, closure, entry, binaries, "b" * 64)


def _linked_sidecars(tmp_path, work, kind):
    outside = tmp_path / "outside"
    sidecars = None
    if kind == "directory":
        outside.mkdir()
        (outside / "package-lock.json.hash").write_bytes(b"outside-output")
        sidecars = cache._tree(outside)
    elif kind == "file":
        outside.write_bytes(b"outside-output")
    try:
        (work / "sidecars").symlink_to(outside, target_is_directory=kind != "file")
    except OSError:
        pytest.skip("symlink creation unavailable")
    return outside, sidecars


@pytest.mark.skipif(os.name != "posix", reason="actual POSIX cache sealing")
@pytest.mark.parametrize("kind", ["directory", "file", "dangling"])
def test_capture_rejects_linked_sidecar_roots_without_touching_target(tmp_path, monkeypatch, kind):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    outside, _sidecars = _linked_sidecars(tmp_path, work, kind)
    before_mode = stat.S_IMODE(outside.stat().st_mode) if outside.exists() else None
    with pytest.raises(RuntimeError, match="symlink|Unsafe|unsafe"):
        cache.capture(project, closure, work, tmp_path / "store", binaries, "b" * 64)
    assert not (work / "manifest.json").exists()
    assert not (tmp_path / "store").exists()
    if before_mode is not None:
        assert stat.S_IMODE(outside.stat().st_mode) == before_mode
        artifact = outside / "package-lock.json.hash" if outside.is_dir() else outside
        assert artifact.read_bytes() == b"outside-output"
    else:
        assert not outside.exists()


@pytest.mark.parametrize("version", ["math-project.build-cache.v1", "math-project.build-cache.v2"])
@pytest.mark.parametrize("kind", ["directory", "file", "dangling"])
def test_verify_rejects_linked_sidecar_roots(tmp_path, monkeypatch, version, kind):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    _outside, sidecars = _linked_sidecars(tmp_path, work, kind)
    manifest = _manifest(project, closure, binaries, work, version, sidecars=sidecars)
    entry = _seal_record(tmp_path, manifest, work)
    before = (entry / "manifest.json").read_bytes()
    with pytest.raises(RuntimeError, match="symlink|Unsafe|unsafe"):
        cache.verify(project, closure, entry, binaries, "b" * 64)
    assert (entry / "manifest.json").read_bytes() == before


@pytest.mark.skipif(os.name != "posix", reason="actual POSIX cache sealing")
@pytest.mark.parametrize("with_sidecars", [False, True])
def test_new_captures_use_v2_and_round_trip(tmp_path, monkeypatch, with_sidecars):
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    if with_sidecars:
        (work / "sidecars").mkdir()
        (work / "sidecars" / "package-lock.json.hash").write_bytes(b"fixed-output")
    entry = cache.capture(project, closure, work, tmp_path / "store", binaries, "b" * 64)
    manifest = json.loads((entry / "manifest.json").read_bytes())
    assert manifest["contract_version"] == "math-project.build-cache.v2"
    assert "sidecars" in manifest["outputs"]
    assert (manifest["outputs"]["sidecars"] is not None) == with_sidecars
    result = cache.verify(project, closure, entry, binaries, "b" * 64)
    assert result["qualification_use"] == "forbidden"
    assert result["file_count"] == 1 + int(with_sidecars)


@pytest.mark.parametrize("action", ["capture", "verify"])
def test_sidecar_root_must_be_a_directory(tmp_path, monkeypatch, action):
    if action == "capture" and os.name != "posix":
        pytest.skip("actual POSIX cache sealing")
    project, closure, binaries, work = _inputs(tmp_path, monkeypatch)
    manifest = _manifest(project, closure, binaries, work, "math-project.build-cache.v2")
    (work / "sidecars").write_bytes(b"not-a-directory")
    with pytest.raises(RuntimeError, match="sidecars path is not a directory"):
        if action == "capture":
            cache.capture(project, closure, work, tmp_path / "store", binaries, "b" * 64)
        else:
            entry = _seal_record(tmp_path, manifest, work)
            cache.verify(project, closure, entry, binaries, "b" * 64)
