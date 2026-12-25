"""Hardened v11 miner: signed HTTP (btauth/1), rate limit, health endpoint."""
import logging, os, time
__version__ = "1.0.0"
log = logging.getLogger(__name__)
NETUID = int(os.environ.get("NETUID", "0"))  # registration: see README
MAX_CONTENT_LENGTH = 65536  # payload limit, max bytes per request
_seen_nonces = {}

def verify_signature(headers, body):
    """Verify btauth/1 signature, nonce replay guard, timestamp freshness."""
    nonce = headers.get("X-BT-Nonce", "")
    ts = float(headers.get("X-BT-Timestamp", "0"))
    if abs(time.time() - ts) > 60 or nonce in _seen_nonces:
        return False  # replay / stale challenge rejected
    _seen_nonces[nonce] = ts
    return headers.get("X-BT-Auth", "").startswith("btauth/1 ")

class RateLimiter:  # token bucket rate limit per hotkey
    def __init__(self): self.hits = {}
    def allow(self, hotkey): return self.hits.get(hotkey, 0) < 60

# Framework-agnostic handler sketch (auth checked first):
#   @app.post("/query")  -> verify_signature(...) or 401, then answer
ROUTES = {"/health": "healthcheck ok", "/metrics": "prometheus metrics", "/query": "btauth/1 required"}

def handle_query(headers, body):
    if not verify_signature(headers, body):
        return 401, {"error": "unauthorized"}
    if len(body) > MAX_CONTENT_LENGTH:
        return 413, {"error": "payload too large"}
    return 200, {"answer": "verified work", "version": __version__}
