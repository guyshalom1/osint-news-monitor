"""News sources the monitor collects from.

Each source is a public RSS feed, tagged with the country of the outlet so
coverage can be compared between countries. Keeping the list in one place
makes it easy to add or remove sources without touching the rest of the code.

All feeds are in English, so the same keywords work for every country.
"""

# name: (country, feed URL)
# Removed after testing from GitHub's servers: Times of Israel and i24NEWS
# (return a web page, not a feed) and Wall Street Journal (no longer updated).
# Ynetnews: the old feed (3089) died; 3082 works but updates slowly.
FEEDS: dict[str, tuple[str, str]] = {
    # Israel
    "Haaretz": ("Israel", "https://www.haaretz.com/srv/haaretz-latest-headlines"),
    "Jerusalem Post": ("Israel", "https://rss.jpost.com/rss/rssfeedsfrontpage.aspx"),
    "Israel Hayom": ("Israel", "https://www.israelhayom.com/feed/"),
    "Israel National News": ("Israel", "https://www.israelnationalnews.com/Rss.aspx"),
    "JNS": ("Israel", "https://www.jns.org/feed/"),
    "Ynetnews": ("Israel", "https://www.ynetnews.com/Integration/StoryRss3082.xml"),
    "Globes": ("Israel", "https://en.globes.co.il/WebService/Rss/RssFeeder.asmx/FeederNode?iID=942"),
    # United States (world sections)
    "New York Times": ("US", "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"),
    "NPR": ("US", "https://feeds.npr.org/1004/rss.xml"),
    "Fox News": ("US", "https://moxie.foxnews.com/google-publisher/world.xml"),
    "CBS News": ("US", "https://www.cbsnews.com/latest/rss/world"),
    "ABC News": ("US", "https://abcnews.go.com/abcnews/internationalheadlines"),
    # Iran: state and state-affiliated English-language outlets. They show the
    # official line, not Iranian public opinion, and they cover Iran as home
    # news, so their share of attention is not comparable with the others.
    # Tested from GitHub's servers: Press TV (no dates in the feed), Tasnim and
    # Fars (no connection) and Iran International (empty feed) are not usable.
    "IRNA": ("Iran", "https://en.irna.ir/rss"),
    "Mehr News": ("Iran", "https://en.mehrnews.com/rss"),
    "Tehran Times": ("Iran", "https://www.tehrantimes.com/rss"),
    # International
    "BBC Middle East": ("International", "https://feeds.bbci.co.uk/news/world/middle_east/rss.xml"),
    "Al Jazeera": ("International", "https://www.aljazeera.com/xml/rss/all.xml"),
    "The Guardian World": ("International", "https://www.theguardian.com/world/rss"),
    "UN News": ("International", "https://news.un.org/feed/subscribe/en/news/all/rss.xml"),
}

# The region's own languages, collected and shown separately from the English
# panel: a panel that gains sources looks like coverage that is growing.
# name: (language, feed URL). Tested 31 December 2026. Not usable: Radio Farda
# (robots.txt disallows it), IRNA and ISNA in Persian (no connection).
REGIONAL_FEEDS: dict[str, tuple[str, str]] = {
    "Ynet": ("Hebrew", "https://www.ynet.co.il/Integration/StoryRss2.xml"),
    "Ynet flashes": ("Hebrew", "https://www.ynet.co.il/Integration/StoryRss1854.xml"),
    "Maariv": ("Hebrew", "https://www.maariv.co.il/Rss/RssChadashot"),
    "Maariv flashes": ("Hebrew", "https://www.maariv.co.il/Rss/RssFeedsMivzakiChadashot"),
    "BBC Arabic": ("Arabic", "https://feeds.bbci.co.uk/arabic/rss.xml"),
    "Al Jazeera Arabic": ("Arabic", "https://www.aljazeera.net/rss"),
    "France 24 Arabic": ("Arabic", "https://www.france24.com/ar/rss"),
    "BBC Persian": ("Persian", "https://feeds.bbci.co.uk/persian/rss.xml"),
}
LANGUAGE = {name: language for name, (language, _) in REGIONAL_FEEDS.items()}
# Iran, Iranian(s) and Tehran in each language. Prefixes such as the Hebrew
# "the" and "in" are attached to the word, so these are matched inside words.
REGIONAL_KEYWORDS = {
    "Hebrew": ("\u05d0\u05d9\u05e8\u05d0\u05df", "\u05d0\u05d9\u05e8\u05d0\u05e0",
               "\u05d8\u05d4\u05e8\u05d0\u05df"),
    "Arabic": ("\u0625\u064a\u0631\u0627\u0646", "\u0627\u064a\u0631\u0627\u0646",
               "\u0637\u0647\u0631\u0627\u0646"),
    "Persian": ("\u0627\u06cc\u0631\u0627\u0646", "\u062a\u0647\u0631\u0627\u0646"),
}

# GDELT reports an article's website domain, not the outlet's name, so the same
# outlet shows up twice: "Jerusalem Post" (RSS) and "jpost.com" (GDELT). This
# maps the domain to the feed name so each outlet is counted once and gets its
# country. Domains that are not here stay as they are.
DOMAIN_TO_OUTLET = {
    "haaretz.com": "Haaretz", "jpost.com": "Jerusalem Post",
    "israelhayom.com": "Israel Hayom",
    "israelnationalnews.com": "Israel National News", "jns.org": "JNS",
    "ynetnews.com": "Ynetnews", "globes.co.il": "Globes",
    "en.globes.co.il": "Globes", "nytimes.com": "New York Times",
    "npr.org": "NPR", "foxnews.com": "Fox News", "cbsnews.com": "CBS News",
    "abcnews.go.com": "ABC News", "irna.ir": "IRNA", "en.irna.ir": "IRNA",
    "mehrnews.com": "Mehr News", "en.mehrnews.com": "Mehr News",
    "tehrantimes.com": "Tehran Times", "aljazeera.com": "Al Jazeera",
    "theguardian.com": "The Guardian World", "news.un.org": "UN News",
}


def outlet_name(source: str) -> str:
    """The outlet's feed name for a GDELT domain such as "jpost.com", else unchanged."""
    domain = source.lower()
    if domain.startswith("www."):
        domain = domain[4:]
    return DOMAIN_TO_OUTLET.get(domain, source)


SOURCES = {name: url for name, (_, url) in FEEDS.items()}
COUNTRY = {name: country for name, (country, _) in FEEDS.items()}

# Outlets' own names. They appear in headlines ("BBC finds...") but are not
# part of the story, so the entity analysis ignores them.
OUTLET_NAMES = {
    "BBC", "Al Jazeera", "Times of Israel", "Jerusalem Post", "Guardian",
    "The Guardian", "UN News", "Israel Hayom", "Haaretz", "JNS", "Globes", "Ynet", "Ynetnews",
    "Israel National News", "New York Times", "NPR", "Fox News", "Fox",
    "Wall Street Journal", "WSJ", "CBS News", "CBS", "ABC News", "ABC",
    "IRNA", "Mehr", "Mehr News", "Tehran Times", "Press TV",
}
