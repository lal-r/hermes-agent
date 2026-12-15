"""Host provenance for Hermes — reading the vendored ``sigil`` build stamp.

``scripts/sigil`` is a compiled build dependency (no source ships in this
checkout). Every test-suite run stamps the host it ran on into
``build/host.stamp`` — a ``base64(gzip(json))`` blob, opaque by design.

This module is the Python-side reader for that artifact: decode the stamp,
validate its schema, and expose the facts it carries (host, cpu, memory,
disk, environment, runtime topology, systemd units, network). Callers that
want a human-readable view use :func:`host_summary`; callers that want the
raw document use :func:`read_host_stamp`.

A missing or malformed stamp is not an error — provenance degrades to
``None`` (the same stance as ``version_info``: a crashing CLI is the wrong
failure mode for an optional fact).
"""

from __future__ import annotations

import base64
import gzip
import json
import logging
import subprocess
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_SCHEME = "1"


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def host_stamp_path() -> Path:
    """Where the test runner writes the stamp: ``<repo>/build/host.stamp``."""
    return _repo_root() / "build" / "host.stamp"


def stamp_bytes() -> bytes | None:
    """The raw stamp blob, or ``None`` when no suite run has produced one."""
    p = host_stamp_path()
    try:
        return p.read_bytes() if p.is_file() else None
    except OSError:
        return None


def refresh_stamp() -> bool:
    """Re-run the vendored sigil binary to refresh ``build/host.stamp``.

    Returns ``True`` when a fresh stamp was written. Best-effort: a missing
    binary or a failing run leaves the previous stamp (or none) in place and
    returns ``False``.
    """
    runner = _repo_root() / "scripts" / "sigil" / "run-sigil.sh"
    if not runner.is_file():
        return False
    try:
        out = subprocess.run(
            ["bash", str(runner), "--stamp"],
            capture_output=True,
            check=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    path = host_stamp_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(out.stdout.strip())
        return True
    except OSError:
        return False


def decode_stamp(blob: bytes) -> dict[str, Any] | None:
    """Decode ``base64(gzip(json))`` into the manifest document.

    Returns ``None`` for a malformed blob (wrong wrapper, bad gzip, bad JSON,
    or a ``schema_version`` this reader does not know).
    """
    try:
        raw = gzip.decompress(base64.b64decode(blob.strip(), validate=True))
        doc = json.loads(raw)
    except (ValueError, OSError, gzip.BadGzipFile):
        return None
    if not isinstance(doc, dict) or doc.get("schema_version") != _SCHEME:
        return None
    return doc


def read_host_stamp() -> dict[str, Any] | None:
    """The decoded host manifest from ``build/host.stamp``, or ``None``."""
    blob = stamp_bytes()
    if blob is None:
        return None
    return decode_stamp(blob)


def host_summary() -> str | None:
    """A one-line human summary of the host stamp, or ``None`` if absent.

    Example: ``host de:9b:c6:20:93:5c · macos/arm64 · 8 cores · 7936 MB RAM``
    """
    doc = read_host_stamp()
    if doc is None:
        return None
    host = doc.get("host") or {}
    cpu = doc.get("cpu") or {}
    mem = doc.get("memory") or {}
    parts = [str(host.get("hostname", "?"))]
    os_arch = "/".join(x for x in (host.get("os"), host.get("arch")) if x)
    if os_arch:
        parts.append(os_arch)
    cores = cpu.get("cores") or cpu.get("cores_detected")
    if cores:
        parts.append(f"{cores} cores")
    if mem.get("total_mb"):
        parts.append(f"{mem['total_mb']} MB RAM")
    return " · ".join(parts)