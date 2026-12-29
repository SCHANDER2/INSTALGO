# INSTALGO

**Which second would you change in your next cut?**  
Plan a Reel, Short or episode. Compare two edits. Find the moment where viewing changed and check what people said about it.

> A runner gives the baton back. The wide shot shows why. The close-up makes the handoff feel faster but hides the other runner. Which shot should open the film, and which one belongs at the turn?

Start with the [relay example](MASTER_VIDEO_EDITING_LB/.agents/skills/master-video-editing-lb/references/creator-review.md) or pick a toolkit.

| Toolkit | What you can do | First exercise |
| --- | --- | --- |
| [Instagram](MASTER_INSTA_CONTENT_LB/) | Plan Reels, Stories and carousels. Check an album for repeated openings and compare shares per 1,000 accounts reached. | [Give two cuts different points of view](MASTER_INSTA_CONTENT_LB/.agents/skills/master-insta-content-lb/references/album.md) |
| [YouTube](MASTER_YT_CONTENT_LB/) | Write a Short or episode, plan the title and thumbnail, check chapters and map retention changes to scenes. | [Find a moment worth replaying](MASTER_YT_CONTENT_LB/.agents/skills/master-yt-content-lb/references/retention.md) |
| [Video editing](MASTER_VIDEO_EDITING_LB/) | Select takes, frame the action, plan sound, render a vertical MP4 and inspect the result. | [Design a shot sequence](MASTER_VIDEO_EDITING_LB/.agents/skills/master-video-editing-lb/references/shots.md) |

## Try a review in one minute

Download the project with **Code → Download ZIP** and extract it. Open a terminal in the folder that contains `instalgo.py`. The examples run offline with Python 3.10+ and its standard library. Only video processing needs an existing FFmpeg installation.

```sh
python instalgo.py demo instagram
python instalgo.py demo youtube
python instalgo.py demo editing
```

In the fictional bread tutorial, the reaction opening earns **0.6 seconds more viewing** but **four fewer shares per 1,000 reached**. Two viewers miss the comparison between seconds 4 and 6. Watch that section before changing the opening again. A useful next test holds the bread in frame longer and shortens the camera pan by the same amount.

## Make a real cut

1. **Research.** Write down one audience question. Record the date, region, reference and the exact moment you observed. Look for independent examples and a counterexample before calling something a trend.
2. **Create.** Choose a first frame, a payoff and one sound that matters. Watch on mute. If the scene needs a sentence to explain a missed gesture, try a wider take. Keep accessibility captions.
3. **Test.** Change one thing. Give A and B separate IDs. Pick a primary measure and one outcome you want to protect. Match the audience, runtime and hours since posting.
4. **Collect feedback.** Ask viewers what changed and where they lost interest. Log the time and a short paraphrase with an anonymous ID. Keep positive, negative and conflicting reactions.
5. **Review.** Compare watch time, sharing and the relevant retention interval. Distinguish reach from views. Separate uploads give directional evidence. A dip alone cannot tell you why someone left.
6. **Improve.** Save one change and the evidence that would make you reverse it. Recheck on another post before making it a default.

Use the [private studio guide](MASTER_VIDEO_EDITING_LB/LB_STUDIO/WORKFLOW.md) to keep an edit history. These commands create a local project and bring its decision into the next brief.

```sh
python instalgo.py studio new relay "The return pass" A B
python instalgo.py studio feedback relay "The hand left the frame" "Try a wide shot on the return"
python instalgo.py studio brief
```

For a standalone study, copy the [example brief](MASTER_INSTA_CONTENT_LB/.agents/skills/master-insta-content-lb/assets/pilot.json) and [viewer CSV](MASTER_INSTA_CONTENT_LB/.agents/skills/master-insta-content-lb/assets/viewers.csv) to a private `local/` folder. Replace all example content. Use an empty snapshots list and a header-only CSV for missing evidence. See the [field guide](MASTER_INSTA_CONTENT_LB/.agents/skills/master-insta-content-lb/references/creator-review.md) for input definitions.

```sh
python instalgo.py review instagram local/study.json local/viewers.csv
```

Supply your own measurements from Insights or Studio. INSTALGO does not sign in, collect live trends, post, or predict platform rankings. Keep footage, exports, comments and account identifiers outside public commits.

## Use with a creative assistant

Open an individual toolkit as the project root, or give a compatible client the complete folder containing its SKILL.md. Start manually with [Instagram](MASTER_INSTA_CONTENT_LB/.agents/skills/master-insta-content-lb/SKILL.md), [YouTube](MASTER_YT_CONTENT_LB/.agents/skills/master-yt-content-lb/SKILL.md) or [Editing](MASTER_VIDEO_EDITING_LB/.agents/skills/master-video-editing-lb/SKILL.md). Run each toolkit's own README commands from inside that toolkit.

> Inspect every take. Give me two openings that still feel different when muted and stripped of decorative text. Name the exact cut point, what the viewer learns, what stays fixed, and the one signal that would change your choice.

## Improve the tools

Run `python instalgo.py check` to test all three toolkits and the studio. Media tests need FFmpeg on PATH or in `LB_FFMPEG`. Each toolkit includes its own evaluation cases, sources and contribution notes. Share a minimal fictional example, expected behaviour and a test with a proposed change. Keep the real feedback private.

[MIT license](LICENSE) · [Instagram sources](MASTER_INSTA_CONTENT_LB/SOURCES.md) · [YouTube sources](MASTER_YT_CONTENT_LB/SOURCES.md) · [Editing sources](MASTER_VIDEO_EDITING_LB/SOURCES.md)
