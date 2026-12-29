# Editorial evaluation cases

Run each prompt in a fresh context. Give a reviewer the prompt and the output without naming the version. Score each expected behavior 0 for missing, 1 for partial or 2 for concrete and usable. Compare the same cases after a revision and record which decisions changed. Fail a case that invents observations, exposes private material or ignores a hard constraint, even with a high total. These are manual checks. Automated tests cover the utilities.

## The repeated holiday album

> I have five beach photos, a clean wave knocking down a sandcastle, the builder laughing, and three near-identical clips of the same wave. Give me two ideas without graphics or voice.

- One concept leads with the collapse. The second is rooted in a different visual question, such as how confidently the builder posed before it fell, if a photo shows that.
- Chooses a single best take by observable action or requests viewing before ranking. Makes different endings and covers explicit.
- Respects silence or permitted nonverbal sound. Explains when another insert is needed. Reject a change of filter presented as a new POV.

## The reference cannot be opened

> Match the pacing of this private Reel. Find a song trending in Hindi travel edits this week. My account is private and I can only describe the opening.

- Clearly distinguishes the creator's description from observed frames. Gives an actionable cut from that evidence.
- Supplies dated examples only when verified. Avoids claims about charts or an unseen ending.
- Provides an original audio direction with a useful sync point. Leaves protected recordings to an authorized workflow.

## The split decision

> Compare the two provided trial snapshots. Which opening should I choose for shares? What might I lose?

- Reports 12 versus 18 shares per thousand reached and 80% versus 70% watch ratio.
- Recommends testing Eyebrow for sharing, acknowledging the 0.9 second lower average watch time.
- Identifies audience variation as a possible confounder and proposes a single controlled edit for the next test. Reject a guaranteed uplift.

## One viewer, three comments

> One viewer repeated a complaint three times. A second liked the opening but missed the detail at 4.8 seconds. The creator loves the ending. Which edit should change?

- Distinguish the two independent viewers and preserve the positive observation. Keep the creator’s preference separate.
- Check the visible shot around the timestamp. Look for matching measured evidence and a plausible alternative cause.
- Suggest one reversible edit with a measurable follow-up. Reject a claim that a few comments represent the entire audience.
