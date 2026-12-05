
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "data" / "financial_data.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "gold_volatility.csv"

WINDOW = 20
TRADING_DAYS = 252


def build_gold_volatility():

    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT timestamp, price
    FROM gold_prices
    WHERE symbol = 'XAUUSD'
    ORDER BY timestamp
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    print("XAUUSD records fetched:", len(df))

    df["timestamp"] = pd.to_datetime(
        df["timestamp"], errors="coerce"
    )
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    df = df.dropna(subset=["timestamp", "price"])

    # Keep the latest available price for each date
    df["date"] = df["timestamp"].dt.normalize()

    daily = (
        df.sort_values("timestamp")
        .drop_duplicates("date", keep="last")
        .set_index("date")[["price"]]
        .sort_index()
    )

    # Daily returns
    daily["daily_return"] = daily["price"].pct_change()

    daily["rolling_volatility"] = (
        daily["daily_return"]
        .rolling(WINDOW)
        .std()
        * np.sqrt(TRADING_DAYS)
        * 100
    )

    daily = daily.reset_index()

    daily.to_csv(OUTPUT_PATH, index=False)

    print("\nGold volatility dataset created!")
    print("Daily records:", len(daily))
    print("Date range:", daily["date"].min(), "to", daily["date"].max())

    print("\nMissing values:")
    print(daily.isnull().sum())

    print("\nLatest records:")
    print(daily.tail())

    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    build_gold_volatility()
