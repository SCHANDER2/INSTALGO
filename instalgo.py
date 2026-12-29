"""One command for the offline examples, a real review or the local studio."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MODULES = {
    "instagram": "MASTER_INSTA_CONTENT_LB",
    "youtube": "MASTER_YT_CONTENT_LB",
    "editing": "MASTER_VIDEO_EDITING_LB",
}


def skill(name):
    folder = MODULES[name]
    return ROOT / folder / ".agents" / "skills" / folder.lower().replace("_", "-")


def run(*parts, capture=False):
    result = subprocess.run([sys.executable, "-B", *map(str, parts)],
                            stdout=subprocess.PIPE if capture else None)
    if result.returncode:
        raise SystemExit(result.returncode)
    if capture:
        return json.loads(result.stdout)


def demo(name):
    home = skill(name)
    data = home / "assets"
    plan = json.loads((data / "pilot.json").read_text(encoding="utf-8"))
    report = run(home / "scripts" / "creator_review.py", data / "pilot.json",
                 data / "viewers.csv", capture=True)
    print(f"\n{name.upper()}  /  fictional example")
    print(plan["audience_interest"])
    for variant, hook in plan["story"]["hooks"].items():
        print(f"  {variant}  {hook}")
    print("Change:", plan["experiment"]["change"])
    for metric, value in report["second_minus_first"].items():
        print(f"  B minus A  {metric}  {value:+g}")
    for variant, details in report["snapshots"].items():
        drop = details.get("largest_drop")
        if drop:
            print(f'  {variant}  Check {drop["start"]:g}-{drop["end"]:g}s '
                  f'({drop["change_pp"]:+g} percentage points)')
            for theme, count in drop["critical_viewers_in_interval"].items():
                print(f"     {count} viewer(s) flagged {theme}")
    print(report["decision"])
    print("Next test from the brief:", report["next_edit"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    example = modes.add_parser("demo", help="Read fictional examples without creating files")
    example.add_argument("module", choices=[*MODULES, "all"], nargs="?", default="all")
    review = modes.add_parser("review", help="Analyze a local study and anonymous reactions")
    review.add_argument("module", choices=MODULES)
    review.add_argument("brief", type=Path)
    review.add_argument("viewers", type=Path)
    studio = modes.add_parser("studio", help="Forward a command to LB Studio")
    studio.add_argument("args", nargs=argparse.REMAINDER)
    modes.add_parser("check", help="Run all four test suites")
    args = parser.parse_args()
    if args.mode == "demo":
        for name in MODULES if args.module == "all" else [args.module]:
            demo(name)
    elif args.mode == "review":
        run(skill(args.module) / "scripts" / "creator_review.py", args.brief, args.viewers)
    else:
        options = ["check"] if args.mode == "check" else args.args or ["brief"]
        run(ROOT / MODULES["editing"] / "LB_STUDIO" / "studio.py", *options)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Check the input and project folders. {error}")
