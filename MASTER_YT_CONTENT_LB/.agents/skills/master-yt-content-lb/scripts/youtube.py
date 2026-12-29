"""Create chapter text or inspect normalized YouTube retention data."""
import argparse
from bisect import bisect_right
import csv
import json
from math import isfinite
from pathlib import Path
import sys


def clock(seconds):
    minutes, sec = divmod(seconds, 60)
    hours, minute = divmod(minutes, 60)
    prefix = f"{hours:02}:" if hours else ""
    return f"{prefix}{minute:02}:{sec:02}"


def parse_map(obj, chapters=False):
    types = (int,) if chapters else (float, int)
    if not isinstance(obj, dict) or type(obj.get("duration_s")) not in types or not (
            isfinite(obj["duration_s"]) and obj["duration_s"] > 0):
        raise ValueError("Use a positive duration, in whole seconds for chapters")
    length = obj["duration_s"]
    segments = obj["sections"]
    if not isinstance(segments, list) or len(segments) < (3 if chapters else 1):
        raise ValueError("Use three or more chapters or at least one section for analysis")
    starts, labels = [], []
    for s in segments:
        if not isinstance(s, dict) or type(s.get("start")) not in types or not isfinite(s["start"]):
            raise ValueError("Use numeric starts, in whole seconds for chapters")
        at = s["start"]
        title = s.get("title")
        if not isinstance(title, str) or not title.strip() or len(title.splitlines()) != 1:
            raise ValueError("Use a single-line chapter title")
        if at >= length or (not starts and at != 0) or (starts and at <= starts[-1]):
            raise ValueError("Start at 0 and increase strictly within runtime")
        starts.append(at)
        labels.append(title.strip())
    if chapters and any(b-a < 10 for a, b in zip(starts, starts[1:] + [length])):
        raise ValueError("Each chapter needs at least 10 seconds including the last one")
    return starts, labels, length


def chapters(obj):
    times, labels, _ = parse_map(obj, True)
    return "\n".join(f"{clock(t)} {s}" for t, s in zip(times, labels))


def analyze(stream, sections=None, top=3):
    if top < 1:
        raise ValueError("top must be positive")
    reader = csv.reader(stream, strict=True)
    if next(reader, []) != ["second", "retained_pct"]:
        raise ValueError("Expected second,retained_pct")
    if sections is not None:
        times, labels, length = parse_map(sections)
    samples = []
    for row in reader:
        if len(row) != 2:
            raise ValueError(f"Bad CSV row {reader.line_num}")
        t, value = map(float, row)
        if not all(isfinite(x) and x >= 0 for x in (t, value)):
            raise ValueError("Time and retention must be finite and nonnegative")
        if samples and t <= samples[-1][0]:
            raise ValueError("Sample times must increase")
        if sections is not None and t > length:
            raise ValueError("Sample exceeds duration")
        samples.append((t, value))
    if len(samples) < 2:
        raise ValueError("Provide at least two samples")
    events = []
    for (a, x), (b, y) in zip(samples, samples[1:]):
        delta = y - x
        record = dict(start_s=a, end_s=b, gap_s=round(b-a, 5), change_pp=round(delta, 5),
                      pp_per_s=round(delta/(b-a), 5))
        if sections is not None:
            record["from_section"], record["to_section"] = [
                labels[bisect_right(times, t)-1] for t in (a, b)]
        events.append(record)
    ordered = sorted(events, key=lambda r: r["change_pp"])
    return {"samples": len(samples),
            "drops": [r for r in ordered if r["change_pp"] < 0][:top],
            "rises": [r for r in reversed(ordered) if r["change_pp"] > 0][:top],
            "note": "Adjacent observations only. Inspect the interval before inferring a reason."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="task", required=True)
    sub.add_parser("chapters").add_argument("file", type=Path)
    data = sub.add_parser("retention")
    data.add_argument("file", type=Path)
    data.add_argument("--beats", type=Path)
    data.add_argument("--top", type=int, default=3)
    args = parser.parse_args()
    try:
        if args.task == "chapters":
            print(chapters(json.loads(args.file.read_text(encoding="utf-8-sig"))))
        else:
            mapping = json.loads(args.beats.read_text(encoding="utf-8-sig")) if args.beats else None
            with args.file.open(encoding="utf-8-sig", newline="") as f:
                print(json.dumps(analyze(f, mapping, args.top), indent=2, allow_nan=False))
        return 0
    except (OSError, ValueError, TypeError, KeyError, csv.Error, OverflowError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
