import sqlite3
import sys
from pathlib import Path

# Make project root accessible
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

from src.sentiment.financial_sentiment import predict_sentiment

DB_PATH = PROJECT_ROOT / "data" / "financial_data.db"


def integrate_sentiment():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Fetch news articles
    cursor.execute("""
        SELECT id, title, summary
        FROM financial_news_articles
    """)

    articles = cursor.fetchall()

    print("Total articles fetched:", len(articles))

    processed = 0

    for article_id, title, summary in articles:

        text = f"{title or ''}. {summary or ''}".strip()

        if not text.strip(". "):
            continue

        # Skip already processed articles
        cursor.execute("""
            SELECT article_id
            FROM article_sentiments
            WHERE article_id = ?
        """, (article_id,))

        if cursor.fetchone():
            continue

        result = predict_sentiment(text)

        cursor.execute("""
            INSERT INTO article_sentiments
            (article_id, sentiment, confidence)
            VALUES (?, ?, ?)
        """, (
            article_id,
            result["sentiment"],
            result["confidence"]
        ))

        processed += 1

        if processed % 10 == 0:
            conn.commit()
            print("Processed:", processed)

    conn.commit()

    print("\nSentiment integration completed!")
    print("New predictions saved:", processed)

    conn.close()


if __name__ == "__main__":
    integrate_sentiment()
