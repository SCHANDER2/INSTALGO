# MASTER_VIDEO_EDITING_LB

**Select takes, direct camera coverage, assemble an MP4 and inspect the delivered frames and sound.** Use it independently or alongside MASTER_INSTA_CONTENT_LB and MASTER_YT_CONTENT_LB.

## Review a real edit

Compare two camera positions. Check whether people lost sight of the handoff and use the result to recut the shot.

Run the fictional example about a relay handoff from the root with Python 3.10+. The same review tool is available in all three repositories so each works on its own.

```sh
python .agents/skills/master-video-editing-lb/scripts/creator_review.py .agents/skills/master-video-editing-lb/assets/pilot.json .agents/skills/master-video-editing-lb/assets/viewers.csv
```

You should see a 0.6 second viewing gain, a lower share rate and two independent viewers flagging the same section. The report keeps mixed opinions visible and skips unmatched comparisons. No login or third-party packages are needed for this example.

[Research to revision](.agents/skills/master-video-editing-lb/references/creator-review.md) · [Study brief](.agents/skills/master-video-editing-lb/assets/pilot.json) · [Viewer feedback](.agents/skills/master-video-editing-lb/assets/viewers.csv) · [Learning log](.agents/skills/master-video-editing-lb/assets/learning-log.md)

## Use as a skill

Open the repository root in a client that reads project skills from `.agents/skills`. If your client uses a different skills directory, give it the complete [master-video-editing-lb](.agents/skills/master-video-editing-lb/) folder, including the supporting files. For a manual review, begin with [SKILL.md](.agents/skills/master-video-editing-lb/SKILL.md). Keep private inputs under an ignored `local/` directory or outside the repo. The examples use fictional material.

> $master-video-editing-lb Review every take in this local folder. Keep the whole group visible through the handoff. Select the clearest action, mix my replacement narration, preserve a clean ending and export a vertical MP4. Tell me which takes you rejected and why.

## Run a four-second project

All commands below start at the repository root. The utilities use Python 3.10+ with no external Python packages. The first command runs without media or FFmpeg. For the demo, render and QC commands use an existing FFmpeg with libx264, AAC and the standard audio and video filters, either on PATH or through `LB_FFMPEG`. The demo also uses lavfi. No media is downloaded.

```sh
python .agents/skills/master-video-editing-lb/scripts/cut.py plan .agents/skills/master-video-editing-lb/assets/timeline.json
python .agents/skills/master-video-editing-lb/scripts/demo.py local/demo
python .agents/skills/master-video-editing-lb/scripts/cut.py qc local/demo/preview.mp4
```

The plan is a fictional lamp reveal. The demo substitutes generated patterns and noise for the media. It creates a fresh `local/demo` containing editable sources, `timeline.json` and a 360 × 640 test movie with 120 frames. Expect a possible freeze warning over the intentional end card. Use a new directory to repeat the demo.

## Make an edit

1. Read [shot choices](.agents/skills/master-video-editing-lb/references/shots.md) and [sound design](.agents/skills/master-video-editing-lb/references/sound.md). Keep a private log of what you actually viewed.
2. Create `local/job/media`. Put your authorized copies there. Save a working copy of [timeline.json](.agents/skills/master-video-editing-lb/assets/timeline.json) in `local/job`. Replace all example values. **The renderer drops source audio.** Put narration, ambience and other cleared tracks in the audio list.
3. Use the [timeline contract](.agents/skills/master-video-editing-lb/references/timeline.md) to check ranges and crops. Then run these commands.

```sh
python .agents/skills/master-video-editing-lb/scripts/inventory.py local/job/media
python .agents/skills/master-video-editing-lb/scripts/cut.py plan local/job/timeline.json --check-files
python .agents/skills/master-video-editing-lb/scripts/cut.py render local/job/timeline.json local/job/cut-v1.mp4
```

Review sound cues, joins and phone framing on the encoded file. Render makes hard cuts in SDR, fits or crops shots, changes speed and mixes separate audio. Use a dedicated editor for stabilization, captions, HDR or animated tracking. [Field notes](.agents/skills/master-video-editing-lb/references/field-notes.md) cover references and permissions.

## Pass timings to the other tools

Run these after the demo. The commands write new JSON files and require no sibling repository.

```sh
python .agents/skills/master-video-editing-lb/scripts/handoff.py album .agents/skills/master-video-editing-lb/assets/posts.json local/demo/album.json
python .agents/skills/master-video-editing-lb/scripts/handoff.py beats local/demo/timeline.json local/demo/beats.json
```

- **Instagram.** Use a copy of [posts.json](.agents/skills/master-video-editing-lb/assets/posts.json) containing one descriptor per timeline. The timeline paths must be under the descriptor directory. Feed the resulting file to `insta.py audit`. Source codes group the same relative path, including disjoint ranges. Copies under different names need manual reconciliation. Review all descriptive text before sharing.
- **YouTube.** Supply the result of `beats` to `youtube.py retention` with `--beats`. Use a normalized retention curve for the same video. The beat file describes shots down to fractional seconds. Choose separate, useful chapters for a public description.

## Build on it

Run `python -m unittest discover -s tests -v` from the root. For creative changes use the [review cases](EVALS.md) as well. [Sources](SOURCES.md) separate research from project decisions. [Contributing](CONTRIBUTING.md) explains how to propose a change. The [MIT license](LICENSE) covers this project. Keep rights to media and third-party material separate. When FFmpeg is unavailable the integration tests are skipped.

## Combine the three repositories

Place MASTER_INSTA_CONTENT_LB, MASTER_YT_CONTENT_LB and MASTER_VIDEO_EDITING_LB side by side. Use the [studio guide](LB_STUDIO/WORKFLOW.md) to start a project, align viewer feedback with a cut and feed decisions into the next brief. From this root run `python -B LB_STUDIO/studio.py brief`. Run `python -B LB_STUDIO/studio.py check` to test the complete set. The review command above works on its own.
