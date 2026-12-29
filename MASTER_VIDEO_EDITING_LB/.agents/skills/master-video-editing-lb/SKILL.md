---
name: master-video-editing-lb
description: Select takes, plan or perform frame-counted video editing, choose camera angles, reframe portrait or landscape footage, design sound and voice-over, and check an exported video. Use for editing photos into movies, slow motion, shot lists, mix problems or delivery checks. Use a platform specialist for channel strategy. Use for anonymous viewer feedback and evidence-based revisions.
---

# Video Editing LB

Keep the requested moment intact. Name the action or emotional change the viewer must be able to see. Treat source selection, sound, delivery and review as separate decisions. Never overwrite originals.

1. **Inspect.** Read [field notes](references/field-notes.md) for media rights and the scope of review. For large local folders run `python scripts/inventory.py path/to/media` from this directory. Reconcile unreadable files and duplicates. A file hash establishes identical bytes only. View every relevant take and log source timecodes in seconds before selecting.
2. **Direct.** Use [shots and movement](references/shots.md) to decide what stays in frame, choose takes and build transitions from action. If planning a shoot, provide the exact positions, eyelines, timing, spare coverage and a practical fallback. For existing footage, distinguish supported changes from reshoots.
3. **Listen.** Read [sound and voice](references/sound.md). Record the intended contribution of each track. Honour muted source or replacement voice requests. Obtain an actual authorized recording or generate original narration when available. Identify missing recordings. Never claim a proposed line is a recorded voice.
4. **Assemble.** Follow the [timeline and delivery guide](references/timeline.md) with the [example timeline](assets/timeline.json) for simple SDR edits. Write a new project file next to a private media directory. Run `python scripts/cut.py plan project/timeline.json --check-files` before rendering. Use a suitable existing editor for other operations. Do not imply an unexecuted effect.
5. **Check.** Inspect the actual movie for frame count, crop, motion, sound, readability and the ending. Play each join at real speed and scrub it. Distinguish intentional holds from broken video. Flag any checks that could not be performed. Deliver the requested cut, summary of creative decisions, and unresolved issues. Provide the timeline for revision when useful.

For critique alone, give the highest-impact change at an observed timestamp and describe the expected improvement. For an executable request, deliver the edited media when the sources and tools allow it.

For platform review, export shot timings using [handoff](references/handoff.md). Keep source paths and viewer data private. Use [the local demo](scripts/demo.py) only to test the pipeline with generated patterns.

## Learn from a published edit

Follow [the creator review](references/creator-review.md) for trend research, comparative cuts, audience comments and next-edit decisions on footage and final video cuts. Before changing a prior edit, read its private learning log. Distinguish viewer likes and dislikes from the creator’s preferences. Use [the study brief](assets/pilot.json) and [anonymous viewer rows](assets/viewers.csv) with `python scripts/creator_review.py assets/pilot.json assets/viewers.csv` from this folder. Use the actual study files when available. Test one change, state what could overturn the result and update the private log.
