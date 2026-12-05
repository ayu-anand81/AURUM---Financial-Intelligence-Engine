
from src.ingestion.rss_feed import fetch_news_feed, extract_articles, url
from bs4 import BeautifulSoup
from src.processing.remove_duplicate import remove_duplicates
from src.database import insert_financial_news_articles
import re


def clean_article(article):
    summary = article.get("summary", "")

    soup = BeautifulSoup(summary, "html.parser")
    summary = soup.get_text(" ")

    summary = summary.replace("\xa0", " ")
    summary = re.sub(r"\s+", " ", summary).strip()

    cleaned_article = {
        "title": article.get("title", "").strip(),
        "published": article.get("published", "").strip(),
        "summary": summary,
        "source": article.get("source", "").strip(),
        "url": article.get("url", "").strip()
    }

    return cleaned_article


def clean_articles(articles):
    cleaned_articles_list = []

    for article in articles:
        cleaned_article = clean_article(article)
        cleaned_articles_list.append(cleaned_article)

    return cleaned_articles_list


if __name__ == "__main__":
    feed = fetch_news_feed(url)

    articles = extract_articles(feed)

    cleaned_articles = clean_articles(articles)
    cleaned_articles = remove_duplicates(cleaned_articles)
    insert_financial_news_articles(cleaned_articles)
    print("Articles have been cleaned and inserted into the database.")

    print("Number of raw articles fetched:", len(articles))
    print("Number of cleaned articles:", len(cleaned_articles))

    if cleaned_articles:
        print("\nFirst Cleaned Article:")
        print(cleaned_articles[3])
    else:
        print("\nNo articles were fetched.")

    