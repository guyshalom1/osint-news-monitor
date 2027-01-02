# Source map: which open sources could have seen the wars with Iran?

Guy Shalom, 1 January 2027, updated on 2 January after a third war opened. Until now this project tested one kind of source, news. Before concluding that open sources cannot warn, the others had to take the same exam: what people look up, markets, GPS jamming, the internet in Iran, airspace warnings, prediction markets and US military aircraft.

![Thirteen sources before three wars, once the first two had begun, and before five crises without a strike](source_map.png)

## Answer

**I tested 13 open sources on the wars of June 2025 and February 2026. Twelve did not warn of both. The one that did, official staff leaving, was built knowing both wars and caught 1 of 9 openings elsewhere. Then a third war opened on 1 January 2027, and none of the 13 rang in the week before it. Under this rule, these sources did not tell in advance. US military aircraft, tested separately, gave the clearest sign of February 2026 and none of the other two.**

The January 2027 war came after scoring ended. It is shown in the tables and charts, marked as not scored, and no count or alarm level was changed because of it. In the points below, "both wars" and "two wars" mean the two scored ones.

1. **June 2025 was close to silent.** Only reports of staff leaving rang, a day ahead. Losses of Iranian internet networks were high (90th percentile) but below the alarm level.
2. **February 2026 was visibly tense, but not exceptional.** Staff reports, oil volatility and the shekel rang. Six of the other ten were at or above the 75th percentile, a level any source reaches about 13 weeks a year.
3. **Most of these sources do react to war.** Ten of 13 rang in the first week of at least one war, seven in both. This control was added after the main result. It shows they detect a war, not that they could detect preparations.
4. **Agreement between sources marked crises, not war within a week.** Four kinds of source rang together twice: in April 2024, days before Iran's attack on Israel and Israel's reply, and in January 2026, a month before the war. Neither of the two wars opened within a week of them.
5. **The finding rule set in advance was not met.** With 13 sources, 0.09 would be expected to catch both wars by luck alone. The bar was 0.05, before counting hindsight.
6. **US aircraft movements were consistent with a build-up before February 2026.** Ten days before the February 2026 war, 33 US tankers were seen over Europe in one day. The highest of the 91 baseline days was 13, and the earlier peacetime maximum was 21. Before June 2025, a war Israel opened, nothing stood out. No measure caught both wars, and none rang before January 2027.
7. **January 2027 was silent in every source.** Data ran to 31 December for most, 30 December for oil volatility, staff reports and aircraft, and 29 December for Brent. [What was visible elsewhere](THIRD_WAR.md).

## Every source

<!-- sources:start -->
| Source | Since | Before June 2025 | Before Feb 2026 | Before Jan 2027, not scored | After June 2025, Feb 2026 began | Crises without a strike | False alarms a year | Week before, percentile (2025, 2026) |
|---|---|---|---|---|---|---|---|---|
| News: volume, tone, talks | 2018-03 | silent | silent | silent | partial data, silent | 3 of 5 | 1.9 | 42, 21 |
| News: reports of preparation | 2018-03 | silent | silent | silent | **rang**, silent | 1 of 5 | 2.2 | 82, 80 |
| News: official staff leaving | 2018-03 | **rang** | **rang** | silent | **rang**, **rang** | 1 of 5 | 1.8 | 99, 99 |
| Wikipedia: Iran | 2018-03 | silent | silent | silent | **rang**, **rang** | 2 of 5 | 2.0 | 12, 60 |
| Wikipedia: strike hardware | 2018-03 | silent | silent | silent | **rang**, **rang** | 1 of 5 | 1.8 | 37, 79 |
| Wikipedia (Hebrew): Home Front Command | 2018-03 | silent | silent | silent | **rang**, **rang** | 0 of 5 | 1.8 | 37, 79 |
| Wikipedia (Persian): Israel | 2018-03 | silent | silent | silent | **rang**, silent | 1 of 5 | 2.2 | 25, 75 |
| Oil price, 5-day change | 2018-03 | silent | silent | silent | **rang**, **rang** | 0 of 5 | 2.0 | 76, 79 |
| Oil volatility (OVX) | 2018-03 | silent | **rang** | silent | **rang**, **rang** | 2 of 5 | 2.0 | 36, 86 |
| Shekel, 5-day change | 2018-03 | silent | **rang** | silent | silent, silent | 0 of 5 | 1.8 | 23, 94 |
| GPS jamming: Iran and the Gulf | 2022-05 | silent | silent | silent | **rang**, **rang** | 1 of 3 | 2.7 | 3, 80 |
| GPS jamming: Israel and neighbors | 2022-05 | silent | silent | silent | silent, **rang** | 1 of 3 | 2.4 | 37, 26 |
| Internet: Iranian networks lost | 2022-04 | silent | silent | silent | silent, silent | 1 of 3 | 1.8 | 90, 33 |
<!-- sources:end -->

The alarm level here is stricter than in [BACKTEST.md](BACKTEST.md): about two alarms a year instead of the top tenth of days. That is why reports of preparation rang before both wars there, with 58 false episodes, and are silent here.

"After June 2025, Feb 2026 began" covers days 1 to 7 of the war. GDELT has no files for 14 June to 1 July 2025, so news is only partly covered there. The last column says how the highest score in the week before the war ranks among all weeks: 50 is ordinary.

## Would a looser rule have worked?

More alarms catch more, mostly for February 2026, and luck catches up. No level finds a second source that rang before both wars.

<!-- levels:start -->
| Alarms allowed a year | Rang before June 2025 | Rang before Feb 2026 | Sources expected to catch both by luck |
|---|---|---|---|
| 2 | News: official staff leaving | News: official staff leaving, Oil volatility (OVX), Shekel, 5-day change | 0.09 |
| 4 | News: official staff leaving, Internet: Iranian networks lost | News: official staff leaving, Oil volatility (OVX), Shekel, 5-day change, GPS jamming: Iran and the Gulf | 0.36 |
| 6 | News: official staff leaving, Internet: Iranian networks lost | News: official staff leaving, Wikipedia (Hebrew): Home Front Command, Wikipedia (Persian): Israel, Oil volatility (OVX), Shekel, 5-day change, GPS jamming: Iran and the Gulf | 0.89 |
<!-- levels:end -->

## Do sources together say more than each alone?

Five kinds of source: news, Wikipedia, markets, GPS, internet. Days since February 2023.

<!-- families:start -->
| Kinds of source ringing in the same week | Share of days | Episodes | Wars that followed within a week |
|---|---|---|---|
| at least 1 | 47% | 27 | 2 of 2 |
| at least 2 | 23% | 19 | 1 of 2 |
| at least 3 | 7% | 8 | 0 of 2 |
| at least 4 | 1% | 2 | 0 of 2 |
| at least 5 | 0% | 0 | 0 of 2 |
<!-- families:end -->

## US military aircraft: clear before February 2026, silent before the other two

![US tankers and heavy transports seen per day, with the alarm level and the wars](aircraft.png)

Aircraft seen each day from 1 January 2025, in the public adsb.lol archive. Days to 29 August 2026 are scored; the chart continues to 30 December 2026. An alarm is a day higher than all of the last 91 peacetime days that are at least two weeks old. The table says whether an alarm was known within 7 or 14 days before each event.

<!-- aircraft:start -->
| Measure | Before June 2025 | Before Feb 2026 | Before Jan 2027, not scored | May 2025 crisis | Jan 2026 crisis | Apr 2026 crisis | Episodes with no war within 14 days | Lucky hit |
|---|---|---|---|---|---|---|---|---|
| US tankers in the Middle East | silent | **14 days** | silent | silent | silent | not scored | 6 of 8 | 18% |
| US heavy transports in the Middle East | silent | **7 days** | silent | silent | silent | not scored | 3 of 4 | 14% |
| US tankers in Europe | silent | **7 days** | silent | silent | silent | not scored | 2 of 3 | 9% |
<!-- aircraft:end -->

"Lucky hit" is the share of scored days that had a false alarm in the 14 days before them. It was added after the result.

- **February 2026 stands out.** The fortnight before the war is the only time in 325 scored days when all three measures had rung within two weeks of each other. They had all rung only once the data of 26 February was out, the day before the war. That comparison was made after seeing the result.
- **It was not just better reception worldwide.** The control, US military aircraft seen worldwide, was ordinary on 18 February: 1,854, against a February median of 1,681. Better reception in Europe alone is not ruled out.
- **Most of these tankers were newly arrived** (checked after the result, from the raw daily files). 26 of the 33 had not been seen in Europe in the 30 days before. On any other peacetime day since February 2025 the most was 8. Only 2 of the 33 were then seen in the Middle East before the war.
- **The jump was short.** US tankers in Europe: 14 on 17 February, 33 on the 18th, 16 on the 19th, 2 on the 20th. Someone looking on the wrong day would have missed it.
- **It says "build-up", not "war in ten days".** Two of the three European episodes, and nine of the twelve in the Middle East, were not followed by a war within 14 days. Four of those nine came within 14 days before limited US strikes, in May and August 2026, which are not counted as wars here.
- **June 2025 was silent.** On 11 June, the last day known before the war, 8 US tankers were in Europe, an ordinary number. On 16 June, with the war under way, there were 29. The United States joined five days later. War days are not scored, so this is an observation, not a hit.

- **January 2027 was silent.** On 30 December, the last day with data, there were 12 US tankers in the Middle East (alarm level 29), 3 heavy transports (14) and 8 tankers in Europe (33). Low-level US strikes were reported through the autumn, so this was not a peacetime period. Trackers reported 14 tankers crossing the Atlantic from 27 to 31 December, some with transponders off.

**Limits.** This is one war caught of three. The 18 February jump was already known from the weekly test when the daily rule was set, and the 14-day window was added then: the original 7-day window would have missed the jump itself. The count could be used from 19 February, nine days before the war. Transponders can be switched off: almost no US tankers were visible in the Middle East before the 2026 war, so small numbers ring there. After 18 February the European alarm level stood at 33, so that measure could hardly ring again. Tankers also cross Europe for exercises, rotations and support to Ukraine; purpose is not visible. Receiver coverage is uneven and changes, especially in the Middle East. Aircraft are identified by type code: 1% to 6% a month in these areas have none, and KC-46s share a code with other Boeing 767s. "Not scored" in the table means the crisis fell within two weeks after a war.

## Airspace warnings: with the war, not before it

EASA, the European aviation safety agency, publishes conflict zone bulletins. Its public list shows the first issue date of these:

| Bulletin | Issued | What happened |
|---|---|---|
| [Iran and neighbouring airspace](https://www.easa.europa.eu/en/domains/air-operations/czibs/2026-02-r1) | 16 January 2026 | a crisis without a strike; still in force when the war began six weeks later |
| [Middle East](https://www.easa.europa.eu/en/domains/air-operations/czibs/2025-02-r2) | 13 June 2025 | the war had begun hours earlier |
| [Middle East](https://www.easa.europa.eu/en/domains/air-operations/czibs/2026-03-r14) | 28 February 2026 | the day the war began |

Neither of these two wars had a new bulletin in the week before it. For bulletins before 2025 the pages show the date of the last revision, so no false alarm rate is given.

## Prediction markets: unsure, and as worried about the false alarm

Polymarket prices, read as a benchmark. They have no long history, and prices can follow the same news. Contracts are compared with others close to their end.

| Contract | Price | What happened |
|---|---|---|
| US strikes Iran by 28 February 2026 | 16.5% at noon UTC on 27 February | war the next morning |
| US strikes Iran by 16 January 2026 | 35.5% at midnight UTC on 15 January | no strike |
| Israel strikes an Iranian nuclear facility before July 2025 | 17% on 10 June, 45% at noon UTC on 12 June | war that night |

With more time left, "by 31 March 2026" stood at 62% the day before the war. The June rise came after reports that US staff were leaving Baghdad, so it is not independent evidence. Prices: [history/markets.csv](../history/markets.csv).

## What this does not prove

- **Three wars.** A source that missed all of them could still catch another, and the reverse: official staff leaving rang before the first two and not before the third.
- **One way of asking.** Each source was reduced to a daily number. An analyst reading the same material could see more.
- **Not every source.** Ships, satellite images and Israeli military activity are missing, and an Israeli opening is exactly what these sources did not show. The claim stays "these sources", not "open sources".

## Not tested, and why

| Source | Why |
|---|---|
| Carrier positions (USNI Fleet Tracker) | the site disallows automated access by AI tools; respected |
| Israeli warplanes | not in the US address range counted here; whether they can be seen was not checked |
| Satellite images | sharp commercial images are paid; free Sentinel images are usable but need a separate method |
| Telegram and X | no suitable archive found for 2018 to 2026 |
| Flight cancellations, Israeli shares | no free daily history located yet |

## The rules, fixed in advance

Written and committed before the first score (commit 42f6969). The shekel and the airspace warnings were added after the first scores, with their rules committed before their data was read.

**Departures from the rules.** Staff reports use the raw share, as in the earlier test, because their usual level is zero and a z-score is undefined. The general news score is still clipped. The control in point 3, the looser levels and the percentiles were added after the main result.

### The question for every source

1. Did it ring in the 7 days before each war (12 June 2025 23:45 UTC, 28 February 2026 06:15 UTC), on data that was already public?
2. How often does it ring when no war follows?
3. Did it ring in the five crises that ended without a strike (N01, N02, N06, N07, N08)?

### One rule for all

Each source is reduced to daily numbers and compared with its own last 90 peacetime days that end a week earlier, exactly as in [PROTOCOL.md](PROTOCOL.md) (robust z-score, war periods left out, at least 60 baseline days). A value for day D counts as public on D+1 at 07:00 UTC. The alarm level is the one that rings **at most twice a year on days before the first war**. It is never set using a war.

**Amendment before any score was seen:** the z-score is not clipped at 5 here. With the clip, some sources reach the maximum more than twice a year and no level can be set.

| Source | Daily measure |
|---|---|
| News: general, preparation | as already defined |
| News: official staff out | as in `theaters.py` |
| Wikipedia, public attention | views of the English article "Iran" |
| Wikipedia, strike hardware | views of B-2 Spirit, GBU-57 MOP, KC-135 and Fordow, summed |
| Wikipedia, Israelis preparing | views of the Hebrew article on the Home Front Command |
| Wikipedia, Iranians looking at Israel | views of the Persian article "Israel" |
| Oil | 5-trading-day change in Brent |
| Oil fear | level of the OVX volatility index |
| GPS jamming, Iran and the Gulf | share of aircraft reporting bad navigation, 24 to 38 N, 44 to 60 E |
| GPS jamming, Israel and neighbors | the same, 29 to 35 N, 32 to 38 E |
| Internet in Iran | networks visible in global routing (BGP), sign reversed |

**Two sources added after the first scores and a review, rules written before looking at their data:**

| Source | Daily measure |
|---|---|
| Shekel | 5-trading-day change in shekels per dollar (Bank of Israel); same family as oil, renamed markets |
| European airspace warnings | rings on the day EASA issues a **new** conflict zone bulletin for Iran, Israel or the Middle East; renewals and revisions do not count |

Wikipedia measures use the logarithm of views. GPS data begins in February 2022, so the 2019 and 2020 crises are not covered by it.

### Do sources together say more than each alone?

This is how an analyst works, so it is the main test. On each day, count how many **independent families** (news, Wikipedia, oil, GPS, internet) have at least one source that rang in the last 7 readings. For every count: how many episodes, how many wars. Days since February 2023, when all families have a baseline.

### Prediction markets

They have no long history, so they get no false alarm rate. They are shown as a benchmark: the price of a strike on the days before each war and in January 2026.

### Guarding against luck

With a dozen sources, one will catch two wars by accident. For each source the share of weeks that contain an alarm is reported, and its square is the chance of catching both by luck. The expected number of lucky sources is the sum of these.

**What would count as a finding:** at least one source, or a count of families, that rang before both wars and that luck alone would produce less than 5% of the time after counting every source tried. Otherwise the conclusion is that the public sources tested here cannot tell in advance.

### US military aircraft: rules, fixed on 1 January 2027 before any count

**Seen before fixing them:** file sizes, and a 70-second sample of one day, 20 May 2026, to check that tankers can be identified.

- **Data:** the public [adsb.lol archive](https://github.com/adsblol/globe_history_2026), every Wednesday from 1 January 2025 to 30 December 2026. Wednesday falls one day before the June 2025 war and three days before the February 2026 war. If a day has several files, the largest is used.
- **Who counts:** aircraft with a US military address (ADF7C8 to AFFFFF), each counted once a day per area if it was seen there at all.
- **Three measures:** tankers (KC-135, KC-46, KC-10) in the Middle East (24 to 40 N, 25 to 60 E); heavy transports (C-17, C-5) in the same area; tankers in Europe (35 to 60 N, 12 W to 25 E), where they stage before moving on. An aircraft seen in both areas counts in both.
- **Alarm:** the count is higher than on every one of the last 13 peacetime Wednesdays that are at least two weeks old. War periods and the 14 days after them are left out, and days to 30 August 2026 are scored. If nothing is going on, this happens by chance one week in 14. The two-a-year level used for other sources cannot be set here, because only five months of data precede the first war.
- **Luck:** one measure catches both wars by chance 1 time in 196; any of three, about 1.5%.
- **What would count as a finding:** a measure that rings before both wars. It is reported with its false alarms and with the crises of May 2025, January 2026 and April 2026.
- **Control:** the number of US military aircraft seen worldwide, to check that a rise is not just better reception.
- **Known blind spots:** aircraft can switch their transponders off, and Israeli warplanes, which opened the June 2025 war, are not in the measure.

### Weekly aircraft result, and the daily test it led to

**Weekly result: the test failed.** No measure rang in the week before either war. One Wednesday of 105 has no file.

**What it showed instead.** On 18 February 2026, ten days before the war, 33 US tankers were seen in Europe. The bar was 11, and no other Wednesday in two years passed 19. All three measures rang that day. It falls outside the 7-day window, and one day a week cannot show how long it lasted or how often such jumps lead nowhere.

**Daily test, rules fixed on 1 January 2027 before any other day was counted, but after seeing the Wednesdays:**

- Same archive, same three measures, every day from 1 January 2025 to 29 August 2026.
- Alarm: the count is higher than on every one of the last 91 peacetime days that are at least two weeks old. Alarm days up to 7 days apart are one episode.
- Reported: whether each measure rang within 7 days and within 14 days before each war, and how many episodes had no war within 14 days.
- Because February 18 was already known, a hit in February 2026 proves little. The open questions are the false alarms and June 2025.

**Daily result:** in the section above. One day, 6 May 2026, has no file. An alarm on 27 February 2026 is not counted as a warning, because that day's data was complete only after the war began, and not as a false alarm either.

## Reproduce

`osint-monitor backtest` rebuilds the chart and tables from `history/`. `tools/fetch_sources.py` downloads the series again from the original sites and lists any difference. Aircraft: `tools/fetch_aircraft.py` reads one day of the archive, 2 to 4 GB, and `tools/aircraft_table.py` builds `history/us_aircraft.csv`. Aircraft data: [adsb.lol](https://www.adsb.lol), under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/); the counts derived from it in `history/us_aircraft.csv` are shared under the same license.
