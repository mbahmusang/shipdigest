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

## How the SDK workflow runs here

1. **Configure once** — `openminion config init` (or `setup`) writes
   `.openminion/agents.json` with the chosen provider connection.
   `Agent()` picks this config up automatically from the project tree.
2. **One agent, one job** — `agent.py` builds
   `openminion.api.Agent(instructions=..., name="shipdigest")` and calls
   `agent.run(prompt)` with the changelog text.
3. **A turn is more than one call** — the runtime classifies freshness,
   extracts memory, reflects, then answers; the returned
   `AgentRunResult` carries `text`, `stats`, `run_state`, the session id
   and full turn metadata (see FINDINGS.md for the measured breakdown).
4. **State persists** — sessions and memory captures are stored under
   `.openminion/state/`, so follow-up runs continue with context.
