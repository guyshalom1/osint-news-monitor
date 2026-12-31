# Backtest protocol

Fixed before any indicator value was computed. The first version is commit `757bd9f`; this version adds the changes that came out of a design review, also before computation. The backtest is **retrospective**: the author knew the history of 2018 to 2026 when choosing the components. Only the forward log (last section) is a true test.

## Question

Does open news coverage change in the days before a US or Israeli strike on Iranian territory, by enough to serve as warning, and where does coverage stand today on the same scale?

Three outcomes are possible and all three get published: coverage gives warning, coverage gives warning only for some kinds of strike, or coverage gives none.

## Target

- **Strike:** an air, missile or drone attack on Iranian territory (land, including islands), claimed by or credibly attributed to the United States or Israel. Maritime incidents, sabotage, cyber attacks, assassinations by other means, and strikes on Iranian assets in third countries are recorded in the ledger as separate types and are not the target.
- **Onset:** the first strike after at least 14 days without one, stored as a UTC timestamp. Days inside a campaign are not onsets: once a war is on, "there will be a strike tomorrow" needs no indicator. A 30-day gap is reported as a sensitivity check.
- **Near miss:** a period in which at least two major outlets reported a US or Israeli strike on Iran as imminent or under active decision, with no strike in the following 14 days. Near misses are the test that matters: an indicator that rises in every crisis is a crisis meter, not a strike warning.

The ledger is compiled from published sources by someone who has not seen the indicator series, with at least two sources per strike. The list is frozen in git before the scores are computed.

## Data

GDELT 1.0 daily event files, 2018 to 2026: every event in which Iran is an actor or a location. The live indicator reads the same files, so past and present are measured with one instrument. Counts are distinct article URLs, because one article can yield 90 event rows.

**Gaps.** No files exist for 2025-06-14 to 2025-07-01, 2022-11-10 and 2023-03-23. Files under 35% of the median size of the surrounding 28 days are treated as missing. A missing day is never a zero.

**As-of rule.** The file for day D is published on the morning of D+1. The reading for D is therefore stamped **D+1 07:00 UTC** and scored only against onsets after that moment, up to 7 days later.

## Index

Four components, chosen from theory and fixed in advance:

1. **Attention:** events involving Iran as a share of all events that day.
2. **Coercion:** articles in which the US or Israel threatens, shows force to or coerces Iran (CAMEO 13, 15, 17, without 172, administrative sanctions), as a share of Iran articles.
3. **Talks:** articles on talks or cooperation (CAMEO 03 to 06) between Iran and the US, Israel or a mediator, as a share of Iran articles, sign reversed. The sign is a guess: talks can also be the deadline itself. It is not changed afterwards, whatever the result.
4. **Tone:** average tone of articles on Iran, sign reversed.

Each is a 3-day mean (at least 2 valid days), turned into a robust z-score (median and MAD, clipped at 5) against the last 90 valid days that end 7 days before the reading. Days inside a campaign and the 14 days after it are left out of the baseline; otherwise war days raise the bar and the next build-up looks calm. At least 60 baseline days are required. The index is the plain average of the four. **No weights are fitted:** with this few onsets a fitted model would memorize them.

Beside the index, the raw attention level is shown as a percentile since 2018. If the two disagree, the output says so.

100 random coercion articles, away from onsets, are labeled by hand. If fewer than 60% are about the US or Israel pressuring Iran, the component is dropped from the index and reported separately.

## Scoring

- **Primary test:** AUC of the index for "onset within 7 days", outside campaigns, with a p-value from circular shifts of the onset dates, which keep the autocorrelation of the series.
- **Lead result in plain counts:** at an alarm budget of 10% of days, how many of the onsets were caught, how many alarm episodes there were, and how many were followed by a strike, with exact intervals.
- **Onsets against near misses:** the peak index in the 7 days before each, every case shown. If they overlap, the finding is "crisis meter".
- **Baselines:** attention alone, and days since the last strike or near miss.
- **Exploratory:** each component alone, shifts within era, the 30-day gap, leaving out one onset at a time.
- The smallest AUC this many onsets could detect is stated next to the result. A null result means "not detectable with this few events", not "no signal".

## What would count as failure

A primary p-value above 0.05, or no improvement over attention alone, or onsets that cannot be told from near misses. In any of these cases the README says so in its first paragraph on the indicator.

## Wording

The output never says "probability of a strike", "predicts", "imminent" or "no strike expected", and never shows a red and green gauge. It says where coverage stands, what followed past readings at that level, in counts, and that a low reading is not reassurance.

## Forward log

Every live reading is appended with its timestamp to a log that is committed normally and never rewritten. It is the only evidence that will not be retrospective.
