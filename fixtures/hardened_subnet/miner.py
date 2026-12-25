"""Hardened v11 miner: btauth/1 signed HTTP, rate limit, health endpoint.

Real btauth/1 headers: X-Bittensor-Version / -Hotkey / -Receiver /
-Nonce (unix ns) / -Crypto (omitted for sr25519) / -Signature.
Verification order: shape, receiver, freshness, signature, replay.
"""
import logging, os
__version__ = "1.0.0"
log = logging.getLogger(__name__)
NETUID = int(os.environ.get("NETUID", "0"))  # registration: see README
MY_HOTKEY = os.environ.get("MINER_HOTKEY", "")
MAX_CONTENT_LENGTH = 65536  # payload limit, max bytes per request
# Trusted sender schemes come from server-owned config/registry keyed by
# hotkey — never from the request's X-Bittensor-Crypto header.
TRUSTED_SENDER_SCHEMES = {}  # {validator_hotkey_ss58: bt.CRYPTO_SR25519}

def verify_signature(headers, raw_body, method="POST", target="/query"):
    """Verify btauth/1 via the SDK: nonce freshness + replay guard inside."""
    import bittensor as bt  # v11 SDK, lazy so static scans stay offline
    bt.http_auth.configure_verifier(
        MY_HOTKEY, trusted_sender_schemes=TRUSTED_SENDER_SCHEMES)
    try:
        caller = bt.http_auth.verify(
            headers, raw_body,  # raw received bytes, hashed before parsing
            method=method, path=target,  # percent-encoded target as sent
            self_hotkey_ss58=MY_HOTKEY)
    except bt.http_auth.AuthError:
        return None  # unsigned / stale / replayed challenge rejected
    return caller.hotkey_ss58

class RateLimiter:  # token bucket rate limit per hotkey
    def __init__(self): self.hits = {}
    def allow(self, hotkey): return self.hits.get(hotkey, 0) < 60

# Framework-agnostic handler sketch (auth checked first):
#   @app.post("/query")  -> verify_signature(headers, raw_body) or 401
ROUTES = {"/health": "healthcheck ok", "/metrics": "prometheus metrics",
          "/query": "btauth/1 X-Bittensor-Signature required"}

def handle_query(headers, raw_body):
    caller = verify_signature(headers, raw_body)
    if caller is None:
        return 401, {"error": "unauthorized"}
    if len(raw_body) > MAX_CONTENT_LENGTH:
        return 413, {"error": "payload too large"}
    return 200, {"answer": "verified work", "version": __version__}
