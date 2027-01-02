# Changelog

## Unreleased

- **Disclaimer and data terms**: [DISCLAIMER.md](DISCLAIMER.md), [DATA.md](DATA.md), and a line in the brief and the report.
- **Shorter stored summaries**: feed summaries are cut to 300 characters, in new and existing rows, because the database is public and some feeds carry long extracts. Keyword matching loses about 0.6% of matching articles; the backtest does not use them.
- **Forks identify themselves**: the User-Agent links to the repository that runs the tool.
- **January 2027 war**: the measures read under unchanged rules. None rang. [docs/THIRD_WAR.md](docs/THIRD_WAR.md).
- **Three wars everywhere**: the event ledger, sign matrix, charts, tables, live report and brief now include the war that opened on 1 January 2027. It is shown, not scored: the frozen backtest counts are unchanged. While a war is under way the report says so instead of comparing today with a run-up, and war days stay out of the baseline.
- **What followed each alarm**: 63 waves of preparation reports since 2018 compared with the ledger (`waves.py`), and a 30-day version of the test. Exploratory.
- **Source map**: 13 open sources (news, Wikipedia, oil, shekel, GPS jamming, Iranian internet) under one alarm budget, plus airspace warnings and prediction markets. Only one rang before the wars of June 2025 and February 2026, and it was built with hindsight. [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md).
- **US military aircraft**: tankers and heavy transports counted daily for 20 months from the adsb.lol archive. All three measures rang in the fortnight before February 2026, none before June 2025.

## 1.1.0 (2026-12-31)

The question changed from "how is Iran covered?" to "does coverage warn of a war?".

- **Backtest** of US and Israeli strikes on Iran since 2018, on GDELT's daily event files: protocol, ledger (35 strikes on land, 17 near misses, 20 related events) and scored days committed before the scores. Results in [docs/BACKTEST.md](docs/BACKTEST.md): the pre-set index failed, a second measure rang before both wars and in 58 other episodes, no better than a coin flip.
- **Third test**: a narrow sign built from the false alarms (7 instead of 58 on Iran), then applied unchanged to 9 openings in other theaters. It caught 1.
- **Strike watch** in the report and the brief: today against the run-up to both wars and to crises that were called off, the track record, a sourced matrix of visible signs, and what the measure cannot tell.
- **Official notices**: US travel advisories, UK travel advice for 11 countries and IAEA news, read at the source and checked for departure language. Standing orders are listed whatever their age.
- **Hebrew, Arabic and Persian feeds**, shown apart from the English panel.
- **Forward log** on the `readings` branch: one commit per reading, never rewritten.
- `osint-monitor backtest`, and `report --history --log`.
- The brief's bottom line opens with the strike watch.

## 1.0.0 (2026-11-11)

Based on a full audit of the earlier code against live data: [docs/AUDIT.md](docs/AUDIT.md).

### Method

- **Fixed panel for trends.** Volume, tone, peak and spike detection now use the RSS feeds outside the topic country. GDELT backfill and home press are counted separately and shown as separate segments in the chart. Why: backfill is uneven from day to day, and Iranian state outlets supplied over half of all matching articles.
- **Noise tests.** A change in volume, tone, a name's share or a framing gap is only called when it is larger than its 95% sampling margin. The framing comparison uses a Bonferroni-corrected bar.
- **Confidence can drop.** One level down when a finding does not hold without the busiest outlet, or when a measured move cannot be confirmed at the sample size.
- **Tone word lists revised** after reading matches in context. "war", "envoy", "delegation" and "agreement" removed; inflected forms added; negated terms and reported failures of diplomacy no longer count.
- **Spike detection** compares each day with the other days at 3 standard deviations with a counting-noise floor. The earlier rule fired in about half of all weeks of pure random variation.
- **Framing comparison** skips a country's own name, uses feed articles only, and attaches a caveat to any gap against home press.
- **Names are merged per article**, so one article cannot count twice for one person.

### Features

- **Daily brief** in HTML (self-contained, charts embedded) and optional PDF: bottom line, key judgments with confidence, what changed, coverage, framing by country, source caveats.
- **spaCy NER** for names, with the regex kept as a fallback. `--ner auto|spacy|regex`.
- **`osint-monitor evaluate`** scores name extraction and the tone lists against 50 hand-labeled articles.
- **Source health** now flags feeds that turned over completely between runs.
- **`prune`** and **`check`** commands for retention and database integrity.

### Engineering

- `http.py`: project User-Agent, robots.txt (RFC 9309), 20-second timeout, retries with exponential backoff and jitter, `Retry-After` honored.
- Headlines escaped in Markdown tables and links; site names stripped from displayed headlines.
- Type hints throughout, checked with `mypy --strict`. `logging` instead of `print`.
- `pyproject.toml` with metadata, the `osint-monitor` entry point, and optional extras `nlp`, `pdf`, `dev`. `requirements.txt` and `pytest.ini` removed.
- MIT license, Makefile (`make install`, `make check`, `make run`, `make evaluate`).
- CI: lint, type check and tests on Python 3.10 and 3.13, a run without the optional dependencies, and an informational live-feed check on pull requests.
- Database and reports moved to the `data` branch (one commit, replaced on every run). Snapshots kept 14 days as workflow artifacts.
- Tests: 70 to 135, 97% line coverage. Two existing volume tests now use larger samples, because 30 against 20 articles is correctly no longer called a rise.

### Schema

- `articles.origin` column (`rss` or `gdelt`), added and backfilled automatically on first open.
