import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / ".agents/skills/master-insta-content-lb"
sys.path.insert(0, str(BASE / "scripts"))
import insta


class Instagram(unittest.TestCase):
    def setUp(self):
        self.album = json.loads((BASE / "assets/album.json").read_text(encoding="utf-8"))
        with (BASE / "assets/trials.csv").open(encoding="utf-8") as f:
            self.trials = list(csv.DictReader(f))

    def test_cli(self):
        for task, name in [("audit", "album.json"), ("compare", "trials.csv")]:
            out = subprocess.check_output([sys.executable, "scripts/insta.py", task, "assets/"+name], cwd=BASE)
            self.assertIsInstance(json.loads(out), dict)

    def test_diversity(self):
        self.assertFalse(insta.audit(self.album)["warnings"])
        self.album[1]["shots"] = list(reversed(self.album[0]["shots"]))
        self.assertIn("shared selects", insta.audit(self.album)["warnings"][0]["review"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            insta.audit([self.album[0]]*2)

    def test_case_consistency(self):
        self.album[1]["shots"] = [dict(s, source=s["source"].upper()) for s in self.album[0]["shots"]]
        self.assertEqual(insta.audit(self.album)["warnings"][0]["overlap"], 1)

    def test_bad_duration(self):
        for x in [0, -1, "nan", True]:
            self.album[0]["shots"][0]["seconds"] = x
            with self.assertRaises(ValueError):
                insta.audit(self.album)

    def test_tradeoff(self):
        d = insta.compare(self.trials)["second_minus_first"]
        self.assertEqual((d["shares_per_1000"], d["watch_ratio_pct"]), (6, -10))

    def test_replays(self):
        self.trials[0]["avg_watch_s"] = "18"
        self.assertEqual(insta.compare(self.trials)["snapshots"][0]["watch_ratio_pct"], 200)

    def test_incomparable(self):
        for k, v in [("hours", "25"), ("audience", "followers"), ("reach", "0"),
                     ("duration_s", "10"), ("shares", "-1"), ("avg_watch_s", "NaN")]:
            with self.subTest(k=k), self.assertRaises(ValueError):
                insta.compare([self.trials[0], dict(self.trials[1], **{k:v})])
