import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / ".agents/skills/master-yt-content-lb"
sys.path.insert(0, str(ROOT/"scripts"))
import creator_review as cr


class CreatorReview(unittest.TestCase):
    def setUp(self):
        self.brief = json.loads((ROOT/"assets/pilot.json").read_text(encoding="utf-8"))
        self.rows = self.brief["snapshots"]
        self.viewers = ROOT/"assets/viewers.csv"

    def report(self):
        return cr.review(self.brief, self.viewers)

    def test_tradeoff(self):
        result = self.report()
        self.assertIn("Retest B", result["decision"])
        self.assertIn("different cuts", result["decision"])
        self.assertEqual(result["second_minus_first"]["avg_watch_s"], 0.6)
        self.assertEqual(result["second_minus_first"]["shares_per_1000_views"], -4)

    def test_themes(self):
        result = self.report()
        b = result["viewer_feedback"]["B"]
        self.assertEqual(b["viewers"], 3)
        self.assertEqual(b["themes"]["explanation"], {"disliked": 1, "confused": 1})
        drop = result["snapshots"]["B"]["largest_drop"]
        self.assertEqual(drop["change_pp"], -24)
        self.assertEqual(drop["critical_viewers_in_interval"]["explanation"], 2)

    def test_block_unmatched(self):
        for field, value in [("audience", "trial"), ("hours", 48), ("account", "other")]:
            before = self.rows[1][field]
            self.rows[1][field] = value
            self.assertFalse(self.report()["second_minus_first"])
            self.assertIn("Hold", self.report()["decision"])
            self.rows[1][field] = before

    def test_bad_snapshot(self):
        for field, value in [("duration_s", 10), ("post", "sample-A"), ("shares", -1),
                             ("curve", [[0, 100], [14, 70]]), ("avg_watch_s", "nan")]:
            before = self.rows[1][field]
            self.rows[1][field] = value
            with self.assertRaises(ValueError):
                self.report()
            self.rows[1][field] = before

    def test_unknown_metrics(self):
        self.rows[0].pop("avg_watch_s")
        self.rows[1]["views"] = 0
        self.assertIn("unavailable", self.report()["decision"])
        self.assertNotIn("shares_per_1000_views", self.report()["snapshots"]["B"])
        self.rows.clear()
        self.assertIn("Await", self.report()["decision"])

    def test_conflicting_notes(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)/"viewers.csv"
            p.write_text(self.viewers.read_text(encoding="utf-8").rstrip() +
                         "\nB,v3,explanation,liked,4.8,Changed my mind\n", encoding="utf-8")
            self.viewers = p
            b = self.report()["viewer_feedback"]["B"]
            self.assertEqual(b["themes"]["explanation"]["mixed"], 1)
            with p.open("a", encoding="utf-8") as f:
                f.write("B,v4,opening,liked,12,Outside the clip\n")
            with self.assertRaises(ValueError):
                self.report()

    def test_cli(self):
        raw = subprocess.check_output([sys.executable, "scripts/creator_review.py",
                                       "assets/pilot.json", "assets/viewers.csv"], cwd=ROOT)
        self.assertEqual(json.loads(raw), self.report())
        self.assertNotIn("I missed", raw.decode())
        self.assertNotIn('"v3"', raw.decode())
