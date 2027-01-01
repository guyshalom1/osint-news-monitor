# Source map: which open sources could have seen the wars with Iran?

**Rules, written before any score was computed (1 January 2027).** So far one kind of source was tested: news. Concluding that open sources cannot warn requires testing the others.

## The question for every source

1. Did it ring in the 7 days before each war (12 June 2025 23:45 UTC, 28 February 2026 06:15 UTC), on data that was already public?
2. How often does it ring when no war follows?
3. Did it ring in the five crises that ended without a strike (N01, N02, N06, N07, N08)?

## One rule for all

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

## Do sources together say more than each alone?

This is how an analyst works, so it is the main test. On each day, count how many **independent families** (news, Wikipedia, oil, GPS, internet) have at least one source that rang in the last 7 readings. For every count: how many episodes, how many wars. Days since February 2023, when all families have a baseline.

## Prediction markets

They have no long history, so they get no false alarm rate. They are shown as a benchmark: the price of a strike on the days before each war and in January 2026.

## Guarding against luck

With a dozen sources, one will catch two wars by accident. For each source the share of weeks that contain an alarm is reported, and its square is the chance of catching both by luck. The expected number of lucky sources is the sum of these.

**What would count as a finding:** at least one source, or a count of families, that rang before both wars and that luck alone would produce less than 5% of the time after counting every source tried. Otherwise the conclusion is that the public sources tested here cannot tell in advance.

## Not testable here, and why

| Source | Why |
|---|---|
| Carrier positions (USNI Fleet Tracker) | the site disallows automated AI access; respected |
| Military aircraft tracking | archives exist but are tens of gigabytes a month; tankers were reported before the 2026 war |
| Commercial satellite images | paid |
| Telegram and X | no lawful free archive for 2018 to 2026 |
