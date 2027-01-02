# OSINT News Monitor

[![Tests](https://github.com/guyshalom1/osint-news-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/guyshalom1/osint-news-monitor/actions/workflows/tests.yml)
[![Collect and report](https://github.com/guyshalom1/osint-news-monitor/actions/workflows/monitor.yml/badge.svg)](https://github.com/guyshalom1/osint-news-monitor/actions/workflows/monitor.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Can open sources show that a war with Iran is coming? Three have opened since June 2025: in June 2025, in February 2026, and on the night of 1 January 2027, while this project was running.**

**I tested news coverage, then 13 open sources under one set of rules, from Wikipedia searches to oil, GPS jamming and Iran's internet, and then US military aircraft. No measure warned of all three wars. The best ones rang before one or two, and far more often before nothing: reports of evacuations and force movements surged 63 times since 2018, and a war opened within a month of 3 of those waves. Before January 2027 every automatic measure was silent. A [written assessment](docs/ASSESSMENT.md), published a day before the strikes, said the forces were in place and a broad strike was openly being weighed, and that open sources could not show whether the decision had been made.**

**My conclusion: an alarm is a reason to start checking, not an answer. This repository shows the tests, the false alarms, the miss, and what an analyst can still say.**

**Newest: [what was visible before the January 2027 war, and what was missed](docs/THIRD_WAR.md).**

This tool watches how Iran is covered across open sources, writes a daily analytic brief, and shows today's coverage next to the run-up to all three wars. It publishes its false alarms with its hits. It runs unattended every 6 hours on GitHub Actions.

I am Guy Shalom, a Government, Diplomacy and Strategy student. I built this independently, for my own open-source research.

## The answer in one chart

![Reports of evacuations and force movements in the 30 days before three wars](docs/run_up.png)

*Data to 1 January 2027. [Live version](https://raw.githubusercontent.com/guyshalom1/osint-news-monitor/data/reports/latest/run_up.png), rebuilt daily.*

Reports of evacuations and force movements rose before the first two wars and not before the third. They also rose in 58 scored episodes that led to none, so they tell an analyst **when to look, not what will happen**. Silence is not reassurance either.

| | June 2025 war | February 2026 war | January 2027 war | Five crises without a strike |
|---|---|---|---|---|
| Reports of preparation | Jumped, 1 day ahead | Elevated on and off for weeks | No rise: percentile 8 | High in 3 of 5 |
| General coverage score: volume, tone, talks | Near normal | Near normal: very high volume, cancelled out by record coverage of talks | Raised, below the alarm level: percentile 83 | High in 3 of 5 |

The first four points below were scored on data to August 2026, by rules fixed in advance, and have not been changed since. The January 2027 war is shown next to them, not scored.

1. **The score chosen in advance failed.** It caught 1 of 9 strikes with 42 false alarms. Its AUC, the chance of ranking a pre-strike day above an ordinary one, was 0.46; a coin flip is 0.50.
2. **Preparation reports failed the same test** (AUC 0.52).
3. **Learning from the false alarms helped, but not enough.** A sign built by elimination, official staff leaving the region, cut 58 false alarms to 7 and still caught the first two wars. Applied unchanged to openings in Ukraine, Lebanon, Venezuela, Cuba, Pakistan, Yemen and Karabakh, it caught 1 of 9. It was silent before January 2027.
4. **Coverage of talks peaked before the first two wars.** That does not mean talks are a bad sign: a peak may be the attempt to prevent the war. Of 6 such peaks since 2018, 2 were followed by the opening of a war within 60 days.
5. **The third war came without a media alarm.** US forces were already in the region, so there was little new for the media to report. Three cases still give no percentage and no date for another.
6. **Most alarms led nowhere.** Of 63 waves of preparation reports since 2018, 3 came within a month before a war, 17 around other real tension, and 43 around nothing in the event list. [The count](docs/THIRD_WAR.md#63-alarms-three-before-a-war)

## Beyond the news: 13 open sources

![Thirteen sources before three wars, once the first two had begun, and before five crises without a strike](docs/source_map.png)

Same alarm budget for every source. June 2025 was close to silent. February 2026 was visibly tense, but not more than in other weeks that led nowhere. Before January 2027 none of the 13 rang. European airspace warnings came out on the day each of the first two wars began, and a prediction market gave a US strike by 28 February 16.5% the day before. [Full source map](docs/SOURCE_MAP.md).

![US tankers and heavy transports seen per day, with the alarm level and the wars](docs/aircraft.png)

**The clearest sign came from US military aircraft.** On 18 February 2026, 33 US tankers were seen over Europe. The highest of the 91 baseline days was 13, and the earlier peacetime maximum was 21. The war began ten days later. The same measure rang twice in 2025 with no war after it, and was silent before June 2025. It was silent before January 2027 too, with data to 30 December. That week trackers reported 14 US tankers crossing the Atlantic, some with transponders off. Aircraft data: [adsb.lol](https://www.adsb.lol) (ODbL).

**What an analyst could say:** [Is a third war with Iran being prepared?](docs/ASSESSMENT.md), one page with competing explanations and signposts, written on 31 December 2026, a day before the war. Its outcome is noted at the top.

**What is worth watching at the source:** departure orders were public before the first two wars, and the UK withdrew its staff from Iran five hours before the third. Every run reads the US travel advisories, UK travel advice for 11 countries and IAEA news directly.

More: [results, corrections and limits](docs/BACKTEST.md), [the rules, fixed before scoring](docs/PROTOCOL.md). From January 2027 every live reading is added to the `readings` branch, which is never rewritten. That is the only test without hindsight, and its first case was a miss: the reading written two hours before the January 2027 strikes was not alarmed.

## The brief

Every run writes a self-contained HTML brief, a PDF of it, and a Markdown report. Current versions, rebuilt every 6 hours from live data: **[brief (PDF)](https://github.com/guyshalom1/osint-news-monitor/blob/data/reports/latest/brief.pdf)** and **[report (Markdown)](https://github.com/guyshalom1/osint-news-monitor/blob/data/reports/latest/report.md)**.

<p align="center"><img src="docs/brief.png" width="760" alt="The daily brief: bottom line, key judgments with confidence levels, what changed, coverage chart"></p>

The screenshot is the brief of 2 January 2027, the day after the third war opened. The charts below are live.

![Coverage per day](https://raw.githubusercontent.com/guyshalom1/osint-news-monitor/data/reports/latest/coverage.png)

![Israeli vs US vs Iranian media](https://raw.githubusercontent.com/guyshalom1/osint-news-monitor/data/reports/latest/comparison.png)

## How it works

```mermaid
flowchart LR
    subgraph Sources
        RSS["19 RSS feeds<br/>Israel, US, Iran, international"]
        GDELT["GDELT DOC API<br/>past days, headlines only"]
        FILES["GDELT daily event files<br/>2018 to yesterday"]
    end
    subgraph Collect
        HTTP["http.py<br/>User-Agent, robots.txt,<br/>timeouts, retries"]
        COL["collector.py / gdelt.py<br/>clean, hash, deduplicate"]
        DB[("SQLite<br/>articles + origin")]
    end
    subgraph Analyze
        DED["dedupe.py<br/>reprints, story clusters"]
        ENT["entities.py<br/>spaCy NER, regex fallback"]
        ANA["analyzer.py<br/>fixed panel, spikes,<br/>country comparison"]
        ASM["assessment.py<br/>judgments, noise tests,<br/>confidence"]
    end
    subgraph Publish
        REP["report.py<br/>Markdown + charts"]
        BRF["brief.py<br/>HTML + PDF"]
    end
    subgraph Watch["Strike watch"]
        EV["gdelt_events.py<br/>daily counts"]
        WARN["warning.py<br/>reading against peacetime"]
        BT["backtest.py<br/>frozen ledger, false alarms"]
        SW["strike_watch.py<br/>three wars and now"]
    end
    FILES --> EV --> WARN --> SW
    WARN --> BT --> SW
    SW --> REP
    SW --> LOG["readings branch<br/>append-only log"]
    RSS --> HTTP --> COL
    GDELT --> COL
    COL --> DB --> DED --> ANA --> ASM
    ENT --> ANA
    ASM --> REP --> BRF
    BRF --> BRANCH["data branch<br/>one commit, replaced every run"]
    DB --> BRANCH
```

1. **Collect** articles from 19 English-language RSS feeds, each tagged by country, into a SQLite database. Duplicates are skipped, so it can run repeatedly and build a history.
   - Israel: Haaretz, Jerusalem Post, Israel Hayom, Israel National News, JNS, Ynetnews, Globes
   - US: New York Times, NPR, Fox News, CBS News, ABC News
   - Iran (state-affiliated, so they show the official line): IRNA, Mehr News, Tehran Times
   - International: BBC, Al Jazeera, The Guardian, UN News
   - In the region's languages, shown beside the English panel and never mixed into its trends: Ynet and Maariv (Hebrew), BBC, Al Jazeera and France 24 (Arabic), BBC (Persian)
   - Requests identify the project in the User-Agent, obey robots.txt, time out after 20 seconds and retry transient failures with exponential backoff.
   - Every run records source health in `source_status.json`: feeds that failed, feeds that stopped updating, and feeds that turned over completely between runs (so items were probably missed).
2. **Backfill** past days for a topic from [GDELT](https://www.gdeltproject.org/), which indexes thousands of outlets and can be queried by day. Backfilled articles are marked as such in the database.
3. **Filter** articles by keywords (whole-word, case-insensitive).
4. **Analyze**
   - articles per day on a fixed panel of sources, with spike detection
   - reprint removal: copies of the same headline under other domains (mostly wire copy on regional sites) are dropped before counting, keeping the earliest
   - stories: articles with similar headlines from different outlets are grouped, so the report shows which events the most outlets picked up
   - names and places mentioned alongside the topic, extracted with spaCy NER
   - country comparison: share of attention and names mentioned, Israel vs US vs Iran
5. **Assess**: three judgments on the last 24 hours against the 24 hours before (volume, tone, framing between countries), each with a confidence level and the numbers behind it, then what changed: new stories and names mentioned more or less. Rule-based, with no language model.
6. **Publish** the brief (HTML and PDF), the Markdown report and the charts to the `data` branch.

<details>
<summary><b>Method: how a judgment is made</b></summary>

Three rules, each added after the first version of this tool got something wrong on real data (see [docs/AUDIT.md](docs/AUDIT.md)).

**1. Compare like with like.** Change over time is measured on a fixed panel: the RSS feeds, without the topic country's own press. GDELT answers on some days and is rate-limited on others, so including it made a day look busy because the backfill had worked. Iranian state outlets mention Iran in nearly every story, sports and tourism included, so their count measures how much they publish. They supplied over half of all matching articles and were setting the trend.

**2. A change must beat its sampling noise.** Counts are tested as Poisson counts, shares with a two-proportion z-test, and the tone balance as a difference of means, all at 95%. The framing comparison tests several names across several country pairs at once, so its bar is raised (Bonferroni). A 6-point move in tone on 150 articles used to be reported as a shift. It is noise, and is now reported as "unchanged" with the margin stated.

**3. One outlet is not a trend.** Every finding is recomputed without the busiest outlet. If it does not hold, confidence drops one level and the brief says which outlet carried it.

**Confidence** starts from the evidence base (High: 60+ articles from 5+ outlets; Medium: 20+ from 3+; otherwise Low). It drops one level when a finding fails rule 3, or when a move was measured that the sample is too small to confirm or rule out.

**Tone** uses two short word lists: military action or threat, and negotiation. A term does not count when negated ("rules out a strike") or, for diplomacy, when its failure is reported ("talks collapse"). "War" is not on the list: once a conflict is called "the Iran war", the word appears in one article in five whatever happens.

### Measured accuracy

The two heuristics that read text are scored on 50 articles drawn at random from the live database and labeled one by one, with AI assistance (`tests/fixtures/labeled_sample.json`). `make evaluate` reproduces the table, and the tests fail if a change pushes a score below its floor.

| | Precision | Recall | F1 |
|---|---|---|---|
| Names: spaCy `en_core_web_sm` | 0.92 | 0.89 | 0.90 |
| Names: regex fallback | 0.73 | 0.80 | 0.76 |
| Tone: escalation list | 0.79 | 0.60 | 0.68 |
| Tone: diplomacy list | 1.00 | 0.75 | 0.86 |

The regex's weakness is precision: in a title-case headline every word looks like a name ("Refrigeration Systems"), and it cannot read "U.S.". The escalation list misses hostile acts described without its vocabulary (a cyberattack, "give them the hammer"). It is used only to compare one day with the next, where a consistent miss affects both sides equally. One annotator and 50 articles, so the scores are indicative.

</details>

## Usage

```bash
make install     # package, dev tools, spaCy model, PDF support
make check       # lint, type check, tests (no network needed)
make run         # collect now, write output/brief.html and output/report.md
make evaluate    # score name extraction and the tone lists on the labeled sample
make backtest    # reproduce docs/BACKTEST.md from history/
```

Or step by step:

```bash
pip install -e ".[nlp,pdf]" && python -m spacy download en_core_web_sm

# collect new articles (run a few times a day to build history)
osint-monitor --db data/articles.db collect

# fill the last 7 days for a topic from GDELT (optional)
osint-monitor --db data/articles.db backfill --keywords Iran Iranian Tehran --days 7

# write the brief, the report and the charts
osint-monitor --db data/articles.db report --keywords Iran Iranian Tehran --days 7 --out output --pdf --history history
```

Both extras are optional. Without `nlp` the names come from the regex fallback, and without `pdf` the brief is HTML only (it prints cleanly from a browser). Any topic works: `--keywords Hezbollah Lebanon`.

<details>
<summary><b>Design decisions</b></summary>

- **Rule-based, not a language model.** The assessment is built from counts and short word lists, so the same data always gives the same text and every sentence can be traced to a number. That makes it auditable, which matters more than fluency for an analytic product.
- **Confidence is stated, not implied, and it can go down.** Each judgment carries High, Medium or Low. Sample size sets the ceiling, and the robustness and noise checks lower it. One outlet repeating itself does not raise confidence.
- **Not calling a change is a result.** When a move is inside its noise margin the brief says "unchanged", gives the measured move and the margin, and lowers confidence. On a normal day the panel has about 45 articles in each window, so only tone moves above roughly 25 points can be called.
- **Volume is judged against two baselines.** The last 24 hours are compared with the 24 hours before and with the usual daily level (the average of the complete days before today, at least 3). A 40% drop after an unusually busy day is reported as "fell against the day before and is near its usual level", not as coverage drying up.
- **Shares instead of raw counts.** Feeds differ in size, so countries are compared by the share of their output that covers the topic.
- **Home press is kept apart.** Iranian state outlets cover Iran as domestic news. They are left out of the trend judgments and the attention comparison, their tone is reported on its own line, and a framing gap against them carries a caveat.
- **A country's own name is not a framing gap.** Israeli outlets mention Israel more than US outlets do. That is geography, so it is skipped when looking for the clearest gap.
- **A spike has to clear a real bar.** Each day is tested against the other days at 3 standard deviations, with a floor for counting noise. The earlier rule (1.5 standard deviations over the week) reported a spike in about half of all weeks of pure random variation. This one does so in about 3%, and still catches a doubling 93% of the time at 30 articles a day.
- **NER with a fallback, and both are measured.** spaCy is an optional dependency. Without it the tool still runs on a regex, and the report says which extractor was used.
- **Incomplete days are labeled, not hidden.** Days before collection started are drawn as partial and left out of peak and spike detection.
- **Agency datelines are stripped before names are counted.** Openings like "TEHRAN, Oct. 29 (MNA) -" say who filed the story, not what it is about. Left in, the agency tag "MNA" was the second most common "name" and showed up in the country comparison.
- **Reprints are removed before counting**, so wire copy republished by many sites does not look like independent coverage.
- **Headlines are untrusted input.** They are escaped in Markdown tables and in the HTML brief, and only http(s) links are rendered.
- **Data is state, not source.** The database and reports live on the `data` branch, which holds exactly one commit that each run replaces. A binary file cannot be diffed, so its history is only weight, and `main` stays a history of human changes. The last 14 days of snapshots are kept as workflow artifacts for rollback, the database is integrity-checked before it is published, and articles older than 180 days are pruned so the file stays far below GitHub's 100 MB limit.
- **Failures are visible.** Each run records source health, a failed scheduled run opens a GitHub issue, and CI runs lint, type checks and tests on two Python versions, plus once without the optional dependencies.

</details>

<details>
<summary><b>Limitations</b></summary>

- The assessment describes what media report, not what happens on the ground. Coverage volume is not importance: one outlet publishing many short updates can inflate a day's count.
- Tone, names and trends are English only. Hebrew, Arabic and Persian headlines are counted and shown, not analyzed.
- Tone uses short word lists. They miss sarcasm, implication and context, and they count hypotheticals ("ready to strike if needed") as escalation language. Recall on the labeled sample is 0.60.
- The noise tests assume independent articles. News comes in bursts around events, so real variation is larger than the tests assume and the margins are a lower bound.
- Outlets are not independent. Two sites rewriting the same wire story count as two outlets, both for stories and for confidence.
- Iranian outlets are state-affiliated. Press TV (no dates), Tasnim and Fars (no connection from cloud servers) and Iran International (empty feed) could not be used.
- Israeli feeds are general news while US feeds are world sections, so attention shares are indicative, not like-for-like. Times of Israel and i24NEWS block automated access from cloud servers.
- Short feeds lose items. A feed that carries 10 items and is polled every 6 hours drops articles on a busy day. Such runs are flagged in source health, not repaired.
- RSS feeds only carry recent items, so trends become meaningful after the collector has run for several days.
- GDELT results carry titles only, and it matches keywords in the full article text, so backfilled articles whose title lacks the keyword are filtered out. It is capped at 250 articles per day per query; a capped day is not marked complete.
- Reprint removal and story grouping compare headline words only (Jaccard similarity), so paraphrased headlines that share few words are treated as different stories. Grouping is deliberately conservative: one event can show up as two or three stories rather than risk merging unrelated ones.
- The small spaCy model was trained on general news and web text. It misses some names in headlines, and the labeled sample is 50 articles from one topic and one week.

</details>

<details>
<summary><b>Project structure</b></summary>

```
osint_monitor/
  sources.py     list of RSS feeds, tagged by country
  http.py        polite fetching: User-Agent, robots.txt, timeouts, retries
  collector.py   fetch, clean, deduplicate and store articles; source health; pruning
  gdelt.py       historical backfill from the GDELT DOC API
  dedupe.py      reprint removal and story grouping by headline similarity
  entities.py    names and places: spaCy NER with a regex fallback
  analyzer.py    keyword filter, fixed panel, daily counts, spikes, country comparison
  assessment.py  key judgments, noise tests, confidence, what changed in 24 hours
  gdelt_events.py    daily Iran counts from the GDELT event files, 2018 to now
  warning.py         the strike-watch reading: today against a peacetime baseline
  backtest.py        scoring against past strikes, with false alarms and exact intervals
  backtest_report.py writes docs/BACKTEST.md
  theaters.py        the narrow sign, tested on wars outside Iran
  strike_watch.py    three wars and now: wording, record, append-only log
  watch_charts.py    its charts
  official.py        US and UK travel notices and IAEA news, read at the source
  regional.py        Hebrew, Arabic and Persian coverage, shown apart
  report.py      Markdown report and charts
  brief.py       HTML and PDF brief (templates/brief.html)
  evaluate.py    scores the heuristics against hand-labeled articles
  models.py      typed shapes of the data passed between modules
  cli.py         command-line interface (osint-monitor)
history/         daily series 2018 to 2026, 13-source data, event ledger, indications matrix
tools/           re-download the source-map data and compare
tests/           188 tests, no network: faked HTTP, a sample feed, a labeled sample
docs/            assessment, protocol, backtest results, audit of the first version
.github/         scheduled collection (every 6 hours) and CI
```

The code is fully type-annotated and checked with `mypy --strict`. See [CHANGELOG.md](CHANGELOG.md) for what changed and why.

</details>

## How it was built

Design, code and source research were done with AI assistance (Claude), including AI-simulated reviewers. One, in the role of a veteran warning analyst, attacked the design before the results and the claims after them. It changed the baseline, the scored period and the headline claim, and it caught a departure order the tool had missed. The commit history shows the order.

## Open questions

Each came out of a result here and can be tested in the same way: rules first, then scores.

1. **Do diplomatic departures measure fear of retaliation, not intent to attack?** They came before the first two wars with Iran and in Ukraine, where Western missions expected to be in danger, and not before US surprise strikes on Venezuela and Cuba. *Test:* classify a new list of openings by whether Western missions were exposed, before looking at coverage.
2. **Is the pattern departures together with active talks?** Coverage of talks was unusually high before the first two wars with Iran, and lower in the false alarms checked. In January 2027 Iran was refusing direct talks, so the pattern did not repeat. *Test:* fix the combined rule now and score it only on future events and other theaters.
3. **Do talks prevent wars, or only come before them?** Talks are most intense when war is most likely, so a peak before a war may be prevention that failed, like finding many fire engines near large fires. *Test:* match crises by severity, using force movements and threats, then compare those with and without talks: how many opened into war, and how long it took. Coverage of talks must be separated from talks that took place.
4. **Does news add anything to prediction markets?** *Test:* compare the date each first moved, on archived market prices, and whether coverage still adds information once the price is known.
5. **Do local-language media move first?** *Test:* after a year of Hebrew, Arabic and Persian collection, compare the timing of the same story across languages.
6. **What do called-off strikes have in common?** The ledger holds 17 near misses, the last of which ended in the January 2027 war. *Test:* compare who called each one off, after what, and what was public that day.

7. **Do the last hours say more than the last weeks?** Before January 2027 the clearest signs were a staff withdrawal notice and a prediction market price, hours ahead. *Test:* read both by the hour, with rules fixed first, and count how often they move and nothing follows.

Smaller improvements: a second person labeling the samples, and story grouping by meaning instead of shared headline words.

## Use and limits

- **Independent student research.** It represents no institution, employer or government, and no outlet or data provider listed here endorses it.
- **Not a forecast, a warning service or advice.** Every automatic measure missed the January 2027 war. Do not use it for safety, travel, financial or operational decisions. For safety, follow the official authorities where you are.
- **Open sources only.** Public data, no accounts bypassed, no confidential information.
- **Event descriptions follow the linked reports.** Attribution is recorded with a confidence level and is not a finding by this project.
- **Forks are not this project.** Say what you changed, and do not present your results as mine.

Full text: [DISCLAIMER.md](DISCLAIMER.md). To report an error or ask for material to be removed, [open an issue](https://github.com/guyshalom1/osint-news-monitor/issues).

## License

The code is under the [MIT License](LICENSE), which comes without warranty or liability. Third-party data and headlines are not covered by it: see [DATA.md](DATA.md) for the source and terms of each series.
