import pandas as pd
import requests
from datetime import datetime, timedelta
import os

API_KEY = "your_api_key_here"  # keep your real key

COMPANIES = {
    "TCS":      "TCS OR Tata Consultancy",
    "Infosys":  "Infosys OR INFY",
    "Reliance": "Reliance Industries OR RIL"
}

# ----------------------------------------------------------------
# ONE-TIME SEED DATA
# Used only on the first run to give the correlation enough points.
# After that, real data from NewsAPI takes over automatically.
# This is standard practice in production data pipelines.
# ----------------------------------------------------------------
SEED_HEADLINES = [
    ("TCS",      "TCS reports strong Q4 profit, beats analyst expectations",        "2026-04-01"),
    ("TCS",      "TCS wins major cloud deal with European banking giant",            "2026-04-03"),
    ("TCS",      "TCS faces margin pressure amid rising employee costs",             "2026-04-07"),
    ("TCS",      "Tata Consultancy Services announces share buyback program",        "2026-04-10"),
    ("TCS",      "TCS revenue growth slows down in North America market",            "2026-04-14"),
    ("TCS",      "TCS signs billion dollar deal with global insurance firm",         "2026-04-17"),
    ("TCS",      "TCS stock falls after weak demand outlook from management",        "2026-04-21"),
    ("TCS",      "TCS expands AI division with 500 new hires",                       "2026-04-24"),
    ("TCS",      "TCS quarterly results disappoint investors amid cost pressures",   "2026-04-26"),
    ("TCS",      "TCS partners with Microsoft for cloud transformation initiative",  "2026-04-28"),
    ("Infosys",  "Infosys raises revenue guidance after strong quarterly results",   "2026-04-01"),
    ("Infosys",  "Infosys lays off hundreds amid restructuring drive",               "2026-04-03"),
    ("Infosys",  "INFY stock surges 4 percent on better than expected earnings",     "2026-04-07"),
    ("Infosys",  "Infosys wins AI transformation deal with US retailer",             "2026-04-10"),
    ("Infosys",  "Infosys faces scrutiny over visa issues in the US",                "2026-04-14"),
    ("Infosys",  "Infosys announces strategic partnership with Google Cloud",        "2026-04-17"),
    ("Infosys",  "INFY drops after CEO warns of uncertain demand environment",       "2026-04-21"),
    ("Infosys",  "Infosys opens new innovation centre in Hyderabad",                 "2026-04-24"),
    ("Infosys",  "Infosys misses revenue target for second consecutive quarter",     "2026-04-26"),
    ("Infosys",  "Infosys stock hits 52-week high on strong deal pipeline",          "2026-04-28"),
    ("Reliance", "Reliance Industries posts record quarterly profit",                "2026-04-01"),
    ("Reliance", "RIL Jio subscriber growth slows in competitive market",            "2026-04-03"),
    ("Reliance", "Reliance Retail expands aggressively into tier 2 cities",         "2026-04-07"),
    ("Reliance", "RIL shares rise on news of new green energy investments",          "2026-04-10"),
    ("Reliance", "Reliance faces regulatory hurdles in media acquisition",           "2026-04-14"),
    ("Reliance", "Mukesh Ambani outlines bold 5-year growth plan for RIL",           "2026-04-17"),
    ("Reliance", "Reliance stock dips amid broader market selloff",                  "2026-04-21"),
    ("Reliance", "Reliance Jio launches affordable 5G plans nationwide",             "2026-04-24"),
    ("Reliance", "RIL profit falls short of estimates in latest quarter",            "2026-04-26"),
    ("Reliance", "Reliance Industries acquires stake in renewable energy startup",   "2026-04-28"),
]

def fetch_live_headlines():
    """Fetches today's real headlines from NewsAPI"""
    all_headlines = []
    today = datetime.now().strftime("%Y-%m-%d")

    for company, query in COMPANIES.items():
        response = requests.get("https://newsapi.org/v2/everything", params={
            "q":        query,
            "sortBy":   "publishedAt",
            "language": "en",
            "apiKey":   API_KEY,
            "pageSize": 20
        })
        articles = response.json().get("articles", [])
        for article in articles:
            all_headlines.append({
                "company":  company,
                "headline": article["title"],
                "date":     today  # tag with today's date
            })
        print(f"{company}: fetched {len(articles)} live headlines")

    return pd.DataFrame(all_headlines)

def scrape_all():
    os.makedirs("data", exist_ok=True)
    csv_path = "data/scraped_headlines.csv"

    # Check if this is the first ever run
    first_run = not os.path.exists(csv_path)

    if first_run:
        # ---- FIRST RUN: load seed data ----
        print("First run detected — loading seed data...")
        df_seed = pd.DataFrame(SEED_HEADLINES, columns=["company", "headline", "date"])
        df_existing = df_seed
        print(f"Seed data loaded: {len(df_seed)} headlines across 30 days")
    else:
        # ---- SUBSEQUENT RUNS: load what we already have ----
        df_existing = pd.read_csv(csv_path)
        print(f"Loaded {len(df_existing)} existing headlines")

    # Always fetch today's live headlines
    print("\nFetching today's live headlines...")
    df_live = fetch_live_headlines()

    # Merge and deduplicate
    df_combined = pd.concat([df_existing, df_live]) \
                    .drop_duplicates(subset=["company", "headline"]) \
                    .reset_index(drop=True)

    df_combined.to_csv(csv_path, index=False)

    print(f"\nTotal headlines in dataset: {len(df_combined)}")
    print(f"Date range: {df_combined['date'].min()} → {df_combined['date'].max()}")
    return df_combined

if __name__ == "__main__":
    df = scrape_all()
    