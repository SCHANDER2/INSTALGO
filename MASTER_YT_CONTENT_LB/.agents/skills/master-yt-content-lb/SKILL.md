---
name: master-yt-content-lb
description: Develop and review YouTube Shorts, long-form videos, titles and thumbnails, episode outlines, chapters, scripts and retention data. Use when adapting a story to YouTube or diagnosing a specific drop in YouTube Studio. Route purely technical editing to a video editor. Use for anonymous viewer feedback and evidence-based revisions.
---

# YouTube Content LB

Start with the question a viewer can answer by the end, the audience's existing knowledge and the strongest available proof. Preserve the user's actual brief. If a video is requested and editing is available, execute the edit and check the file. For a script, supply usable words and shot directions. Avoid padding a focused request with an entire channel strategy.

Read [field notes](references/field-notes.md) for footage, reference, permissions and trend work. If a competitor example is unavailable, identify the missing evidence. Do not invent its timing, analytics or comments.

## Choose the path

- **Shorts** — Open on an observable change or unresolved result. Try the first picture without speech. Trace one clear question through its resolution. Test the last second against a clean ending and a loop. Cut whichever version hides the answer. Use [story craft](references/stories.md).
- **Long form** — Match the opening evidence to the title and thumbnail. Give each section a job, one new fact or complication, a visual and a handoff. Establish what actually happened before writing suspense. Choose chapters after the final cut.
- **Packaging** — Use [packaging](references/packaging.md) for title and thumbnail pairs. Produce materially different promises only when all are supported. If the request is both formats, give the Short a complete small result and leave a deeper question for the episode.
- **Measurement** — Read [retention](references/retention.md). Use `python scripts/youtube.py retention assets/curve.csv --beats assets/chapters.json` from this directory for normalized data. Inspect the underlying edit near each candidate change. State hypotheses separately from measurement.
- **Chapters** — Use `python scripts/youtube.py chapters assets/chapters.json` with the real edit's duration and sections. For short pieces, prefer an ordinary beat list.

For an edit handoff, give verified source IDs and usable time ranges, ordered visual actions, narration, audio cues and the promised payoff. Use the optional $master-video-editing-lb skill or local editing tools. Never claim that a script or storyboard is a finished render.

## Learn from a published edit

Follow [the creator review](references/creator-review.md) for trend research, comparative cuts, audience comments and next-edit decisions on YouTube Shorts and long videos. Before changing a prior edit, read its private learning log. Distinguish viewer likes and dislikes from the creator’s preferences. Use [the study brief](assets/pilot.json) and [anonymous viewer rows](assets/viewers.csv) with `python scripts/creator_review.py assets/pilot.json assets/viewers.csv` from this folder. Use the actual study files when available. Test one change, state what could overturn the result and update the private log.
