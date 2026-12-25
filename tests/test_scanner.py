import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from subnet_doctor.scanner import scan
from subnet_doctor.rules import RULES
from subnet_doctor.report import to_json, to_sarif, to_markdown, to_html
from subnet_doctor.cli import main

ROOT = os.path.join(os.path.dirname(__file__), "..")

def scan_snippet(code, name="miner.py", extra=None):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, name), "w") as f: f.write(code)
        for fn, content in (extra or {}).items():
            p = os.path.join(d, fn); os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f: f.write(content)
        return scan(d)

def ids(r): return {f["rule_id"] for f in r["findings"]}

class TestCatalogue(unittest.TestCase):
    def test_at_least_40_rules(self): self.assertGreaterEqual(len(RULES), 40)
    def test_unique_ids(self): self.assertEqual(len({r.id for r in RULES}), len(RULES))
    def test_all_categories_covered(self):
        self.assertEqual({r.category for r in RULES},
                         {"migration","security","incentive","quality","launch"})
    def test_every_rule_has_fix(self): self.assertTrue(all(r.fix for r in RULES))
    def test_every_rule_has_description(self): self.assertTrue(all(r.description for r in RULES))

class TestMigration(unittest.TestCase):
    def test_axon(self): self.assertIn("MIG001", ids(scan_snippet("x = bt.axon(port=1)")))
    def test_dendrite(self): self.assertIn("MIG002", ids(scan_snippet("d = bt.dendrite()")))
    def test_synapse(self): self.assertIn("MIG003", ids(scan_snippet("class Q(bt.Synapse): pass")))
    def test_template(self): self.assertIn("MIG004", ids(scan_snippet("from template.protocol import X")))
    def test_missing_btauth(self): self.assertIn("MIG005", ids(scan_snippet("x=1")))
    def test_btauth_present(self): self.assertNotIn("MIG005", ids(scan_snippet("# btauth/1 verify_signature")))
    def test_old_pin(self): self.assertIn("MIG008", ids(scan_snippet("bittensor==9.1.0", "requirements.txt")))
    def test_new_pin_ok(self): self.assertNotIn("MIG008", ids(scan_snippet("bittensor==11.0.0", "requirements.txt")))

class TestSecurity(unittest.TestCase):
    def test_hardcoded_secret(self): self.assertIn("SEC001", ids(scan_snippet('api_key = "sk-live-1234567890ab"')))
    def test_private_key(self): self.assertIn("SEC003", ids(scan_snippet("k='-----BEGIN PRIVATE KEY-----'")))
    def test_verify_false(self): self.assertIn("SEC006", ids(scan_snippet("requests.get(u, verify=False)")))
    def test_verify_false_autofix(self):
        r = scan_snippet("requests.get(u, verify=False)")
        f = [x for x in r["findings"] if x["rule_id"]=="SEC006"][0]
        self.assertIn("verify=True", f["autofix_diff"])
    def test_shell_true(self): self.assertIn("SEC007", ids(scan_snippet("subprocess.run(c, shell=True)")))
    def test_pickle(self): self.assertIn("SEC008", ids(scan_snippet("pickle.loads(data)")))
    def test_eval(self): self.assertIn("SEC008", ids(scan_snippet("eval(user_input)")))
    def test_debug(self): self.assertIn("SEC009", ids(scan_snippet("app.run(debug=True)")))
    def test_no_rate_limit(self): self.assertIn("SEC010", ids(scan_snippet("x=1")))
    def test_evidence_line(self):
        r = scan_snippet("\n\nx = bt.axon()")
        f = [x for x in r["findings"] if x["rule_id"]=="MIG001"][0]
        self.assertEqual(f["line"], 3)

class TestIncentive(unittest.TestCase):
    def test_no_dedup(self): self.assertIn("INC001", ids(scan_snippet("x=1")))
    def test_dedup_present(self): self.assertNotIn("INC001", ids(scan_snippet("# duplicate dedup response_hash")))
    def test_no_replay_guard(self): self.assertIn("INC002", ids(scan_snippet("x=1")))
    def test_no_clipping(self): self.assertIn("INC004", ids(scan_snippet("x=1")))
    def test_predictable_seed(self): self.assertIn("INC008", ids(scan_snippet("random.seed(42)")))
    def test_trusts_miner_score(self): self.assertIn("INC010", ids(scan_snippet("s = response.score")))

class TestQualityLaunch(unittest.TestCase):
    def test_no_tests(self): self.assertIn("QUA001", ids(scan_snippet("x=1")))
    def test_no_ci(self): self.assertIn("QUA002", ids(scan_snippet("x=1")))
    def test_no_readme(self): self.assertIn("LCH001", ids(scan_snippet("x=1")))
    def test_hardcoded_netuid(self): self.assertIn("LCH006", ids(scan_snippet("netuid = 42")))
    def test_bare_except(self): self.assertIn("QUA005", ids(scan_snippet("try:\n pass\nexcept:\n pass")))
    def test_unpinned(self): self.assertIn("QUA003", ids(scan_snippet("requests\n", "requirements.txt")))

class TestFixturesAndScoring(unittest.TestCase):
    def test_vulnerable_scores_low(self):
        r = scan(os.path.join(ROOT, "fixtures/vulnerable_subnet"))
        self.assertLess(r["overall_score"], 50); self.assertEqual(r["grade"], "F")
    def test_hardened_scores_high(self):
        r = scan(os.path.join(ROOT, "fixtures/hardened_subnet"))
        self.assertGreaterEqual(r["overall_score"], 90)
    def test_hardened_beats_vulnerable_by_40(self):
        v = scan(os.path.join(ROOT, "fixtures/vulnerable_subnet"))["overall_score"]
        h = scan(os.path.join(ROOT, "fixtures/hardened_subnet"))["overall_score"]
        self.assertGreaterEqual(h - v, 40)
    def test_scores_bounded(self):
        r = scan(os.path.join(ROOT, "fixtures/vulnerable_subnet"))
        self.assertTrue(all(0 <= s <= 100 for s in r["category_scores"].values()))
    def test_self_scan_runs(self):
        r = scan(ROOT); self.assertGreater(r["files_scanned"], 5)

class TestReportsAndCli(unittest.TestCase):
    def setUp(self): self.r = scan(os.path.join(ROOT, "fixtures/vulnerable_subnet"))
    def test_json_valid(self): self.assertEqual(json.loads(to_json(self.r))["tool"], "subnet-doctor")
    def test_sarif_valid(self):
        s = json.loads(to_sarif(self.r)); self.assertEqual(s["version"], "2.1.0")
        self.assertTrue(s["runs"][0]["results"])
    def test_markdown(self): self.assertIn("Subnet Doctor report", to_markdown(self.r))
    def test_html(self):
        h = to_html(self.r); self.assertIn("<html", h); self.assertIn("Filter findings", h)
    def test_html_escapes(self):
        r = scan_snippet('x = bt.axon()  # <script>alert(1)</script>')
        self.assertNotIn("<script>alert", to_html(r))
    def test_cli_list_rules(self): self.assertEqual(main(["--list-rules"]), 0)
    def test_cli_min_score_gate_fails(self):
        self.assertEqual(main([os.path.join(ROOT,"fixtures/vulnerable_subnet"),"--min-score","80"]), 1)
    def test_cli_min_score_gate_passes(self):
        self.assertEqual(main([os.path.join(ROOT,"fixtures/hardened_subnet"),"--min-score","80"]), 0)
    def test_cli_bad_path(self): self.assertEqual(main(["/nonexistent-xyz"]), 2)

if __name__ == "__main__":
    unittest.main()

class TestBenchmarkFixes(unittest.TestCase):
    def test_bt_axon_capital(self): self.assertIn("MIG001", ids(scan_snippet("class M(bt.Axon): pass")))
    def test_secret_evidence_redacted(self):
        r=scan_snippet('api_key = "supersecretvalue123"')
        ev=[f["evidence"] for f in r["findings"] if f["rule_id"]=="SEC001"]
        self.assertTrue(ev and "supersecretvalue123" not in ev[0] and "<redacted>" in ev[0])
    def test_placeholder_secret_ignored(self): self.assertNotIn("SEC001", ids(scan_snippet('api_key = "your-api-key-here"')))
    def test_depends_auth_route_ignored(self):
        self.assertNotIn("SEC004", ids(scan_snippet("@app.post('/x')\ndef x(u=Depends(get_current_user)): pass")))
    def test_tx_hash_not_private_key(self):
        self.assertNotIn("SEC003", ids(scan_snippet("genesis_hash = '0x"+"a"*64+"'")))

class TestBtauthRules(unittest.TestCase):
    def test_fake_btauth_headers_flagged(self):
        self.assertIn("MIG011", ids(scan_snippet('h = {"X-BT-Auth": "btauth/1 signed"}')))
    def test_real_btauth_headers_ok(self):
        r = scan_snippet('# X-Bittensor-Signature via bt.http_auth.verify, timeout=10')
        self.assertNotIn("MIG011", ids(r)); self.assertNotIn("MIG005", ids(r))
    def test_trusting_crypto_header_flagged(self):
        self.assertIn("MIG012", ids(scan_snippet(
            "bt.http_auth.verify(h, b, expected_crypto_type=headers.get('X-Bittensor-Crypto'))")))
    def test_reserialized_body_hash_flagged(self):
        self.assertIn("MIG013", ids(scan_snippet(
            "import hashlib, json\nd = hashlib.sha256(json.dumps(payload).encode()).hexdigest()")))
