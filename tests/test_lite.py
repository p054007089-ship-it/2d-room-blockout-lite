#!/usr/bin/env python3
"""Automated verification suite for 2D Room Blockout Lite (MIT) - Python 3.9+ stdlib only."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import room_lite as lite  # noqa: E402
import room_verify as ver  # noqa: E402

SAMPLE = ROOT / "samples" / "castle_courtyard.json"


class TestLite(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_sample_verifies_clean(self):
        errs, warns = ver.verify_room(self.doc)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_fresh_merge_matches_and_compresses(self):
        out = lite.merge_room(self.doc)
        self.assertEqual(out["collisions"], self.doc["collisions"])
        self.assertGreaterEqual(out["stats"]["reduction_pct"], 85)
        self.assertEqual(ver.verify_room(out)[0], [])

    def test_verifier_catches_errors(self):
        d = copy.deepcopy(self.doc)
        d["collisions"]["solid"].append(dict(d["collisions"]["solid"][0]))
        self.assertTrue(any("overlap" in e for e in ver.verify_room(d)[0]))
        d2 = copy.deepcopy(self.doc)
        d2["collisions"]["solid"].pop(0)
        self.assertTrue(any("uncovered" in e for e in ver.verify_room(d2)[0]))

    def test_cli_merge_and_verify(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "merged.json"
            r = subprocess.run([sys.executable, "-B", str(ROOT / "room_lite.py"), "merge", str(SAMPLE), "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = subprocess.run([sys.executable, "-B", str(ROOT / "room_lite.py"), "verify", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            bad = json.loads(out.read_text())
            bad["collisions"]["solid"].pop(0)
            badp = Path(td) / "bad.json"
            badp.write_text(json.dumps(bad))
            r = subprocess.run([sys.executable, "-B", str(ROOT / "room_lite.py"), "verify", str(badp)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)

    def test_lite_stays_lite(self):
        txt = "".join(p.read_text(encoding="utf-8") for p in ROOT.glob("*.py"))
        for leak in ("export_godot", "export_unity", "gd_scene", "PlatformEffector2D", "ruins_demo_world", "shaft_climb"):
            self.assertNotIn(leak, txt, leak)
        self.assertFalse(list(ROOT.rglob("*.tscn")) or list(ROOT.rglob("*.cs")) or list(ROOT.rglob("*.gd")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
