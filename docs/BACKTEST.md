# Does the news see a war with Iran coming?

Results of the backtest defined in [PROTOCOL.md](PROTOCOL.md). The rules, the event list and the scored days were committed before the scores (`5d48a91`). `osint-monitor backtest` reproduces every number here from `history/`.

**Update, 2 January 2027.** A third war opened on 1 January 2027. It came after scoring ended, so it is not in the counts on this page; where the text says "both wars" it means June 2025 and February 2026. Neither measure rang before the third: reports of preparation were at the 8th percentile and general coverage at the 83rd, below its alarm level. Details: [THIRD_WAR.md](THIRD_WAR.md).

## Answer

**Following open media is not enough to know that a war is about to open.** Three measures were tried. Two failed on Iran, and the third looked promising there and failed on other wars.

**General coverage** (volume, tone and talks, the index chosen in advance) was no better than chance at telling the week before a strike from any other week: AUC 0.46, 1 of 9 strikes caught, 42 false alarms.

**Reports of preparation** (evacuations, force movements, airspace) rang before both wars, and in 58 other episodes: AUC 0.52, a coin flip. Scored on the two wars alone it reaches 0.63, still inside chance (p = 0.23). The word list was written knowing how both wars began, so its two hits are partly built in.

The honest use of the second measure is to tell an analyst when to look. Two wars could not support a percentage or a date for a third, and the third opened without this alarm.

![Before three wars and now](strike_watch.png)

## The run-ups

**June 2025.** Israel struck on 12 June at about 23:45 UTC. Until 10 June there were 0 to 9 preparation articles a day in the GDELT file, almost none of them about a strike on Iran. On 11 June there were 43, led by the order to move non-essential staff out of the Baghdad embassy. That file was public on 12 June at 07:00 UTC, about 17 hours before the first strike. US-Iran talks were on the calendar for 15 June. The warning was one day of coverage and essentially one story.

**February 2026.** The US and Israel struck on 28 February at 06:15 UTC. Preparation reports were elevated on and off from 11 January, through the crisis over the killing of protesters. The last episode began on 13 February with 116 articles, when a second carrier was ordered to the region. It continued through the 10 to 15 day ultimatum (19 February), the order to leave the Beirut embassy (23 February) and the departure of staff from Israel (27 February). The start date depends on how episodes are grouped: with a 10-day gap instead of 7 there is one episode, beginning 48 days before the war, instead of a false alarm followed by a hit.

**January 2027, not scored.** The US and Israel struck on 1 January at about 22:10 UTC. In the last 30 days preparation reports stayed between 0% and 5% of articles on Iran and never reached the alarm level. US carriers, tankers and fighters were already in the region, so there was little new deployment to report. General coverage was raised in the last days of December without ringing in the live log.

**The composite read ordinary before the first two wars, for different reasons.** In June 2025 volume and tone were near normal. In February 2026 Iran's share of coverage was in the top 5% since 2018, but record coverage of talks cancelled it out in the average. The three months with the highest share of articles on talks are February 2026, April 2025 and May 2025: talks were on the calendar before both wars. This does not show that talks are a bad sign, see the next paragraph.

**A peak in talks may be the attempt to prevent a war.** A quick look, made after the results and not scored: in the 30 days before both wars the share of articles on talks was at the 96th and 99th percentile since 2018. Before the five crises that ended without a strike it was at the 74th, 61st, 98th, 37th and 88th. So most of those crises did not end behind an unusual peak in talks. The exception is May 2025, when Trump held Israel back because of the talks, and war came two weeks later: there talks delayed it. Counted the other way, talks peaked 6 times since 2018 and a war opened within 60 days of 2 of them. These numbers cannot say whether talks prevented anything, because nobody knows what would have happened without them.

**Near misses do not separate either.** Three of the five crises that ended without a strike were loud (+2.0 to +3.0) and two were not (May 2025, April 2026). One of the loud ones, January 2026, came six weeks before a war.

<!-- cases:start -->
| Case | What followed | Coverage through | Preparation share | Preparation | General |
|---|---|---|---|---|---|
| June 2025 war | war | 2025-06-11 | 4.3% | +3.9 | +0.2 |
| 2026 war | war | 2026-02-26 | 6.2% | +2.6 | -0.5 |
| January 2027 war | war, not scored | 2026-12-31 | 0.6% | -1.0 | +0.9 |
| June 2019, strike called off | no strike | 2019-06-19 | 7.3% | +3.7 | +2.0 |
| January 2020, after Soleimani | no strike | 2020-01-07 | 6.2% | +4.7 | +2.1 |
| May 2025, Trump holds Israel back | no strike | 2025-05-27 | 0.5% | -0.9 | -1.1 |
| January 2026, protest crisis | no strike | 2026-01-13 | 3.1% | +4.0 | +3.0 |
| April 2026, truce deadline | no strike | 2026-04-20 | 1.0% | -0.7 | +1.1 |
| Isfahan, drone workshop | strike, no war | 2023-01-27 | 1.2% | +0.4 | -0.6 |
| Isfahan, air-defense radar | strike, no war | 2024-04-17 | 1.5% | -0.1 | +1.4 |
| October 2024 strikes | strike, no war | 2024-10-24 | 2.2% | -0.1 | -0.4 |
| Hormuz coast, May 2026 | strike, no war | 2026-05-06 | 3.1% | +0.7 | +0.7 |
| Bandar Abbas, May 2026 | strike, no war | 2026-05-24 | 2.2% | -0.1 | -0.3 |
| Sirik and Qeshm, June 2026 | strike, no war | 2026-06-25 | 1.8% | -0.3 | -0.5 |
| Larak Island, August 2026 | strike, no war | 2026-08-29 | 2.0% | -0.4 | -0.5 |
<!-- cases:end -->

The 2026 war sits just below the alarm level (+2.9) in this table because it shows the last reading; the alarm rang earlier that week.

"Preparation" and "General" are distances from a 90-day peacetime baseline, in robust standard deviations. Each row is the last reading that was public before the strike or the expected date.

## A narrower sign, and why it is not a rule

Two wars are too few to learn a warning from, so the third test started from the false alarms. Most of the 58 had nothing to do with a strike: evacuated Syrian towns, French companies leaving Iran, Iranian warships in Brazil, the evacuation of Kabul. Removing that noise left one narrow sign, **official staff out**: reports that a government moves diplomats, embassy staff or dependents out. Its alarm level was set only on days before June 2025. On the scored days it rang in 9 episodes instead of 60, before both wars and 7 other times.

That looked like a finding. The protocol then required the same definition and the same rule to work on wars it was not built on, with failure set in advance at fewer than half.

<!-- theaters:start -->
| Theater | Opening | Rang in the week before | In the month before | Alarms, 2018 to 2026 |
|---|---|---|---|---|
| Iran | June 2025 | yes | yes | 10 |
| Iran | February 2026 | yes | yes | 10 |
| Ukraine | February 2022 | yes | yes | 8 |
| Lebanon | September 2024 | no | yes | 12 |
| Venezuela | January 2026 | no | no | 8 |
| Cuba | December 2026 | no | no | 8 |
| Pakistan | February 2019 | no | no | 4 |
| Pakistan | May 2025 | no | no | 4 |
| Yemen | January 2024 | no | no | 12 |
| Yemen | March 2025 | no | no | 12 |
| Azerbaijan and Armenia | September 2020 | no | no | 25 |
| Taiwan | none | - | - | 8 |
| South Korea | none | - | - | 8 |
| Ethiopia | none | - | - | 8 |
<!-- theaters:end -->

**It failed: 1 of 9 openings outside Iran in the week before, 2 of 9 in the month before**, and the most prominent article behind the Lebanon alarm was about a diplomat urging calm. The one clear success is Ukraine, where embassies began to leave a month before the invasion. The sign is worth following on Iran. It is not a general rule, and its record on Iran is weaker evidence than it looked.

One explanation, thought of after the result: the sign may measure fear of retaliation against Western diplomats rather than an intention to attack. It appeared where that was expected (Iran, Ukraine), not when the United States struck by surprise (Venezuela, Cuba) or when others fought each other. This has not been tested. Coverage of some theaters is thin, and the US embassy in Venezuela had been closed since 2019.

## All scores

<!-- results:start -->
| Measure | AUC | AUC needed | p | Leaving one strike out | Strikes caught | Alarms followed by a strike |
|---|---|---|---|---|---|---|
| **General index** (primary test) | 0.46 | 0.66 | 0.69 | 0.41 to 0.50 | 1 of 9 (0% to 48%) | 1 of 43 |
| Attention alone | 0.64 | 0.69 | 0.10 | 0.60 to 0.71 | 2 of 9 (3% to 60%) | 2 of 34 |
| Talks alone | 0.32 | 0.68 | 0.96 | 0.28 to 0.35 | 0 of 9 (0% to 34%) | 0 of 47 |
| Tone alone | 0.39 | 0.66 | 0.86 | 0.34 to 0.43 | 0 of 9 (0% to 34%) | 0 of 50 |
| **Preparation** (second hypothesis, exploratory) | 0.52 | 0.65 | 0.42 | 0.47 to 0.57 | 4 of 9 (14% to 79%) | 4 of 60 |
<!-- results:end -->

- **AUC** is the chance that a random day in the week before a strike scores above a random other day. 0.50 is a coin flip. **AUC needed** is what 5% of random placements of the strikes reach by luck.
- **Alarms** are the top 10% of days, grouped into episodes. The level is set over the whole period, in hindsight; a level set only from past days catches the same four strikes. A strike is caught if an alarm rang on a reading published in the 7 days before it.
- Any week has a 24% chance of containing a preparation alarm. Both wars being preceded by one would happen by luck about 6% of the time, before counting that this was the second measure tried.

![Every alarm since 2018](record.png)

## Corrections made after the first run

- **A boundary bug.** A reading published on the morning of a strike, before the strike, was left out of the scored days. Fixing it moved the primary AUC from 0.465 to 0.457 and the preparation measure from 3 strikes caught to 4 (it added June 2025, whose alarm came that morning). The conclusion on the general index did not change. `test_reading_published_on_the_morning_of_a_strike_is_scored` covers it.
- **The second measure** was registered in the protocol after the first one failed and before it was computed. It was scored on the same events, so it is exploratory.
- **Commit order is self-reported.** The freeze, the second hypothesis and the results were committed on the same day by the same people. The forward log is the real test.

## Data quality

- **Coercion was dropped.** The protocol required 60 of 100 individually checked articles to be about US or Israeli pressure on Iran. 14 were (`history/coercion_labels.csv`). GDELT's codes for "threaten" and "coerce" mostly catch prisoner swaps, trials and unrelated news.
- **The preparation words are noisy on ordinary days.** In 60 random articles, about 8 were about military steps toward Iran. In the two run-ups most were.
- **Missing files:** 14 June to 1 July 2025 (GDELT outage, during the war), 10 November 2022, 23 March 2023. Four truncated files in November 2020 are treated as missing.

## Limits

- Two scored wars, and a third that the measures missed. Nothing here is a probability.
- **Undisclosed strikes.** US media reported unannounced low-level strikes on the Iranian coast from September 2026. The project is about the opening of a broad war, so they are treated as background, but scoring stops at 30 August 2026 because later days cannot be labeled quiet.
- **Forces already in place.** US carriers and tankers never left after 2026. A third round could open with little new to report. In January 2027 one did.
- The labels, the event list and the matrix were compiled with AI assistance in one pass, with sources on every row. Some sources were read as search extracts. `history/events.csv` marks the confidence of each row.
- GDELT sees what is online and indexed. Hebrew, Persian and Arabic outlets are in it, but the word list is English.

## What would change this

The forward log (branch `readings`, from January 2027) records every reading, one commit each, never rewritten. It is scored against one target, set in advance: a multi-site strike on Iranian land, acknowledged by the US or Israel, on a named date. The first such strike came on 1 January 2027. The last reading before it, written at 19:56 UTC that day, was not alarmed.
