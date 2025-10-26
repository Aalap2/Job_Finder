#!/usr/bin/env python3
"""
Simple polite scraper to fetch job cards from Indeed search results and save CSV.

NOTES:
 - This is a starter script for small-scale scraping/testing only.
 - Respect robots.txt and site's terms of use.
 - Start with pages=1 or pages=2. Increase only if allowed.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[0] / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUT_CSV = DATA_DIR / "raw_jobs.csv"

# Change query and location as needed. Use '+' for spaces in the query (or build params).
QUERY = "data+scientist"   # change to data+scientist, data+engineer, etc.
LOCATION = "United States"       # some sites treat location param differently
BASE_URL = "job_market_ai/backend/data/raw_jobs.csv.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

def fetch_jobs_indeed(query=QUERY, location=LOCATION, pages=1, pause=(1.0, 2.0)):
    """
    Fetch job cards from Indeed search results.
    pages: number of pages (each page usually ~10 job cards, depends on site).
    pause: tuple(min,max) seconds to sleep between page requests.
    Returns pandas DataFrame.
    """
    rows = []
    for p in range(pages):
        params = {"q": query, "l": location, "start": p * 10}
        try:
            r = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                print(f"Warning: Received status {r.status_code} for page {p}. Response may be blocked.")
                break
            soup = BeautifulSoup(r.text, "html.parser")
            # Indeed uses 'job_seen_beacon' on many pages; fallback selectors are included
            cards = soup.select(".job_seen_beacon")
            if not cards:
                # Try alternate card selector
                cards = soup.select(".result, .jobsearch-SerpJobCard")
            if not cards:
                print("No job cards found on page", p)
                break

            for card in cards:
                # robust extraction with try/except for missing nodes
                try:
                    title_node = card.select_one("h2.jobTitle")
                    title = title_node.get_text(strip=True) if title_node else ""
                except Exception:
                    title = ""

                try:
                    company_node = card.select_one("span.companyName")
                    company = company_node.get_text(strip=True) if company_node else ""
                except Exception:
                    company = ""

                try:
                    loc_node = card.select_one("div.companyLocation")
                    location_text = loc_node.get_text(strip=True) if loc_node else ""
                except Exception:
                    location_text = ""

                try:
                    snippet_node = card.select_one("div.job-snippet")
                    snippet = snippet_node.get_text(" ", strip=True) if snippet_node else ""
                except Exception:
                    snippet = ""

                try:
                    # find link to job detail if present
                    a = card.select_one("a")
                    href = a["href"] if a and a.has_attr("href") else ""
                    if href and href.startswith("/"):
                        url = "https://www.indeed.com" + href
                    elif href:
                        url = href
                    else:
                        url = ""
                except Exception:
                    url = ""

                rows.append({
                    "title": title,
                    "company": company,
                    "location": location_text,
                    "description_snippet": snippet,
                    "url": url
                })
            # polite pause
            time.sleep(random.uniform(pause[0], pause[1]))
        except Exception as e:
            print(f"Error fetching page {p}: {e}", file=sys.stderr)
            break

    df = pd.DataFrame(rows)
    # drop duplicates
    df.drop_duplicates(subset=["title", "company", "location", "description_snippet"], inplace=True)
    return df

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run starter Indeed scraper")
    parser.add_argument("--query", default=QUERY, help="Search query, use + for spaces, e.g. data+analyst")
    parser.add_argument("--location", default=LOCATION, help="Search location")
    parser.add_argument("--pages", type=int, default=1, help="Number of pages to fetch")
    args = parser.parse_args()

    print("Running scraper with:", args)
    df = fetch_jobs_indeed(query=args.query, location=args.location, pages=args.pages)
    if df.empty:
        print("No rows scraped. Consider reducing pages or checking robots.txt / site blocking.")
    else:
        df.to_csv(OUT_CSV, index=False)
        print(f"Saved {len(df)} rows to {OUT_CSV}")
