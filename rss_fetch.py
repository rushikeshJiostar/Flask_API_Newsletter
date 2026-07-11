import feedparser
import gspread
import gspread.http_client
import requests
import urllib3
import ssl
import os
import pandas as pd
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import AuthorizedSession, Request
from datetime import datetime

# -----------------------------
# SSL / REQUESTS CONFIG
# -----------------------------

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


# -----------------------------
# GOOGLE SHEETS CONFIG
# -----------------------------

SERVICE_ACCOUNT_FILE = "service_account.json"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE,
    scopes=SCOPES
)

client = gspread.authorize(
    creds,
    http_client=VerifiedHTTPClient,
    session=get_requests_session(),
)

SPREADSHEET_NAME = "Startup Tracker"
SHEET_NAME = "Master"

worksheet = client.open(SPREADSHEET_NAME).worksheet(SHEET_NAME)

# -----------------------------
# RSS FEEDS
# -----------------------------

RSS_FEEDS = [
    ("Artificial Intelligence","https://news.google.com/rss/search?q=Artificial+Intelligence+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Generative AI","https://news.google.com/rss/search?q=Generative+AI+sports+media+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Sports Technology","https://news.google.com/rss/search?q=Sports+Technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("SportsTech","https://news.google.com/rss/search?q=SportsTech+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Broadcast","https://news.google.com/rss/search?q=sports+broadcasting+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Broadcast Technology","https://news.google.com/rss/search?q=broadcast+technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Media Rights","https://news.google.com/rss/search?q=sports+media+rights+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Broadcast Rights","https://news.google.com/rss/search?q=broadcast+rights+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("OTT","https://news.google.com/rss/search?q=OTT+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Fan Engagement","https://news.google.com/rss/search?q=fan+engagement+sports+technology+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Creator Economy","https://news.google.com/rss/search?q=creator+economy+media+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Sports Funding","https://news.google.com/rss/search?q=SportsTech+funding+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Media Funding","https://news.google.com/rss/search?q=MediaTech+startup+funding+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("AR VR","https://news.google.com/rss/search?q=AR+VR+sports+broadcast+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Mixed Reality","https://news.google.com/rss/search?q=Mixed+Reality+sports+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Cricket","https://news.google.com/rss/search?q=international+cricket+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Football","https://news.google.com/rss/search?q=international+football+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Tennis","https://news.google.com/rss/search?q=international+tennis+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Kabaddi","https://news.google.com/rss/search?q=kabaddi+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Badminton","https://news.google.com/rss/search?q=international+badminton+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Rugby","https://news.google.com/rss/search?q=international+rugby+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Formula1","https://news.google.com/rss/search?q=Formula+1+when:7d&hl=en-US&gl=US&ceid=US:en"),
    ("Innovation","https://news.google.com/rss/search?q=sports+innovation+technology+when:7d&hl=en-US&gl=US&ceid=US:en")
]

# -----------------------------
# FETCH NEWS
# -----------------------------

news = []
seen_links = set()

for _, url in RSS_FEEDS:

    feed = feedparser.parse(url)

    for entry in feed.entries:

        link = entry.get("link", "").strip()

        if not link or link in seen_links:
            continue

        seen_links.add(link)

        title = entry.get("title", "").strip()

        try:
            published = datetime(
                *entry.published_parsed[:6]
            ).strftime("%Y-%m-%d %H:%M:%S")
        except:
            published = ""

        source = ""

        if " - " in title:
            source = title.split(" - ")[-1]

        news.append([
            published,
            link,
            source,
            title
        ])

# -----------------------------
# SORT
# -----------------------------

df = pd.DataFrame(
    news,
    columns=[
        "Published",
        "Link",
        "Entity Name",
        "Title"
    ]
)

df = df.sort_values(
    by="Published",
    ascending=False
)

# -----------------------------
# WRITE TO SHEET
# -----------------------------

worksheet.clear()

worksheet.append_row([
    "Published",
    "Link",
    "Entity Name",
    "Title"
])

worksheet.append_rows(df.values.tolist())

print(f"Successfully added {len(df)} articles.")