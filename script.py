import os
import re
import sys
import time
import ssl
import urllib3
import requests
import feedparser
import pandas as pd
import gspread
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from urllib.parse import quote_plus
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import AuthorizedSession, Request

sys.stdout.reconfigure(encoding="utf-8")

# =========================================================
# AUTHENTICATION
# =========================================================
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

creds = Credentials.from_service_account_file(
    "service_account.json",
    scopes=scope,
)


def disable_global_ssl_verification():
    for var in ("GOOGLE_API_CA_BUNDLE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE"):
        os.environ.pop(var, None)

    ssl._create_default_https_context = ssl._create_unverified_context
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_requests_session():
    session = requests.Session()

    disable_ssl = os.getenv("DISABLE_SSL_VERIFY", "").lower() in ("1", "true", "yes")
    if disable_ssl:
        disable_global_ssl_verification()
        session.verify = False
        return session

    ca_bundle_path = (
        os.getenv("GOOGLE_API_CA_BUNDLE")
        or os.getenv("REQUESTS_CA_BUNDLE")
        or os.getenv("CURL_CA_BUNDLE")
    )

    if ca_bundle_path:
        if not os.path.isfile(ca_bundle_path):
            raise FileNotFoundError(
                f"CA bundle file not found: {ca_bundle_path}. "
                "Set GOOGLE_API_CA_BUNDLE or REQUESTS_CA_BUNDLE to a valid CA bundle."
            )
        session.verify = ca_bundle_path

    return session


class VerifiedHTTPClient(gspread.http_client.HTTPClient):
    def __init__(self, auth, session=None):
        self.timeout = 30

        if session is not None:
            auth_request = Request(session)
            authorized = AuthorizedSession(auth, auth_request=auth_request)
            authorized.verify = session.verify
            self.session = authorized
        else:
            super().__init__(auth, session)


client = gspread.authorize(
    creds,
    http_client=VerifiedHTTPClient,
    session=get_requests_session(),
)

# =========================================================
# DATE FILTER (from April 1, 2026)
# =========================================================
Q1_START = datetime(2026, 4, 1)

# =========================================================
# RSS FEEDS
# =========================================================
RSS_FEEDS = [
    ("Artificial Intelligence", "https://news.google.com/rss/search?q=Artificial+Intelligence+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Generative AI", "https://news.google.com/rss/search?q=Generative+AI+sports+media+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("AI Broadcast", "https://news.google.com/rss/search?q=AI+broadcast+technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("AI Production", "https://news.google.com/rss/search?q=AI+sports+production+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("SportsTech", "https://news.google.com/rss/search?q=SportsTech+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Sports Technology", "https://news.google.com/rss/search?q=Sports+Technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Sports Analytics", "https://news.google.com/rss/search?q=sports+analytics+technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Wearables", "https://news.google.com/rss/search?q=wearable+technology+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Broadcast", "https://news.google.com/rss/search?q=sports+broadcasting+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Broadcast Tech", "https://news.google.com/rss/search?q=broadcast+technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Live Production", "https://news.google.com/rss/search?q=live+sports+production+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Remote Production", "https://news.google.com/rss/search?q=remote+production+broadcast+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Cloud Production", "https://news.google.com/rss/search?q=cloud+broadcast+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("AR VR", "https://news.google.com/rss/search?q=AR+VR+sports+broadcast+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Mixed Reality", "https://news.google.com/rss/search?q=Mixed+Reality+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Virtual Production", "https://news.google.com/rss/search?q=virtual+production+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("SportsTech Funding", "https://news.google.com/rss/search?q=SportsTech+funding+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("MediaTech Funding", "https://news.google.com/rss/search?q=MediaTech+startup+funding+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Sports VC", "https://news.google.com/rss/search?q=SportsTech+venture+capital+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Creator Economy", "https://news.google.com/rss/search?q=creator+economy+media+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Sports Creators", "https://news.google.com/rss/search?q=sports+creator+economy+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Media Rights", "https://news.google.com/rss/search?q=sports+media+rights+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Broadcast Rights", "https://news.google.com/rss/search?q=broadcast+rights+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Rights Deal", "https://news.google.com/rss/search?q=media+rights+deal+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("OTT", "https://news.google.com/rss/search?q=OTT+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Streaming", "https://news.google.com/rss/search?q=sports+streaming+platform+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Fan Engagement", "https://news.google.com/rss/search?q=fan+engagement+sports+technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Cricket", "https://news.google.com/rss/search?q=international+cricket+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Football", "https://news.google.com/rss/search?q=international+football+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Tennis", "https://news.google.com/rss/search?q=international+tennis+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Badminton", "https://news.google.com/rss/search?q=international+badminton+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Kabaddi", "https://news.google.com/rss/search?q=kabaddi+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Rugby", "https://news.google.com/rss/search?q=international+rugby+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Formula 1", "https://news.google.com/rss/search?q=Formula+1+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Sports Innovation", "https://news.google.com/rss/search?q=sports+innovation+technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("AI Gameplay", "https://news.google.com/rss/search?q=AI+in+sports+gameplay+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Smart Stadium", "https://news.google.com/rss/search?q=smart+stadium+innovation+when:7d&hl=en-US&gl=US&ceid=US:en"),
]

# =========================================================
# SOURCE NAME
# =========================================================
def get_feed_name(feed, feed_url):
    try:
        if hasattr(feed, "feed") and "title" in feed.feed:
            return feed.feed.title.strip()
    except Exception:
        pass

    domain = feed_url.replace("https://", "").replace("http://", "").split("/")[0]

    domain_map = {
        "techcrunch.com": "TechCrunch",
        "venturebeat.com": "VentureBeat",
        "sportstechx.com": "SportsTechX",
        "sportbusiness.com": "SportBusiness",
        "sportsbusinessjournal.com": "SBJ",
        "theverge.com": "The Verge",
        "technologyreview.com": "MIT Tech Review",
        "streamingmedia.com": "Streaming Media",
        "roadtovr.com": "Road to VR",
        "news.google.com": "Google News",
    }

    return domain_map.get(domain, domain)


# =========================================================
# INSIGHT FUNCTION
# =========================================================
def generate_insight(title):
    title = title.lower()

    if "funding" in title or "raises" in title or "raised" in title:
        return "Startup secured funding → growth & investor confidence"
    if "acquire" in title:
        return "Acquisition → expansion or market consolidation"
    if "launch" in title:
        return "Product launch → innovation signal"
    if "partnership" in title:
        return "Strategic partnership → scaling opportunity"
    return "General update → monitor"


# =========================================================
# RELEVANCE FILTER
# =========================================================
def is_relevant(title):
    keywords = [
        "funding", "raises", "raised", "acquire", "acquired",
        "launch", "launches", "partnership", "investment",
        "expansion", "deal", "merger", "merged", "invested", "deals",
        "launched", "expands", "fundings", "synergy", "burn rate",
        "surpasses", "early mover", "stealthy",
    ]
    return any(k in title.lower() for k in keywords)


# =========================================================
# EVENT SIGNATURE
# =========================================================
def extract_event_signature(title):
    title = title.lower()

    if "raise" in title or "funding" in title:
        event_type = "funding"
    elif "acquire" in title:
        event_type = "acquisition"
    elif "launch" in title:
        event_type = "launch"
    else:
        event_type = "other"

    amount_match = re.search(r"\$(\d+)\s?(m|b)", title)
    amount = amount_match.group(0) if amount_match else ""

    valuation_match = re.search(r"\$?\d+\s?b valuation|\$?\d+\s?b", title)
    valuation = valuation_match.group(0) if valuation_match else ""

    return event_type, amount, valuation


# =========================================================
# READ STARTUPS
# =========================================================
def get_existing_keys(sheet):
    data = sheet.get_all_values()

    if len(data) <= 1:
        return set()

    return set((row[1], row[2]) for row in data[1:] if len(row) > 2)


def fetch_startup_news(startup, startup_map, startup_pattern):
    articles = []

    try:
        query = f"{startup} (funding OR acquisition OR launch) after:2026-01-01"
        encoded_query = quote_plus(query)
        google_url = f"https://news.google.com/rss/search?q={encoded_query}"
        feed = feedparser.parse(google_url)
        source_name = get_feed_name(feed, google_url)

        for entry in feed.entries[:20]:
            if not hasattr(entry, "published_parsed") or entry.published_parsed is None:
                continue

            published_time = datetime(*entry.published_parsed[:6])
            if published_time < Q1_START:
                continue

            title_raw = entry.get("title", "")
            title = title_raw.lower()

            if not is_relevant(title):
                continue

            if not startup_pattern.search(title_raw):
                continue

            articles.append([
                startup_map[startup],
                title_raw,
                entry.get("link", ""),
                entry.get("published", ""),
                source_name,
                generate_insight(title_raw),
                datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            ])
    except Exception as exc:
        print(f"Error processing {startup}: {exc}")

    return articles


def collect_startup_articles(startups, startup_map, startup_patterns):
    if not startups:
        return []

    all_articles = []
    max_workers = min(8, max(4, len(startups)))

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(fetch_startup_news, startup, startup_map, startup_patterns[startup])
            for startup in startups
        ]

        for future in as_completed(futures):
            all_articles.extend(future.result())

    return all_articles


def main():
    max_retries = 3

    for retry_count in range(max_retries):
        try:
            sheet = client.open("Startup Tracker").sheet1
            data = sheet.get_all_records()
            break
        except Exception as exc:
            if retry_count >= max_retries - 1:
                print(f"Failed to connect after {max_retries} retries: {exc}")
                raise
            print(f"Connection error, retrying ({retry_count + 1}/{max_retries})...")
            time.sleep(2 ** (retry_count + 1))
    else:
        raise RuntimeError("Unable to access the Startup Tracker sheet")

    startup_map = {
        row["Startup Name"].strip().lower(): row["Startup Name"].strip()
        for row in data
        if row.get("Startup Name")
    }
    startups = list(startup_map.keys())
    startup_patterns = {
        startup: re.compile(rf"(?<!\\w){re.escape(startup)}(?!\\w)", re.IGNORECASE)
        for startup in startups
    }

    print("Startups loaded:", startups)
    print("Processing startup news and feed updates...")

    all_articles = collect_startup_articles(startups, startup_map, startup_patterns)

    rss_results = []
    max_feed_workers = min(8, max(4, len(RSS_FEEDS)))

    with ThreadPoolExecutor(max_workers=max_feed_workers) as executor:
        futures = {
            executor.submit(feedparser.parse, feed_url[1]): feed_url[1]
            for feed_url in RSS_FEEDS
        }

        for future in as_completed(futures):
            try:
                feed = future.result()
                rss_results.append((feed, get_feed_name(feed, futures[future])))
            except Exception as exc:
                print(f"Error loading feed {futures[future]}: {exc}")

    for feed, source_name in rss_results:
        for entry in feed.entries[:20]:
            title_raw = entry.get("title", "")
            title = title_raw.lower()

            if not is_relevant(title):
                continue

            matching_startups = [
                startup for startup in startups
                if startup_patterns[startup].search(title_raw)
            ]

            if not matching_startups:
                continue

            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published_time = datetime(*entry.published_parsed[:6])
            else:
                published_time = datetime.now(timezone.utc)

            if published_time < Q1_START:
                continue

            fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            for startup in matching_startups:
                all_articles.append([
                    startup_map[startup],
                    title_raw,
                    entry.get("link", ""),
                    entry.get("published", ""),
                    source_name,
                    generate_insight(title_raw),
                    fetched_at,
                ])

    event_groups = {}
    for row in all_articles:
        startup, title = row[0], row[1]
        event_type, amount, valuation = extract_event_signature(title)

        if event_type == "other" or (amount == "" and valuation == ""):
            continue

        key = f"{startup}_{event_type}_{amount}_{valuation}"
        if key not in event_groups or len(title) > len(event_groups[key][1]):
            event_groups[key] = row

    all_articles = list(event_groups.values())

    df = pd.DataFrame(all_articles, columns=[
        "Startup Name",
        "Title",
        "Link",
        "Published",
        "Source",
        "Insights",
        "Fetched At",
    ])

    output_sheet = client.open("Startup Tracker").worksheet("Master")
    existing_keys = get_existing_keys(output_sheet)
    title_link_pairs = df[["Title", "Link"]].apply(tuple, axis=1)
    df_new = df[~title_link_pairs.isin(existing_keys)]

    print(f"\nNew rows: {len(df_new)}")

    status_sheet = client.open("Startup Tracker").worksheet("System_Status")
    current_time = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    if df_new.empty:
        print("No new updates — system ran successfully")
        status_sheet.update([["Last Updated", "Status", "New Records"]], "A1")
        status_sheet.update([[current_time, "No New Updates", 0]], "A2")
    else:
        output_sheet.append_rows(df_new.values.tolist(), value_input_option="RAW")
        print("Only NEW insights added")
        status_sheet.update([["Last Updated", "Status", "New Records"]], "A1")
        status_sheet.update([[current_time, "Updated", len(df_new)]], "A2")


if __name__ == "__main__":
    main()