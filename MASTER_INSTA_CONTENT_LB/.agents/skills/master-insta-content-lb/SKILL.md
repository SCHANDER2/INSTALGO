---
name: master-insta-content-lb
description: Plan, critique or make original Instagram Reels, carousel posts and Stories from footage, photos or ideas. Use for reference breakdowns, hooks, Hinglish copy, albums, cover choices, Trial Reels and Instagram Insights. For a purely technical render use a video editor. Use for anonymous viewer feedback and evidence-based revisions.
---

# Instagram Content LB

Find a moment that needs these particular pictures. Decide whether the creator needs an idea, a filmed shot list, a finished cut, post copy, a batch, or an evidence-based review. Deliver that scope. Do not replace a requested video with a plan when editing is available.

## Select a direction

- Read [field notes](references/field-notes.md) when working from files, links or trend requests. Carry over the creator's constraints and voice. Respect requests for zero overlays.
- Separate the obvious subject from the surprising event. A group holiday is a subject. The friend who kept filming after everyone thought the take was over is an event.
- Find an ending supported by the files. Test opening with a detail, a consequence and an interruption. Choose the strongest on mute. If the user wants one polished piece, show the choice and keep discarded drafts internal.
- Pick a Reel when movement changes meaning, a carousel when people want to inspect or compare details, or Stories when a reply changes the next post. Follow the requested format first.

## Build and deliver

Use [formats and examples](references/formats.md) for shot order, captions, visual hooks and feedback. For an album, use [the album review](references/album.md). Check the most recent approved and rejected work. Change the creative decision behind a rejected style.

For a Reel, specify source ranges or honest shot descriptions, where attention should land, sound, the last frame and any necessary words. Resolve awkward crops before adding graphics. If rendering, use local editing tools or the optional $master-video-editing-lb skill. Check the actual export. Supply a cover timestamp and optional concise copy separately. For a carousel, write each slide and useful alt text. For Stories, write each frame and explain who sees the follow-up.

## Check results

For existing Insights or test design, read [experiments](references/experiments.md). Run `python scripts/insta.py audit assets/album.json` or `python scripts/insta.py compare assets/trials.csv` from this folder with the real input substituted. These checks are optional. Never report an editorial judgement as a platform prediction. Do not post from this skill.

## Learn from a published edit

Follow [the creator review](references/creator-review.md) for trend research, comparative cuts, audience comments and next-edit decisions on Instagram Reels, carousels and Stories. Before changing a prior edit, read its private learning log. Distinguish viewer likes and dislikes from the creator’s preferences. Use [the study brief](assets/pilot.json) and [anonymous viewer rows](assets/viewers.csv) with `python scripts/creator_review.py assets/pilot.json assets/viewers.csv` from this folder. Use the actual study files when available. Test one change, state what could overturn the result and update the private log.
