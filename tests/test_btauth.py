import hashlib, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from subnet_doctor.btauth import (
    GOLDEN, AuthError, BadSignature, InMemoryNonceStore, MalformedAuth,
    ReplayedRequest, StaleRequest, UnsupportedScheme, WrongReceiver,
    build_payload, conformance_report, ed25519_sign, ed25519_verify,
    sign_headers_ed25519, ss58_decode, ss58_encode, verify_request)
from subnet_doctor.cli import main

SEED = bytes(range(32))
RECEIVER = GOLDEN["receiver"]
NOW = 1_752_076_800_000_000_000


def signed(body=b'{"prompt": "hello"}', target="/generate?stream=false",
           receiver=RECEIVER, nonce=NOW):
    return sign_headers_ed25519(SEED, "POST", target, body,
                                receiver=receiver, nonce_ns=nonce)


class TestGoldenVector(unittest.TestCase):
    def test_conformance_report_all_pass(self):
        self.assertTrue(all(ok for _n, ok, _d in conformance_report()))

    def test_payload_exact_bytes(self):
        p = build_payload("sr25519", "POST", GOLDEN["target"], GOLDEN["body"],
                          GOLDEN["nonce"], GOLDEN["sender_sr25519"],
                          GOLDEN["receiver"])
        self.assertEqual(p.decode(), "\n".join([
            "btauth/1", "sr25519", "POST", "/generate?stream=false",
            GOLDEN["body_sha256"], GOLDEN["nonce"],
            GOLDEN["sender_sr25519"], GOLDEN["receiver"]]))

    def test_unbound_receiver_is_dash(self):
        p = build_payload("ed25519", "get", "/x", b"", "1", "SENDER")
        self.assertTrue(p.endswith(b"\n-"))
        self.assertIn(b"\nGET\n", p)

    def test_body_hash_is_raw_bytes(self):
        self.assertIn(hashlib.sha256(b"{}").hexdigest().encode(),
                      build_payload("ed25519", "POST", "/x", b"{}", "1", "S"))


class TestSs58(unittest.TestCase):
    def test_alice_bob_roundtrip(self):
        for addr in (GOLDEN["sender_sr25519"], GOLDEN["receiver"]):
            self.assertEqual(ss58_encode(ss58_decode(addr)), addr)

    def test_bad_checksum_rejected(self):
        bad = GOLDEN["receiver"][:-1] + "1"
        with self.assertRaises(MalformedAuth):
            ss58_decode(bad)

    def test_wrong_prefix_rejected(self):
        addr = ss58_encode(bytes(32), prefix=0)
        with self.assertRaises(MalformedAuth):
            ss58_decode(addr)


class TestEd25519(unittest.TestCase):
    def test_sign_verify_roundtrip(self):
        pub, sig = ed25519_sign(SEED, b"hello")
        self.assertTrue(ed25519_verify(pub, b"hello", sig))

    def test_tamper_rejected(self):
        pub, sig = ed25519_sign(SEED, b"hello")
        with self.assertRaises(BadSignature):
            ed25519_verify(pub, b"hellp", sig)


class TestVerifyRequest(unittest.TestCase):
    def verify(self, headers, body=b'{"prompt": "hello"}', **kw):
        kw.setdefault("now_ns", NOW)
        return verify_request(headers, body, "POST",
                              "/generate?stream=false", RECEIVER,
                              "ed25519", **kw)

    def test_happy_path(self):
        caller = self.verify(signed())
        self.assertEqual(caller.scheme, "ed25519")

    def test_wrong_receiver(self):
        with self.assertRaises(WrongReceiver):
            self.verify(signed(receiver=GOLDEN["sender_sr25519"]))

    def test_unbound_rejected_by_default(self):
        with self.assertRaises(WrongReceiver):
            self.verify(signed(receiver=None))

    def test_stale_and_future(self):
        with self.assertRaises(StaleRequest):
            self.verify(signed(nonce=NOW - 11_000_000_000))
        with self.assertRaises(StaleRequest):
            self.verify(signed(nonce=NOW + 3_000_000_000))

    def test_replay_rejected_second_time(self):
        store = InMemoryNonceStore()
        self.verify(signed(), nonce_store=store)
        with self.assertRaises(ReplayedRequest):
            self.verify(signed(), nonce_store=store)

    def test_bad_signature_does_not_poison_replay_store(self):
        store = InMemoryNonceStore()
        h = signed()
        h["X-Bittensor-Signature"] = "0x" + "00" * 64
        with self.assertRaises(AuthError):
            self.verify(h, nonce_store=store)
        self.verify(signed(), nonce_store=store)  # still accepted

    def test_crypto_header_conflict_rejected(self):
        h = signed()
        del h["X-Bittensor-Crypto"]  # now claims sr25519, trusted ed25519
        with self.assertRaises(BadSignature):
            self.verify(h)

    def test_malformed_headers(self):
        for mutate in (
                lambda h: h.update({"X-Bittensor-Version": "2"}),
                lambda h: h.update({"X-Bittensor-Nonce": "12.5"}),
                lambda h: h.update({"X-Bittensor-Signature": "0xAB" * 32}),
                lambda h: h.pop("X-Bittensor-Hotkey")):
            h = signed()
            mutate(h)
            with self.assertRaises(MalformedAuth):
                self.verify(h)

    def test_sr25519_honestly_unsupported(self):
        h = signed()
        del h["X-Bittensor-Crypto"]
        with self.assertRaises(UnsupportedScheme):
            verify_request(h, b'{"prompt": "hello"}', "POST",
                           "/generate?stream=false", RECEIVER, "sr25519",
                           now_ns=NOW)

    def test_cli_conformance(self):
        self.assertEqual(main(["--btauth-conformance"]), 0)


if __name__ == "__main__":
    unittest.main()
