
import os
import requests
from dotenv import load_dotenv
from src.database import insert_gold_prices

load_dotenv()

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")


def get_historical_gold():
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

    print(f"Historical records received: {len(rows)}")


if __name__ == "__main__":
    get_historical_gold()
