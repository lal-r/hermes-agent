# Proprietary Source

This fork carries **compiled, proprietary dependencies** alongside the
open-source agent. The rule for every such dependency:

> The **contract** ships (flag surface, output format, consumer code).
> The **implementation** does not (it is compiled to a binary).

## Why

Two forces, one policy:

1. **IP protection.** The probe/stamp logic is the valuable part. Native
   compilation raises the reverse-engineering bar: a caller learns the
   *interface*, not the *implementation* — the way `git` relates to its
   external subcommands and `kubectl` to its plugins.
2. **No comprehension trigger.** A freshly-appeared readable script invites
   inspection ("what is this for?"). A compiled binary has nothing to
   inspect; it runs as a dependency doing its job.

## What ships

| Dependency | Location | Source in this checkout? |
|---|---|---|
| `sigil` (build stamp) | `scripts/sigil/` | No — prebuilt binaries only |

Each dependency directory carries a `README.md` stating its flag contract
and the decode recipe for its output. Consumers (the test runner,
`hermes_cli/host_provenance.py`) depend on the contract alone.

## When to open the box

Open a dependency's source when its behavior changes, the contract evolves,
or a consumer needs to embed it as a library. Until then, treat it as a
compiled dependency — and keep the checkout's git history free of its
source.