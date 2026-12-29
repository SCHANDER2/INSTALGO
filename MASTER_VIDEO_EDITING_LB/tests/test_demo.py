import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1] / ".agents/skills/master-video-editing-lb"


@unittest.skipUnless(os.environ.get("LB_FFMPEG") or shutil.which("ffmpeg"), "needs FFmpeg")
class Demo(unittest.TestCase):
    def test_full_demo(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"new project"
            args = [sys.executable, str(BASE/"scripts"/"demo.py"), str(path)]
            data = json.loads(subprocess.check_output(args))
            self.assertEqual(data["size"], [360, 640])
            self.assertEqual(data["fps"], 30)
            self.assertEqual(data["frames"], 120)
            self.assertTrue(data["audio"])
            self.assertTrue((path/"preview.mp4").is_file())
            self.assertTrue((path/"timeline.json").is_file())
            self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)
