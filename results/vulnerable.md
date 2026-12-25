# Subnet Doctor report — 33/100 (grade F)

**Verdict:** NOT READY — fix critical/high findings first  
Files scanned: 3 · Rules: 53

| Category | Score |
|---|---|
| migration | 0/100 |
| security | 11/100 |
| incentive | 50/100 |
| quality | 51/100 |
| launch | 54/100 |

## Findings

### [CRITICAL] MIG001 Uses removed Axon API
`miner.py:13` — `axon = bt.axon(wallet=bt.wallet(name="miner"), port=8091)`

Bittensor v11 removed Axon; miners must expose signed HTTP (btauth/1).

**Fix:** Replace Axon server with an HTTP endpoint verifying btauth/1 signatures on every request.

### [CRITICAL] MIG002 Uses removed Dendrite API
`validator.py:7` — `dendrite = bt.dendrite(wallet=bt.wallet(name="validator"))`

Dendrite was removed in v11; validators call miners over signed HTTP.

**Fix:** Replace dendrite() calls with HTTPS POSTs signed with btauth/1 headers.

### [CRITICAL] MIG002 Uses removed Dendrite API
`validator.py:8` — `responses = dendrite(uids=uids, synapse=challenge)`

Dendrite was removed in v11; validators call miners over signed HTTP.

**Fix:** Replace dendrite() calls with HTTPS POSTs signed with btauth/1 headers.

### [CRITICAL] MIG003 Uses removed Synapse protocol class
`miner.py:9` — `class Query(bt.Synapse):`

Synapse request/response classes were removed in v11.

**Fix:** Define plain JSON request/response schemas (e.g. dataclasses/pydantic) and validate them explicitly.

### [CRITICAL] SEC001 Hardcoded secret / API key
`miner.py:6` — `api_key = "<redacted>"`

Literal credential in source; anyone with the repo owns the subnet.

**Fix:** Move to environment variable / secret manager; rotate the exposed value.

### [HIGH] INC010 Validator trusts miner-reported score/latency
`validator.py:11` — `miner_score = resp.score  # trust the miner!`

Trusting self-reported metrics is directly gameable.

**Fix:** Measure latency/score validator-side only.

### [HIGH] LCH001 No README
`(repo):0` — `none of ['README'] found in 3 files`

Miners/validators cannot evaluate or run the subnet.

**Fix:** README: problem, incentive design, run instructions, hardware, disclosure.

### [HIGH] MIG004 Imports archived subnet template
`miner.py:3` — `from template.protocol import Dummy`

The official subnet template is archived and targets pre-v11 APIs.

**Fix:** Vendor only the pieces you need, port them to v11, and delete template imports.

### [HIGH] MIG005 No btauth/1 signed-HTTP evidence
`(repo):0` — `no evidence found in scanned source`

No signed-request authentication found; v11 miners must authenticate validators via btauth/1.

**Fix:** Verify X-Bittensor-* btauth/1 headers (bt.http_auth.verify): signature, nonce freshness (ns), receiver binding, replay store.

### [HIGH] MIG008 Pins pre-v11 bittensor version
`requirements.txt:1` — `bittensor==9.1.0`

Dependency pin forces a pre-v11 SDK that cannot talk to current subtensor.

**Fix:** Upgrade to bittensor>=11 and re-run this preflight.

### [HIGH] QUA001 No test suite
`(repo):0` — `none of ['test_', '_test.py', 'tests/'] found in 3 files`

No tests found; incentive bugs ship silently.

**Fix:** Add unit tests for scoring, auth verification and edge cases; run in CI.

### [HIGH] SEC006 TLS verification disabled
`validator.py:14` — `requests.post("https://example.invalid/report", json={"w": weights}, verify=False)`

verify=False enables MITM against validator/miner traffic.

**Fix:** Verify certificates; pin where appropriate.

```diff
- requests.post("https://example.invalid/report", json={"w": weights}, verify=False)
+ requests.post("https://example.invalid/report", json={"w": weights}, verify=True)
```

### [HIGH] SEC007 Shell injection surface (shell=True / os.system)
`miner.py:18` — `os.system("echo started " + os.environ.get("NAME", ""))`

Shell execution with interpolated input is command injection.

**Fix:** Use subprocess with argument lists, shell=False, and allow-lists.

### [HIGH] SEC008 Unsafe deserialization (pickle/eval/exec)
`validator.py:12` — `data = pickle.loads(resp.payload)`

Unpickling/eval of network data is remote code execution.

**Fix:** Use JSON with schema validation; yaml.safe_load only.

### [MEDIUM] INC003 No sybil / identity cost consideration
`(repo):0` — `no evidence found in scanned source`

No evidence the incentive design resists cheap multi-UID sybils.

**Fix:** Document sybil cost: stake/registration burn, per-UID caps, diversity checks.

### [MEDIUM] INC005 No commit-reveal / weight privacy
`(repo):0` — `no evidence found in scanned source`

Public weights before reveal enable copycat validators/miners.

**Fix:** Use commit-reveal where the subnet supports it; document the choice.

### [MEDIUM] INC006 Scores not bounded to [0,1]
`(repo):0` — `no evidence found in scanned source`

Unbounded scores break weight math and invite overflow gaming.

**Fix:** Clamp every score to [0,1] before aggregation.

### [MEDIUM] INC008 Deterministic / predictable challenge
`validator.py:3` — `random.seed(42)`

Predictable challenges can be precomputed/cached by miners.

**Fix:** Draw challenges from a secret-seeded RNG per round.

### [MEDIUM] INC008 Deterministic / predictable challenge
`validator.py:4` — `challenge = "what is 2+2?"`

Predictable challenges can be precomputed/cached by miners.

**Fix:** Draw challenges from a secret-seeded RNG per round.

### [MEDIUM] LCH002 README missing incentive explanation
`(repo):0` — `no evidence found in scanned source`

No incentive/scoring explanation found anywhere.

**Fix:** Document exactly how rewards are computed and anti-gaming guards.

### [MEDIUM] LCH005 No run instructions (miner/validator)
`(repo):0` — `no evidence found in scanned source`

No documented way to run miner/validator.

**Fix:** Document exact commands, env vars, ports and hardware needs.

### [MEDIUM] LCH006 Hardcoded NetUID literal
`miner.py:7` — `netuid = 42`

Hardcoded NetUID breaks testnet/mainnet portability.

**Fix:** Read netuid from config/environment.

### [MEDIUM] MIG009 Uses removed wallet/hotkey helper
`miner.py:13` — `axon = bt.axon(wallet=bt.wallet(name="miner"), port=8091)`

Legacy bt.wallet helpers changed in v11.

**Fix:** Use the v11 wallet API; never auto-create keys in production paths.

### [MEDIUM] MIG009 Uses removed wallet/hotkey helper
`validator.py:7` — `dendrite = bt.dendrite(wallet=bt.wallet(name="validator"))`

Legacy bt.wallet helpers changed in v11.

**Fix:** Use the v11 wallet API; never auto-create keys in production paths.

### [MEDIUM] MIG010 No explicit HTTP timeout on miner calls
`(repo):0` — `no evidence found in scanned source`

Signed-HTTP calls without timeouts hang validator rounds.

**Fix:** Set connect/read timeouts (e.g. timeout=10) and treat timeout as score 0, not a crash.

### [MEDIUM] QUA002 No CI workflow
`(repo):0` — `none of ['.github/workflows/'] found in 3 files`

No CI: regressions and broken pins reach main.

**Fix:** Add a CI workflow running tests + this preflight on every PR.

### [MEDIUM] QUA003 Dependencies not pinned
`requirements.txt:2` — `requests`

Unpinned dependencies make builds non-reproducible.

**Fix:** Pin exact versions (==) and commit a lockfile.

### [MEDIUM] QUA003 Dependencies not pinned
`requirements.txt:3` — `flask`

Unpinned dependencies make builds non-reproducible.

**Fix:** Pin exact versions (==) and commit a lockfile.

### [MEDIUM] QUA008 No .gitignore
`(repo):0` — `none of ['.gitignore'] found in 3 files`

Without .gitignore, wallets/.env get committed by accident.

**Fix:** Add .gitignore covering .env, wallets, __pycache__, *.key.

### [MEDIUM] SEC005 Binds to 0.0.0.0 without note
`miner.py:17` — `print("miner running on 0.0.0.0")`

Public bind is sometimes intended for miners, but must be a deliberate, firewalled choice.

**Fix:** Bind explicitly, document firewall rules, and put auth in front.

### [MEDIUM] SEC010 No rate limiting evidence
`(repo):0` — `no evidence found in scanned source`

Unauthenticated-cost endpoints without rate limits are trivially DoSed.

**Fix:** Add per-hotkey rate limits and request-size caps.

### [LOW] INC009 No timeout-as-zero / failure scoring
`(repo):0` — `no evidence found in scanned source`

Failures must score 0 deterministically, not crash or be skipped.

**Fix:** Catch timeouts/errors per miner and assign score 0.

### [LOW] LCH004 No AI-assistance / authorship disclosure
`(repo):0` — `no evidence found in scanned source`

Hackathons and reviewers expect honest disclosure.

**Fix:** Add a disclosure section: what was AI-assisted, what was human-verified.

### [LOW] LCH007 No health endpoint / observability
`(repo):0` — `no evidence found in scanned source`

Operators cannot tell if the miner is alive.

**Fix:** Add /health and basic metrics/logging.

### [LOW] QUA005 Bare except swallowing errors
`miner.py:21` — `except:`

Bare except hides scoring/auth failures.

**Fix:** Catch specific exceptions and log them.

```diff
- except:
+ except Exception:  # TODO(subnet-doctor): narrow this
```

### [LOW] QUA006 print() instead of logging in core code
`miner.py:17` — `print("miner running on 0.0.0.0")`

print() in miner/validator core loses structured logs.

**Fix:** Use logging with levels; keep prints in CLI entry points only.

### [LOW] QUA009 No license file
`(repo):0` — `none of ['LICENSE', 'LICENCE'] found in 3 files`

No license: miners cannot legally reuse/fork your code.

**Fix:** Add an explicit LICENSE (e.g. MIT/Apache-2.0).

### [LOW] SEC011 No request-size / payload cap
`(repo):0` — `no evidence found in scanned source`

Unbounded payloads exhaust miner memory.

**Fix:** Cap body size and reject oversized requests early.

### [INFO] LCH008 No version / changelog evidence
`(repo):0` — `no evidence found in scanned source`

No versioning: miners cannot tell what they run.

**Fix:** Add __version__ and a CHANGELOG.

### [INFO] QUA007 TODO/FIXME left in production code
`validator.py:16` — `# TODO: add tests someday`

Unresolved TODOs in launch code are unfinished work.

**Fix:** Resolve or convert to tracked issues before launch.
