
import time
import requests

from src.processing.remove_duplicate import remove_duplicates
from src.processing.news_cleaner import clean_articles
from src.database import insert_financial_news_articles


URL = "https://api.gdeltproject.org/api/v2/doc/doc"

# Search different gold-market topics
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


def fetch_news(query_params: dict) -> dict:
    response = requests.get(URL, params=query_params, timeout=30)
    response.raise_for_status()
    return response.json()


def extract_articles(data: dict) -> list:
    articles = []

    for article in data.get("articles", []):
        articles.append({
            "title": article.get("title", ""),
            "published": article.get("seendate", ""),
            "source": article.get("domain", ""),
            "url": article.get("url", ""),
            "summary": article.get("summary", "")
        })

    return articles


def collect_gdelt_news():

    all_articles = []

    for query in SEARCH_QUERIES:

        print(f"\nSearching GDELT for: {query}")

        query_params = {
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "maxrecords": 200,
            "sort": "DateDesc"
        }

        try:
            data = fetch_news(query_params)
            articles = extract_articles(data)

            all_articles.extend(articles)

            print("Articles fetched:", len(articles))

        except requests.exceptions.RequestException as e:
            print("Request error:", e)

        except ValueError as e:
            print("Invalid API response:", e)

        # Avoid sending requests too quickly
        time.sleep(2)

    print("\nTotal raw articles:", len(all_articles))

    cleaned_articles = clean_articles(all_articles)
    unique_articles = remove_duplicates(cleaned_articles)

    print("After cleaning and deduplication:", len(unique_articles))

    if unique_articles:
        insert_financial_news_articles(unique_articles)
        print("Articles inserted into database.")
    else:
        print("No new articles to insert.")

    return unique_articles


if __name__ == "__main__":
    collect_gdelt_news()
