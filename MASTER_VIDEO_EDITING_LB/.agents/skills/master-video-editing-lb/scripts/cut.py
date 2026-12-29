"""Local, frame-counted SDR assembly and delivery inspection. Python 3.10+."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
PHOTO = {".jpg", ".jpeg", ".png", ".webp"}
AUDIO = {".wav", ".flac", ".mp3", ".m4a", ".aac", ".ogg"}
FORMATS = {".mp4": "mov", ".mov": "mov", ".m4v": "mov", ".m4a": "mov",
           ".mkv": "matroska", ".webm": "matroska", ".avi": "avi",
           ".jpg": "image2", ".jpeg": "image2", ".png": "image2", ".webp": "image2",
           ".wav": "wav", ".flac": "flac", ".mp3": "mp3", ".aac": "aac", ".ogg": "ogg"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, allowed):
    require(isinstance(obj, dict), "Expected a JSON object")
    unknown = set(obj) - set(allowed.split())
    require(not unknown, f"Unknown fields {sorted(unknown)}")


def num(x, low, high, integer=False):
    ok = type(x) in (float, int) and (not integer or type(x) is int)
    require(ok and math.isfinite(x) and low <= x <= high,
            f"Expected {'integer' if integer else 'number'} within {low} to {high}, got {x!r}")
    return x


def local(base, value, suffixes, check):
    require(isinstance(value, str) and value.strip(), "Missing local source")
    rel = Path(value)
    require(not rel.anchor and ".." not in rel.parts and not re.search(r"[:%*?\[\]\\\x00-\x1f]", value),
            "Use a relative local path with forward slashes")
    path = (base / rel).resolve()
    require(path.is_relative_to(base.resolve()) and path.suffix.lower() in suffixes,
            f"Unsupported source {value}")
    if check:
        require(path.is_file() and path.stat().st_size, f"Missing or empty source {value}")
    return path


def plan(data, base, check=False):
    fields(data, "version fps width height shots audio")
    require(type(data.get("version")) is int and data["version"] == 1, "Use version 1")
    fps = num(data["fps"], 10, 60, True)
    w, h = [num(data[k], 64, 4096, True) for k in ("width", "height")]
    require(w % 2 == h % 2 == 0, "Use even output dimensions")
    shots, audio = data["shots"], data.get("audio", [])
    require(isinstance(shots, list) and shots, "Supply at least one shot")
    require(isinstance(audio, list), "audio must be a list")
    rows, labels, seen, warnings = [], set(), {}, []
    total = 0
    for shot in shots:
        fields(shot, "id file in_s frames speed mode x y purpose")
        label = shot["id"]
        require(isinstance(label, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", label)
                and label not in labels, "Use distinct ASCII shot IDs with letters, numbers, - or _")
        labels.add(label)
        path = local(base, shot["file"], VIDEO | PHOTO, check)
        purpose = shot.get("purpose", "")
        require(isinstance(purpose, str) and purpose.strip(), f"Describe the purpose of {label}")
        start = num(shot.get("in_s", 0), 0, 86400)
        count = num(shot["frames"], 1, 86400 * fps, True)
        speed = num(shot.get("speed", 1), 0.1, 8)
        x, y = [num(shot.get(k, 0.5), 0, 1) for k in ("x", "y")]
        mode = shot.get("mode", "fit")
        require(mode in ("fit", "fill"), "mode must be fit or fill")
        still = path.suffix.lower() in PHOTO
        require(not still or (start == 0 and speed == 1), f"{label} is a still")
        require(mode == "fill" or (x == y == 0.5), "x/y only apply to fill")
        end = start + count * speed / fps
        for left, right, previous in seen.get(path, []):
            if still or min(right, end) - max(left, start) > 0.000001:
                warnings.append(f"{label} reuses media from {previous}")
        seen.setdefault(path, []).append((start, end, label))
        if speed < 1:
            warnings.append(f"{label} needs about {fps/speed:.2f} source fps for smooth slow motion")
        if count < fps / 5:
            warnings.append(f"{label} is under 0.2 seconds. Check readability and flashing")
        rows.append(dict(id=label, file=shot["file"], purpose=purpose, first=total, stop=total+count,
                         in_s=start, out_s=None if still else round(end, 6),
                         speed=speed, mode=mode, x=x, y=y))
        total += count
    for track in audio:
        fields(track, "file start_frame frames in_s gain_db fade_frames")
        local(base, track["file"], AUDIO, check)
        at = num(track.get("start_frame", 0), 0, total-1, True)
        n = num(track["frames"], 1, total-at, True)
        num(track.get("in_s", 0), 0, 86400)
        num(track.get("gain_db", 0), -90, 12)
        num(track.get("fade_frames", 0), 0, n//2, True)
    if not audio:
        warnings.append("Silent master. No source dialogue or audio tracks included")
    return dict(width=w, height=h, fps=fps, frames=total, seconds=round(total/fps, 6),
                edits=rows, audio=audio, warnings=warnings)


def ffmpeg(argv, level="error", cwd=None):
    exe = os.environ.get("LB_FFMPEG") or shutil.which("ffmpeg")
    require(exe, "FFmpeg unavailable. Configure LB_FFMPEG with an existing executable or use plan")
    if os.path.dirname(exe):
        exe = os.path.abspath(exe)
    result = subprocess.run([exe, "-nostdin", "-hide_banner", "-loglevel", level,
                             "-xerror", "-n", *map(str, argv)], capture_output=True,
                            text=True, encoding="utf-8", errors="replace", cwd=cwd)
    if result.returncode:
        raise ValueError("FFmpeg failed. " + result.stderr[-1100:])
    return result.stderr + "\n" + result.stdout


def source(path, offset=0):
    return ["-threads", 2, "-protocol_whitelist", "file", "-f", FORMATS[path.suffix.lower()],
            "-ss", offset, "-i", path]


def number_of_frames(movie):
    result = ffmpeg(["-progress", "pipe:1", *source(movie), "-map", "0:v:0", "-an",
                     "-vsync", 0, "-f", "null", "-"])
    values = re.findall(r"^frame=(\d+)", result, re.M)
    require(values, "Could not count decoded frames")
    return int(values[-1])


def inspect(path):
    require(path.is_file() and path.suffix.lower() in VIDEO, "Expected a local movie")
    log = ffmpeg(["-progress", "pipe:1", *source(path), "-map", "0:v:0", "-map", "0:a:0?",
                  "-vf", "blackdetect=d=0.15:pix_th=0.10,freezedetect=n=-55dB:d=0.65",
                  "-af", "silencedetect=n=-50dB:d=0.6,ebur128=peak=true:framelog=verbose",
                  "-vsync", 0, "-f", "null", "-"], "info")
    events = [s.split("] ", 1)[-1] for s in log.splitlines()
              if re.search(r"black_start:|freeze_(?:start|end|duration):|silence_(?:start|end):", s)]
    entries = re.findall(r"^frame=(\d+)", log, re.M)
    require(entries, "Video could not be decoded")
    stream = next((s for s in log.splitlines() if "Video:" in s), "")
    dim = re.search(r"\b(\d{2,5})x(\d{2,5})\b", stream)
    rate = re.search(r"([\d.]+) fps", stream)
    peak = re.findall(r"Peak:\s+([-\d.inf]+) dBFS", log)
    loud = re.findall(r"I:\s+([-\d.inf]+) LUFS", log)
    has_audio = "Audio:" in log
    if peak and float(peak[-1]) > -1:
        events.append("Inspect true peak above -1 dBFS")
    return dict(frames=int(entries[-1]), size=list(map(int, dim.groups())) if dim else None,
                fps=float(rate[1]) if rate else None, audio=has_audio, flags=events,
                peak_dbfs=peak[-1] if peak else None, integrated_lufs=loud[-1] if loud else None)


def segment(row, edit, base, target):
    path = (base / row["file"]).resolve()
    fps, w, h = edit["fps"], edit["width"], edit["height"]
    count = row["stop"] - row["first"]
    still = path.suffix.lower() in PHOTO
    if still:
        args = ["-protocol_whitelist", "file", "-f", "image2", "-pattern_type", "none",
                "-framerate", fps, "-loop", 1, "-i", path]
    else:
        args = source(path, row["in_s"])
    if row["mode"] == "fit":
        size = (f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black")
    else:
        size = (f"scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,"
                f"crop={w}:{h}:(iw-ow)*{row['x']}:(ih-oh)*{row['y']}")
    vf = (f"settb=AVTB,setpts=(PTS-STARTPTS)/{row['speed']},fps={fps},"
          f"{size},setsar=1,format=yuv420p")
    ffmpeg([*args, "-map", "0:v:0", "-an", "-sn", "-dn", "-map_metadata", -1, "-map_chapters", -1,
            "-filter_threads", 2, "-vf", vf, "-frames:v", count, "-c:v", "libx264", "-threads", 3,
            "-preset", "veryfast", "-crf", 16, "-pix_fmt", "yuv420p", "-bf", 0,
            "-video_track_timescale", 90000, target])
    require(number_of_frames(target) == count, f"Short source for {row['id']}. Trim or select a longer take")


def render(edit, base, out):
    require(out.suffix.lower() == ".mp4" and not out.exists(), "Choose an unused .mp4 output")
    require(out.parent.is_dir(), "Choose an existing output directory")
    fps = edit["fps"]
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        lines = []
        for i, row in enumerate(edit["edits"]):
            part = root / f"part{i:05}.mp4"
            segment(row, edit, base, part)
            lines.extend([f"file {part.name}", f"duration {(row['stop']-row['first'])/fps:.9f}"])
        listing = root/"parts.txt"
        listing.write_text("\n".join(lines)+"\n", encoding="ascii")
        # Resolve internal names from cwd. FFmpeg interprets '#' in a list URL as a fragment.
        inputs = ["-protocol_whitelist", "file", "-f", "concat", "-safe", 1, "-i", listing.name]
        filters = []
        for i, item in enumerate(edit["audio"], 1):
            file = (base/item["file"]).resolve()
            length = round(item["frames"] * 48000 / fps)
            delay = round(item.get("start_frame", 0) * 48000 / fps)
            fade = round(item.get("fade_frames", 0) * 48000 / fps)
            inputs.extend(source(file, item.get("in_s", 0)))
            chain = (f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,"
                     f"atrim=end_sample={length},asetpts=PTS-STARTPTS,volume={item.get('gain_db',0)}dB")
            if fade:
                chain += f",afade=t=in:ss=0:ns={fade},afade=t=out:ss={length-fade}:ns={fade}"
            filters.append(chain+f",adelay={delay}S:all=1[a{i}]")
        maps = ["-map", "0:v:0", "-an"]
        if filters:
            n = len(filters)
            total = round(edit["frames"] * 48000 / fps)
            mix = "".join(f"[a{k+1}]" for k in range(n))
            # Compensate for 5 ms of limiter lookahead even on FFmpeg 5.0.
            filters.append(mix+f"amix=inputs={n}:normalize=0,apad=whole_len={total+240},"
                           f"alimiter=limit=0.85:level=0:attack=5,atrim=start_sample=240:"
                           f"end_sample={total+240},asetpts=PTS-STARTPTS[mix]")
            maps = ["-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[mix]",
                    "-c:a", "aac", "-b:a", "192k"]
        product = root / "check.mp4"
        ffmpeg([*inputs, *maps, "-c:v", "copy", "-map_metadata", -1, "-map_chapters", -1,
                "-movflags", "+faststart", product.name], cwd=root)
        report = inspect(product)
        require(report["frames"] == edit["frames"] and report["size"] == [edit["width"], edit["height"]]
                and report["fps"] == fps and report["audio"] == bool(filters),
                "Delivery does not match the timeline")
        with product.open("rb") as reader, out.open("xb") as writer:
            shutil.copyfileobj(reader, writer)
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("plan", "render", "qc"):
        s = sub.add_parser(action)
        s.add_argument("path", type=Path)
        if action == "render":
            s.add_argument("output", type=Path)
        if action == "plan":
            s.add_argument("--check-files", action="store_true")
    args = parser.parse_args()
    try:
        path = args.path.resolve()
        if args.action == "qc":
            report = inspect(path)
        else:
            spec = json.loads(path.read_text(encoding="utf-8-sig"))
            report = plan(spec, path.parent, args.action == "render" or args.check_files)
            if args.action == "render":
                report["delivery"] = render(report, path.parent, args.output.absolute())
        print(json.dumps(report, indent=2, allow_nan=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
