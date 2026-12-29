# MASTER_YT_CONTENT_LB

**Shape YouTube Shorts and longer episodes around a question you can answer on screen.**

A doorbell that flashes a lamp works perfectly until someone opens the curtains. The Short follows the missed flash to a small fix. The episode shows why it failed and tests whether the fix holds up. The sample files show how to compare those editorial decisions with audience data.

## Review a real edit

Use a viewer question to test the opening of a demonstration. Locate the biggest retention drop and inspect matching feedback.

Run the fictional example about a daylight prototype test from the root with Python 3.10+. The same review tool is available in all three repositories so each works on its own.

```sh
python .agents/skills/master-yt-content-lb/scripts/creator_review.py .agents/skills/master-yt-content-lb/assets/pilot.json .agents/skills/master-yt-content-lb/assets/viewers.csv
```

You should see a 0.6 second viewing gain, a lower share rate and two independent viewers flagging the same section. The report keeps mixed opinions visible and skips unmatched comparisons. No login or third-party packages are needed for this example.

[Research to revision](.agents/skills/master-yt-content-lb/references/creator-review.md) · [Study brief](.agents/skills/master-yt-content-lb/assets/pilot.json) · [Viewer feedback](.agents/skills/master-yt-content-lb/assets/viewers.csv) · [Learning log](.agents/skills/master-yt-content-lb/assets/learning-log.md)

## Use as a skill

Open the repository root in a client that reads project skills from `.agents/skills`. If your client uses a different skills directory, give it the complete [master-yt-content-lb](.agents/skills/master-yt-content-lb/) folder, including the supporting files. For a manual review, begin with [SKILL.md](.agents/skills/master-yt-content-lb/SKILL.md). Keep private inputs under an ignored `local/` directory or outside the repo. The examples use fictional material.

> $master-yt-content-lb Turn a failed daylight test and a successful repeat into a 16-second Short and an episode outline. Give each its own first picture. Show what proves the title and flag missing evidence. Keep the successful test in the Short.

## Try the tools

From the root, use Python 3.10+ with the standard library. No account access or API key is needed.

```sh
python .agents/skills/master-yt-content-lb/scripts/youtube.py chapters .agents/skills/master-yt-content-lb/assets/chapters.json
python .agents/skills/master-yt-content-lb/scripts/youtube.py retention .agents/skills/master-yt-content-lb/assets/curve.csv --beats .agents/skills/master-yt-content-lb/assets/chapters.json --top 3
```

The first command prints five copyable chapter labels. The second locates an 18 percentage point drop between 17 s and 21 s. The next step is to watch that interval. A shot of someone reading a parts list might be losing attention. A confusing jump in the explanation could cause the same pattern.

| Work | Starting point |
| --- | --- |
| Plan a Short or episode | [Worked story and timed shots](.agents/skills/master-yt-content-lb/references/stories.md) |
| Write a title and choose its visual proof | [Packaging](.agents/skills/master-yt-content-lb/references/packaging.md) |
| Review an export from Studio | [Metrics and limitations](.agents/skills/master-yt-content-lb/references/retention.md), [curve.csv](.agents/skills/master-yt-content-lb/assets/curve.csv) |
| Publish useful timestamps | [Example chapters](.agents/skills/master-yt-content-lb/assets/chapters.json) |
| Compare references or check media | [Field notes](.agents/skills/master-yt-content-lb/references/field-notes.md) |

`--beats` accepts fractional seconds, including the beat file from MASTER_VIDEO_EDITING_LB. Use separate whole-second editorial sections for published chapters. The utility does not fetch Studio data, infer audience motives, publish a video or promise recommendations.

## Build on it

Run `python -m unittest discover -s tests -v` from the root. For creative changes use the [review cases](EVALS.md) as well. [Sources](SOURCES.md) separate research from project decisions. [Contributing](CONTRIBUTING.md) explains how to propose a change. The [MIT license](LICENSE) covers this project. Keep rights to media and third-party material separate.

## Combine the three repositories

Place MASTER_INSTA_CONTENT_LB, MASTER_YT_CONTENT_LB and MASTER_VIDEO_EDITING_LB side by side. Open `LB_STUDIO/WORKFLOW.md` inside MASTER_VIDEO_EDITING_LB to retain decisions and test revisions across the three projects. The review command above works on its own.
