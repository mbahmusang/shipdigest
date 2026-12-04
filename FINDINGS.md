# Building Blocks Tested / What We Learned — ShipDigest diary
Project: release-digest agent on OpenMinion 0.1.24 (PyPI), Python 3.12.
This diary is written as the work happens; entries are dated and factual.

## 2026-12-04 — Day 1: install, config, first run

### Building blocks exercised
- PyPI install of `openminion==0.1.24` into a clean venv: clean, imports fine.
- CLI surface: `setup`, `config init`, `doctor`, `scaffold`.
- Python SDK: `openminion.api.Agent` (`run`, typed `AgentRunResult`).
- Provider system: `echo` preset via `config init`.
- Runtime internals visible in result metadata: sessions, memory capture,
  telemetry, tool registry bootstrap (File/Code/Exec/Browser/Search tools).

### Findings
1. **Inconsistent provider surfaces (setup vs config init).**
   `openminion setup --provider echo --no-chat` fails with
   "Unsupported provider preset 'echo'" and lists 20 presets without echo,
   while `openminion config init --provider echo` succeeds and writes a
   working config. A new builder following the setup path concludes echo
   does not exist. Expected: both surfaces accept the same preset list.
2. **A single trivial turn spends 4 internal LLM calls before/around the
   agent's own work.** With the echo provider, `Agent.run("Digest this
   changelog: ...")` reported `llm_call_counts_by_purpose` =
   entry 1, freshness_classify 2, reflect 1, act/decide 0. The purposes
   are visible only inside result metadata; nothing in the run output
   explains that classification/reflection calls happen per turn. On a
   metered provider this is real cost a builder cannot predict from the
   docs. (Same shape independently reported by another Hackathon #5
   builder about the memory extractor's submit_output-only call.)
3. **Token usage is silently unmetered under echo.** All usage fields
   reported 0 with coverage marked "missing" for every event class, yet
   `telemetry_recorded: true`. A builder testing with echo gets no signal
   that production runs would report differently.
4. **`AgentRunResult` repr floods logs.** Printing the result object dumps
   the full raw metadata (tens of KB, including capture receipts and
   hashes). `result.text` is the usable field; the docs/examples path we
   found does not warn about this.
5. **What worked well:** `Agent()` with no explicit config path picked up
   the project-local `.openminion/agents.json` automatically, the run
   completed in 814 ms with a persisted session and memory capture, and
   the metadata is genuinely rich once you know where to look (run_id,
   thread decisions, memory envelope status are all inspectable).

### Next
- Wire a real model (Ollama local or OpenRouter free tier) and repeat the
  same digest task; compare call counts and metering against echo.
- Add a decorated file-reading tool so the agent fetches the changelog
  itself instead of receiving it inline; test the approval flow for the
  digest file write.

## 2026-12-04 — Day 1 (night): ecosystem check while the local model downloads
6. **The official submission path is still a dead end in the docs.**
   The Hackathon #5 docs page (docs-v2.cortensor.network, "Last updated:
   2026-10-07") still instructs builders to "Submit a PR … to the
   dedicated Hackathon #5 repository. The repository URL will be added
   before kickoff." Kickoff was 2026-10-16. As of 2026-12-04 neither
   GitHub org (cortensor: 4 repos; openminion: 12 repos) contains a
   submissions repository. Builders cannot follow step 4 as written;
   the only announced channel for the URL is the Discord. For a
   hackathon whose scoring rewards reproducibility, the submission
   instructions themselves are the least reproducible part.

## 2026-12-04 — Day 1 (late night): HEADLINE BUG — no real provider can complete a turn

7. **Every real model provider fails before the first HTTP request with
   `ProviderError: InvalidURL: Invalid port: ':1]'`.**
   - Repro (clean, minimal): venv + `pip install openminion==0.1.24`;
     `openminion setup --provider ollama --model qwen2.5:0.5b --no-chat`;
     any turn — Python `Agent.run(...)` or `openminion run "..." --runtime-source inproc` —
     fails in ~15–20 s with:
     `PROVIDER_ERROR: The configured model provider failed before it could return a decision (InvalidURL: Invalid port: ':1]').`
   - **Not Ollama-specific:** after re-running setup with
     `--provider openai --model gpt-4.1-mini` (with a dummy OPENAI_API_KEY
     exported so setup succeeds), the identical error occurs. An auth
     failure (401) would prove the plumbing works; instead the same
     InvalidURL fires, so the break is in shared provider plumbing,
     upstream of any vendor adapter.
   - **Not my config:** agents.json shows base_url `http://127.0.0.1:11434`
     for ollama (the SDK's own default in five separate places) and the
     standard `https://api.openai.com/v1` for openai. Gateway host in
     config is `127.0.0.1:18789`. No IPv6 literal exists anywhere in the
     config or in the SDK's llm modules (grep-verified).
   - **Not the model server:** Ollama 0.40.21 answers direct
     `POST /api/chat` correctly (qwen2.5:0.5b, ~5 s).
   - **Not the network/proxy:** re-ran with all *_PROXY env vars unset —
     same error. Instrumented the process with httpx spies on
     `Client.send`, `AsyncClient.send`, and `httpx.URL` construction:
     no HTTP request is ever attempted and no bad URL passes through
     httpx in the main process — the InvalidURL is raised during URL
     construction somewhere in the SDK's provider path (possibly a
     worker/sidecar process the instrumentation cannot see).
   - **The echo provider works** (full turn, session + memory capture),
     so the runtime core is fine; only real-provider turns break.
   - Environment: Linux x86-64, Python 3.12.3, openminion 0.1.24.
     Suspected trigger (hypothesis, not proven): this machine resolves
     `localhost` IPv6-first (`::1` is the first localhost line in
     /etc/hosts); the malformed port fragment `':1]'` is consistent with
     an IPv6 literal like `[::1]:<port>` being re-parsed by naive
     host:port splitting somewhere in the provider path. We could not
     reach the exact construction site from outside the package.
   - Impact: on such a machine the SDK cannot be used with any real
     model at all — the failure mode a new builder hits in their first
     ten minutes, with an error message that points at neither the
     provider, the URL, nor the environment.
   - Suggested direction for maintainers: log the exact URL string at
     the point of ProviderError wrapping; audit host:port handling for
     IPv6 literals in the provider/gateway path; add a localhost
     IPv6-first resolution case to the provider smoke tests.
8. **Follow-up experiment on Finding 7 (negative result, recorded as
   such):** the provider base_url was rewritten three ways —
   `http://127.0.0.1:11434`, `http://localhost:11434`,
   `http://[::1]:11434` — and the `':1]'` error is byte-identical in all
   three. The mangled URL is therefore NOT the configured provider
   base_url; it is constructed elsewhere in the SDK and is invariant to
   provider URL spelling. This narrows the search space for maintainers
   and is written up as a standalone repro in `REPRO-invalid-url.md`.
9. **Version scope of Finding 7 widened:** upgraded the same venv to
   `openminion==0.1.25` (the current release; release notes mention
   HTTP-reuse and tool-call-fallback work) and re-ran the identical
   Ollama turn — byte-identical `Invalid port: ':1]'` failure. The bug
   is live in the current release, not a stale-version artifact.
   `REPRO-invalid-url.md` updated to state the two-version scope.
