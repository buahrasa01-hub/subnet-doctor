# Subnet Doctor — Benchmark on Real Public Subnet Repositories

Date: **25 December 2026** (Asia/Jakarta). Tool version: subnet-doctor 1.0.0 (50 rules).
Status: internal benchmark, not published; no repository below was contacted and no
finding was submitted anywhere.

## Methodology (read-only, reproducible)

1. Ten public Bittensor subnet repositories (plus the archived official template) were
   shallow-cloned with `git clone --depth 1` into a scratch directory. HEAD commit and
   date are recorded per repo below, so the run can be repeated at the same revisions.
2. **No third-party code was executed and no dependencies were installed.** Each clone
   was only read as text by our own scanner:
   `python -m subnet_doctor <clone> --format json`.
3. The scanner reads text files (`.py/.md/.txt/.toml/.yml/.yaml/.json/.cfg/.ini/.sh/.js/.ts`
   and extensionless files, ≤512 KB each, skipping `.git`/vendored dirs), applies 50
   rules, caps evidence at **5 rows per rule per repo**, and deducts each triggered rule
   once per category. Scores are therefore "which rule classes fired", not a count of
   occurrences.
4. **Every critical finding (123 capped rows) was then checked manually** by reading the
   cited `file:line` plus surrounding context (auth dependencies, bind host, compose
   port publishing, test/local-dev intent). Each was classified as:
   - **A — true positive in production code** (would break on v11, or a real
     unauthenticated endpoint in shipped code),
   - **B — real pattern, overstated severity** (tests, mocks, docs examples, committed
     throwaway local-dev wallets, localhost/internal services),
   - **C — false positive** (comment/docstring mention, placeholder secret, hash or
     public key mistaken for a private key, auth present next to the route).
   Secret values are never reproduced in this document; locations only.

## Results

| Repo (subnet) | HEAD | Files scanned | Overall | Mig | Sec | Inc | Qual | Launch | Crit/High |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| opentensor/bittensor-subnet-template (archived template) | `539b77c` 2026-07-10 | 53 | **68 C** | 0 | 92 | 69 | 88 | 89 | 15 / 7 |
| macrocosm-os/data-universe (SN13) | `45adf5a` 2026-12-07 | 170 | **55 D** | 0 | 4 | 100 | 82 | 89 | 21 / 6 |
| taoshidev/proprietary-trading-network (SN8) | `afe9855` 2026-12-23 | 494 | **54 D** | 0 | 0 | 92 | 90 | 89 | 19 / 16 |
| manifold-inc/targon (SN4, mostly Go) | `ea2ec08` 2026-12-05 | 15 | **61 C** | 37 | 41 | 54 | 77 | 97 | 2 / 6 |
| inference-labs-inc/omron-subnet (SN2, Rust) | `5019f7b` 2026-10-20 | 51 | **88 B** | 100 | 84 | 69 | 89 | 97 | 0 / 1 |
| backend-developers-ltd/ComputeHorde (SN12) | `ac3d7ae` 2026-12-19 | 949 | **72 C** | 77 | 0 | 100 | 93 | 92 | 18 / 7 |
| natixnetwork/streetvision-subnet (SN72) | `5d0756b` 2026-05-07 | 120 | **70 C** | 0 | 77 | 84 | 93 | 97 | 15 / 6 |
| 404-Repo/three-gen-subnet (SN17) | `5e9dbf5` 2025-11-17 | 226 | **64 C** | 0 | 52 | 85 | 85 | 97 | 18 / 9 |
| macrocosm-os/pretraining (SN9) | `2def63f` 2025-05-28 | 49 | **61 C** | 4 | 60 | 69 | 74 | 97 | 3 / 7 |
| masa-finance/masa-bittensor (SN42) | `e9b6968` 2025-02-27 | 76 | **66 C** | 0 | 69 | 77 | 96 | 89 | 12 / 6 |

Scan wall-time: 0.2–1.8 s for small repos, 2.4–5.2 s mid-size, 11.0 s (ComputeHorde,
949 files) and 29.6 s (Taoshi PTN, 494 files). "Scans in milliseconds" is only true
for small repos — the README claim needs softening.

### Headline observations

- **Pre-v11 networking is still everywhere in Python subnet code.** 8 of 10 repos score
  Migration 0–4. Even actively developed repos (data-universe HEAD 2026-12-07, Taoshi
  PTN HEAD 2026-12-23, streetvision 2026-05-07) still construct `bt.Axon`/`bt.Dendrite`
  and subclass `bt.Synapse` in production paths, and pin `bittensor` 9.x–10.5
  (e.g. data-universe `bittensor==10.3.0`, taoshi `bittensor == 10.3.0`,
  targon `bittensor==10.5.0`, streetvision `>=9.9.0,<10.0.0`). No repo contained any
  `btauth` string at all (grep over `*.py`: 0 hits in all 10). This is the core
  migration-preflight value proposition, and it is real.
- **ComputeHorde is the migration outlier** (77): no `bt.Axon/Dendrite/Synapse` in
  Python at all — it already runs its own HTTP facilitator architecture. Its Security 0
  is, however, mostly a scanner artifact (see FP audit).
- **Omron's 88/B and Migration 100 must not be read as "v11-ready".** The repo is Rust
  (68 `.rs` files, 2 `.py`); `.rs` is not a scanned extension, so the score mostly
  reflects docs/config. Same caveat, smaller, for Targon (35 `.go` files, 1 `.py`;
  only `weights-api/` was really scanned). Non-Python subnets are under-scanned by
  design today.
- Incentive scores of 85–100 on large repos mean "anti-gaming keywords/guards exist
  somewhere in the corpus", not that the incentive math is sound. Absence-rules are
  satisfied by a single keyword hit anywhere, including docs.

## Manual false-positive audit of all 123 critical findings

| Rule | Rows | A: prod TP | B: real, overstated | C: false positive |
|---|---:|---:|---:|---:|
| MIG001 Axon | 24 | 19 | 3 | 2 |
| MIG002 Dendrite | 30 | 19 | 7 | 4 |
| MIG003 Synapse | 27 | 18 | 6 | 3 |
| SEC001 hardcoded secret | 14 | 0 | 5 | 9 |
| SEC002 seed/mnemonic | 5 | 0 | 5 | 0 |
| SEC003 private-key literal | 7 | 0 | 3 | 4 |
| SEC004 unauthenticated endpoint | 16 | 2 | 9 | 5 |
| **Total** | **123** | **58 (47%)** | **38 (31%)** | **27 (22%)** |

Reading: **migration findings are trustworthy** (56/81 production TPs, 72/81 = 89%
real patterns; the rest are tests/mocks/comments). **Security criticals are not yet
trustworthy as "critical"**: only 2/42 are production true positives; the rest are
placeholders, test fixtures, throwaway local-dev material, or auth the heuristic
couldn't see. Category scores that hit Security 0 (ComputeHorde, Taoshi) are driven
largely by B/C rows and overstate the risk.

### Concrete examples (file:line, verified by reading context)

True positives worth a subnet team's attention:

- `targon/weights-api/main.py:4` imports `traceback, uvicorn` from
  `bittensor.core.axon` — a v11-breaking import in shipped code; and
  `weights-api/main.py:54` `POST /api/v1/set-weights` has **no authentication at all**
  while holding a hotkey from env and binding `0.0.0.0:80` (line 84). Mitigating
  context the scanner cannot see: the provided
  `deploy/docker-compose-validator.yml` does not publish the weights-api port, so it is
  only reachable inside the compose network unless an operator exposes it.
- `404gen/generation/serve.py:44` `POST /generate/` (GPU work) with
  `uvicorn.run(..., host="0.0.0.0")` at line 99 and no auth — a real unauthenticated
  compute endpoint if run as-is. Its sibling `validation/server/app.py` routes are
  also unauthenticated but default to `127.0.0.1`, so those 4 rows are B, not A.
- Production legacy networking, e.g. `data-universe/neurons/miner.py:119`
  `bt.Axon(...)`, `masa/masa/base/miner.py:76`, `streetvision/natix/base/validator.py:104`,
  `404gen/neurons/common/protocol.py:71` `class PullTask(bt.Synapse)`.

False positives / overstated, by cause:

- **Auth in the handler signature, not the decorator** — all 4 data-universe SEC004
  rows (`vali_utils/api/server.py:97,114,121,128`) are protected by
  `Depends(self.require_metrics_api_key)` / `Depends(self.require_master_key)` on the
  next line; the heuristic only looks for the substring "auth" in the following lines.
  Same for `taoshi mining/run_receive_signals_server.py:162`, which checks the API key
  inside the handler.
- **Placeholder secrets** — 9 of 14 SEC001 rows are docs placeholders
  (`docs/apify.md:13`, `docs/validator.md:90`, `pretraining/docs/miner.md:70`, …) and
  the other 5 are test fixtures. **Zero** production hardcoded secrets were found.
- **Hashes/public keys ≠ private keys** — SEC003 fired on genesis hashes
  (`taoshi vali_objects/contract/validator_contract_manager.py:571-572`), a block hash
  in test helpers, and a `coldkeypub.txt` public-key file.
- **Intentional throwaway dev material** — ComputeHorde's SEC002/SEC003 rows are test
  mnemonics (`compute_horde/test_wallet.py`) and committed `local_stack/wallets/`
  dev wallets for its self-contained local stack (README: "does not require a
  subtensor"). Real key material in a repo is still worth flagging, but as a
  "never reuse on mainnet" warning, not a critical breach.
- **Comments/docstrings/docs** — e.g. `pretraining/neurons/validator.py:146` is a
  commented-out dendrite line; template README examples and protocol docstrings
  account for most template C rows. The archived template scoring 68/C overall also
  shows the score is too forgiving for a repo whose entire purpose is legacy code
  (Migration 0 is right; Quality/Launch points dilute it).

### False negatives spotted while auditing

- `taoshi neurons/validator_base.py:20` `class HotkeyBoundAxon(bt.Axon)` and
  `:297` `bt.Axon.add_args(parser)` were **missed**: MIG001 matches `bt.axon` or
  `Axon(`, not `bt.Axon` subclassing/`add_args`. Capitalised-API subclass and
  attribute uses need patterns.
- The 5-row cap hides scale: uncapped `*.py` grep counts include data-universe
  Synapse 12 lines, taoshi Synapse 17, template Axon 9. Fine for a report, but the
  report should say "≥5" / show the uncapped count.
- Rust/Go subnet code (omron, targon) is effectively unscanned.

### Tool bug found by this benchmark (fix before publishing any report)

**Evidence lines are not redacted.** SEC001/SEC002/SEC003 findings embed the matched
source line verbatim in JSON/SARIF/Markdown/HTML output — i.e. a report about a leaked
seed phrase would itself contain the seed phrase. Evidence for secret-class rules must
be masked before any benchmark table or sample report is shared publicly.

## Honest limitations of this benchmark

- One shallow snapshot per repo (HEAD dates span 2025-02 to 2026-12); older repos
  (masa, pretraining) naturally look more legacy. No repo was run, so "would break on
  v11" is inferred from removed-API references, not from executing against SDK v11.
- Manual A/B/C classification is one reviewer's judgment from context; B vs C for
  test/dev material is a severity opinion, not a fact. Only criticals were audited;
  high/medium rows (e.g. SEC008 pickle/eval ×17, SEC007 shell ×12) were not
  individually verified.
- Scores are not comparable across languages (Python vs Rust/Go) or repo shapes
  (template vs production subnet vs monorepo with local-dev stacks).
- Absence-rules (incentive/launch) reward keyword presence; a high score is weak
  evidence. Presence-rules (migration) are the strong evidence in this benchmark.

## What this proves, and what it does not

Proves: the problem is real and current — actively maintained Python subnet repos in
December 2026 still ship removed v10 networking APIs, pre-v11 pins, and zero `btauth`
evidence, and a zero-dependency static scan finds the exact `file:line` locations in
seconds with ~89% pattern precision on migration rules. That is a credible, demonstrable
preflight niche.

Does not prove: superiority over assay/YumaLab/tensortape as products. Those tools
simulate incentive mechanisms, Yuma consensus, and validator↔miner traffic replay —
different jobs. This benchmark strengthens the *differentiation* claim ("the
before-you-launch migration/security gate they don't provide") and gives judge-checkable
evidence on real repos, which is exactly the checklist item the competitor evaluation
asked for. But the security category, evidence redaction, capitalised-API false
negatives, and non-Python coverage must be fixed before claiming the tool is
"maximally" better; today a judge running it on ComputeHorde would see Security 0 for
mostly test fixtures and could discount the whole report.
