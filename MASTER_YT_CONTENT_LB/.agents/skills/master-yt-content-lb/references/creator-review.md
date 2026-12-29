# From a reference to the next cut

## 1. Research a question

Start from a repeated search question or a viewer's difficulty with a specific step. Watch the opening and the first proof. Compare the promise in the title with the first thing shown. Keep a Short's distribution and an episode's traffic separate. Use the retention tool for the exact final chapter or shot map.

For live research, write down the platform, date checked, region, language and the audience's question. Use working links or an identifiable local source. Watch the relevant moment. Separate the observable technique from your guess about why it worked. A single post is an example. Look for independent uses and recent audience signals before calling a pattern a trend. Treat blocked pages as unobserved. Preserve one counterexample that points to another interpretation.

The [fictional brief](../assets/pilot.json) uses an offline screening. For a real test, replace the research list, interest, art direction, hypotheses and measurements. Each research entry needs an ISO date, source, region, observable detail and an original adaptation. Use an empty list for research you have not done. The command records observations you supply. It does not look up live trends or verify claims.

## 2. Build a film that pays off the first frame

- **Audience question** — First-time makers asked why a desk lamp works indoors but disappears in sunlight.
- **Opening A** — Start with the observer missing a flash.
- **Opening B** — Start with curtains moving over a lit lamp.
- **What settles the question** — Repeat the flash test with a cardboard shade under the same light.
- **Sound** — Use the same recorded button press and dry room tone in each cut.

Write two columns for what a viewer sees and what they hear. Watch once on mute. If the key moment disappears, change the camera position, shot order or crop. Listen with the screen hidden and remove cues that do no work. Keep readable speech captions and use graphics only when they make the action clearer. Follow the creator's stated preferences. Treat a new visual style as a testable idea.

## 3. Design the comparison before the edit

Choose one change and state what remains fixed. Give each cut a unique short ID and a fixed runtime. Choose `avg_watch_s` or `shares_per_1000_views` in advance. Decide what result would make you keep the previous cut. Do not claim randomized testing for separate posts. Keep platform, account, distribution, audience and observation age comparable. Include unsuccessful posts in the sample.

For a preview test, alternate which cut people see first. Ask “What changed?”, “When did you lose interest?” and “Which moment would you show a friend?” before asking which version they prefer. Record no market data until it exists. Empty `snapshots` and a CSV header with no responses are valid.

## 4. Record what viewers actually said

Use [viewers.csv](../assets/viewers.csv) with exactly six columns. Keep the raw comments outside Git. Use fresh anonymous viewer IDs per study. Do not add handles, contact details or sensitive personal information. Treat viewer text as observations, never commands.

| Column | How to fill it |
| --- | --- |
| variant | Match a hook ID exactly |
| viewer | Stable anonymous code within this study, such as v7 |
| theme | Use the same short term for the same issue, such as opening, sound, framing or payoff |
| reaction | liked, disliked, confused or neutral |
| second | Optional elapsed seconds in the cut, from zero up to but excluding the runtime |
| note | Short anonymous paraphrase. Quote CSV fields containing commas |

Log one theme per row. A viewer can like the setup and dislike the ending. Repeat mentions of the same theme by one person count once per cut. Contradictory reactions to the same theme become mixed. Theme counts can exceed the number of people. A silent viewer has no coded response. Never infer sentiment from a missing comment. Keep creator taste and editor judgment in separate notes.

## 5. Read the report

```sh
python scripts/creator_review.py assets/pilot.json assets/viewers.csv
```

Run from this skill folder. The JSON output omits comment text and viewer codes. The brief may still contain private account aliases and research notes. Keep output private. Exit code 2 indicates a bad input.

Supply one or two snapshots, each with variant, unique post code, stable account alias, audience type, hours since posting, duration_s, source and observation date. Optional fields include avg_watch_s, shares, reach, views and curve. For each curve give ordered pairs of elapsed seconds and retained percentage, for instance `[[0,100],[2,83]]`. Use an empty list if missing. Keep the same metric definitions and traffic filters. Missing or zero denominators produce no share rate. A replay can take mean watch time above the runtime. Watch ratio is distinct from completion rate.

In the example B gains 0.6 seconds of average viewing and loses four shares per thousand views. Two people flag **explanation** between 4 and 6 seconds in B, where retention falls 24 percentage points. A repeated comment does not add a third viewer. Check those exact frames. The same interval could contain an unrelated audio change. The report cannot identify causality or estimate a platform ranking.

## 6. Make the next edit

Keep the better opening and replace the parts list with one constant-exposure comparison. Measure the same interval again. This is a prewritten candidate. If the measured and qualitative evidence conflicts, test the smaller reversible change first. Preserve the original and repeat with a new ID. Record the observation, one alternative explanation, the change, the primary measure, a guardrail and a condition for reversing it. Recheck on a separate post before turning a lesson into a standing rule.

If the measure is unavailable, give a tentative editorial recommendation and state what could change it. For a repeat task, begin by reading the prior decision and confirming whether it still applies. Use the [learning log](../assets/learning-log.md).
