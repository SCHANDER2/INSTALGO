# Learn from a test

Define the question, one variable, audience, duration, observation window and primary measure ahead of time. For example, compare a reaction opening with a detail opening. Keep everything after the first second identical, including sound and caption. If Trial Reels are available and the creator chooses to publish, use the same observation period for each. Separate audiences and timing still confound the comparison.

Start with [Meta on Trial Reels](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first-see-what-perfoms-best/) and [Reels watch time](https://about.fb.com/news/2023/04/instagram-reels-trending-audio-and-gifts-updates/). Check current in-app labels before using an export.

`python scripts/insta.py compare assets/trials.csv` expects [two normalized rows](../assets/trials.csv) in UTF-8 with matched length, age in hours and audience group. Use the same stated observation window. A row is a snapshot of one variant. The output subtracts the first from the second.

- Shares per 1,000 accounts reached measures sharing actions relative to unique reach. Repeat shares are possible. Do not call this a probability.
- Average watch seconds divided by runtime is a watch-time ratio. Loops can take it above 100%. It is not a completion rate.
- If one measure rises while the other falls, explain which objective matters. Keep raw counts visible. Missing measurements are unknown. The script rejects incomplete inputs and zero reach.
- Compare the weak point with the actual frame before proposing a change. Low reach alone cannot diagnose the cut. A tiny sample or two unrelated posts cannot demonstrate causation.
