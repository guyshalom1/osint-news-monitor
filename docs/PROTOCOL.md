# Backtest protocol

> **Note, 2 January 2027.** These rules were written when there had been two wars, and they stay as written. A third opened on 1 January 2027 at about 22:10 UTC. See [the last section](#the-third-war-added-on-2-january-2027).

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

Four candidate components, chosen from theory and fixed in advance:

1. **Attention:** events involving Iran as a share of all events that day.
2. **Coercion:** articles in which the US or Israel threatens, shows force to or coerces Iran (CAMEO 13, 15, 17, without 172, administrative sanctions), as a share of Iran articles.
3. **Talks:** articles on talks or cooperation (CAMEO 03 to 06) between Iran and the US, Israel or a mediator, as a share of Iran articles, sign reversed. The sign is a guess: talks can also be the deadline itself. It is not changed afterwards, whatever the result.
4. **Tone:** average tone of articles on Iran, sign reversed.

Each is a 3-day mean (at least 2 valid days), turned into a robust z-score (median and MAD, clipped at 5) against the last 90 valid days that end 7 days before the reading. Days inside a campaign and the 14 days after it are left out of the baseline; otherwise war days raise the bar and the next build-up looks calm. At least 60 baseline days are required. The index is the plain average of the components. **No weights are fitted:** with this few onsets a fitted model would memorize them.

Beside the index, the raw attention level is shown as a percentile since 2018. If the two disagree, the output says so.

100 random coercion articles, away from onsets, are labeled one by one. If fewer than 60% are about the US or Israel pressuring Iran, the component is dropped from the index and reported separately.

**Outcome of the check, before scoring:** 14 of 100 (`history/coercion_labels.csv`). CAMEO 173 (arrest and detention) and 130 (generic threat) mostly catch prisoner swaps, trials and third-party news. The component is dropped. **The index has three components: attention, talks, tone.**

## The two round openers

The owner's question is about the strike that opens a round, not the next strike in a running one. Two rounds of war have been fought: they opened on **2025-06-12 23:45 UTC** (Israel) and **2026-02-28 06:15 UTC** (US and Israel). These two cases lead the report. For each: the index and its parts on every one of the 30 days before, where the last usable reading ranked among all earlier readings, and what else was publicly visible (the indications matrix), next to the crises that did not end in a strike. Two cases are a documented comparison, not a statistic, and no p-value is given for them. The nine onsets below are the supporting test.

## Frozen event list

`history/events.csv`, committed before scoring.

- **Onsets scored (9):** S04, S05, S06, S07, S09, S10, S11, S18, S23.
- **Sensitivity:** adding S01 and S03, small unclaimed drones. In the main run, readings whose window touches S01, S03 or 1 to 14 February 2022 (S02, date disputed) are left out: neither positives nor clean negatives.
- **Near misses scored (5), with the date a strike was expected:** N01 2019-06-20, N02 2020-01-08, N06 2025-05-28, N07 2026-01-14, N08 2026-04-21. N06 is also reported without, since S07 came 16 days later. N08 falls in the aftermath of a war.
- **Shown, not scored:** N04 and N05 (waits that ended in S05 and S06), N09, N11.
- **Scoring ends with the reading stamped 2026-08-30 07:00 UTC.** From September 2026, NBC, the Wall Street Journal and the New York Times reported undisclosed US strikes on the Iranian coast, so no later day can be labeled quiet. No autumn onset is scored. **Today's reading is therefore outside the conditions the backtest was scored on**, and the output says so.
- **Not covered:** the periods 2018 to 2020 and July 2025 to February 2026 were searched for strikes, not swept month by month. Unexplained blasts in July and August 2025 were not credibly attributed.

## Scoring

- **Primary test:** AUC of the index for "onset within 7 days", outside campaigns, with a p-value from circular shifts of the onset dates, which keep the autocorrelation of the series. Only days on which an onset was possible are scored: not during a campaign, nor while the whole 7-day window lies within 14 days of the last strike.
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

Its target is defined now, because low-level strikes may be going on unannounced: **a multi-site strike on Iranian land, acknowledged by the United States or Israel, on a named date.**

## Second hypothesis, added after the first result

The index above was scored once and failed (`docs/BACKTEST.md`). This section was written after that and before the new measure was computed, so it is **exploratory**: the same events are used twice, and a good result here would be a hypothesis for the forward log, not a finding.

Idea: before a strike, tone and volume may say nothing, while reports of *preparation* do. The measure is the share of Iran articles whose URL text mentions a drawdown (evacuation, embassy departures, travel warnings), airspace (closures, suspended flights) or force movement (carriers, bombers, refueling tankers, THAAD and Patriot deployments, troop buildup). The word list is `PREPARATION` in `osint_monitor/gdelt_events.py`. It follows the rows of the indications matrix, was written in one pass, and is not tuned. English-language URLs only. Same baseline, same scored days, same tests, same failure rule.

## Third test: elimination, and other wars

Written after the first two results. The owner's idea: two wars are too few to learn a warning from, but 58 false alarms are not too few to learn noise from.

**Step one, already seen when this was written.** Reading the 58 false alarms showed that most had nothing to do with a strike. A narrower sign was defined, **official staff out**: articles whose URL says that a government moves diplomats, embassy staff or dependents out, or closes a mission (`staff_out` in `osint_monitor/theaters.py`). The alarm level is set only on days before the first war, as the level that rings at most once a year. On Iran it rang in 9 episodes instead of 60 and before both wars. The definition was written by someone who knew how both wars began, so on Iran alone this proves little.

**Step two, fixed here before computing it.** The same definition and the same rule, unchanged, are applied to theaters it was not built on:

| Theater | Opening scored |
|---|---|
| Ukraine | 24 February 2022, Russian invasion |
| Venezuela | 3 January 2026, US strikes and capture of Maduro |
| Lebanon | 23 September 2024, Israeli air campaign |
| Azerbaijan and Armenia | 27 September 2020, second Karabakh war |
| Pakistan | 26 February 2019, Indian air strike; 7 May 2025, Indian strikes |
| Yemen | 11 January 2024, US and UK strikes; 15 March 2025, US campaign |
| Cuba | first US strikes of December 2026 |
| Taiwan, South Korea, Ethiopia | none: false alarms only |

For each theater: articles in which the country is an actor or a location; the share of them that match, as a 3-day mean; an alarm level that rings at most once a year on days before that theater's first opening (all days where there was none); a hit if a reading published in the 7 days before the opening is at that level. A 30-day window is reported as well. Theaters with under 20 articles a day on the median are reported as too thin.

**What would count as failure:** hits in fewer than half of the openings outside Iran. Then the sign is a feature of how the two Iran wars began, not a general one, and the README says so.

**Outcome:** 1 of 9 openings outside Iran in the 7-day window. The test failed. See [BACKTEST.md](BACKTEST.md).

## The third war, added on 2 January 2027

The United States and Israel opened a third war on **2027-01-01 at about 22:10 UTC** (S39 in the ledger). How it is handled:

- **The scored results do not change.** Scoring ended on 30 August 2026, before this war, and the counts are still for nine onsets and two wars. Adding the new case after seeing it would mix a frozen test with a later one.
- **It is shown next to them**, in every table and chart, marked "not scored".
- **It is not an onset by the 14-day rule**, because low-level strikes were reported until 30 December. It is the opening of a broad war, which is the question of this project, so it is listed by name.
- **It is the first case in the forward log.** The log's target, a multi-site strike acknowledged by the United States or Israel on a named date, was met on 1 January. The last reading before it was written at 19:56 UTC and was not alarmed.
- **War days stay out of the baseline** until the war ends. In the ledger its end is "ongoing".

Results: [THIRD_WAR.md](THIRD_WAR.md).
