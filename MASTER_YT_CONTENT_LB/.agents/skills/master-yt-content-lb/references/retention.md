# Read a retention curve without inventing certainty

Use [YouTube Studio definitions](https://support.google.com/youtubecreatorstudio/answer/12220281) for current metrics. On Shorts, separate the decision to stay past the opening from the fraction watched by those who stayed. On a long video compare title and thumbnail expectations with the early section people actually saw. A graph alone cannot reveal motives.

## Input contract

Use UTF-8 CSV with exactly `second,retained_pct` and at least two ordered rows as in [the sample](../assets/curve.csv). Normalize an export into elapsed seconds and percentages first. Convert 0.68 to 68 when the source is a fraction. If the time axis is relative, multiply the fraction by the known video duration. Do not guess units. Replays can lift a point above 100. Omitted rows remain unobserved. Keep the original export private.

`python scripts/youtube.py retention assets/curve.csv --beats assets/chapters.json --top 3` reports changes in percentage points between adjacent samples and their rates per second. It labels the section on each end of an interval. Rate is sensitive to sparse or noisy data, so the tool sorts by total change and also shows the gap. It never interpolates frames.

Check the matching scene before giving advice. A dip around a title card suggests comparing a cut with the title removed. A spike around wiring might be interest or confusion. Check the resolution and labels. An old video with a changed traffic source may not be comparable with a recent one. Record a counter-explanation and one follow-up decision.

## Chapter output

The [chapter input](../assets/chapters.json) also serves as a section map. For a long video's manual chapters the helper checks the first timestamp at zero, at least three named chapters and ten seconds for each including the last, per [YouTube chapter guidance](https://support.google.com/youtube/answer/9884579). It uses whole seconds and prints copyable timestamps. Retention mapping can use shorter sections and fewer labels. The channel and video must still be eligible for chapters.

For analysis only, the optional editing skill can export shot purposes as section labels. Supply that JSON via `--beats`. It preserves fractional start times. Match the curve to the exact same cut before comparing.
