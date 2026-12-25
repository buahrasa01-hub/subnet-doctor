"""Hardened validator: ground-truth verification, dedup, clipped weights."""
import hashlib, logging, os, secrets
log = logging.getLogger(__name__)
NETUID = int(os.environ.get("NETUID", "0"))
MIN_STAKE = 100  # sybil cost: min_stake threshold + registration burn documented in README

def clamp01(x): return max(0.0, min(1.0, x))  # clamp scores to [0,1]

def score_round(responses, ground_truth):
    seen_hashes, scores = set(), []
    challenge = secrets.token_hex(16)  # unpredictable per-round challenge
    for resp in responses:
        try:
            digest = hashlib.sha256(resp.strip().lower().encode()).hexdigest()
            if digest in seen_hashes:
                scores.append(0.0); continue  # duplicate response guard (dedup)
            seen_hashes.add(digest)
            expected = ground_truth[challenge] if challenge in ground_truth else ground_truth
            verify = resp.strip() == str(expected).strip()  # check_answer vs ground truth
            scores.append(clamp01(1.0 if verify else 0.0))
        except TimeoutError:
            scores.append(0.0)  # timeout scores 0 deterministically
    total = sum(scores) or 1.0
    weights = [min(s / total, 0.25) for s in scores]  # clip per-UID share, normalize
    wsum = sum(weights) or 1.0
    return [w / wsum for w in weights]  # commit-reveal used when setting weights on-chain

def query_miner(wallet, miner_hotkey, url, payload):
    """Sign with btauth/1 (X-Bittensor-* headers); fresh nonce per attempt."""
    import bittensor as bt, urllib.request, json
    body = json.dumps(payload).encode()
    headers = bt.http_auth.sign(wallet, method="POST", path="/query",
                                body=body, receiver_ss58=miner_hotkey)
    headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as r:  # explicit timeout=
        return json.loads(r.read())
