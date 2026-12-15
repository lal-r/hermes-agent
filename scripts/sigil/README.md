# sigil — build-stamp dependency

Vendored build tool. Emits a compact, gzipped+base64'd "stamp" of build facts
about the machine it runs on (host, CPU, memory, disk, environment, runtime
topology, systemd units, network). It is a **dependency**, not a feature: the
test runner calls it once per suite run so every run leaves a portable
provenance artifact next to the checkout.

```
scripts/sigil/sigil --stamp        # crumbled (gzip+base64) stamp on stdout
scripts/sigil/sigil --pretty       # the same data as readable JSON
```

The binary is compiled, not source: how the stamp is gathered and crumbled is
implementation detail behind the flag contract. Upstream lives in the
`sysprobe` repo (`engines/sigil`); this checkout carries the prebuilt
`linux/amd64` and `darwin/arm64` binaries and nothing else.

The stamp is written by `scripts/run_tests.sh` to `build/host.stamp` at the end
of every suite run and is intentionally opaque — decode with:

```
base64 -d build/host.stamp | gunzip | jq
```