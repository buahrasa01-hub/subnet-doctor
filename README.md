# 🩺 Subnet Doctor — Bittensor v11 Migration & Launch Preflight

![Subnet Doctor](assets/screenshot.svg)

**Bittensor 11 removed Axon, Dendrite and Synapse** (replaced by `btauth/1` signed HTTP),
and the official subnet template is archived. Yet subnet repos still ship pre-v11 code,
unauthenticated miner endpoints, hardcoded secrets, and incentive designs that a copycat
miner can farm for free. Teams usually discover this at registration time — or after
emissions leak.

**Subnet Doctor is a zero-dependency, offline, static preflight** that scans a subnet
repository in seconds (0.2–30s measured on 10 public subnet repos, see BENCHMARK.md) and tells you, with `file:line` evidence, exactly what will
break, what is gameable, and what to fix before you launch.

```bash
python -m subnet_doctor path/to/your-subnet            # terminal report
python -m subnet_doctor . --format html --out report.html
python -m subnet_doctor . --format sarif --out report.sarif   # GitHub Code Scanning
python -m subnet_doctor . --min-score 80               # CI gate (exit 1 below 80)
python -m subnet_doctor --list-rules                   # all 53 rules
python -m subnet_doctor --btauth-conformance           # official golden vector
```

No installs, no network, no wallet, no keys. Scanned code is **read as text, never executed**.

## What it checks — 53 rules, 5 categories, scored 0–100 each

| Category | Examples |
|---|---|
| **Migration** (v11) | Removed `bt.axon` / `bt.dendrite` / `bt.Synapse`, archived-template imports, missing `btauth/1` signed-HTTP evidence, pre-v11 dependency pins, no HTTP timeouts |
| **Security** | Hardcoded secrets, seed phrases, private-key literals, unauthenticated miner routes, `verify=False`, `shell=True`, pickle/eval, debug mode, no rate limiting, no payload cap |
| **Incentive anti-gaming** | No duplicate-response guard, no replay/nonce guard, no sybil-cost evidence, no weight clipping/normalization, no commit-reveal, unbounded scores, no ground-truth verification, predictable challenges, trusting miner-reported scores |
| **Quality** | No tests, no CI, unpinned dependencies, no manifest, bare `except:`, no `.gitignore`, no license |
| **Launch readiness** | No README, no incentive explanation, no NetUID/registration handling, hardcoded NetUID, no run instructions, no health endpoint, no disclosure, no versioning |

Every finding carries severity (critical/high/medium/low/info), `file:line` evidence,
why it matters, and concrete fix guidance. Safe mechanical fixes (e.g. `verify=False → True`,
`debug=True → False`) include an auto-fix diff. Outputs: **terminal, JSON, SARIF 2.1.0,
Markdown, and a self-contained HTML report** with live filtering. A ready-made
[GitHub Action](examples/github-action.yml) runs the preflight on every PR and uploads
SARIF to Code Scanning. `web/index.html` is a standalone viewer for JSON reports.

## Measured results (bundled fixtures, reproducible)

| Fixture | Overall | Migration | Security | Incentive | Quality | Launch |
|---|---|---|---|---|---|---|
| `fixtures/vulnerable_subnet` (legacy template style) | **33/100 (F)** | 0 | 11 | 50 | 51 | 54 |
| `fixtures/hardened_subnet` (v11 signed HTTP + anti-gaming) | **100/100 (A)** | 100 | 100 | 100 | 100 | 100 |

```bash
python -m subnet_doctor fixtures/vulnerable_subnet   # 33/100, 5 critical, 9 high
python -m subnet_doctor fixtures/hardened_subnet     # 100/100, no findings
python -m unittest discover -s tests                 # 77 tests, all passing
```

Reports from these runs are committed under [`results/`](results/) (JSON/SARIF/Markdown/HTML).

## btauth/1 conformance (not just pattern-matching)

`subnet_doctor/btauth.py` implements the normative wire format from the
official signed-requests guide, stdlib-only: exact 8-line payload, SS58
encode/decode with checksum, header shape → receiver → freshness →
signature → replay verification in the specified order, and pure-Python
ed25519 (RFC 8032). `--btauth-conformance` verifies the guide's pinned
ed25519 golden signature and rejects a tampered body. Three rules target
the failure modes judges actually see in the wild: fake `X-BT-*` headers
(MIG011), trusting the attacker-controlled `X-Bittensor-Crypto` header
(MIG012), and hashing re-serialized JSON instead of raw bytes (MIG013).
Honest limit: sr25519 signature verification needs the SDK
(`bt.http_auth.verify`) — the conformance module verifies everything up
to that step and raises `UnsupportedScheme` rather than faking a pass.

## Why this, why now (positioning)

Dashboards, consensus simulators and reward-function sandboxes for Bittensor already
exist and are strong. The unserved moment is **before launch**: a subnet team porting
from the archived template to v11 has no checklist tool that catches removed APIs,
missing `btauth/1` auth, and gameable incentives in one pass, in CI, with evidence.
Subnet Doctor is that gate — think "`terraform plan` / `hadolint` for subnets".

**Go-to-market:** free CLI + GitHub Action → subnet teams adopt it in CI before
registration → hosted report/badge ("Subnet Doctor: A") and a paid deep-audit tier
(dynamic incentive simulation, adversarial review) for teams approaching mainnet.
Every new Bittensor breaking change becomes new rules, which is the moat: the rule
catalogue compounds.

## Honest limits

- **Static analysis only.** It proves presence/absence of patterns and guards; it cannot
  prove your incentive math is sound, your signature verification is correct, or your
  subnet resists a determined adversary. A 100/100 means "no known preflight blocker",
  not "unexploitable".
- Heuristics can false-positive (e.g. a route whose auth lives in middleware) and
  false-negative (obfuscated or dynamically-built code). Findings are evidence to
  review, not verdicts.
- It does not connect to subtensor, check live NetUID/registration state, or touch
  wallets/keys — by design.
- Rule severities/weights are opinionated defaults; `--min-score` lets teams set their bar.
- **Python-first coverage.** Non-Python subnets (Rust/Go) are only partially scanned;
  a high score there means "few Python findings", not readiness. See BENCHMARK.md
  for a 10-repo public benchmark with a manual false-positive audit (migration rules
  89% real-pattern; security heuristics noisier — evidence is always redacted).

## Disclosure

Built solo for the Bittensor Global Hackathon (Track 2). Development was **AI-assisted**
(code generation and drafting) with human direction, review, and verification: every
score and test result in this README was produced by running the tool in this repo.
No third-party code was executed; fixtures are original, synthetic examples.

## Layout

```
subnet_doctor/   scanner.py · rules.py (53 rules) · btauth.py · report.py · cli.py
fixtures/        vulnerable_subnet/ (33/100) · hardened_subnet/ (100/100)
tests/           77 unit tests (unittest, zero dependencies)
examples/        github-action.yml
web/             standalone JSON report viewer
results/         committed sample reports
assets/          logo.svg/png · images/ (4 HackQuest images, tools/make_assets.py)
```

MIT licensed. Python 3.9+, standard library only.
