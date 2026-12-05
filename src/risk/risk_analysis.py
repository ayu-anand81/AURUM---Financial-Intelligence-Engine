import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
db_path = PROJECT_ROOT / "data" / "financial_data.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "gold_risk_metrics.csv"

VOLATILITY_WINDOW = 20
MAX_VOLATILITY = 30.0
MAX_DRAWDOWN = 50.0


def analyse_gold_price():
    #1. Load gold prices from the database
    conn = sqlite3.connect(db_path)

    try:
        df = pd.read_sql_query(
            """
            SELECT timestamp, price
            FROM gold_prices
            ORDER BY timestamp ASC
            """,
            conn
        )
    finally:
        conn.close()

    #2. Clean the data
    df['timestamp'] = pd.to_datetime(df['timestamp'], 
                                     errors= 'coerce', utc = True)
    df['price'] = pd.to_numeric(df['price'], errors= 'coerce')

    df = df.dropna(subset=["timestamp", "price"])
    df = df[df["price"] > 0].copy()
    df = df.sort_values("timestamp")

    # Keep the date only
    df['date'] = df['timestamp'].dt.strftime("%d-%m-%Y")
    df = df.drop_duplicates(subset= 'date', keep = 'last').copy()
    df['timestamp'] = df['date']
    df = df.drop(columns=["date"]).reset_index(drop=True)

    #3. Calculate daily returns
    daily_ret = df['price'].pct_change()
    df['daily_returns_pct'] = daily_ret *100

    #4. Calculate annualized rolling volatility
    df["volatility_pct"] = (
        daily_ret.rolling(window = VOLATILITY_WINDOW, min_periods = 10)
        .std()
        * (252 ** 0.5)* 100
    )

    #5. Calculate peak price and drawdown
    df['peak_price'] = df['price'].cummax()
    df['drawdown_pct'] = (
        ((df['price'] - df['peak_price'])
        /df['peak_price']) * 100
    )

    #6. Calculate a prototype risk score from 0 to 100
    volatility_risk = (
        df["volatility_pct"] / MAX_VOLATILITY * 100
    ).clip(lower=0, upper=100)

    drawdown_risk = (
        df["drawdown_pct"].abs() / MAX_DRAWDOWN * 100
    ).clip(lower=0, upper=100)

    df["risk_score_pct"] = (
        (volatility_risk + drawdown_risk) / 2
    ).round(3)

    #7. Save all metrics in one CSV file
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = df.round({
        "price": 2,
        "daily_return_pct": 4,
        "volatility_pct": 4,
        "peak_price": 2,
        "drawdown_pct": 4,
        "risk_score_pct": 2
    })

    df.to_csv(OUTPUT_PATH, index=False)

    # 8. Display the latest results
    latest = df.iloc[-1]

    print("\nGold Risk Analysis Completed")
    print("--------------------------------")
    print("Records analysed:", len(df))
    print("Latest date:", latest["timestamp"])
    print("Latest gold price:", latest["price"])
    print("Latest daily return (%):", latest["daily_returns_pct"])
    print("Latest volatility (%):", latest["volatility_pct"])
    print("Current drawdown (%):", latest["drawdown_pct"])
    print("Maximum historical drawdown (%):", round(df["drawdown_pct"].min(), 2))
    print("Current gold risk score (%):", latest["risk_score_pct"])
    print("\nAll metrics saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    analyse_gold_price()
