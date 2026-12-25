# HackQuest Submission — Bittensor Global Hackathon, Track 2

**Project:** Subnet Doctor — Bittensor v11 Migration & Launch Preflight
**Deadline:** 19 Jan 2027, 23:59 (UTC+8) · **Track 2 prizes:** $1,500 / $1,000 + 5×$100
**Team:** solo · **License:** MIT

## One-liner
A zero-dependency static preflight that scans a subnet repo and scores its v11
migration, security, incentive anti-gaming, quality and launch readiness — with
`file:line` evidence, fix guidance, auto-fix diffs, and JSON/SARIF/Markdown/HTML output.

## Problem
Bittensor 11 removed Axon/Dendrite/Synapse (now `btauth/1` signed HTTP) and the
official subnet template is archived. Subnet teams still ship pre-v11 code,
unauthenticated miner endpoints and gameable incentives, discovering it at
registration or after emissions leak. Existing tools simulate consensus/rewards or
dashboard live subnets; none gates the repo before launch.

## Solution / prototype
- CLI: `python -m subnet_doctor <repo>` — 53 rules, 5 categories, 0–100 scores,
  severity + evidence + fix per finding, `--min-score` CI gate.
- Outputs: terminal, JSON, SARIF 2.1.0 (GitHub Code Scanning), Markdown, HTML report.
- GitHub Action example, standalone web report viewer, logo + screenshot.
- Offline, stdlib-only, never executes scanned code, no wallet/network/keys.

## Measured results
- Legacy-template fixture: **33/100 (F)** — migration 0, security 11, 5 critical findings.
- Hardened v11 fixture: **100/100 (A)** — zero findings.
- **77 unit tests passing** (incl. evidence-redaction, false-positive regressions, and btauth/1 conformance) (`python -m unittest discover -s tests`).
- **btauth/1 conformance**: `--btauth-conformance` verifies the official guide's pinned ed25519 golden signature (payload, SS58, tamper rejection); sr25519 signature step honestly delegated to the SDK.
- Sample reports committed in `results/`.

## Deliverables checklist
- [x] Public repo (this repository)
- [x] Working prototype (CLI + web viewer + fixtures)
- [x] Demo video (`demo.mp4`, captions + narration, 77 tests / 53 rules / conformance)
- [x] Logo PNG 512/1024 + 4 images 1280×720 (`assets/`, generated from real output)
- [x] Benchmark 10 repo publik nyata (`BENCHMARK.md`, audit FP manual 123 kritis)
- [x] Hosting: GitHub Pages report viewer
- [x] Pitch (this file + README positioning/GTM section)

## Honest limits
Static heuristics only: proves presence/absence of patterns and guards, not incentive
soundness or signature correctness; possible false positives/negatives; no live
subtensor/NetUID checks by design. 100/100 = no known preflight blocker, not unexploitable.

## Disclosure
AI-assisted development with human direction, review and verification; all reported
scores/tests reproduced by running the tool. Fixtures are original synthetic code.

## GTM
Free CLI + GitHub Action → CI adoption pre-registration → report badge + paid
deep-audit tier; rule catalogue compounds with each Bittensor breaking change.
