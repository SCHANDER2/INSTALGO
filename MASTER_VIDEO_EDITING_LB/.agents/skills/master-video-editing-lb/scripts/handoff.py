"""Turn approved edit timelines into Instagram album or YouTube beat JSON."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import cut


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def beats(edit):
    # These are analytical beats. Public chapters have separate timing rules.
    return dict(duration_s=edit["frames"]/edit["fps"],
                sections=[dict(start=row["first"]/edit["fps"], title=row["purpose"].strip())
                          for row in edit["edits"]])


def album(path):
    items = read(path)
    cut.require(isinstance(items, list) and items, "Provide a nonempty list of post descriptors")
    result = []
    used = set()
    root = path.resolve().parent
    for obj in items:
        cut.fields(obj, "id timeline pov payoff audio overlays")
        summary = {}
        for key in ("id", "pov", "payoff", "audio"):
            cut.require(isinstance(obj[key], str) and obj[key].strip(), "Missing " + key)
            summary[key] = " ".join(obj[key].split())
        identifier = summary["id"].casefold()
        cut.require(identifier not in used, "Duplicate post id")
        used.add(identifier)
        if "overlays" in obj:
            summary["overlays"] = cut.num(obj["overlays"], 0, 100000, True)
        source = cut.local(root, obj["timeline"], {".json"}, True)
        edit = cut.plan(read(source), source.parent)
        shots = []
        for row in edit["edits"]:
            key = (source.parent / row["file"]).resolve().relative_to(root).as_posix()
            code = hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]
            shots.append(dict(source=code, seconds=(row["stop"]-row["first"])/edit["fps"]))
        result.append(dict(summary, shots=shots))
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("format", choices=["beats", "album"])
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    try:
        if args.format == "album":
            data = album(args.input)
        else:
            data = beats(cut.plan(read(args.input), args.input.resolve().parent))
        cut.require(args.output.suffix.lower() == ".json", "Choose a fresh .json file")
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(data, f, indent=2, allow_nan=False)
            f.write("\n")
        return 0
    except (OSError, ValueError, OverflowError, TypeError, KeyError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
