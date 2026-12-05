
import requests
import os
import sqlite3
from dotenv import load_dotenv
from src.database import insert_gold_prices

load_dotenv()

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")


def get_gold_price():
    url = "https://www.alphavantage.co/query"

    params = {
        "function": "GOLD_SILVER_HISTORY",
        "symbol": "GOLD",
        "interval": "daily",
        "apikey": API_KEY
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    if "data" not in data:
        print("API error:", data)
        return None

    # Check existing timestamps to avoid inserting duplicates.
    conn = sqlite3.connect("data/financial_data.db")
    existing = {
        row[0] for row in conn.execute(
            "SELECT timestamp FROM gold_prices WHERE symbol = ?",
            ("XAUUSD",)
        ).fetchall()
    }
    conn.close()

    prices = []
    print("First API record:", data["data"][0])

    for record in data["data"]:
        timestamp = record["date"]
        price = record["price"]

        if price not in (None, "", ".") and timestamp not in existing:
            prices.append(("XAUUSD", timestamp, float(price)))

    if prices:
        insert_gold_prices(prices)

    print("Historical records fetched:", len(data["data"]))
    print("New records inserted:", len(prices))

    return data


if __name__ == "__main__":
    get_gold_price()
