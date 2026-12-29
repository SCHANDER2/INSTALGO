"""Audit an Instagram slate or compare two matched snapshots. Python 3.10+."""
import argparse
import csv
import json
import math
import sys
from itertools import combinations
from pathlib import Path


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected a nonempty text field")
    return " ".join(value.split())


def numeric(v, positive=False):
    if isinstance(v, bool) or not isinstance(v, (float, int, str)):
        raise ValueError("Expected a numeric field")
    n = float(v)
    if not math.isfinite(n) or n < 0 or (positive and n == 0):
        raise ValueError("Check the range of the measurement")
    return n


def audit(items):
    if not isinstance(items, list) or not items:
        raise ValueError("Use a nonempty list of post plans")
    records, warnings, used = {}, [], set()
    for row in items:
        if not isinstance(row, dict):
            raise ValueError("Each plan must be an object")
        key = label(row["id"])
        if key.casefold() in used:
            raise ValueError(f"Duplicate post id {key}")
        used.add(key.casefold())
        shots = row["shots"]
        if not isinstance(shots, list) or not shots or not all(isinstance(s, dict) for s in shots):
            raise ValueError(f"{key} needs an ordered shot list")
        ids = [label(s["source"]) for s in shots]
        duration = math.fsum(numeric(s["seconds"], True) for s in shots)
        count = row.get("overlays")
        if count is not None and (type(count) is not int or count < 0):
            raise ValueError("overlays counts text events")
        records[key] = dict(first=ids[0], last=ids[-1], sources=sorted(set(ids)),
                            duration_s=round(duration, 3), overlays=count,
                            **{k: label(row[k]) for k in ("pov", "payoff", "audio")})
    for (a, x), (b, y) in combinations(records.items(), 2):
        flags = [k for k in ("first", "last", "pov", "payoff", "audio")
                 if x[k].casefold() == y[k].casefold()]
        u, v = [{name.casefold() for name in row["sources"]} for row in (x, y)]
        ratio = len(u & v) / len(u | v)
        if ratio >= 0.6:
            flags.append("shared selects")
        if flags:
            warnings.append(dict(pair=[a, b], review=flags, overlap=round(ratio, 3)))
    return dict(posts=records, warnings=warnings, basis="IDs and supplied descriptions only")


def compare(rows):
    if len(rows) != 2:
        raise ValueError("Provide exactly two snapshots")
    results = []
    for row in rows:
        if None in row:
            raise ValueError("Unexpected extra column")
        reach = int(row["reach"])
        shares = int(row["shares"])
        if reach <= 0 or shares < 0:
            raise ValueError("Reach must be positive and shares nonnegative")
        seconds = numeric(row["duration_s"], True)
        watch = numeric(row["avg_watch_s"])
        results.append(dict(variant=label(row["variant"]), audience=label(row["audience"]),
                            duration_s=seconds, hours=numeric(row["hours"], True),
                            reach=reach, shares=shares, avg_watch_s=watch,
                            shares_per_1000=1000 * shares / reach,
                            watch_ratio_pct=100 * watch / seconds))
    a, b = results
    if a["variant"].casefold() == b["variant"].casefold():
        raise ValueError("Name two distinct variants")
    for key in ("audience", "duration_s", "hours"):
        if a[key] != b[key]:
            raise ValueError(f"Unmatched {key}. Compare like with like")
    diff = {k: round(b[k]-a[k], 4) for k in ("shares_per_1000", "avg_watch_s", "watch_ratio_pct")}
    return dict(snapshots=results, second_minus_first=diff,
                note="Watch delta is in percentage points. Descriptive only. Replays can exceed 100%.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["audit", "compare"])
    parser.add_argument("file", type=Path)
    parser.add_argument("--strict", action="store_true", help="Return 1 on audit warnings")
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf-8-sig", newline="") as f:
            if args.task == "audit":
                report = audit(json.load(f))
            else:
                table = csv.DictReader(f, strict=True)
                if not table.fieldnames or len(set(table.fieldnames)) != len(table.fieldnames):
                    raise ValueError("Missing or repeated header")
                report = compare(list(table))
        print(json.dumps(report, indent=2, allow_nan=False))
        return int(args.strict and bool(report.get("warnings")))
    except (OSError, ValueError, KeyError, TypeError, OverflowError, csv.Error) as e:
        print(f"Input error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
