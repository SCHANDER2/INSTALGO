# MASTER_INSTA_CONTENT_LB

**Instagram Reels, carousels and Stories built around the moment that actually happened.**

One birthday candle, two different stories. One film opens on a wick that refuses to go out. The other watches the friend hiding a spare candle. The distinction is visible with sound off and all captions hidden.

## Review a real edit

Plan a Reel from a workshop question. Test the opening, group comments about the result and compare sharing against watch time.

Run the fictional example about a baking lesson from the root with Python 3.10+. The same review tool is available in all three repositories so each works on its own.

```sh
python .agents/skills/master-insta-content-lb/scripts/creator_review.py .agents/skills/master-insta-content-lb/assets/pilot.json .agents/skills/master-insta-content-lb/assets/viewers.csv
```

You should see a 0.6 second viewing gain, a lower share rate and two independent viewers flagging the same section. The report keeps mixed opinions visible and skips unmatched comparisons. No login or third-party packages are needed for this example.

[Research to revision](.agents/skills/master-insta-content-lb/references/creator-review.md) · [Study brief](.agents/skills/master-insta-content-lb/assets/pilot.json) · [Viewer feedback](.agents/skills/master-insta-content-lb/assets/viewers.csv) · [Learning log](.agents/skills/master-insta-content-lb/assets/learning-log.md)

## Use as a skill

Open the repository root in a client that reads project skills from `.agents/skills`. If your client uses a different skills directory, give it the complete [master-insta-content-lb](.agents/skills/master-insta-content-lb/) folder, including the supporting files. For a manual review, begin with [SKILL.md](.agents/skills/master-insta-content-lb/SKILL.md). Keep private inputs under an ignored `local/` directory or outside the repo. The examples use fictional material.

> $master-insta-content-lb Review these photos and clips. Pick the best take of each action. Build three distinct Reels, each with a different opening, payoff and sound cue. Use conversational Hinglish only when it adds something. No decorative text. Identify any missing shots.

## Try the tools

Run from the repository root with Python 3.10 or later. No external Python packages, account access or API key required.

```sh
python .agents/skills/master-insta-content-lb/scripts/insta.py audit .agents/skills/master-insta-content-lb/assets/album.json --strict
python .agents/skills/master-insta-content-lb/scripts/insta.py compare .agents/skills/master-insta-content-lb/assets/trials.csv
```

The sample album has two distinct openings. Change one starting source to match the other to see a warning. The sample comparison finds 6 more shares per 1,000 reached for the second opening and a 10 percentage point lower watch ratio. Decide which outcome matters before choosing what to test next.

| I want to | Read | Try |
| --- | --- | --- |
| Find the best opening, caption or cover | [Formats](.agents/skills/master-insta-content-lb/references/formats.md) | Compare a reaction, an action and a sound cue |
| Avoid ten copies of one Reel | [Album review](.agents/skills/master-insta-content-lb/references/album.md) | Populate [album.json](.agents/skills/master-insta-content-lb/assets/album.json) or use an album handoff from MASTER_VIDEO_EDITING_LB |
| Test a change against Insights | [Experiments](.agents/skills/master-insta-content-lb/references/experiments.md) | Fill [trials.csv](.agents/skills/master-insta-content-lb/assets/trials.csv) with comparable snapshots |
| Research a trend | [Field notes](.agents/skills/master-insta-content-lb/references/field-notes.md) | Record date, region, accessible examples and limits |

The utilities read supplied descriptions and numbers. They cannot see your camera roll, operate Instagram, publish a post or predict distribution. Use an editor to produce the actual master and inspect it before posting.

## Build on it

Run `python -m unittest discover -s tests -v` from the root. For creative changes use the [review cases](EVALS.md) as well. [Sources](SOURCES.md) separate research from project decisions. [Contributing](CONTRIBUTING.md) explains how to propose a change. The [MIT license](LICENSE) covers this project. Keep rights to media and third-party material separate.

## Combine the three repositories

Place MASTER_INSTA_CONTENT_LB, MASTER_YT_CONTENT_LB and MASTER_VIDEO_EDITING_LB side by side. Open `LB_STUDIO/WORKFLOW.md` inside MASTER_VIDEO_EDITING_LB to retain decisions and test revisions across the three projects. The review command above works on its own.
