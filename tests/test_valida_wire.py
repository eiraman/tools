# SPDX-FileCopyrightText: 2026 Paolo Ungari and contributors
# SPDX-License-Identifier: Apache-2.0
"""Tests for valida_wire.py: format check of Eiraman Wire messages (registro `_dialetto/wire.json`)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import valida_wire as vw

W = {"intestazione": r"^@(?P<a>[a-z0-9-]+) (?P<da>[a-z0-9-]+) #(?P<wp>\S+) T:(?P<task>\S+) W0\.2$",
     "campi": ["OBJ", "IN", "OUT", "CRIT", "MUST", "NEVER", "RES", "EV", "VRD", "DX", "ISS", "Q", "NEXT", "REF"],
     "verdetti": ["pass", "pass-cond", "fail"], "diagnosi": ["I", "A", "R", "P", "C"],
     "simboli_vietati": ["!", "!!", "✓", "✗", "∅", "~", "^"],
     "mittenti": ["coordinator", "interprete"],
     "limiti": {"campo_caratteri": 800, "messaggio_caratteri": 4000}}
REGISTRY = os.path.abspath(os.environ.get("EIRAMAN_REGISTRY") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "role-profiles"))
HEAD = "@tester coordinator #WP-1 T:T02 W0.2\n"

class WireTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(vw.check(HEAD + "IN: a.md\nNEVER: do not read code\nVRD: fail\nDX: I\n", W), [])
    def test_bad_header(self):
        self.assertIn("intestazione non valida", vw.check("@tester coordinator #WP-1 T:T02 W0.1\nVRD: pass\n", W))
    def test_bang_forbidden(self):
        e = vw.check(HEAD + "NEXT: tester !! receives code\n", W)
        self.assertTrue(any("vietato" in x for x in e))
    def test_bang_in_code_allowed(self):
        self.assertEqual(vw.check(HEAD + "EV: `python3 -c 'print(1 != 2)'` pass\n", W), [])
    def test_symbol_forbidden(self):
        self.assertTrue(any("✓" in x for x in vw.check(HEAD + "EV: tests ✓\n", W)))
    def test_order_and_repeat(self):
        self.assertTrue(any(x.startswith("campi fuori ordine") for x in vw.check(HEAD + "VRD: pass\nIN: a.md\n", W)))
        self.assertTrue(any(x.startswith("campo ripetuto") for x in vw.check(HEAD + "IN: a.md\nIN: b.md\n", W)))
    def test_verdict_and_diagnosis(self):
        e = vw.check(HEAD + "VRD: ok\nDX: Z\n", W)
        self.assertTrue(any("verdetto" in x for x in e) and any("diagnosi" in x for x in e))
    def test_length(self):
        self.assertTrue(any("oltre 800" in x for x in vw.check(HEAD + "RES: " + "x" * 801 + "\n", W)))
    def test_per_field_limit_for_in(self):
        w = dict(W, limiti=dict(W["limiti"], campo_caratteri_IN=2400))
        self.assertEqual(vw.check(HEAD + "IN: " + "x" * 2400 + "\n", w), [])
        self.assertTrue(any("campo IN oltre 2400" in x for x in vw.check(HEAD + "IN: " + "x" * 2401 + "\n", w)))
        self.assertTrue(any("oltre 800" in x for x in vw.check(HEAD + "RES: " + "x" * 801 + "\n", w)))
    def test_unknown_field(self):
        self.assertTrue(any("non ammesso" in x for x in vw.check(HEAD + "FOO: bar\n", W)))

    def test_uppercase_header_rejected(self):
        self.assertIn("intestazione non valida", vw.check("@Interprete Coordinatore #WP-1 T:answers W0.2\nVRD: pass\n", W))

    def test_sender_must_be_known(self):
        self.assertTrue(any("mittente" in x for x in vw.check("@tester pippo #WP-1 T:T02 W0.2\nIN: a.md\n", W)))

    def test_numbered_manager_answers_in_one_field(self):
        m = '@coordinator interprete #WP-S1 T:answers W0.2\nMUST: 1 "Sì, approvo!" ; 2 "No!!"\nNEVER: "Gli esterni no."\nREF: manager/risposta-03.md\n'
        self.assertEqual(vw.check(m, W), [])
        self.assertTrue(any(x.startswith("campo ripetuto") for x in vw.check(m.replace("NEVER", "MUST"), W)))

    def test_prose_and_q_lines_rejected(self):
        e = vw.check(HEAD + "Ecco l'ordine di lavoro in prosa.\nQ1: una domanda\n", W)
        self.assertEqual(len([x for x in e if "non è un campo" in x]), 2)

    def test_bang_in_quotes_allowed_outside_rejected(self):
        self.assertEqual(vw.check(HEAD + 'MUST: "Va bene!" ; follow it\n', W), [])
        self.assertTrue(any("vietato" in x for x in vw.check(HEAD + 'MUST: stop now! "Va bene"\n', W)))

    def test_registry_wire_json_is_consistent(self):
        p = os.path.join(REGISTRY, "_dialetto", "wire.json")
        if not os.path.isfile(p): self.skipTest("registry not found")
        import json
        with open(p, encoding="utf-8") as f: R = json.load(f)
        self.assertEqual(vw.check("\n".join(R["esempio"]) + "\n", R), [])
        self.assertEqual(vw.check("\n".join(R["esempio_risposte_manager"]) + "\n", R), [])
        self.assertEqual(vw.check("\n".join(R["schema"]).replace("<role-id>", "x").replace("<work-package>", "w").replace("<catalog-task-id>", "T01") + "\n", R), [])

if __name__ == "__main__":
    unittest.main()
