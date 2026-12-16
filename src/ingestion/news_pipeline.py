
import time
import requests

from src.ingestion.rss_feed import (
    fetch_news_feed,
    extract_articles,
    url as RSS_URL
)
from src.processing.news_cleaner import clean_articles
from src.processing.remove_duplicate import remove_duplicates
from src.database import insert_financial_news_articles


GDELT_URL = "https://api.gdeltproject.org/api/v2/doc/doc"

SEARCH_QUERIES = [
    "XAUUSD",
    '"gold price"',
    '"gold market"',
    '"gold bullion"',
    '"gold futures"',
    '"central bank gold"',
    '"gold inflation"',
    '"Federal Reserve" gold',
    '"interest rates" gold',
    '"US dollar" gold'
]


def fetch_gdelt_news():
    articles = []

    for query in SEARCH_QUERIES:
        params = {
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "maxrecords": 100,
            "sort": "DateDesc"
        }

        try:
            response = requests.get(
                GDELT_URL,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()

            for article in data.get("articles", []):
                articles.append({
                    "title": article.get("title", ""),
                    "published": article.get("seendate", ""),
                    "source": article.get("domain", ""),
                    "url": article.get("url", ""),
                    "summary": article.get("summary", "")
                })

            print(f"GDELT [{query}]: fetched")

        except (requests.RequestException, ValueError) as error:
            print(f"GDELT error [{query}]: {error}")

        time.sleep(2)

    return articles


def collect_news():
    all_articles = []

    # Google News RSS
    try:
        feed = fetch_news_feed(RSS_URL)
        rss_articles = extract_articles(feed)
        all_articles.extend(rss_articles)
        print("RSS articles:", len(rss_articles))

    except Exception as error:
        print("RSS error:", error)

    gdelt_articles = fetch_gdelt_news()
    all_articles.extend(gdelt_articles)

    print("Total raw articles:", len(all_articles))

    cleaned = clean_articles(all_articles)
    print("Gold-relevant articles:", len(cleaned))

    unique = remove_duplicates(cleaned)
    print("Unique articles:", len(unique))

    # Insert into database
    if unique:
        insert_financial_news_articles(unique)
        print("Articles submitted to database.")
    else:
        print("No relevant articles to insert.")

    return unique


if __name__ == "__main__":
    collect_news()
