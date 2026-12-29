import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1] / ".agents/skills/master-video-editing-lb"
sys.path.insert(0, str(BASE / "scripts"))
import handoff


class Bridge(unittest.TestCase):
    def test_handoff(self):
        with tempfile.TemporaryDirectory() as temp:
            for name, source in [("album", "posts"), ("beats", "timeline")]:
                out = Path(temp)/(name+".json")
                args = [sys.executable, "scripts/handoff.py", name, "assets/"+source+".json", str(out)]
                subprocess.check_call(args, cwd=BASE)
                data = json.loads(out.read_text(encoding="utf-8"))
                if name == "album":
                    self.assertEqual([s["seconds"] for s in data[0]["shots"]], [0.9, 1.5, 1.6])
                    self.assertNotIn(".mov", repr(data))
                else:
                    self.assertEqual([s["start"] for s in data["sections"]], [0, 0.9, 2.4])
                self.assertEqual(subprocess.run(args, cwd=BASE, capture_output=True).returncode, 2)

    def test_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            post = json.loads((BASE/"assets/posts.json").read_text(encoding="utf-8"))
            post[0]["timeline"] = "../timeline.json"
            path = Path(temp)/"posts.json"
            path.write_text(json.dumps(post), encoding="utf-8")
            with self.assertRaises(ValueError):
                handoff.album(path)
