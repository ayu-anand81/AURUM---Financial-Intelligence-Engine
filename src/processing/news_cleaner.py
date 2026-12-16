
from bs4 import BeautifulSoup
import re

GOLD_KEYWORDS = {
    "gold", "xauusd", "bullion", "precious metal",
    "precious metals", "gold price", "gold prices",
    "gold market", "gold futures", "gold etf",
    "gold mining", "gold demand", "gold supply",
    "central bank gold", "gold reserves"
}

MACRO_KEYWORDS = {
    "federal reserve", "interest rate", "interest rates",
    "inflation", "us dollar", "treasury yields",
    "bond yields", "monetary policy", "rate cut",
    "rate hike", "real yields"
}


def clean_atricles(article):
    summary = article.get('summary','')
    soup = BeautifulSoup(summary, "html.parser")
    summary = soup.get_text(" ")

    summary = summary.replace("\xa0", " ")
    summary = re.sub(r"\s+", " ", summary).strip()

    return {
        "title": article.get("title", "").strip(),
        "published": article.get("published", "").strip(),
        "summary": summary,
        "source": article.get("source", "").strip(),
        "url": article.get("url", "").strip()
    }

def is_gold_relevant(article):
    text = (
        f'{article.get("title", "")} '
        f'{article.get("summary", "")}'
    ).casefold()

    has_gold = any(keyword in text for keyword in GOLD_KEYWORDS)
    has_macro = any(keyword in text for keyword in MACRO_KEYWORDS)

    return has_gold or (
        "gold" in text and has_macro
    )


def clean_articles(articles):
    cleaned = []

    for article in articles:
        item = clean_article(article)

        if not item["title"] or not item["url"]:
            continue

        if not is_gold_relevant(item):
            continue

        cleaned.append(item)

    return cleaned
