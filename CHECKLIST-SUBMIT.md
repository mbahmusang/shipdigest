# Submission checklist — Cortensor Hackathon #5 (self-audit, 2026-12-04)

Criteria from the official DoraHacks page + official docs
(docs-v2.cortensor.network/ecosystem/hackathon-5/). Status per item:
READY = evidence in this repo · PENDING = outside this repo / blocked.

## Submission package (goes into the PR)
- [x] Public source repository — READY: https://github.com/mbahmusang/shipdigest
      (published 2026-12-05, MIT, full history).
- [x] README with setup and run instructions — READY (`README.md`).
- [x] Short explanation of the OpenMinion SDK workflow — READY
      (`README.md` § "How the SDK workflow runs here").
- [x] One working example — READY (`agent.py` + `sample_CHANGELOG.md`;
      echo-provider run completes end-to-end, session + memory persisted).
- [x] Demo video, 1–5 minutes — READY (`media/demo.mp4`, 82 s; shows the
      echo run and the real-provider failure honestly). The file ships in the repo;
      if the PR form needs a hosted link, upload is a 2-minute owner step.
- [x] "Building Blocks Tested" note — READY (`FINDINGS.md`, 9 findings).
- [x] "What We Learned" note — READY (`FINDINGS.md`).
- [ ] PR to the dedicated Hackathon #5 submission repository —
      **BLOCKED**: the repository URL has never been published (docs
      still say "will be added before kickoff", checked 2026-12-04;
      neither GitHub org has such a repo). Announced channel: Discord
      (needs the owner's account).

## Judging criteria (official weights) — where our evidence sits
- Working functionality (25%) — agent completes its workflow on the
  echo path; real-model path blocked by an SDK bug, documented with a
  standalone repro (`REPRO-invalid-url.md`, confirmed on 0.1.24 + 0.1.25).
- Meaningful SDK usage (20%) — `openminion.api.Agent`, sessions, memory
  capture, provider system, CLI surfaces, all exercised and measured.
- Reproducibility & demo (20%) — pinned version, clean-venv steps in
  README + REPRO; demo video shows real outputs only.
- Findings & feedback (25%) — 9 findings incl. one total-severity,
  cross-version bug with ruled-out causes and a negative-result
  follow-up experiment.
- Relevance to builder workflows (10%) — the bug and the doc gaps hit
  every new builder's first hour; the repro is written for maintainers.

## Other official steps
- [ ] Follow OpenMinion + Cortensor on GitHub — PENDING (owner account,
      same session as publishing).
- [ ] Follow on X — BLOCKED by owner's standing instruction (X account
      must not be touched until the owner says so).
- [ ] Bug-fix PR bonus — the InvalidURL issue body is ready
      (`REPRO-invalid-url.md`); filing needs the owner's GitHub account.
      (Report-first etiquette observed in this ecosystem: file the
      issue, wait for acknowledgement, then offer a fix PR.)
