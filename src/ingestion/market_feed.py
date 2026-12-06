
import time
import math
import requests

from src.database import get_connection

API_URL = "https://xaus.com/api/v1/spot"

_last_fetch_time = 0
_last_result = None


def update_gold_price(force=False):
    global _last_fetch_time, _last_result

    # Avoid unnecessary API calls within 60 seconds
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
            cursor = conn.execute("""
                INSERT OR IGNORE INTO gold_prices
                (symbol, timestamp, price)
                VALUES (?, ?, ?)
            """, ("XAUUSD", timestamp, price))

            conn.commit()

            inserted = cursor.rowcount > 0

        finally:
            conn.close()

        result = {
            "status": "fresh",
            "symbol": "XAUUSD",
            "price": price,
            "date": timestamp,
            "source": "XAUS",
            "inserted": inserted
        }

        _last_fetch_time = time.monotonic()
        _last_result = result

        return result

    except Exception as e:
        result = {
            "status": "error",
            "message": str(e)
        }

        _last_fetch_time = time.monotonic()
        _last_result = result

        return result
