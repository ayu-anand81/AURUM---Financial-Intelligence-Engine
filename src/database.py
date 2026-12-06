
import sqlite3
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "financial_data.db"
BACKUP_PATH = PROJECT_ROOT / "data" / "gold_prices_backup.csv"


def get_connection():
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

        # Remove any existing duplicate gold records
        conn.execute("""
            DELETE FROM gold_prices
            WHERE id NOT IN (
                SELECT MIN(id)
                FROM gold_prices
                GROUP BY symbol, timestamp
            )
        """)

        # Prevent duplicate symbol/date combinations
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_gold_prices_symbol_timestamp
            ON gold_prices(symbol, timestamp)
        """)

        conn.commit()
        print("Database tables created successfully.")

    finally:
        conn.close()


# --------------------------------------------------
# 2. INSERT GOLD PRICE DATA
# --------------------------------------------------

def insert_gold_prices(prices):
    if not prices:
        return 0

    conn = get_connection()

    try:
        before = conn.total_changes

        conn.executemany("""
            INSERT OR IGNORE INTO gold_prices
            (symbol, timestamp, price)
            VALUES (?, ?, ?)
        """, prices)

        inserted_count = conn.total_changes - before
        conn.commit()

        print("New gold records inserted:", inserted_count)
        return inserted_count

    finally:
        conn.close()


# --------------------------------------------------
# 3. FETCH LATEST GOLD PRICE
# --------------------------------------------------

def get_latest_gold_price():
    conn = get_connection()

    try:
        row = conn.execute("""
            SELECT symbol, timestamp, price
            FROM gold_prices
            WHERE symbol IN ('XAUUSD', 'GOLD')
            ORDER BY timestamp DESC, id DESC
            LIMIT 1
        """).fetchone()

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

    try:
        inserted_count = 0

        query = """
            INSERT OR IGNORE INTO financial_news_articles
            (title, published, summary, source, url)
            VALUES (?, ?, ?, ?, ?)
        """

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

        print("New articles inserted:", inserted_count)
        print(
            "Existing articles ignored:",
            len(financial_news_articles) - inserted_count
        )

        return inserted_count

    finally:
        conn.close()


# --------------------------------------------------
# 5. FETCH FINANCIAL NEWS ARTICLES
# --------------------------------------------------

def fetch_financial_news_articles():
    conn = get_connection()
    conn.row_factory = sqlite3.Row

    try:
        articles = conn.execute("""
            SELECT id, title, published, summary, source, url
            FROM financial_news_articles
            ORDER BY published DESC
        """).fetchall()

        return [dict(article) for article in articles]

    finally:
        conn.close()


# --------------------------------------------------
# 6. INSERT NEWS TOPIC CLASSIFICATION
# --------------------------------------------------

def insert_article_prediction(article_id, category, confidence):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT OR REPLACE INTO news_classifications
            (article_id, category, confidence)
            VALUES (?, ?, ?)
        """, (article_id, category, confidence))

        conn.commit()

    finally:
        conn.close()


# --------------------------------------------------
# 7. INSERT NEWS SENTIMENT
# --------------------------------------------------

def insert_article_sentiment(article_id, sentiment, confidence):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT OR REPLACE INTO article_sentiments
            (article_id, sentiment, confidence)
            VALUES (?, ?, ?)
        """, (article_id, sentiment, confidence))

        conn.commit()

    finally:
        conn.close()


# --------------------------------------------------
# 8. FETCH GOLD PRICE RECORDS
# --------------------------------------------------

def see():
    conn = get_connection()
    conn.row_factory = sqlite3.Row

    try:
        results = conn.execute("""
            SELECT symbol, timestamp, price
            FROM gold_prices
            ORDER BY timestamp DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        conn.close()


# --------------------------------------------------
# 9. RESTORE GOLD PRICE DATA FROM CSV BACKUP
# --------------------------------------------------

def restore_gold_prices():
    if not BACKUP_PATH.exists():
        print("Gold price backup file not found:", BACKUP_PATH)
        return 0

    try:
        df = pd.read_csv(BACKUP_PATH)

        # Accept either timestamp or date as the date column
        if "timestamp" not in df.columns and "date" in df.columns:
            df = df.rename(columns={"date": "timestamp"})

        required_columns = {"timestamp", "price"}

        if not required_columns.issubset(df.columns):
            raise ValueError(
                "Backup CSV must contain 'timestamp' and 'price' columns."
            )

        df = df[["timestamp", "price"]].copy()

        df["timestamp"] = df["timestamp"].astype(str).str.strip()
        df["price"] = pd.to_numeric(df["price"], errors="coerce")

        df = df.dropna(subset=["price"])
        df = df[df["timestamp"].ne("") & df["timestamp"].ne("nan")]

        # Remove duplicate dates inside the CSV itself
        df = df.drop_duplicates(subset=["timestamp"])

        prices = [
            ("XAUUSD", timestamp, float(price))
            for timestamp, price in zip(df["timestamp"], df["price"])
        ]

        inserted_count = insert_gold_prices(prices)

        print("Backup records available:", len(prices))
        print("New records restored:", inserted_count)

        return inserted_count

    except Exception as e:
        print("Gold price restoration failed:", str(e))
        raise


# --------------------------------------------------
# 10. DATABASE STATISTICS
# --------------------------------------------------

def get_database_stats():
    conn = get_connection()

    try:
        tables = {
            "news_articles": "financial_news_articles",
            "gold_prices": "gold_prices",
            "classifications": "news_classifications",
            "sentiments": "article_sentiments"
        }

        stats = {}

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
    restore_gold_prices()

    print("\nDatabase Statistics")
    print("-------------------")

    stats = get_database_stats()

    for name, count in stats.items():
        print(f"{name}: {count}")

    print("\nLatest Gold Price")
    print("-----------------")
    print(get_latest_gold_price())

    print("\nTotal News Articles")
    print("-------------------")
    articles = fetch_financial_news_articles()
    print(len(articles))
