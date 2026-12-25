# Demo video script (rendered demo.mp4, 1:29, flite narration + burned captions, tools/make_video.py)

**0:00 Hook** — "Bittensor 11 deleted Axon, Dendrite and Synapse, and archived the
subnet template. If your subnet still looks like this…" *(show vulnerable fixture code)*

**0:20 Problem** — "…you find out at registration, or after copycat miners farm your
emissions. Dashboards and simulators exist. Nothing gates your repo before launch."

**0:40 Run it** — `python -m subnet_doctor fixtures/vulnerable_subnet`
→ "33 out of 100. Migration zero: removed Axon/Dendrite/Synapse, archived template,
pre-v11 pin. Security 11: hardcoded API key, pickle, verify=False. Incentive:
no dedup, no replay guard, trusts miner-reported scores. Every finding has
file-and-line evidence and a concrete fix — some with an auto-fix diff."

**1:20 The fix** — `python -m subnet_doctor fixtures/hardened_subnet`
→ "Same subnet, ported to btauth/1 signed HTTP with nonce replay guards, ground-truth
scoring, duplicate detection, clipped weights: 100 out of 100."

**0:57 Conformance** — `--btauth-conformance` → 7/7 PASS vs official golden vector.

**1:18 CI + reports** — show `--format html` report (filter "critical"), SARIF in
GitHub Code Scanning, `--min-score 80` failing a PR. "Zero dependencies, offline,
never executes your code, no wallet, no keys."

**2:10 Proof + limits** — `python -m unittest discover -s tests` → 77 passing.
"Honest limit: static analysis proves guards exist, not that your math is sound.
100 means no known preflight blocker."

**2:25 Close** — "Subnet Doctor: the preflight gate every subnet runs before
registration. Free CLI and GitHub Action today; badge and deep-audit tier next."
*(logo + repo URL on screen)*
