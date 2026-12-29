"""Generate and check a four-second test pattern project using only local FFmpeg."""
import argparse
import json
from pathlib import Path
import sys

import cut


def make_project(folder):
    folder = folder.absolute()
    folder.mkdir(parents=True, exist_ok=False)
    media = folder / "media"
    media.mkdir()
    for i, name in enumerate(["hand.mov", "lamp.mp4"]):
        cut.ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=640x360:rate=60:duration=2.5",
                    "-vf", "hflip" if i else "null", "-an", "-c:v", "libx264",
                    "-threads", 2, "-preset", "veryfast", media/name])
    cut.ffmpeg(["-f", "lavfi", "-i", "smptebars=size=360x640", "-frames:v", 1,
                "-threads", 1, "-update", 1, media/"room.jpg"])
    for file, src in [("room.wav", "anoisesrc=c=pink:a=0.06:r=48000:d=4:s=5"),
                      ("click.wav", "anoisesrc=c=white:a=0.25:r=48000:d=0.3:s=1")]:
        cut.ffmpeg(["-f", "lavfi", "-i", src, "-c:a", "pcm_s16le", media/file])
    asset = Path(__file__).resolve().parents[1]/"assets"/"timeline.json"
    example = json.loads(asset.read_text(encoding="utf-8"))
    example.update(width=360, height=640)
    for row, reason in zip(example["shots"], ["Check the left crop", "Check half speed on the right",
                                            "Check the end hold and colour bars"]):
        row["purpose"] = reason
    timeline = folder / "timeline.json"
    timeline.write_text(json.dumps(example, indent=2) + "\n", encoding="utf-8")
    plan = cut.plan(example, folder, True)
    return cut.render(plan, folder, folder/"preview.mp4")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_folder", type=Path, help="use a fresh private path")
    args = parser.parse_args()
    try:
        print(json.dumps(make_project(args.new_folder), indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(f"Demo error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
