
import sqlite3
import pandas as pd

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "data" / "financial_data.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "news_risk_features.csv"


def build_risk_dataset():

    conn = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            a.id AS article_id,
            a.title,
            a.published,
            n.category,
            n.confidence AS topic_confidence,
            s.sentiment,
            s.confidence AS sentiment_confidence

        FROM financial_news_articles a

        INNER JOIN news_classifications n
            ON a.id = n.article_id

        INNER JOIN article_sentiments s
            ON a.id = s.article_id
    """

    try:
        df = pd.read_sql_query(query, conn)

    finally:
        conn.close()

    print("Total joined records:", len(df))

    # Remove incomplete records
    df = df.dropna(
        subset=[
            "published",
            "category",
            "sentiment",
            "topic_confidence",
            "sentiment_confidence"
        ]
    ).copy()

    # Normalize sentiment labels
    df["sentiment"] = (
        df["sentiment"].astype(str).str.lower().str.strip()
    )

    # Encode sentiment
    sentiment_mapping = {
        "positive": 1,
        "neutral": 0,
        "negative": -1
    }

    df["sentiment_encoded"] = df["sentiment"].map(
        sentiment_mapping
    )

    # Remove invalid sentiment labels
    df = df.dropna(subset=["sentiment_encoded"])

    # Convert confidence values to numeric
    df["topic_confidence"] = pd.to_numeric(
        df["topic_confidence"], errors="coerce"
    )

    df["sentiment_confidence"] = pd.to_numeric(
        df["sentiment_confidence"], errors="coerce"
    )

    df = df.dropna(
        subset=["topic_confidence", "sentiment_confidence"]
    )

    # Sort by publication date
    df["published"] = pd.to_datetime(
        df["published"], errors="coerce",
        format = 'mixed',
        utc=True
    )

    df = df.dropna(subset=["published"])

    df = df.sort_values("published").reset_index(drop=True)

    # Save dataset
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nRisk feature dataset created successfully.")

    print("Dataset shape:", df.shape)

    print("\nDataset columns:")
    print(df.columns.tolist())

    print("\nCategory distribution:")
    print(df["category"].value_counts())

    print("\nSentiment distribution:")
    print(df["sentiment"].value_counts())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nSample records:")
    print(df.head())


if __name__ == "__main__":
    build_risk_dataset()
