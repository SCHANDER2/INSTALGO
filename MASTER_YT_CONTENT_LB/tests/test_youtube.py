import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

BASE = Path(__file__).resolve().parents[1] / ".agents/skills/master-yt-content-lb"
sys.path.insert(0, str(BASE / "scripts"))
import youtube


def curve(s):
    return io.StringIO("second,retained_pct\n"+s)


class YouTube(unittest.TestCase):
    def setUp(self):
        self.beats = json.loads((BASE/"assets/chapters.json").read_text(encoding="utf-8"))

    def test_chapters(self):
        text = youtube.chapters(self.beats)
        self.assertTrue(text.startswith("00:00 The missed signal"))
        self.assertIn("02:10 Repeating the test", text)
        self.assertEqual(youtube.clock(3661), "01:01:01")

    def test_order(self):
        for pos, start in [(0, 2), (1, 0), (2, 25), (4, 149)]:
            b = json.loads(json.dumps(self.beats))
            b["sections"][pos]["start"] = start
            with self.assertRaises(ValueError):
                youtube.chapters(b)

    def test_too_few(self):
        self.beats["sections"] = self.beats["sections"][:2]
        with self.assertRaises(ValueError):
            youtube.chapters(self.beats)

    def test_bad_samples(self):
        for rows in ["", "0,9", "1,90\n1,20", "0,80\n1,nan", "0,90\n155,11", "0,-1\n3,0"]:
            with self.assertRaises(ValueError):
                youtube.analyze(curve(rows), self.beats)

    def test_replay(self):
        r = youtube.analyze(curve("1,99\n2,125\n6,115"))
        self.assertEqual(r["rises"][0]["change_pp"], 26)
        self.assertEqual(r["drops"][0]["pp_per_s"], -2.5)

    def test_constant(self):
        r = youtube.analyze(curve("0,98\n5,98"))
        self.assertFalse(r["drops"] or r["rises"])

    def test_frame_boundaries(self):
        beats = dict(duration_s=4.0, sections=[dict(start=0, title="Reach"),
                     dict(start=0.9, title="Click"), dict(start=2.4, title="Hold")])
        changes = youtube.analyze(curve("0.88,99\n0.90,81\n2.41,88"), beats)
        self.assertEqual(changes["drops"][0]["to_section"], "Click")
        with self.assertRaises(ValueError):
            youtube.chapters(beats)

    def test_cli(self):
        args = [sys.executable, "scripts/youtube.py"]
        r = subprocess.check_output(args+["chapters","assets/chapters.json"], cwd=BASE, text=True)
        self.assertIn("00:54 Testing in daylight", r)
        data = subprocess.check_output(args+["retention","assets/curve.csv","--beats","assets/chapters.json"], cwd=BASE)
        drop = json.loads(data)["drops"][0]
        self.assertEqual(drop["change_pp"], -18)
        self.assertEqual(drop["to_section"], "How the lamp works")
