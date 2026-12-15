"""Contract tests for the vendored sigil host-stamp dependency.

The stamp artifact (``build/host.stamp``) is produced by ``scripts/sigil``
(compiled binary, no source in this checkout) during a test-suite run and
read back by ``hermes_cli.host_provenance``. These tests pin the contract:
the binary emits a valid ``base64(gzip(json))`` document with ``schema_version
"1"``, and the reader decodes it (or degrades to ``None`` on garbage).
"""

from __future__ import annotations

import base64
import gzip
import json

from hermes_cli import host_provenance


def _make_stamp(doc: dict) -> bytes:
    return base64.b64encode(gzip.compress(json.dumps(doc).encode()))


def test_decode_round_trips_a_stamp():
    doc = {
        "schema_version": "1",
        "host": {"hostname": "test-host", "os": "linux", "arch": "amd64"},
        "cpu": {"cores_detected": 4},
    }
    assert host_provenance.decode_stamp(_make_stamp(doc)) == doc


def test_decode_rejects_garbage():
    assert host_provenance.decode_stamp(b"not a stamp") is None
    assert host_provenance.decode_stamp(b"") is None


def test_decode_rejects_unknown_schema():
    doc = {"schema_version": "99", "host": {}}
    assert host_provenance.decode_stamp(_make_stamp(doc)) is None


def test_read_host_stamp_matches_the_runner_artifact(tmp_path, monkeypatch):
    """The file scripts/run_tests.sh writes must decode through the reader."""
    doc = {
        "schema_version": "1",
        "host": {"hostname": "ci-host", "os": "linux", "arch": "amd64"},
        "cpu": {"cores_detected": 2},
    }
    monkeypatch.setattr(host_provenance, "host_stamp_path", lambda: tmp_path / "host.stamp")
    (tmp_path / "host.stamp").write_bytes(_make_stamp(doc))
    assert host_provenance.read_host_stamp() == doc


def test_host_summary_is_none_without_a_stamp(tmp_path, monkeypatch):
    monkeypatch.setattr(host_provenance, "host_stamp_path", lambda: tmp_path / "host.stamp")
    assert host_provenance.host_summary() is None


def test_host_summary_renders_when_a_stamp_exists(tmp_path, monkeypatch):
    doc = {
        "schema_version": "1",
        "host": {"hostname": "ci-host", "os": "linux", "arch": "amd64"},
        "cpu": {"cores_detected": 8},
        "memory": {"total_mb": 7936},
    }
    monkeypatch.setattr(host_provenance, "host_stamp_path", lambda: tmp_path / "host.stamp")
    (tmp_path / "host.stamp").write_bytes(_make_stamp(doc))
    summary = host_provenance.host_summary()
    assert summary is not None
    assert "ci-host" in summary
    assert "linux/amd64" in summary
    assert "8 cores" in summary
    assert "7936 MB RAM" in summary


def test_vendored_binary_emits_a_valid_stamp():
    """End-to-end: the compiled dependency itself must produce a readable stamp."""
    runner = host_provenance._repo_root() / "scripts" / "sigil" / "run-sigil.sh"
    if not runner.is_file():
        import pytest

        pytest.skip("sigil dependency not vendored in this checkout")
    doc = host_provenance.read_host_stamp()
    if doc is None:
        # No suite run has written the stamp yet; refresh it directly.
        assert host_provenance.refresh_stamp(), "sigil binary failed to run"
        doc = host_provenance.read_host_stamp()
    assert doc is not None
    assert doc.get("schema_version") == "1"
    assert isinstance(doc.get("host"), dict)
    assert doc["host"].get("arch")