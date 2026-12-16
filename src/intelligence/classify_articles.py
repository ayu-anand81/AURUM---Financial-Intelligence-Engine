
from src.database import (
    insert_article_prediction,
    insert_financial_news_articles,
    fetch_financial_news_articles
)
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "financial_data.db"


def classify_articles():
    # Load the NLP model only when classification is requested
    from src.intelligence.predict import predict_event

    articles = fetch_financial_news_articles()
    print("Articles fetched:", len(articles))

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT article_id
        FROM news_classifications
    """)

    classified_ids = {
        row[0] for row in cursor.fetchall()
    }

    conn.close()

    unclassified_articles = [
        article for article in articles
        if article["id"] not in classified_ids
    ]

    print("Already classified:", len(classified_ids))
    print("Remaining articles:", len(unclassified_articles))

    predictions = []

    for article in unclassified_articles:
        article_id = article["id"]

        text = (
            f'{article["title"] or ""}. '
            f'{article["summary"] or ""}'
        ).strip()

        if not text.strip(". "):
            continue

        try:
            prediction = predict_event(text)

            category = prediction["Category"]
            confidence = prediction["Confidence Percentage"]

            insert_article_prediction(
                article_id,
                category,
                confidence
            )

            predictions.append({
                "article_id": article_id,
                "category": category,
                "confidence": confidence
            })

            if len(predictions) % 10 == 0:
                print("New articles classified:", len(predictions))

        except Exception as e:
            print(f"Error processing article {article_id}: {e}")

    print("\nClassification completed!")
    print("New predictions saved:", len(predictions))

    return predictions


if __name__ == "__main__":
    results = classify_articles()

    print("\nFirst 5 new predictions:")

    for result in results[:5]:
        print(result)
