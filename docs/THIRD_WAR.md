# January 2027: what the signs showed before the strikes

Guy Shalom, 2 January 2027. On the night of 1 to 2 January 2027 the United States and Israel opened a large campaign against Iran ([Axios](https://www.axios.com/2027/01/01/us-strikes-iran-major-combat), [CNN](https://www.cnn.com/2027/01/01/world/live-news/us-iran-strikes)). Media reports put the first explosions at about 22:10 UTC on 1 January.

## Answer

**The measures missed it.** The live log, 13 sources and US aircraft counts were all below their alarm levels on the last data available. The clearest signs came in the final hours, in places the alarms do not read.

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
| Trackers [reported](https://geopolitiki.com/military/us-refuelling-tankers-return-europe-middle-east-trump-weighs-iran-strikes/) 14 US tankers crossing the Atlantic, some tankers flying with transponders off | 27 to 31 December |
| Brent futures rose 7%, according to CNN | 31 December |
| The UK [announced](https://www.gov.uk/foreign-travel-advice/iran) that its staff had been temporarily withdrawn from Iran | 1 January, 17:05 |
| Polymarket: implied chance of a US strike by the end of 2 January, Iran time, rose from 16% at noon to 71% | 1 January, 21:00 |

- **The UK notice was in this project's report**, first in the list of official notices, two hours before the strikes. It is shown to the reader and sets off no alarm.
- **The market had not been that high for nothing before.** In 22 earlier contracts of this kind since October that ended without a qualifying strike, the highest implied chance in the last four days was 57.5%. The comparison was made after the result, and these contracts also count small strikes.
- **Public statements pointed both ways.** On 31 December President Trump said no strike was imminent. Reports later said he decided that evening.

## What changes

1. The project now has three wars. None of its automatic measures caught all three.
2. Daily data is too slow for a decision taken one evening and carried out the next. The signs of the last hours were a staff withdrawal and a market price, both readable within minutes.
3. Two candidates for the next test, with rules to be fixed first: new withdrawal notices read at the source, and prediction market prices by the hour. Both need a count of their false alarms. Nothing here shows they would work.

## Rules, fixed on 2 January 2027 before the sources were scored

- **Nothing is changed.** Same sources, alarm levels and baselines as in [SOURCE_MAP.md](SOURCE_MAP.md), same aircraft rule.
- **Cut-off:** data of 31 December 2026, the last day known before the strikes. Later data is not evidence of warning.
- **Every result is reported**, silent ones included.
- **Already seen when this was written:** the live log (not alarmed, 19:56 UTC on 1 January), a press report that Brent rose 7% on 31 December, and the UK notice that its staff had left Iran, dated 1 January.
- **Known weakness:** low-level US strikes were reported from October to December 2026, so those months are not a clean quiet baseline.
