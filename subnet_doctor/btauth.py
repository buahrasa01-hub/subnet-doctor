"""btauth/1 conformance helpers — stdlib only, offline.

Implements the normative wire format from the Bittensor signed-requests
guide (https://www.bittensor.com/docs/guides/signed-requests):

* exact 8-line signed payload (no trailing newline, lowercase hex body hash,
  uppercase method, percent-encoded request target, "-" for unbound receiver)
* SS58 encode/decode (prefix 42 hotkeys, checksum verified)
* header shape / receiver / freshness / signature / replay verification
  in the normative order — the replay store is only consulted after the
  signature verifies, so unauthenticated traffic cannot poison it
* ed25519 verification and signing in pure Python (RFC 8032), pinned
  against the guide's deterministic golden vector

Honest limit: sr25519 (schnorrkel, substrate context) and the hashed
schemes cannot be verified with the Python standard library alone.
For those schemes this module verifies payload construction, SS58,
shape, receiver and freshness, then raises UnsupportedScheme at the
signature step instead of pretending to check the signature. Use
``bt.http_auth.verify`` from the SDK for sr25519 signature checks.
"""
import hashlib
import re
import time

SCHEMES = ("sr25519", "ed25519", "hashed", "hashed-ed25519")
# Header X-Bittensor-Crypto is omitted entirely for sr25519.
_CRYPTO_HEADER_VALUES = ("ed25519", "hashed", "hashed-ed25519")

GOLDEN = {
    "sender_ed25519": "5FA9nQDVg267DEd8m1ZypXLBnvN7SFxYwV7ndqSYGiN9TTpu",
    "sender_sr25519": "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY",
    "receiver": "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty",
    "nonce": "1752076800000000000",
    "method": "POST",
    "target": "/generate?stream=false",
    "body": b'{"prompt": "hello"}',
    "body_sha256": "341c57448e531310fbbe83f44cea2a5e838bd9e8a6b82b269f01d0dbbc23c3cc",
    "ed25519_signature": (
        "0x1a6b631988bf1f7ea093ab9d5acf61f05c316d0b0e428b24b487b75a5f6ee0e"
        "1a56a26918fdf871b6cf09437e6588023a4ce423cf622621b2a7feee17612f704"
    ),
}


class AuthError(Exception):
    """Base class; messages are safe to return to the unauthenticated caller."""


class MalformedAuth(AuthError):
    pass


class WrongReceiver(AuthError):
    pass


class StaleRequest(AuthError):
    pass


class ReplayedRequest(AuthError):
    pass


class BadSignature(AuthError):
    pass


class UnsupportedScheme(AuthError):
    """Signature step needs the SDK (sr25519/hashed); never silently passed."""


# ---------------------------------------------------------------- SS58 ----
_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_B58_INDEX = {c: i for i, c in enumerate(_B58)}


def _b58decode(s):
    n = 0
    for c in s:
        if c not in _B58_INDEX:
            raise MalformedAuth("invalid base58 in ss58 address")
        n = n * 58 + _B58_INDEX[c]
    pad = len(s) - len(s.lstrip("1"))
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    return b"\x00" * pad + raw


def _b58encode(raw):
    pad = len(raw) - len(raw.lstrip(b"\x00"))
    n = int.from_bytes(raw, "big") if raw.strip(b"\x00") else 0
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = _B58[r] + out
    return "1" * pad + out


def _prefix_bytes(prefix):
    if prefix < 64:
        return bytes([prefix])
    if prefix > 16383:
        raise ValueError("ss58 prefix out of range")
    return bytes([((prefix & 0xFC) >> 2) | 0x40,
                  (prefix >> 8) | ((prefix & 0x03) << 6)])


def ss58_encode(pubkey, prefix=42):
    if len(pubkey) != 32:
        raise ValueError("pubkey must be 32 bytes")
    head = _prefix_bytes(prefix)
    checksum = hashlib.blake2b(b"SS58PRE" + head + pubkey,
                                digest_size=64).digest()[:2]
    return _b58encode(head + pubkey + checksum)


def ss58_decode(address, expect_prefix=42):
    """Return the 32-byte public key; raise MalformedAuth on any defect."""
    if not isinstance(address, str) or not address:
        raise MalformedAuth("missing ss58 address")
    raw = _b58decode(address)
    if len(raw) < 35:
        raise MalformedAuth("ss58 address too short")
    if raw[0] < 64:
        prefix, head_len = raw[0], 1
    else:
        prefix = ((raw[0] & 0x3F) << 2) | (raw[1] >> 6) | ((raw[1] & 0x3F) << 8)
        head_len = 2
    if len(raw) != head_len + 34:
        raise MalformedAuth("ss58 address has wrong length")
    pubkey, checksum = raw[head_len:head_len + 32], raw[head_len + 32:]
    expect = hashlib.blake2b(b"SS58PRE" + raw[:head_len] + pubkey,
                              digest_size=64).digest()[:2]
    if checksum != expect:
        raise MalformedAuth("ss58 checksum mismatch")
    if expect_prefix is not None and prefix != expect_prefix:
        raise MalformedAuth(f"ss58 prefix {prefix} != {expect_prefix}")
    return pubkey


# -------------------------------------------------------------- payload ----
def build_payload(scheme, method, target, body, nonce, sender, receiver=None):
    """Exact btauth/1 signed payload bytes (8 lines, no trailing newline)."""
    if scheme not in SCHEMES:
        raise ValueError(f"unknown scheme {scheme!r}")
    lines = [
        "btauth/1",
        scheme,
        method.upper(),
        target,
        hashlib.sha256(body).hexdigest(),
        str(nonce),
        sender,
        receiver if receiver else "-",
    ]
    return "\n".join(lines).encode("utf-8")


# -------------------------------------------------------------- ed25519 ----
_Q = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, -1, _Q)) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)


def _xrecover(y):
    xx = (y * y - 1) * pow(_D * y * y + 1, -1, _Q) % _Q
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0:
        x = x * _I % _Q
    if (x * x - xx) % _Q != 0:
        raise BadSignature("point not on curve")
    return x


_BY = 4 * pow(5, -1, _Q) % _Q
_BX = _xrecover(_BY)
if _BX & 1:
    _BX = _Q - _BX
_BASE = (_BX, _BY, 1, _BX * _BY % _Q)
_IDENTITY = (0, 1, 1, 0)


def _decode_point(data):
    if len(data) != 32:
        raise BadSignature("encoded point must be 32 bytes")
    y = int.from_bytes(data, "little") & ((1 << 255) - 1)
    sign = data[31] >> 7
    if y >= _Q:
        raise BadSignature("y coordinate out of range")
    x = _xrecover(y)
    if x == 0 and sign:
        raise BadSignature("invalid sign bit for x=0")
    if (x & 1) != sign:
        x = _Q - x
    return (x, y, 1, x * y % _Q)


def _encode_point(p):
    x, y, z, _t = p
    zinv = pow(z, -1, _Q)
    ax, ay = x * zinv % _Q, y * zinv % _Q
    bits = ay | ((ax & 1) << 255)
    return bits.to_bytes(32, "little")


def _add(p, q):
    x1, y1, z1, t1 = p
    x2, y2, z2, t2 = q
    a = (y1 - x1) * (y2 - x2) % _Q
    b = (y1 + x1) * (y2 + x2) % _Q
    c = 2 * _D * t1 * t2 % _Q
    d = 2 * z1 * z2 % _Q
    e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % _Q, g * h % _Q, f * g % _Q, e * h % _Q)


def _double(p):
    x, y, z, _t = p
    a = x * x % _Q
    b = y * y % _Q
    c = 2 * z * z % _Q
    d = -a % _Q
    e = ((x + y) ** 2 - a - b) % _Q
    g = (d + b) % _Q
    f = (g - c) % _Q
    h = (d - b) % _Q
    return (e * f % _Q, g * h % _Q, f * g % _Q, e * h % _Q)


def _scalarmult(p, e):
    result = _IDENTITY
    while e:
        if e & 1:
            result = _add(result, p)
        p = _double(p)
        e >>= 1
    return result


def _points_equal(p, q):
    return (p[0] * q[2] - q[0] * p[2]) % _Q == 0 and \
           (p[1] * q[2] - q[1] * p[2]) % _Q == 0


def _is_small_order(p):
    return _points_equal(_scalarmult(p, 8), _IDENTITY)


def ed25519_verify(pubkey, message, signature):
    """RFC 8032 verification (cofactorless equation, small-order rejected)."""
    if len(pubkey) != 32 or len(signature) != 64:
        raise BadSignature("bad key/signature length")
    r_enc, s = signature[:32], int.from_bytes(signature[32:], "little")
    if s >= _L:
        raise BadSignature("S out of range")
    a_point = _decode_point(pubkey)
    r_point = _decode_point(r_enc)
    if _is_small_order(a_point) or _is_small_order(r_point):
        raise BadSignature("small-order point")
    k = int.from_bytes(hashlib.sha512(r_enc + pubkey + message).digest(),
                       "little") % _L
    if not _points_equal(_scalarmult(_BASE, s),
                         _add(r_point, _scalarmult(a_point, k))):
        raise BadSignature("signature does not verify")
    return True


def ed25519_sign(seed, message):
    """Deterministic RFC 8032 signing from a 32-byte seed (demo/tests)."""
    if len(seed) != 32:
        raise ValueError("seed must be 32 bytes")
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    pubkey = _encode_point(_scalarmult(_BASE, a))
    r = int.from_bytes(hashlib.sha512(h[32:] + message).digest(),
                       "little") % _L
    r_enc = _encode_point(_scalarmult(_BASE, r))
    k = int.from_bytes(hashlib.sha512(r_enc + pubkey + message).digest(),
                       "little") % _L
    s = (r + k * a) % _L
    return pubkey, r_enc + s.to_bytes(32, "little")


# ------------------------------------------------------------- verifier ----
_NONCE_RE = re.compile(r"^[0-9]{1,20}$")
_SIG_RE = re.compile(r"^0x[0-9a-f]{128}$")


class Caller:
    def __init__(self, hotkey_ss58, scheme, nonce):
        self.hotkey_ss58 = hotkey_ss58
        self.scheme = scheme
        self.nonce = nonce

    def __repr__(self):
        return f"Caller({self.hotkey_ss58}, {self.scheme}, nonce={self.nonce})"


class InMemoryNonceStore:
    """(hotkey, nonce) replay store; multi-process servers need shared
    storage with the same check-and-set shape (e.g. Redis SET NX EX)."""

    def __init__(self):
        self._seen = {}

    def check_and_add(self, hotkey, nonce, now_ns, window_ns):
        cutoff = now_ns - window_ns
        self._seen = {k: v for k, v in self._seen.items() if v >= cutoff}
        key = (hotkey, nonce)
        if key in self._seen:
            return False
        self._seen[key] = nonce
        return True


def verify_request(headers, body, method, target, self_hotkey_ss58,
                   trusted_scheme, require_receiver=True, max_age=10,
                   allowed_skew=2, now_ns=None, nonce_store=None):
    """Verify a btauth/1 request in normative order.

    ``trusted_scheme`` must come from server-owned configuration/registry,
    never from the request's X-Bittensor-Crypto header. ``target`` is the
    percent-encoded request target exactly as sent; ``body`` is the raw
    received bytes. Returns Caller or raises an AuthError subclass.
    """
    if trusted_scheme not in SCHEMES:
        raise ValueError(f"unknown trusted scheme {trusted_scheme!r}")
    h = {}
    for k, v in headers.items():
        lk = k.lower()
        if lk in h:
            raise MalformedAuth(f"repeated header {k}")
        h[lk] = v.strip() if isinstance(v, str) else v

    # 1. Shape
    if h.get("x-bittensor-version") != "1":
        raise MalformedAuth("X-Bittensor-Version must be 1")
    sender = h.get("x-bittensor-hotkey")
    receiver = h.get("x-bittensor-receiver")
    nonce_s = h.get("x-bittensor-nonce", "")
    sig_s = h.get("x-bittensor-signature", "")
    crypto = h.get("x-bittensor-crypto")
    if not sender:
        raise MalformedAuth("missing X-Bittensor-Hotkey")
    sender_pub = ss58_decode(sender)
    if receiver:
        ss58_decode(receiver)
    if not _NONCE_RE.match(nonce_s or ""):
        raise MalformedAuth("nonce must be 1-20 decimal digits (unix ns)")
    if not _SIG_RE.match(sig_s or ""):
        raise MalformedAuth("signature must be 0x + 128 lowercase hex chars")
    if crypto is not None and crypto not in _CRYPTO_HEADER_VALUES:
        raise MalformedAuth("unknown X-Bittensor-Crypto value")
    header_scheme = crypto if crypto is not None else "sr25519"
    if header_scheme != trusted_scheme:
        raise BadSignature("crypto header conflicts with trusted scheme")
    nonce = int(nonce_s)

    # 2. Receiver binding
    if require_receiver and receiver != self_hotkey_ss58:
        raise WrongReceiver("request is not bound to this hotkey")

    # 3. Freshness (nonce is unix time in nanoseconds)
    now = time.time_ns() if now_ns is None else now_ns
    if now - nonce > max_age * 1_000_000_000:
        raise StaleRequest("nonce older than max_age")
    if nonce - now > allowed_skew * 1_000_000_000:
        raise StaleRequest("nonce too far in the future")

    # 4. Signature over payload rebuilt from received method/target/body
    payload = build_payload(trusted_scheme, method, target, body,
                            nonce_s, sender, receiver)
    signature = bytes.fromhex(sig_s[2:])
    if trusted_scheme == "ed25519":
        ed25519_verify(sender_pub, payload, signature)
    else:
        raise UnsupportedScheme(
            f"{trusted_scheme} signature check needs the Bittensor SDK "
            "(bt.http_auth.verify); payload/shape/freshness already verified")

    # 5. Replay — only after the signature verifies
    if nonce_store is not None:
        window = (max_age + allowed_skew) * 1_000_000_000
        if not nonce_store.check_and_add(sender, nonce, now, window):
            raise ReplayedRequest("(hotkey, nonce) already accepted")
    return Caller(sender, trusted_scheme, nonce)


def sign_headers_ed25519(seed, method, target, body, receiver=None,
                         nonce_ns=None):
    """Produce conforming btauth/1 headers for an ed25519 hotkey (demo)."""
    nonce = str(time.time_ns() if nonce_ns is None else nonce_ns)
    # pubkey first (sign a probe), then sign the real payload
    pubkey, _ = ed25519_sign(seed, b"")
    sender = ss58_encode(pubkey)
    payload = build_payload("ed25519", method, target, body, nonce,
                            sender, receiver)
    _pk, signature = ed25519_sign(seed, payload)
    headers = {
        "X-Bittensor-Version": "1",
        "X-Bittensor-Hotkey": sender,
        "X-Bittensor-Nonce": nonce,
        "X-Bittensor-Crypto": "ed25519",
        "X-Bittensor-Signature": "0x" + signature.hex(),
    }
    if receiver:
        headers["X-Bittensor-Receiver"] = receiver
    return headers


def conformance_report():
    """Run the guide's golden vector; return list of (check, ok, detail)."""
    g = GOLDEN
    checks = []
    digest = hashlib.sha256(g["body"]).hexdigest()
    checks.append(("body sha256 matches guide", digest == g["body_sha256"],
                   digest))
    payload = build_payload("ed25519", g["method"], g["target"], g["body"],
                            g["nonce"], g["sender_ed25519"], g["receiver"])
    checks.append(("payload is 8 lines, no trailing newline",
                   payload.count(b"\n") == 7 and not payload.endswith(b"\n"),
                   payload.decode().replace("\n", " | ")))
    for name in ("sender_ed25519", "sender_sr25519", "receiver"):
        pub = ss58_decode(g[name])
        checks.append((f"ss58 roundtrip {name}",
                       ss58_encode(pub) == g[name], g[name]))
    sig = bytes.fromhex(g["ed25519_signature"][2:])
    try:
        ed25519_verify(ss58_decode(g["sender_ed25519"]), payload, sig)
        checks.append(("ed25519 golden signature verifies", True,
                       g["ed25519_signature"][:26] + "…"))
    except AuthError as e:
        checks.append(("ed25519 golden signature verifies", False, str(e)))
    # tamper: one body byte must break verification
    bad = build_payload("ed25519", g["method"], g["target"], g["body"] + b" ",
                        g["nonce"], g["sender_ed25519"], g["receiver"])
    try:
        ed25519_verify(ss58_decode(g["sender_ed25519"]), bad, sig)
        checks.append(("tampered body rejected", False, "verified?!"))
    except AuthError:
        checks.append(("tampered body rejected", True, "BadSignature"))
    return checks
