# LB Studio

The three repositories in the workspace are the source of creative guidance and working tools. Use this private studio for each new brief, revision and feedback cycle. Project IDs and cut IDs use letters, digits, hyphens or underscores. Use a fresh ID when an edit changes.

## Start here

Place all three named repositories side by side. Run from the MASTER_VIDEO_EDITING_LB root with Python 3.10 or later. The review tools use the standard library. For editing and full video tests, set `LB_FFMPEG` to a trusted, existing FFmpeg executable or use FFmpeg on PATH.

```sh
python -B LB_STUDIO/studio.py brief
python -B LB_STUDIO/studio.py check
```

The brief reads actual local evidence, the most recent decisions, and the active cuts. A missing value stays unknown. No posting, scheduled polling, background uploads or account changes take place. Reading a dashboard requires a separately accessible account.

## Work on the next video

1. Pick a project ID. For example, `python -B LB_STUDIO/studio.py new fog "Morning in the hills" A B`. Place authorized copies under `LB_STUDIO/private/fog/media`. To work on just one draft, specify only A.
2. Run the video repository's `inventory.py` on the media folder. Keep file IDs, take groups, allowed audio and actual review status. Review clips directly. Inspect unsupported media separately. The inventory count is about files.
3. Apply the appropriate platform instructions to the actual footage. Agree on one moment, hook, payoff and sound. If testing, change one decision and write down the key measure before looking at data. Keep different formats separate.
4. Save a timeline named after each variant, such as `A.json` and `B.json` beside the media directory. Follow the editing repo's `assets/timeline.json`. A `posts.json` list using the editing repo's format enables the Instagram audit. Run `python -B LB_STUDIO/studio.py review fog` to check local files and export beats. A high overlap is expected for a controlled opening test.
5. Use the editing repo's `cut.py render` on each timeline to a fresh output path under `LB_STUDIO/out`. Inspect the rendered result, including sound and the last second. Check flags against planned stills. Keep each upload ID attached to the exact cut.

## Close the loop

- For direct feedback use `python -B LB_STUDIO/studio.py feedback fog "The ending was rushed" "Hold the reaction two beats longer"`. Use `--origin editor` for editorial opinions or `--origin measurement` to log a decision supported by an actual report. Keep creator constraints ahead of speculative trends.
- For feedback from viewers use the study command below. For measured rows, export your platform data into the documented local fields.
- Import a saved record with `python -B LB_STUDIO/studio.py import fog path/to/record.json`. Re-importing an identical record is safe. Use `brief` to see the result. Corrections should be identified as such in the next decision. Preserve the original report privately.
- On Instagram, compare only same account, same audience type, same window and length. Separate posts at different times are directional observations. On YouTube, match the elapsed-second curve to that exact edit. A drop across a change suggests a section to inspect. It cannot explain why a viewer left.
- Make one explicit next-cut decision from the evidence. Record what could disprove it. Generalize into the public repos only after repeatable improvements or clear workflow bugs. Replace private examples with synthetic test cases. Run the suite before distributing a revision.

## Bring viewer reactions into the next brief

Copy the relevant skill's `assets/pilot.json` into your private project as `study.json`. Replace all sample details including the runtime, cut IDs and measurements. Use an empty snapshots array when unpublished. Fill `viewers.csv` beside it, following the exact header of `assets/viewers.csv`. Use anonymous IDs and short paraphrases. Do not confuse the creator's opinion with viewer evidence.

```sh
python -B LB_STUDIO/studio.py study fog LB_STUDIO/private/fog/study.json viewers
python -B LB_STUDIO/studio.py brief
```

The importer matches the cut IDs and durations to the beat maps created by review. It stores grouped reactions and the study in a private revision. The final argument is the CSV stem without an extension. An identical rerun is skipped. A changed CSV creates a separate record. Inspect the flagged interval, record one change in the feedback log and repeat the measurement on the next edit.

Only the scripts, guide and synthetic tests belong in a reusable project. Keep the workspace, private account snapshots, footage, review page, exports and feedback out of public remotes.
