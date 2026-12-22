
import os
import time
import math
import requests
import pandas as pd
import numpy as np

from pathlib import Path
from dotenv import load_dotenv
from src.database import get_connection, insert_gold_prices

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "financial_data.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "gold_volatility.csv"

API_URL = "https://xaus.com/api/v1/spot"
API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")

WINDOW = 20
TRADING_DAYS = 252

_last_fetch_time = 0
_last_result = None


def rebuild_gold_volatility():
    """Rebuild daily gold volatility from the SQLite database."""

    conn = get_connection()

    try:
        df = pd.read_sql_query(
            """
            SELECT timestamp, price
            FROM gold_prices
            WHERE symbol = 'XAUUSD'
            ORDER BY timestamp
            """,
            conn
        )
    finally:
        conn.close()

    print("DEBUG - Database path:", DB_PATH)
    print("DEBUG - Raw XAUUSD records:", len(df))

    if df.empty:
        print("No XAUUSD records available.")
        return False

    print("DEBUG - Latest raw database records:")
    print(df.tail(5).to_string(index=False))

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format = 'mixed',
        errors="coerce",
        utc=True
    )

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    print("DEBUG - Invalid timestamps:", df["timestamp"].isna().sum())
    print("DEBUG - Invalid prices:", df["price"].isna().sum())

    df = df.dropna(subset=["timestamp", "price"])

    if df.empty:
        print("No valid XAUUSD records.")
        return False

    print("DEBUG - Latest valid timestamp:", df["timestamp"].max())

    # One latest price per UTC calendar day
    df["date"] = df["timestamp"].dt.floor("D")

    daily = (
        df.sort_values("timestamp")
        .groupby("date", as_index=False)
        .last()[["date", "price"]]
        .sort_values("date")
        .reset_index(drop=True)
    )

    daily["daily_return"] = daily["price"].pct_change()

    daily["rolling_volatility"] = (
        daily["daily_return"]
        .rolling(WINDOW)
        .std()
        * np.sqrt(TRADING_DAYS)
        * 100
    )

    daily["date"] = daily["date"].dt.strftime("%Y-%m-%d")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    daily.to_csv(OUTPUT_PATH, index=False)

    print("Volatility CSV rebuilt.")
    print("Total daily records:", len(daily))
    print("Latest date:", daily["date"].iloc[-1])
    print("Latest volatility records:")
    print(daily.tail(5).to_string(index=False))

    return True


def update_gold_price(force=False):
    """Fetch latest spot price, save it, and refresh volatility data."""

    global _last_fetch_time, _last_result

    if (
        not force
        and _last_result is not None
        and time.monotonic() - _last_fetch_time < 60
    ):
        return _last_result

    try:
        response = requests.get(
            API_URL,
            params={"compact": "1"},
            timeout=15
        )
        response.raise_for_status()

        data = response.json()

        price = float(data["spot_usd_oz"])

        if not math.isfinite(price) or price <= 0:
            raise ValueError("Invalid gold price received.")

        data_state = data.get("data_state", {})
        status = data_state.get("status", "unknown")

        timestamp = (
            data.get("price_as_of")
            or data_state.get("as_of")
            or data.get("updated_at")
        )

        if not timestamp:
            raise ValueError("Gold price timestamp is missing.")

        if status != "fresh":
            result = {
                "status": status,
                "message": "Provider did not confirm a fresh market price.",
                "price": price,
                "date": timestamp
            }

            _last_fetch_time = time.monotonic()
            _last_result = result
            return result

        conn = get_connection()

        try:
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO gold_prices
                (symbol, timestamp, price)
                VALUES (?, ?, ?)
                """,
                ("XAUUSD", timestamp, price)
            )

            conn.commit()
            inserted = cursor.rowcount > 0

        finally:
            conn.close()

        csv_refreshed = rebuild_gold_volatility()

        result = {
            "status": "fresh",
            "symbol": "XAUUSD",
            "price": price,
            "date": timestamp,
            "source": "XAUS",
            "inserted": inserted,
            "volatility_csv_refreshed": csv_refreshed
        }

        _last_fetch_time = time.monotonic()
        _last_result = result

        return result

    except Exception as error:
        result = {
            "status": "error",
            "message": str(error)
        }

        _last_fetch_time = time.monotonic()
        _last_result = result

        print("Gold price update failed:", error)

        return result


def get_historical_gold():
    """Fetch historical daily gold prices from Alpha Vantage."""

    if not API_KEY:
        print("ALPHA_VANTAGE_API_KEY is missing.")
        return

    url = "https://www.alphavantage.co/query"

    params = {
        "function": "GOLD_SILVER_HISTORY",
        "symbol": "GOLD",
        "interval": "daily",
        "apikey": API_KEY
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        if "data" not in data:
            print("Alpha Vantage API error:", data)
            return

        rows = []

        for row in data["data"]:
            price = row.get("price")

            if price not in (None, "", "."):
                rows.append((
                    "XAUUSD",
                    row["date"],
                    float(price)
                ))

        if not rows:
            print("No historical records found.")
            return

        insert_gold_prices(rows)

        rebuild_gold_volatility()

        print("Historical records received:", len(rows))
        print("Historical data and volatility CSV refreshed.")

    except Exception as error:
        print("Historical gold ingestion failed:", error)


if __name__ == "__main__":
    get_historical_gold()
    update_gold_price(force=True)
