# Send timing to the platform reviewers

Run from this skill folder with Python 3.10+. The [handoff script](../scripts/handoff.py) operates on plans without decoding media. Write outputs to fresh JSON paths in an existing private folder.

## Instagram album

Create [a post list](../assets/posts.json) in the common parent directory of your timelines. Each descriptor needs a unique id, timeline path, pov, payoff and audio description. The optional overlays field counts text events.

```sh
python scripts/handoff.py album project/posts.json project/album.json
```

The result goes into `insta.py audit`. Timings come from the ordered frames. Source IDs are short hashes of project-relative paths. Use a stable spelling for each file. A renamed copy gets a new code. Different excerpt ranges from one file share one code. The names and story text are still private. Review every pair before deciding to discard a cut.

## YouTube retention

```sh
python scripts/handoff.py beats project/timeline.json project/beats.json
```

The result goes into `youtube.py retention` as its `--beats` argument. Every shot purpose becomes a label and each first frame becomes elapsed seconds. Use single-line purposes. Supply a real normalized curve for this exact cut. A change across several shots needs manual review. Separate the short beat map from publishable whole-second chapters.

## Verify the tools locally

`python scripts/demo.py project-check` creates a new directory with diagnostic test patterns, synthetic room noise and a short sound burst. Check the 120-frame output. No original creative assets or account credentials are needed. Re-run with a fresh path.
