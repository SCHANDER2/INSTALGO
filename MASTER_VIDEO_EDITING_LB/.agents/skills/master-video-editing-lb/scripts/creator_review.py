"""Review anonymized feedback and two comparable edits. Python 3.10+, offline."""
import argparse
import csv
import datetime
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys


def check(ok, message):
    if not ok:
        raise ValueError(message)


def label(x):
    check(isinstance(x, str) and x.strip() and len(x) <= 600, "Expected short text")
    return " ".join(x.split())


def number(x, positive=False, count=False):
    check(type(x) in (int, float, str), "Use a number")
    v = float(x)
    check(math.isfinite(v) and v >= 0 and (not positive or v > 0), "Check measurement range")
    check(not count or v.is_integer(), "Use whole counts")
    return int(v) if count else v


def title(x):
    check(isinstance(x, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", x), "Use a short anonymous ID")
    return x


def unique(obj, keys):
    check(set(obj) == set(keys.split()), "Expected fields " + keys)


def research(rows):
    seen = set()
    notes = []
    for row in rows:
        unique(row, "date source region observation adaptation")
        day = datetime.date.fromisoformat(row["date"])
        observation = {key: label(value) for key, value in row.items()}
        check((day, observation["source"]) not in seen, "Repeated reference")
        seen.add((day, observation["source"]))
        notes.append(observation)
    return notes


def retention(curve, runtime):
    if not curve:
        return []
    check(isinstance(curve, list) and len(curve) >= 2, "Use at least two retention samples")
    samples = []
    for point in curve:
        check(isinstance(point, list) and len(point) == 2, "Use pairs of seconds and percentages")
        at, pct = map(number, point)
        check(at <= runtime and (not samples or at > samples[-1][0]), "Retention time outside edit or unordered")
        samples.append((at, pct))
    return [dict(start=t, end=u, change_pp=round(y-x, 4))
            for (t, x), (u, y) in zip(samples, samples[1:])]


def snapshot(item, platform, length):
    required = set("variant post account audience hours duration_s source date".split())
    check(required <= set(item) <= required | {"avg_watch_s", "reach", "shares", "views", "curve"},
          "Check snapshot fields")
    v = title(item["variant"])
    duration = number(item["duration_s"], True)
    check(duration == length, "Runtime does not match the edit")
    datetime.date.fromisoformat(item["date"])
    context = (label(item["account"]), label(item["audience"]), number(item["hours"], True))
    info = dict(post=title(item["post"]), source=label(item["source"]), date=item["date"],
                hours=context[2], audience=context[1], account=context[0])
    if item.get("avg_watch_s") is not None:
        info["avg_watch_s"] = number(item["avg_watch_s"])
        info["watch_ratio_pct"] = round(100*info["avg_watch_s"]/length, 3)
    for k in ("reach", "views", "shares"):
        if item.get(k) is not None:
            info[k] = number(item[k], count=True)
    base = "reach" if platform == "instagram" else "views"
    if info.get(base) and "shares" in info:
        info["shares_per_1000_" + base] = round(1000*info["shares"]/info[base], 3)
    curve = retention(item.get("curve"), length)
    drops = [change for change in curve if change["change_pp"] < 0]
    if drops:
        info["largest_drop"] = min(drops, key=lambda d: d["change_pp"])
    if curve:
        info["retention_end_s"] = curve[-1]["end"]
    return v, context, info


def reactions(path, variants, duration):
    # Only count one response per viewer, theme and cut. Contradictions remain visible.
    answers = defaultdict(set)
    times = defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        table = csv.DictReader(stream, strict=True)
        check(table.fieldnames == ["variant", "viewer", "theme", "reaction", "second", "note"],
              "Use the exact viewer CSV header")
        for row in table:
            v = row["variant"]
            check(v in variants and None not in row, "Viewer row has a wrong cut or extra field")
            who = title(row["viewer"])
            theme = title(row["theme"]).lower()
            stance = row["reaction"]
            check(stance in {"liked", "disliked", "confused", "neutral"}, "Unknown reaction")
            label(row["note"])
            pair = (v, theme, who)
            answers[pair].add(stance)
            if row["second"] != "":
                second = number(row["second"])
                check(second < duration, "Viewer timestamp outside the edit")
                times[pair].add(second)
    by_theme = defaultdict(Counter)
    for (v, topic, who), choices in answers.items():
        by_theme[v, topic][next(iter(choices)) if len(choices) == 1 else "mixed"] += 1
    return {v: dict(viewers=len({who for cut, _, who in answers if cut == v}),
                    themes={topic: dict(counts) for (cut, topic), counts in sorted(by_theme.items()) if cut == v})
            for v in variants}, answers, times


def review(data, path):
    unique(data, "platform audience_interest research story experiment snapshots")
    platform = data["platform"]
    check(platform in ("instagram", "youtube"), "Choose instagram or youtube")
    story = data["story"]
    unique(story, "duration_s hooks payoff sound")
    length = number(story["duration_s"], True)
    hooks = story["hooks"]
    check(isinstance(hooks, dict) and len(hooks) == 2, "Supply exactly two hooks")
    cuts = [title(v) for v in hooks]
    check(len({v.casefold() for v in cuts}) == 2, "Use distinct cut IDs")
    check(len({label(h).casefold() for h in hooks.values()}) == 2, "Use different opening ideas")
    exp = data["experiment"]
    unique(exp, "change fixed primary next_test")
    rate = "shares_per_1000_" + ("reach" if platform == "instagram" else "views")
    primary = exp["primary"]
    check(primary in {"avg_watch_s", rate}, "Choose avg_watch_s or " + rate)
    output = dict(platform=platform, audience_interest=label(data["audience_interest"]),
                  research=research(data["research"]), cuts=cuts, hooks=hooks,
                  payoff=label(story["payoff"]), sound=label(story["sound"]),
                  experiment={k: label(x) for k, x in exp.items()})
    audience, answers, times = reactions(path, cuts, length)
    output["viewer_feedback"] = audience
    info, groups = {}, set()
    for item in data["snapshots"]:
        cut, group, record = snapshot(item, platform, length)
        check(cut in cuts and cut not in info, "Unknown or repeated snapshot")
        check(record["post"] not in {r["post"] for r in info.values()}, "One post cannot represent both cuts")
        groups.add(group)
        info[cut] = record
        if "largest_drop" in record:
            dip = record["largest_drop"]
            evidence = defaultdict(set)
            for key, values in times.items():
                v, theme, who = key
                if v == cut and len(answers[key]) == 1 and answers[key] & {"confused", "disliked"}:
                    if any(dip["start"] <= t <= dip["end"] for t in values):
                        evidence[theme].add(who)
            dip["critical_viewers_in_interval"] = {k: len(v) for k, v in sorted(evidence.items())}
    output["snapshots"] = info
    a, b = cuts
    changes = {}
    if len(groups) > 1:
        reason = "Hold comparison. Account, audience or measurement age differs."
    elif len(info) != 2:
        reason = "Await two measured posts. Preview feedback can guide a draft."
    else:
        for measure in ("avg_watch_s", rate, "watch_ratio_pct"):
            if all(measure in info[k] for k in cuts):
                changes[measure] = round(info[b][measure] - info[a][measure], 4)
        if primary not in changes:
            reason = "Primary measure unavailable. Keep both options open."
        elif not changes[primary]:
            reason = "Primary measure tied. Test a fresh opening."
        else:
            lead = b if changes[primary] > 0 else a
            reason = f"Retest {lead} on {primary}. Treat this as a directional result."
            if changes.get(rate, 0) * changes.get("avg_watch_s", 0) < 0:
                reason += " Watch time and sharing favor different cuts."
    output["second_minus_first"] = changes
    output["decision"] = reason
    output["next_edit"] = label(exp["next_test"])
    output["limits"] = ("Self-selected responses describe the sample. A time overlap cannot establish cause. "
                        "Watch ratio can exceed 100% on replay. Recheck publication and audience context.")
    return output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("brief", type=Path)
    cli.add_argument("viewers", type=Path)
    args = cli.parse_args()
    try:
        data = json.loads(args.brief.read_text(encoding="utf-8-sig"))
        print(json.dumps(review(data, args.viewers), indent=2, allow_nan=False))
        return 0
    except (KeyError, OSError, ValueError, TypeError, OverflowError, csv.Error) as e:
        print("Review error:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
