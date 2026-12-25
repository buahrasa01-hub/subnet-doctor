# Hardened Subnet (fixture)

Incentive design: rewards follow verified scoring against ground truth;
duplicate answers score 0, weights are clipped and normalized, sybil cost
comes from registration burn plus a minimum stake threshold, and weights
are set with commit-reveal. Emission goes to miners who do real work.

Run the miner: `python miner.py` · Run the validator: `python validator.py`
Set NETUID in the environment after registration on your chosen network.
Health: GET /health · Metrics: GET /metrics

Disclosure: this fixture was AI-assisted and human-reviewed.
CHANGELOG: 1.0.0 initial hardened release.
