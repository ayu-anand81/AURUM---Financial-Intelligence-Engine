
import sqlite3
import pandas as pd

from pathlib import Path


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "financial_data.db"


def get_connection():
    """Create and return a database connection."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# --------------------------------------------------
# 1. CREATE DATABASE TABLES
# --------------------------------------------------

def create_table():

    conn = get_connection()

    try:
        queries = [
            """
            CREATE TABLE IF NOT EXISTS gold_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT,
                timestamp DATETIME,
                price FLOAT
            )
            """,

            """
            CREATE TABLE IF NOT EXISTS financial_news_articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                published DATETIME,
                summary TEXT,
                source TEXT,
                url TEXT UNIQUE
            )
            """,

            """
            CREATE TABLE IF NOT EXISTS news_classifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER UNIQUE,
                category TEXT,
                confidence FLOAT,
                FOREIGN KEY (article_id)
                REFERENCES financial_news_articles(id)
            )
            """,

            """
            CREATE TABLE IF NOT EXISTS article_sentiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER UNIQUE,
                sentiment TEXT,
                confidence FLOAT,
                FOREIGN KEY (article_id)
                REFERENCES financial_news_articles(id)
            )
            """
        ]

        for query in queries:
            conn.execute(query)

        conn.commit()

        print("Database tables created successfully.")

    finally:
        conn.close()


# --------------------------------------------------
# 2. INSERT GOLD PRICE DATA
# --------------------------------------------------

def insert_gold_prices(prices):

    conn = get_connection()

    query = """
        INSERT INTO gold_prices
        (symbol, timestamp, price)
        VALUES (?, ?, ?)
    """

    try:
        conn.executemany(query, prices)
        conn.commit()

        print(f"Gold price records inserted: {len(prices)}")

    finally:
        conn.close()


# --------------------------------------------------
# 3. FETCH LATEST GOLD PRICE
# --------------------------------------------------

def get_latest_gold_price():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT symbol, timestamp, price
            FROM gold_prices
            WHERE symbol IN ('XAUUSD', 'GOLD')
            ORDER BY timestamp DESC, id DESC
            LIMIT 1
        """)

        row = cursor.fetchone()

        if row is None:
            return None

        return {
            "symbol": row[0],
            "date": row[1],
            "price": float(row[2])
        }

    finally:
        conn.close()


# --------------------------------------------------
# 4. INSERT FINANCIAL NEWS ARTICLES
# --------------------------------------------------

def insert_financial_news_articles(financial_news_articles):

    conn = get_connection()

    query = """
        INSERT OR IGNORE INTO financial_news_articles
        (title, published, summary, source, url)
        VALUES (?, ?, ?, ?, ?)
    """

    inserted_count = 0

    try:
        for article in financial_news_articles:

            article_data = (
                article.get("title", "").strip(),
                article.get("published", ""),
                article.get("summary", ""),
                article.get("source", ""),
                article.get("url", "").strip() or None
            )

            cursor = conn.execute(query, article_data)

            if cursor.rowcount > 0:
                inserted_count += 1

        conn.commit()

        ignored_count = len(financial_news_articles) - inserted_count

        print("New articles inserted:", inserted_count)
        print("Existing URLs ignored:", ignored_count)

        return inserted_count

    finally:
        conn.close()


# --------------------------------------------------
# 5. FETCH FINANCIAL NEWS ARTICLES
# --------------------------------------------------

def fetch_financial_news_articles():

    conn = get_connection()
    conn.row_factory = sqlite3.Row

    query = """
        SELECT
            id,
            title,
            published,
            summary,
            source,
            url
        FROM financial_news_articles
        ORDER BY published DESC
    """

    try:
        articles = conn.execute(query).fetchall()

        return [dict(article) for article in articles]

    finally:
        conn.close()


# --------------------------------------------------
# 6. INSERT NEWS TOPIC CLASSIFICATION
# --------------------------------------------------

def insert_article_prediction(article_id, category, confidence):

    conn = get_connection()

    query = """
        INSERT OR REPLACE INTO news_classifications
        (article_id, category, confidence)
        VALUES (?, ?, ?)
    """

    try:
        conn.execute(
            query,
            (article_id, category, confidence)
        )

        conn.commit()

    finally:
        conn.close()


# --------------------------------------------------
# 7. INSERT NEWS SENTIMENT
# --------------------------------------------------

def insert_article_sentiment(article_id, sentiment, confidence):

    conn = get_connection()

    query = """
        INSERT OR REPLACE INTO article_sentiments
        (article_id, sentiment, confidence)
        VALUES (?, ?, ?)
    """

    try:
        conn.execute(
            query,
            (article_id, sentiment, confidence)
        )

        conn.commit()

    finally:
        conn.close()


# --------------------------------------------------
# 8. FETCH GOLD PRICE RECORDS
# --------------------------------------------------

def see():

    conn = get_connection()
    conn.row_factory = sqlite3.Row

    query = """
        SELECT
            symbol,
            timestamp,
            price
        FROM gold_prices
        ORDER BY timestamp DESC
    """

    try:
        results = conn.execute(query).fetchall()

        return [dict(row) for row in results]

    finally:
        conn.close()


# --------------------------------------------------
# 9. RESTORE GOLD PRICE DATA FROM CSV BACKUP
# --------------------------------------------------

def restore_gold_prices():

    csv_path = PROJECT_ROOT / "data" / "gold_prices_backup.csv"

    if not csv_path.exists():
        print("Gold price backup file not found.")
        return

    df = pd.read_csv(csv_path)

    df = df[["timestamp", "price"]].dropna()

    prices = [
        ("XAUUSD", str(timestamp), float(price))
        for timestamp, price in zip(
            df["timestamp"],
            df["price"]
        )
    ]

    insert_gold_prices(prices)

    print(f"Restored {len(prices)} gold-price records.")


# --------------------------------------------------
# 10. DATABASE STATISTICS
# --------------------------------------------------

def get_database_stats():

    conn = get_connection()

    try:
        stats = {}

        tables = {
            "news_articles": "financial_news_articles",
            "gold_prices": "gold_prices",
            "classifications": "news_classifications",
            "sentiments": "article_sentiments"
        }

        for name, table in tables.items():

            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            stats[name] = count

        return stats

    finally:
        conn.close()


# --------------------------------------------------
# 11. MAIN
# --------------------------------------------------

if __name__ == "__main__":

    create_table()

    print("\nDatabase Statistics")
    print("-------------------")

    stats = get_database_stats()

    for name, count in stats.items():
        print(f"{name}: {count}")

    print("\nLatest News Articles")
    print("--------------------")

    articles = fetch_financial_news_articles()

    print(f"Total articles fetched: {len(articles)}")
