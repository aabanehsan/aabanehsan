# Portfolio pipeline

Year plan: Nov 24 2026 to Nov 24 2027. Target about 80 public repos, roughly 70% cyber and 30% software engineering, anchored by 5 flagships. Updated at the start and end of every run.

## Flagships

| # | Repo | Milestone now | Next milestone | Last touched | Status |
|---|---|---|---|---|---|
| 1 | promptprobe | v0.5 feature-complete (plugins, generators, multi-turn strategies, RAG suite, tool results on openai/ollama/anthropic/gemini); v0.6 nearly done: `promptprobe history` and `promptprobe serve` (local read-only dashboard) shipped | v0.5/v0.6 release tag, then publish the Action to the Marketplace, then v0.7: MCP target (offer a server's real tools in a run); `promptprobe mcp-scan` static metadata scanner shipped 2026-12-26; static HTML export of the compare view (`diff -f html`, dashboard download) shipped 2026-12-31; v0.8 left: docs site, demo GIF, Marketplace publish | 2026-12-31 | in progress |
| 2 | redvblue-lab | v0.2 feature-complete; v0.3 emulator shipped (`rvb emulate`: read-only, ATT&CK-tagged HTTP GET, flag capture, TCP banner and single SSH login steps, private-address-only, linux-basic playbook with tests and CI) | v0.2 and v0.3 release tags (needs Aaban to confirm CI is green), then v0.4 Elastic telemetry (log detector `rvb detect` and the Elastic compose overlay `make telemetry-up` shipped; next: run the stack end to end, `rvb detect --elastic` and continuous `--watch` shipped 2026-12-30; then v0.5 scoreboard) | 2026-12-30 | in progress |
| 3 | iam-pathfinder | not started | v0.1 policy parser and permission graph | - | waiting for repo |
| 4 | detectlab | not started | v0.1 Sigma-style rule engine over JSON logs | - | waiting for repo |
| 5 | breachlaw-atlas | not started | v0.1 dataset schema and first 10 states, sourced | - | waiting for repo |

Core repos: grc-mapper (empty, needs first commit), security-notes- (empty), recruitly (v1.0 shipped, maintenance only). cyber-law-notes has its own monthly task.

## Monthly small projects

| Month | Repo | Category | Description | Status |
|---|---|---|---|---|
| 2026-12 | jwt-inspector | cyber | Decode JWTs and flag weak algorithms, missing claims and risky settings | waiting for repo |
| 2026-12 | header-audit | cyber | Audit CORS, CSP and other security headers from a URL or saved response | waiting for repo |
| 2026-12 | dockerfile-lint | cyber | Dockerfile security linter (root user, latest tags, secrets in layers) | waiting for repo |
| 2026-12 | tf-aws-lint | cyber | Terraform misconfiguration linter for common AWS resources | waiting for repo |
| 2026-12 | linkloop | swe | URL shortener in Go with click analytics, rate limiting and safe redirects | waiting for repo |
| 2026-12 | study-planner | swe | Next.js study planner with auth and per-user data | waiting for repo |

## Counts toward 80

| | Cyber | SWE | Total |
|---|---|---|---|
| Shipped new small repos | 0 | 0 | 0 |
| Flagships with content (promptprobe, redvblue-lab) | 2 | 0 | 2 |
| Existing before the plan (recruitly) | 0 | 1 | 1 |

Running total: 3 of 80. Target split 70/30.

## Profile README

- 2026-12-19: daily heatmap generator and workflow added (`scripts/gen_heatmap.py`, `update-profile-art.yml`); project table refreshed to match promptprobe v0.5+ and redvblue-lab. Still to do: `ls ~/projects --all` collapsible list grouped by category once more repos exist.
