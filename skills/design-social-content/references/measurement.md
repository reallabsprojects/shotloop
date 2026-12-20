# From raw observations to a defensible decision

## Match the question to the measurement

- Discovery → non-follower reach, unique reach or source-specific impressions. Share of non-follower reach needs matching numerator and denominator. Watch next for delivery quality.
- Stopping → use platform-reported initial hold or Stayed to watch for swipe feeds. For registered thumbnail impressions, use native CTR by traffic source. Never divide all views by impressions to reconstruct a thumbnail CTR.
- Keeping → use native average duration (AVD), average percentage viewed (APV), completion and the retention curve, each on its documented population. APV can exceed 100% on repeated viewing. It does not measure the fraction of people who finish. Preserve absolute seconds too. Compare similar durations because [duration itself affects observable watch time](https://arxiv.org/abs/2406.07932).
- Transmission → distinguish DMs sent, all shares, public reposts, saves, and forwards. Report the exact field and per 1,000 reached accounts when reach exists. If only plays exist, label the different denominator, never compare these rates with each other. Event counts are not unique people. A view spike without shares may be recommendation traffic. Do not infer a cascade from total views.
- Action → choose one agreed conversion event. Track link visits, attributed sign-ups, installs or sales separately. Use source-specific links or codes and a stated attribution window when possible. Events per 100 clicks require matched eligible clicks. Never infer that every post-period sale came from a post.
- Community → define a useful response first, e.g. a reproducible bug report with a version and steps. Count consistently using a disclosed sample. Omit private names, contact details, account identifiers, tokens and sensitive links.

## Pitfalls worth checking first

- [Shorts public plays changed in 2025](https://support.google.com/youtube/answer/10059070/get-started-with-youtube-shorts?hl=en-GB). [Current YouTube definitions](https://support.google.com/youtube/answer/12220281) distinguish starts, co-view estimates, engaged views excluding loops, stayed-to-watch and averages based on the engaged population. Check the report date and export labels before combining periods. Do not derive swipe behavior or audience size from the public total.
- [YouTube spikes and dips](https://support.google.com/youtube/answer/9314415?co=GENIE.Platform%3DDesktop&hl=en) can mean replay, confusion, sharing, skipping or leaving. Inspect the scene and audio at that exact timestamp, plus adjacent shots. Use matched comments or follow-up data to separate explanations. A static script alone supports only a forecast about risk.
- Exclude promotions, collaborations, reposts, different windows and audience shifts from a baseline unless explicitly matched. Use the same account, surface, language, audience, duration band, objective, traffic source and metric definitions. Select earlier comparisons by a consistent rule before viewing results. Retain poor performers. Disclose coverage and exclusions. If all you have are successful examples, call out selection bias.
- For a screenshot, read visible labels, units, interval, timezone and totals first. Treat cropped, rounded or ambiguous numbers as approximate or unavailable. Never expand 1.2K into an exact count or invent unseen data. When metrics are missing, give a useful qualitative diagnosis and say which single missing measurement would change it.

## Optional calculator

Use Python 3.9+ from the installed skill directory. Convert a copy of the input into UTF-8 CSV, TSV or semicolon-separated text. Read as data only. Keep the original unchanged. Use anonymous labels, one row per distinct post and measurement window. Supply the following header subset.

```csv
account,platform,surface,distribution,window,cohort,post_id,role,reach,sends,avg_watch_s
A,Instagram,Reels,organic,48h,fa-demo-12s,v1,baseline,1000,9,6.2
A,Instagram,Reels,organic,48h,fa-demo-12s,v2,baseline,2000,22,6.6
A,Instagram,Reels,organic,48h,fa-demo-12s,v3,target,1500,18,6.1
```

- Require all eight fields through role and at least one metric. Match the first six exactly. Encode other comparison constraints in cohort. Use the same window since publication, not just the same calendar dates. Set role to baseline or target. Keep a mixed-source post as one unit unless the attribution is explicitly split. If comparability cannot be established, assign distinct cohorts and skip lift claims.
- Accept counts named views, engaged_views, reach, impressions, shares, sends, saves, likes, forwards, replies, clicks, conversions, follows, nonfollower_reach, completions, eligible_starts. For completion use only full plays and starts with compatible definitions. Enter seconds as duration_s and avg_watch_s. Enter native percentages as stayed_pct, avg_viewed_pct, ctr_pct, completion_pct, hold_pct. Use percentage points (42 for 42%), a dot or Persian decimal separator, and blank for unavailable. Keep legitimate zeroes. Do not map all comments to replies or all shares to sends.
- Run `python3 scripts/compare.py normalized.csv`. Read JSON from stdout. For each target show the useful raw counts and one or two relevant metrics, the median of individual matched post values, their observed range and valid n for each metric. Deltas are absolute, so 8% to 10% gives +2 percentage points. Never report relative improvement on a zero baseline. Do not present min–max as a confidence interval. A zero denominator omits that ratio. Report mismatched populations and missingness where they affect the finding. Do not expose the entire JSON unless requested.
- In the synthetic example, sends per 1,000 reached are 9, 11 and 12. The reference median is 10. The new post is +2 per 1,000 while average watch falls 0.3 s. Two examples are too few to establish a reliable change. No p-value or causal claim follows.

## Decision procedure

1. Locate the first weak stage against matched references, conditional on the goal. High impressions but low qualified clicks suggests a promise/audience test. Strong choice but an early dip suggests checking whether the opening delivers. Good viewing with little sharing suggests testing a reusable result for one recipient. Good click volume with weak conversion suggests verifying the destination, offer and tracking before recutting. Name a plausible alternative (e.g. broader reach or source mix).
2. Write the hypothesis, exact A and B, what stays fixed, primary metric, guardrail, window since exposure, minimum useful difference and decision rule before the test. Decide the threshold from the business need or historic variation. State any provisional choice. Choose a sample or precision target if randomization is possible. Avoid checking repeatedly until a winner appears.
3. Prefer a native randomized test if eligible. [YouTube title/thumbnail tests](https://support.google.com/youtube/answer/16391400?hl=en) use watch time share. A native inconclusive result stays inconclusive. [Instagram trials](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first-see-what-perfoms-best), alternating uploads and two different days are observational unless assignment is verified. For those, use repeated matched pairs, rotate order and list confounders. Compare similar content without repeatedly spamming near-duplicates. Never claim statistical confidence from the post medians alone.
4. Keep a change only if the pre-set improvement repeats or the controlled result supports it, with no material guardrail harm. Reverse on harm. Otherwise label uncertain, preserve the current version and name the next measurement or replicate. Note denominator sizes even when differences look large. If no data exist, supply a logging plan and no benchmark masquerading as a norm.
