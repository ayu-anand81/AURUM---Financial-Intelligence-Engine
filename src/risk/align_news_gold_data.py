
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

NEWS_PATH = PROJECT_ROOT / "data" / "news_risk_features.csv"
GOLD_PATH = PROJECT_ROOT / "data" / "gold_volatility.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "news_gold_aligned.csv"

future_days = 5


def align_news_gold_data():

    news_df = pd.read_csv(NEWS_PATH)
    gold_df = pd.read_csv(GOLD_PATH)

    print("News records:", len(news_df))
    print("Gold records:", len(gold_df))

    # Convert news publication timestamps to UTC, then remove timezone
    news_df["published"] = pd.to_datetime(
        news_df["published"],
        errors="coerce",
        utc=True
    ).dt.tz_convert(None)

    gold_df["date"] = pd.to_datetime(
        gold_df["date"],
        errors="coerce"
    ).dt.normalize()

    news_df = news_df.dropna(subset=["published"])
    gold_df = gold_df.dropna(subset=["date"])

    news_df = news_df.sort_values("published").reset_index(drop=True)
    gold_df = gold_df.sort_values("date").reset_index(drop=True)

    # Calculate daily returns
    gold_df["daily_return"] = gold_df["price"].pct_change()

    # Calculate volatility using the next 5 daily returns
    future_volatility = []

    for i in range(len(gold_df)):

        future_returns = gold_df["daily_return"].iloc[
            i + 1:i + 1 + future_days
        ]

        if len(future_returns) == future_days and future_returns.notna().all():
            volatility = (
                future_returns.std() * np.sqrt(252) * 100
            )
        else:
            volatility = np.nan

        future_volatility.append(volatility)

    gold_df["future_volatility"] = future_volatility

    # A daily price is treated as available after that date has completed
    gold_df["available_at"] = (
        gold_df["date"] + pd.Timedelta(days=1)
    )

    # Match each article with the latest completed gold observation
    aligned = pd.merge_asof(
        news_df.sort_values("published"),
        gold_df[
            [
                "date",
                "available_at",
                "price",
                "rolling_volatility",
                "future_volatility"
            ]
        ].sort_values("available_at"),
        left_on="published",
        right_on="available_at",
        direction="backward"
    )

    # Remove records without a valid previous price or future target
    aligned = aligned.dropna(
        subset=[
            "price",
            "rolling_volatility",
            "future_volatility"
        ]
    )

    aligned.to_csv(OUTPUT_PATH, index=False)

    print("\nAlignment completed!")
    print("Aligned records:", len(aligned))

    print("\nDate coverage:")
    print("First article:", aligned["published"].min())
    print("Last article:", aligned["published"].max())

    print("\nFuture volatility statistics:")
    print(aligned["future_volatility"].describe())

    print("\nMissing values:")
    print(aligned.isnull().sum())

    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    align_news_gold_data()
