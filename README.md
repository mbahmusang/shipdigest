# ShipDigest — a release-digest agent (OpenMinion 0.1)

ShipDigest reads a project's CHANGELOG and produces a short, faithful
release digest (Highlights / Breaking changes / Fixes) using the
OpenMinion 0.1 Python SDK. Built for Cortensor Hackathon #5.

## Run
```sh
python3 -m venv .venv && .venv/bin/pip install "openminion==0.1.24"
.venv/bin/openminion config init --provider echo   # offline smoke test
.venv/bin/python agent.py
```
For a real model, re-init with `--provider ollama` or
`--provider openrouter` and set the provider's key in the environment.

## Files
- `agent.py` — the agent (SDK `Agent`, one repeatable workflow).
- `sample_CHANGELOG.md` — fixture input.
- `FINDINGS.md` — Building Blocks Tested / What We Learned diary.
