
import sqlite3

DB_PATH = "data/financial_data.db"


def check_gold_data():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM gold_prices")
    total_records = cursor.fetchone()[0]

    cursor.execute("""
        SELECT MIN(timestamp), MAX(timestamp)
        FROM gold_prices
    """)
    date_range = cursor.fetchone()

    cursor.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT timestamp
            FROM gold_prices
            GROUP BY timestamp
            HAVING COUNT(*) > 1
        )
    """)
    duplicate_timestamps = cursor.fetchone()[0]

    print("Total gold-price records:", total_records)
    print("Earliest timestamp:", date_range[0])
    print("Latest timestamp:", date_range[1])
    print("Timestamps appearing more than once:", duplicate_timestamps)

    connection.close()


if __name__ == "__main__":
    check_gold_data()
