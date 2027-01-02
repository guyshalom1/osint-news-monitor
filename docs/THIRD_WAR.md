# January 2027: what the signs showed before the strikes

Guy Shalom, 2 January 2027. On the night of 1 to 2 January 2027 the United States and Israel opened a large campaign against Iran ([Axios](https://www.axios.com/2027/01/01/us-strikes-iran-major-combat), [CNN](https://www.cnn.com/2027/01/01/world/live-news/us-iran-strikes)). Media reports put the first explosions at about 22:10 UTC on 1 January.

## Answer

**The measures missed it.** The live log, 13 sources and US aircraft counts were all below their alarm levels on the last data available. The clearest signs came in the final hours, in places the alarms do not read.

**A written assessment came closer, and did not call it.** [ASSESSMENT.md](ASSESSMENT.md) was [published](https://github.com/guyshalom1/osint-news-monitor/commit/df555c6) on 31 December at 18:56 UTC, about 27 hours before the strikes. It said that the United States, possibly with Israel, had the forces for a broad strike in place and was openly weighing one, and that open sources did not show a decision. It gave preparation for war and pressure on Iran almost equal weight. Reports say the decision was made that same evening.

![Reports of evacuations and force movements in the 30 days before three wars](run_up.png)

## What the measures read before the strikes

| Measure | Last data | Reading |
|---|---|---|
| Live log: reports of preparation | 31 December | percentile 8, no alarm |
| Live log: general coverage | 31 December | percentile 83, no alarm |
| 13 sources of the source map | 29 to 31 December | none rang on any day from 22 December |
| US tankers in the Middle East | 30 December | 12, alarm level 29 |
| US heavy transports in the Middle East | 30 December | 3, alarm level 14 |
| US tankers in Europe | 30 December | 8, alarm level 33 |

- The log was written at 19:56 UTC on 1 January, about two hours before the first explosions, to the [readings branch](https://github.com/guyshalom1/osint-news-monitor/blob/readings/strike_watch.csv), which is never rewritten.
- The report of that hour said: "Neither measure has separated wars from false alarms, so this is not reassurance." It also warned that US forces were already in the region, so a war could open without a new wave of deployments.
- **Gaps:** the sources did not all reach 31 December. Brent ends on 29 December, oil volatility and staff reports on 30 December. The aircraft archive had no files for 31 December and 1 January when this was written.
- **The European aircraft level is too high to be useful.** It is still set by the jump of 18 February 2026. Without it the count was ordinary too: 8, against a maximum of 19 between September and mid-December.

## What was visible outside the alarms

Collected after the strikes, so these show what could have been read, not what would have been believed.

| Sign | When (UTC) |
|---|---|
| Press: President Trump was weighing extensive strikes, according to the New York Times ([CNBC](https://www.cnbc.com/2026/12/31/oil-price-trump-iran-war-2026.html)) | 30 December |
| Trackers [reported](https://geopolitiki.com/military/us-refuelling-tankers-return-europe-middle-east-trump-weighs-iran-strikes/) 14 US tankers crossing the Atlantic, some tankers flying with transponders off | 27 to 31 December |
| Brent futures rose 7%, according to CNN | 31 December |
| The UK [announced](https://www.gov.uk/foreign-travel-advice/iran) that its staff had been temporarily withdrawn from Iran | 1 January, 17:05 |
| Polymarket: implied chance of a US strike by the end of 2 January, Iran time, rose from 16% at noon to 71% | 1 January, 21:00 |

- **The UK notice was in this project's report**, first in the list of official notices, two hours before the strikes. It is shown to the reader and sets off no alarm.
- **The market had not been that high for nothing before.** In 22 earlier contracts of this kind since October that ended without a qualifying strike, the highest implied chance in the last four days was 57.5%. The comparison was made after the result, and these contracts also count small strikes.
- **Airspace gave no warning.** Iraq closed its airspace at 22:57 UTC and Iran at 23:08, after the first explosions ([AeroCorner](https://aerocorner.com/news/israel-iran-iraq-airspace-closed-us-israel-strikes)).
- **Public statements pointed both ways.** On 31 December President Trump said no strike was imminent. Reports later said he decided that evening.

## 63 alarms, three before a war

A miss is one half of the question. The other is how often the same alarm rang and nothing followed.

**Exploratory.** This section was written after the war. The 30-day window and the grouping were chosen with the results known, and the alarm levels are those of the backtest. A wave is a run of alarm days no more than a week apart, outside the wars and the two weeks after them, from March 2018 to 31 December 2026.

<!-- waves:start -->
| Measure | Waves | Followed by a war within 30 days | Wars with an alarm in the 30 days before | Any day with an alarm in the last 30 |
|---|---|---|---|---|
| Reports of preparation | 63 | 3 | 2 of 3: June 2025, February 2026 | 56% |
| General coverage | 45 | 2 | 2 of 3: February 2026, January 2027 | 44% |
<!-- waves:end -->

A longer window does not rescue the alarm. Reports of preparation rang in the month before two of the three wars, and on any day since 2018 the chance of having had such an alarm in the last 30 days was more than half. The general index "caught" January 2027 in this window with one day, 29 December, just over the level (1.5 against 1.4), computed afterwards. The live log never showed an alarm.

What happened around each of the 63 waves, from a week before it to 30 days after:

<!-- kinds:start -->
| Around the wave | Waves |
|---|---|
| A war opened within 30 days | 3 |
| A limited strike | 9 |
| A strike that was called off or put off | 5 |
| A related event: sabotage, killing, attack elsewhere | 3 |
| No event in the ledger | 43 |
| **All** | **63** |
<!-- kinds:end -->

- **Most were noise:** 43 had no event in the list near them. Many were about other things, such as evacuations elsewhere or Iranian ships on visits.
- **17 came around real tension that did not become a war.** An alarm there was not wrong about the tension. It could not say where it would end.
- **Some of these links are chance.** The window is long and the last years are full of events.
- **Fewer alarms had a price.** A narrower sign, official staff leaving, cut 58 false alarms to 7. It then caught 1 of 9 openings in other countries and was silent before January 2027.

**What this means for monitoring:** an alarm is a reason to start checking, not an answer. Next to every sign, write how many times it appeared and nothing followed.

## What changes

1. The project now has three wars. None of its automatic measures caught all three. The scored results are still for the first two ([PROTOCOL.md](PROTOCOL.md#the-third-war-added-on-2-january-2027)).
2. Daily data is too slow for a decision taken one evening and carried out the next. The signs of the last hours were a staff withdrawal and a market price, both readable within minutes.
3. Two candidates for the next test, with rules to be fixed first: new withdrawal notices read at the source, and prediction market prices by the hour. Both need a count of their false alarms. Nothing here shows they would work.

## Rules, fixed on 2 January 2027 before the sources were scored

- **Nothing is changed.** Same sources, alarm levels and baselines as in [SOURCE_MAP.md](SOURCE_MAP.md), same aircraft rule.
- **Cut-off:** data of 31 December 2026, the last day known before the strikes. Later data is not evidence of warning.
- **Every result is reported**, silent ones included.
- **Already seen when this was written:** the live log (not alarmed, 19:56 UTC on 1 January), a press report that Brent rose 7% on 31 December, and the UK notice that its staff had left Iran, dated 1 January.
- **Known weakness:** low-level US strikes were reported from October to December 2026, so those months are not a clean quiet baseline.
