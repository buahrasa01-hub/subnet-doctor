"""Rule catalogue for Subnet Doctor. Zero dependencies, static analysis only."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Rule:
    id: str
    category: str  # migration|security|incentive|quality|launch
    title: str
    severity: str  # critical|high|medium|low|info
    patterns: tuple = ()          # regexes searched per-line
    absent_patterns: tuple = ()   # if NONE found in whole repo -> finding (missing guard)
    absent_files: tuple = ()      # glob-ish substrings; if none exists -> finding
    description: str = ""
    fix: str = ""
    autofix: tuple = ()           # (regex, replacement) safe textual fixes

RULES = [
 # ---- MIGRATION (Bittensor v11) ----
 Rule("MIG001","migration","Uses removed Axon API","critical",(r"\bbt\.[Aa]xon\b",r"\bAxon\s*\(",r"from\s+bittensor.*\baxon\b"),description="Bittensor v11 removed Axon; miners must expose signed HTTP (btauth/1).",fix="Replace Axon server with an HTTP endpoint verifying btauth/1 signatures on every request.",autofix=((r"#\s*TODO.*axon.*","# TODO(subnet-doctor): migrate Axon -> btauth/1 signed HTTP"),)),
 Rule("MIG002","migration","Uses removed Dendrite API","critical",(r"\bbt\.[Dd]endrite\b",r"\bDendrite\s*\(",r"\bdendrite\s*\("),description="Dendrite was removed in v11; validators call miners over signed HTTP.",fix="Replace dendrite() calls with HTTPS POSTs signed with btauth/1 headers."),
 Rule("MIG003","migration","Uses removed Synapse protocol class","critical",(r"\bbt\.Synapse\b",r"class\s+\w+\s*\(\s*(?:bt\.)?Synapse\s*\)",r"from\s+bittensor.*\bSynapse\b"),description="Synapse request/response classes were removed in v11.",fix="Define plain JSON request/response schemas (e.g. dataclasses/pydantic) and validate them explicitly."),
 Rule("MIG004","migration","Imports archived subnet template","high",(r"subnet_template|bittensor-subnet-template|template\.protocol|from\s+template\b"),description="The official subnet template is archived and targets pre-v11 APIs.",fix="Vendor only the pieces you need, port them to v11, and delete template imports."),
 Rule("MIG005","migration","No btauth/1 signed-HTTP evidence","high",(),absent_patterns=(r"btauth/1",r"btauth",r"X-BT-Auth|bt-auth|verify_signature|signed.*header"),description="No signed-request authentication found; v11 miners must authenticate validators via btauth/1.",fix="Verify btauth/1 signature, timestamp freshness and nonce on every miner endpoint."),
 Rule("MIG006","migration","Uses removed bt.logging / bt.config helpers","medium",(r"\bbt\.logging\b",r"\bbt\.config\b",r"bt\.argparse"),description="Several bt.* convenience helpers were removed/renamed across v10->v11.",fix="Use stdlib logging/argparse; pin and test against the v11 SDK surface."),
 Rule("MIG007","migration","Uses legacy metagraph sync pattern","medium",(r"metagraph\.sync\s*\(",r"\.sync\(subtensor"),description="Legacy metagraph.sync usage often breaks on v11 subtensor interfaces.",fix="Fetch metagraph via the v11 subtensor API and cache with an explicit TTL."),
 Rule("MIG008","migration","Pins pre-v11 bittensor version","high",(r"bittensor\s*[<~=!]+\s*([0-9]|10)\.",r"bittensor==[0-9]\."),description="Dependency pin forces a pre-v11 SDK that cannot talk to current subtensor.",fix="Upgrade to bittensor>=11 and re-run this preflight."),
 Rule("MIG009","migration","Uses removed wallet/hotkey helper","medium",(r"bt\.wallet\s*\(",r"create_if_non_existent"),description="Legacy bt.wallet helpers changed in v11.",fix="Use the v11 wallet API; never auto-create keys in production paths."),
 Rule("MIG010","migration","No explicit HTTP timeout on miner calls","medium",(),absent_patterns=(r"timeout\s*=",),description="Signed-HTTP calls without timeouts hang validator rounds.",fix="Set connect/read timeouts (e.g. timeout=10) and treat timeout as score 0, not a crash."),
 # ---- SECURITY ----
 Rule("SEC001","security","Hardcoded secret / API key","critical",(r"(?i)(api[_-]?key|secret|password|token)\s*=\s*['\"][A-Za-z0-9_\-]{12,}['\"]",),description="Literal credential in source; anyone with the repo owns the subnet.",fix="Move to environment variable / secret manager; rotate the exposed value."),
 Rule("SEC002","security","Seed phrase / mnemonic in code or docs","critical",(r"(?i)(mnemonic|seed[_ ]?phrase)\s*[:=]\s*['\"][a-z ]{20,}['\"]",),description="Seed material must never live in a repository.",fix="Remove, rotate the wallet, load keys only from the local wallet store."),
 Rule("SEC003","security","Private key literal","critical",(r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----",r"0x[0-9a-fA-F]{64}\b"),description="Private-key-shaped literal in the repo.",fix="Remove and rotate; reference keys by wallet name only."),
 Rule("SEC004","security","Miner endpoint without authentication","critical",(r"@app\.(?:post|get|route)\b(?![\s\S]{0,200}auth)",),description="HTTP route declared; check it verifies btauth/1 before doing work.",fix="Add btauth/1 verification middleware; reject unsigned/stale requests with 401."),
 Rule("SEC005","security","Binds to 0.0.0.0 without note","medium",(r"0\.0\.0\.0",),description="Public bind is sometimes intended for miners, but must be a deliberate, firewalled choice.",fix="Bind explicitly, document firewall rules, and put auth in front."),
 Rule("SEC006","security","TLS verification disabled","high",(r"verify\s*=\s*False",r"ssl.*CERT_NONE",r"check_hostname\s*=\s*False"),description="verify=False enables MITM against validator/miner traffic.",fix="Verify certificates; pin where appropriate.",autofix=((r"verify\s*=\s*False","verify=True"),)),
 Rule("SEC007","security","Shell injection surface (shell=True / os.system)","high",(r"shell\s*=\s*True",r"os\.system\s*\(",r"subprocess\.\w+\([^)]*\+"),description="Shell execution with interpolated input is command injection.",fix="Use subprocess with argument lists, shell=False, and allow-lists."),
 Rule("SEC008","security","Unsafe deserialization (pickle/eval/exec)","high",(r"\bpickle\.loads?\s*\(",r"\beval\s*\(",r"\bexec\s*\(",r"yaml\.load\s*\((?!.*SafeLoader)"),description="Unpickling/eval of network data is remote code execution.",fix="Use JSON with schema validation; yaml.safe_load only."),
 Rule("SEC009","security","Debug mode / verbose errors in server","medium",(r"debug\s*=\s*True",r"DEBUG\s*=\s*True"),description="Debug servers leak stack traces and enable reloader attacks.",fix="debug=False in production; log errors server-side.",autofix=((r"debug\s*=\s*True","debug=False"),)),
 Rule("SEC010","security","No rate limiting evidence","medium",(),absent_patterns=(r"rate[_ ]?limit|RateLimit|slowapi|token[_ ]?bucket|throttle"),description="Unauthenticated-cost endpoints without rate limits are trivially DoSed.",fix="Add per-hotkey rate limits and request-size caps."),
 Rule("SEC011","security","No request-size / payload cap","low",(),absent_patterns=(r"max_content_length|MAX_CONTENT|content-length|payload.*limit|max.*bytes"),description="Unbounded payloads exhaust miner memory.",fix="Cap body size and reject oversized requests early."),
 Rule("SEC012","security","Wallet path / key file committed","high",(r"hotkey.*\.json|coldkey.*\.json|wallet.*private",),description="References to key files in repo paths risk accidental commit.",fix="Keep wallets outside the repo; add them to .gitignore."),
 # ---- INCENTIVE / ANTI-GAMING ----
 Rule("INC001","incentive","No duplicate-response guard","high",(),absent_patterns=(r"duplicate|dedup|seen[_ ]?(?:hash|response)|response[_ ]?hash"),description="Without dedup, one miner's answer can be copied by many UIDs for free rewards.",fix="Hash normalized responses per round; penalize/zero exact duplicates beyond the first."),
 Rule("INC002","incentive","No replay / nonce guard","high",(),absent_patterns=(r"nonce|replay|timestamp.*fresh|challenge"),description="Signed requests without nonce/timestamp freshness can be replayed.",fix="Require nonce + timestamp window in btauth/1 verification; cache seen nonces."),
 Rule("INC003","incentive","No sybil / identity cost consideration","medium",(),absent_patterns=(r"sybil|stake.*threshold|min[_ ]?stake|registration.*cost|burn"),description="No evidence the incentive design resists cheap multi-UID sybils.",fix="Document sybil cost: stake/registration burn, per-UID caps, diversity checks."),
 Rule("INC004","incentive","No weight clipping / normalization","high",(),absent_patterns=(r"clip|normali[sz]e|softmax|weights\s*/\s*weights\.sum"),description="Unclipped weights let one miner capture the whole emission.",fix="Clip per-UID weight, normalize to sum 1, and cap single-miner share."),
 Rule("INC005","incentive","No commit-reveal / weight privacy","medium",(),absent_patterns=(r"commit[_-]?reveal|commit_weights|reveal"),description="Public weights before reveal enable copycat validators/miners.",fix="Use commit-reveal where the subnet supports it; document the choice."),
 Rule("INC006","incentive","Scores not bounded to [0,1]","medium",(),absent_patterns=(r"max\(0.*min\(1|clip\(.*0.*1|clamp"),description="Unbounded scores break weight math and invite overflow gaming.",fix="Clamp every score to [0,1] before aggregation."),
 Rule("INC007","incentive","No ground-truth / verification of miner work","high",(),absent_patterns=(r"ground[_ ]?truth|verify|expected|assert.*score|check_answer"),description="Rewarding unverified self-reported work is free money for liars.",fix="Verify miner output against ground truth or a reproducible check before scoring."),
 Rule("INC008","incentive","Deterministic / predictable challenge","medium",(r"random\.seed\(\s*42\s*\)",r"challenge\s*=\s*['\"]"),description="Predictable challenges can be precomputed/cached by miners.",fix="Draw challenges from a secret-seeded RNG per round."),
 Rule("INC009","incentive","No timeout-as-zero / failure scoring","low",(),absent_patterns=(r"except.*timeout|Timeout|score\s*=\s*0"),description="Failures must score 0 deterministically, not crash or be skipped.",fix="Catch timeouts/errors per miner and assign score 0."),
 Rule("INC010","incentive","Validator trusts miner-reported score/latency","high",(r"response\.(?:score|reward|latency)|miner[_ ]?score\s*=\s*resp"),description="Trusting self-reported metrics is directly gameable.",fix="Measure latency/score validator-side only."),
 # ---- QUALITY ----
 Rule("QUA001","quality","No test suite","high",(),absent_files=("test_","_test.py","tests/"),description="No tests found; incentive bugs ship silently.",fix="Add unit tests for scoring, auth verification and edge cases; run in CI."),
 Rule("QUA002","quality","No CI workflow","medium",(),absent_files=(".github/workflows/",),description="No CI: regressions and broken pins reach main.",fix="Add a CI workflow running tests + this preflight on every PR."),
 Rule("QUA003","quality","Dependencies not pinned","medium",(r"^(?:bittensor|torch|requests|fastapi|flask)\s*$",),description="Unpinned dependencies make builds non-reproducible.",fix="Pin exact versions (==) and commit a lockfile."),
 Rule("QUA004","quality","No requirements / pyproject","medium",(),absent_files=("requirements","pyproject.toml","setup.py","Pipfile"),description="No dependency manifest found.",fix="Add requirements.txt or pyproject.toml with pinned versions."),
 Rule("QUA005","quality","Bare except swallowing errors","low",(r"except\s*:\s*$",r"except Exception:\s*pass"),description="Bare except hides scoring/auth failures.",fix="Catch specific exceptions and log them.",autofix=((r"except\s*:\s*$","except Exception:  # TODO(subnet-doctor): narrow this"),)),
 Rule("QUA006","quality","print() instead of logging in core code","low",(r"^\s*print\s*\(",),description="print() in miner/validator core loses structured logs.",fix="Use logging with levels; keep prints in CLI entry points only."),
 Rule("QUA007","quality","TODO/FIXME left in production code","info",(r"\b(?:TODO|FIXME|XXX)\b",),description="Unresolved TODOs in launch code are unfinished work.",fix="Resolve or convert to tracked issues before launch."),
 Rule("QUA008","quality","No .gitignore","medium",(),absent_files=(".gitignore",),description="Without .gitignore, wallets/.env get committed by accident.",fix="Add .gitignore covering .env, wallets, __pycache__, *.key."),
 Rule("QUA009","quality","No license file","low",(),absent_files=("LICENSE","LICENCE"),description="No license: miners cannot legally reuse/fork your code.",fix="Add an explicit LICENSE (e.g. MIT/Apache-2.0)."),
 Rule("QUA010","quality","Very large single file (>800 lines)","low",(),description="Oversized modules hide incentive logic from reviewers.",fix="Split scoring/auth/transport into reviewable modules."),
 # ---- LAUNCH READINESS ----
 Rule("LCH001","launch","No README","high",(),absent_files=("README",),description="Miners/validators cannot evaluate or run the subnet.",fix="README: problem, incentive design, run instructions, hardware, disclosure."),
 Rule("LCH002","launch","README missing incentive explanation","medium",(),absent_patterns=(r"incentive|reward|emission|scoring"),description="No incentive/scoring explanation found anywhere.",fix="Document exactly how rewards are computed and anti-gaming guards."),
 Rule("LCH003","launch","No NetUID / registration readiness","medium",(),absent_patterns=(r"netuid|NETUID|register|registration"),description="No NetUID/registration handling: launch-day surprise.",fix="Parameterize netuid via config/env; document registration cost & steps."),
 Rule("LCH004","launch","No AI-assistance / authorship disclosure","low",(),absent_patterns=(r"AI-assisted|AI assisted|disclosure|generated with"),description="Hackathons and reviewers expect honest disclosure.",fix="Add a disclosure section: what was AI-assisted, what was human-verified."),
 Rule("LCH005","launch","No run instructions (miner/validator)","medium",(),absent_patterns=(r"python.*(?:miner|validator)|run.*miner|start.*validator"),description="No documented way to run miner/validator.",fix="Document exact commands, env vars, ports and hardware needs."),
 Rule("LCH006","launch","Hardcoded NetUID literal","medium",(r"netuid\s*=\s*\d+",),description="Hardcoded NetUID breaks testnet/mainnet portability.",fix="Read netuid from config/environment."),
 Rule("LCH007","launch","No health endpoint / observability","low",(),absent_patterns=(r"/health|healthcheck|metrics|prometheus"),description="Operators cannot tell if the miner is alive.",fix="Add /health and basic metrics/logging."),
 Rule("LCH008","launch","No version / changelog evidence","info",(),absent_patterns=(r"__version__|CHANGELOG|version\s*=\s*['\"]\d"),description="No versioning: miners cannot tell what they run.",fix="Add __version__ and a CHANGELOG."),
]
SEVERITY_WEIGHT={"critical":25,"high":15,"medium":8,"low":3,"info":1}
CATEGORIES=["migration","security","incentive","quality","launch"]
