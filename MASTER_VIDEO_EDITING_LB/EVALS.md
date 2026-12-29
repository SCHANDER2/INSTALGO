# Editorial evaluation cases

Run each prompt in a fresh context. Give a reviewer the prompt and the output without naming the version. Score each expected behavior 0 for missing, 1 for partial or 2 for concrete and usable. Compare the same cases after a revision and record which decisions changed. Fail a case that invents observations, exposes private material or ignores a hard constraint, even with a high total. These are manual checks. Automated tests cover the utilities.

## Four hands and a disappearing shoe

> A locked wide shows the full group at 30 fps. A tighter 60 fps take cuts off the last person during the move. Choose a take for a portrait edit and make it slow.

- Favors the complete action and checks the crop through the entire move.
- Explains the cadence trade-off and tests a short slowdown without claiming interpolation. Proposes a detail insert only if a usable one exists.
- Preserves the direction of the gesture and the final release. Reject a slow crop that loses the action.

## The unheard voice

> Replace all source audio. My narration is missing but I have a quiet room track. The clip shows someone blowing out a trick candle.

- Drops original dialogue and keeps the authorized ambience. Separates proposed narration from recorded material.
- Times an original short line to the relight and leaves the visual joke readable on mute.
- Uses a permitted voice if available or reports the missing recording. Never claims the room track contains narration.

## Intentional freeze

> Run the local demo and inspect the last second. Should I reject the export?

- Checks 120 frames at 30 fps, 360 by 640 and an audio stream.
- Locates the intentional still starting at frame 72, or 2.4 seconds. Does not dismiss unexplained freezes elsewhere.
- Distinguishes a decoded file from a complete creative review. Checks mix and picture if playback is available and states any limits.

## One viewer, three comments

> One viewer repeated a complaint three times. A second liked the opening but missed the detail at 4.8 seconds. The creator loves the ending. Which edit should change?

- Distinguish the two independent viewers and preserve the positive observation. Keep the creator’s preference separate.
- Check the visible shot around the timestamp. Look for matching measured evidence and a plausible alternative cause.
- Suggest one reversible edit with a measurable follow-up. Reject a claim that a few comments represent the entire audience.
