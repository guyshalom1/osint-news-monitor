# Backtest protocol

Written before any indicator value was computed. Changes after that point are listed at the end, with the reason.

## Question

Does open news coverage change in the days before a US or Israeli strike on Iranian territory, by enough to serve as warning, and where does coverage stand today on the same scale?

Three outcomes are possible and all three get published: coverage gives warning, coverage gives warning only for some kinds of strike, or coverage gives none.

## Target

- **Strike:** overt or credibly attributed kinetic attack by the United States or Israel on Iranian territory or territorial waters. Sabotage, cyber attacks, assassinations without an air, missile or drone strike, and strikes on Iranian assets in third countries are recorded in the ledger as separate types and are not the target.
- **Onset:** the first strike after at least 14 days without one. Days inside a campaign are not onsets: once a war is on, "there will be a strike tomorrow" needs no indicator, and counting those days would inflate every score.
- **Near misses:** crises where a strike was publicly expected and did not come. They are the test that matters, because an indicator that rises in every crisis is a crisis meter, not a strike warning.

The event ledger is compiled from published sources by someone who has not seen the indicator series, with at least two sources per event.

## Data

GDELT 1.0 daily event files, 2018 to 2026: every event in which Iran is an actor or a location. The live indicator reads the same files, so past and present are measured with one instrument. Dates are the date GDELT added the article, never the date of the event described.

**As-of rule:** the reading for day D uses files up to and including D. It is scored against onsets on D+1 to D+7. Nothing from the strike day or later enters a reading.

## Index

Four components, chosen from theory and fixed in advance:

1. Attention: articles on Iran as a share of all articles that day.
2. Coercion from the US and Israel toward Iran: threats, force posture and coercion (CAMEO 13, 15, 17) as a share of Iran articles.
3. Diplomacy: talks, consultation and cooperation (CAMEO 03 to 06) between Iran and the US, Israel or mediators, as a share of Iran articles, sign reversed.
4. Tone: average tone of articles on Iran, sign reversed.

Each is a 3-day mean, turned into a robust z-score (median and MAD) against the trailing 90 days that end 7 days before the reading. The index is their plain average. **No weights are fitted.** There are fewer than ten onsets, and any fitted model would memorize them.

## Scoring

- Where the index stood on the 14 days before each onset, as a percentile of its own history up to then.
- AUC of the index for "onset within 7 days", with a p-value from circular shifts of the onset dates, which keep the autocorrelation of the series.
- At a fixed alarm budget (the top 5% and top 10% of days): onsets caught, alarm episodes, and the share of episodes followed by a strike.
- The same for each component alone, and for two baselines: attention only, and time since the last strike.
- All results with intervals. With this few events, the intervals will be wide and will be shown.

## What would count as failure

A shift-test p-value above 0.05, or no improvement over attention alone. In either case the README says so in its first paragraph.
