from pathlib import Path
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

BASE = Path(__file__).resolve().parents[1] / ".agents/skills/master-video-editing-lb"
sys.path.insert(0, str(BASE / "scripts"))
import cut


class ShotList(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((BASE/"assets/timeline.json").read_text(encoding="utf-8"))

    def test_plan_command(self):
        result = subprocess.check_output([sys.executable, "scripts/cut.py", "plan", "assets/timeline.json"], cwd=BASE)
        info = json.loads(result)
        self.assertEqual((info["frames"],info["seconds"]), (120,4))
        self.assertEqual(info["edits"][1]["out_s"], 1.25)
        self.assertEqual(info["edits"][2]["first"], 72)

    def test_reuse(self):
        self.spec["shots"].append(dict(self.spec["shots"][0], id="repeat"))
        self.assertTrue(any("reuses" in w for w in cut.plan(self.spec,BASE)["warnings"]))

    def test_file_check(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(ValueError):
            cut.plan(self.spec, Path(d), True)

    def test_unsafe(self):
        for file in ("../out.mp4","https://site/a.mov","a.m3u8","/outside.mov","C:/hidden.mov","a%03d.jpg"):
            self.spec["shots"][0]["file"] = file
            with self.subTest(file=file), self.assertRaises(ValueError):
                cut.plan(self.spec, BASE)

    def test_bad_timing(self):
        for key,v in [("speed",0), ("frames",2.2), ("x",-1), ("mode","pan"), ("id","lamp"),
                      ("in_s","100"), ("frames",False), ("spped",3), ("speed",float("nan"))]:
            old = self.spec["shots"][0]
            self.spec["shots"][0] = dict(old, **{key:v})
            with self.subTest(key=key), self.assertRaises(ValueError):
                cut.plan(self.spec, BASE)
            self.spec["shots"][0] = old

    def test_audio_boundary(self):
        self.spec["audio"][0]["frames"] += 1
        with self.assertRaises(ValueError):
            cut.plan(self.spec, BASE)

    def test_invalid_frame_size(self):
        self.spec["width"] = 719
        with self.assertRaises(ValueError):
            cut.plan(self.spec, BASE)


@unittest.skipUnless(os.environ.get("LB_FFMPEG") or shutil.which("ffmpeg"), "needs FFmpeg")
class Delivery(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(prefix="check #1 ")
        self.addCleanup(d.cleanup)
        self.path = Path(d.name)
        # Generated test patterns and a diagnostic tone, no personal media.
        cut.ffmpeg(["-f","lavfi","-i","testsrc2=size=320x180:rate=60:duration=2",
                    "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-shortest",
                    "-c:v","libx264","-c:a","aac","-threads","2",self.path/"motion.mp4"])
        cut.ffmpeg(["-f","lavfi","-i","color=c=blue:size=240x300","-frames:v","1",
                    "-threads","1","-update","1",self.path/"still.png"])
        with wave.open(str(self.path/"cue.wav"), "wb") as f:
            f.setparams((1,2,48000,0,"NONE",""))
            f.writeframes(b"".join(struct.pack("<h",int(9000*math.sin(i*0.095))) for i in range(48000)))
        self.out = self.path/"output.mp4"
        self.spec = dict(version=1, fps=30, width=144, height=256, shots=[
            dict(id="a",file="motion.mp4",in_s=0.1,frames=15,mode="fill",x=0.2,purpose="test crop"),
            dict(id="b",file="motion.mp4",in_s=0.8,frames=24,speed=0.5,purpose="test slow motion"),
            dict(id="c",file="still.png",frames=30,purpose="hold")])

    def export(self):
        return cut.render(cut.plan(self.spec,self.path,True),self.path,self.out)

    def test_silent(self):
        report = self.export()
        self.assertEqual(report["frames"], 69)
        self.assertFalse(report["audio"])
        self.assertEqual(report["size"],[144,256])
        self.assertTrue(any("freeze" in s for s in report["flags"]))

    def test_mix(self):
        self.spec["audio"] = [dict(file="cue.wav",frames=15,start_frame=k,gain_db=-5,fade_frames=2)
                              for k in (0,42)]
        report = self.export()
        self.assertTrue(report["audio"])
        self.assertTrue(-40 < float(report["peak_dbfs"]) < 0, report)
        args = [os.environ.get("LB_FFMPEG","ffmpeg"),"-v","error","-i",str(self.out),"-vn",
                "-f","s16le","-ar","48000","-ac","1","-"]
        decoded = subprocess.check_output(args)
        self.assertLessEqual(abs(len(decoded)//2 - 69*1600), 1024)
        for frame, loud in [(6, True),(29, False),(51, True)]:
            samples = list(struct.iter_unpack("<h", decoded[frame*3200:frame*3200+3200]))
            self.assertEqual(max(abs(v[0]) for v in samples)>500, loud)

    def test_reject_overrun(self):
        self.spec["shots"][0]["frames"] = 105
        with self.assertRaises(ValueError):
            self.export()
        self.assertFalse(self.out.exists())

    def test_source_protection(self):
        self.out.write_bytes(b"keep me")
        with self.assertRaises(ValueError):
            self.export()
        self.assertEqual(self.out.read_bytes(), b"keep me")
