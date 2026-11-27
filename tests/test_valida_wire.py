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
     "limiti": {"campo_caratteri": 800, "messaggio_caratteri": 4000}}
HEAD = "@coordinator tester #WP-1 T:T02 W0.2\n"

class WireTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(vw.check(HEAD + "IN: a.md\nNEVER: do not read code\nVRD: fail\nDX: I\n", W), [])
    def test_bad_header(self):
        self.assertIn("intestazione non valida", vw.check("@coordinator tester #WP-1 T:T02 W0.1\nVRD: pass\n", W))
    def test_bang_forbidden(self):
        e = vw.check(HEAD + "NEXT: tester !! receives code\n", W)
        self.assertTrue(any("vietato" in x for x in e))
    def test_bang_in_code_allowed(self):
        self.assertEqual(vw.check(HEAD + "EV: `python3 -c 'print(1 != 2)'` pass\n", W), [])
    def test_symbol_forbidden(self):
        self.assertTrue(any("✓" in x for x in vw.check(HEAD + "EV: tests ✓\n", W)))
    def test_order_and_repeat(self):
        self.assertIn("campi fuori ordine", vw.check(HEAD + "VRD: pass\nIN: a.md\n", W))
        self.assertIn("campo ripetuto", vw.check(HEAD + "IN: a.md\nIN: b.md\n", W))
    def test_verdict_and_diagnosis(self):
        e = vw.check(HEAD + "VRD: ok\nDX: Z\n", W)
        self.assertTrue(any("verdetto" in x for x in e) and any("diagnosi" in x for x in e))
    def test_length(self):
        self.assertTrue(any("oltre 800" in x for x in vw.check(HEAD + "RES: " + "x" * 801 + "\n", W)))
    def test_unknown_field(self):
        self.assertTrue(any("non ammesso" in x for x in vw.check(HEAD + "FOO: bar\n", W)))

if __name__ == "__main__":
    unittest.main()
