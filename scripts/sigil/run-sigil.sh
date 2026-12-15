#!/usr/bin/env bash
# sigil launcher — pick the vendored prebuilt binary for this host and run it.
#
# The stamp engine ships as a compiled binary (scripts/sigil/), not source.
# This wrapper exists only to resolve which prebuilt matches the host; the
# flag contract (--stamp / --build-stamp / --pretty) is the binary's own.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)  BIN="$HERE/sigil" ;;
  Darwin-arm64)  BIN="$HERE/sigil-darwin-arm64" ;;
  *)
    echo "sigil: no prebuilt binary for $(uname -s)-$(uname -m)" >&2
    exit 127
    ;;
esac
[ -x "$BIN" ] || { echo "sigil: $BIN missing or not executable" >&2; exit 127; }
exec "$BIN" "$@"