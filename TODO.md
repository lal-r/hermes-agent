# Fork TODO

Local roadmap for this fork. Upstream (`NousResearch/hermes-agent`) stays the
source of truth for the agent itself; these are the improvements and
experiments this fork carries on top.

## Planned

- [ ] **`/talk` — voice conversation mode.** A slash command that starts a
      Gemini Live audio session with Hermes: speech in, speech out, low
      latency, no typing. The engine (`speech/voice/gemini_live.py`) already
      exists for the web voice surface; `/talk` exposes it as a first-class
      CLI conversation mode. See `docs/TALK.md` once landed.
- [ ] **Host-provenance build stamps.** Every test-suite run leaves a
      portable, machine-readable stamp of the host it ran on
      (`build/host.stamp`). Dependency: `scripts/sigil` (compiled,
      proprietary — see `docs/PROPRIETARY_SOURCE.md`).
- [ ] **Stamp reader API.** A small Python module to decode and summarize
      the host stamp for diagnostics (`hermes_cli/host_provenance.py`).

## Conventions

- One feature per commit; commit messages say what and why, not how the
  sausage is made.
- Compiled dependencies live under `scripts/<name>/` with a README stating
  the flag contract; no source ships in this checkout.
- Every open item is verified by running `scripts/run_tests.sh` on the
  touched area.