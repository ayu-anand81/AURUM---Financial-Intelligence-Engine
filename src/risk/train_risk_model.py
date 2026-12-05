
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "news_gold_aligned.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "risk_model.pkl"


def evaluate_model(name, model, X_train, X_test, y_train, y_test):

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    print(f"\n{name}")
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))

    return model, mae, rmse, r2


def train_risk_model():

    df = pd.read_csv(DATA_PATH)

    df["published"] = pd.to_datetime(
        df["published"], errors="coerce", utc=True
    )

    df["future_volatility"] = pd.to_numeric(
        df["future_volatility"], errors="coerce"
    )

    df = df.dropna(
        subset=["published", "future_volatility", "rolling_volatility"]
    )

    df = df.sort_values("published").reset_index(drop=True)

    # Chronological split
    split_index = int(len(df) * 0.8)
    gap = 5

    train_df = df.iloc[:split_index].copy()
    test_df = df.iloc[split_index + gap:].copy()

    y_train = train_df["future_volatility"]
    y_test = test_df["future_volatility"]

    print("Training records:", len(train_df))
    print("Gap records:", gap)
    print("Testing records:", len(test_df))

    # Market-only features
    market_features = ["rolling_volatility"]

    # Market + news features
    full_numeric = [
        "rolling_volatility",
        "topic_confidence",
        "sentiment_encoded",
        "sentiment_confidence"
    ]

    categorical = ["category"]

    # Baseline
    baseline = DummyRegressor(strategy="mean")
    baseline.fit(
        train_df[market_features],
        y_train
    )

    baseline_pred = baseline.predict(
        test_df[market_features]
    )

    baseline_mae = mean_absolute_error(y_test, baseline_pred)
    baseline_rmse = np.sqrt(mean_squared_error(y_test, baseline_pred))
    baseline_r2 = r2_score(y_test, baseline_pred)

    print("\nBASELINE")
    print("MAE:", round(baseline_mae, 4))
    print("RMSE:", round(baseline_rmse, 4))
    print("R2:", round(baseline_r2, 4))

    # Market-only Ridge
    market_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", Ridge(alpha=10))
    ])

    market_model, market_mae, _, _ = evaluate_model(
        "RIDGE - MARKET ONLY",
        market_pipeline,
        train_df[market_features],
        test_df[market_features],
        y_train,
        y_test
    )

    # Market + news Ridge
    numeric_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_transformer, full_numeric),
        ("category", categorical_transformer, categorical)
    ])

    full_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", Ridge(alpha=10))
    ])

    full_model, full_mae, _, _ = evaluate_model(
        "RIDGE - MARKET + NEWS",
        full_pipeline,
        train_df[full_numeric + categorical],
        test_df[full_numeric + categorical],
        y_train,
        y_test
    )

    # Select the best candidate
    candidates = [
        ("market_only", market_model, market_mae),
        ("market_plus_news", full_model, full_mae)
    ]

    best_name, best_model, best_mae = min(
        candidates, key=lambda item: item[2]
    )

    print("\nMODEL SELECTION")
    print("Best candidate:", best_name)
    print("Best MAE:", round(best_mae, 4))
    print("Baseline MAE:", round(baseline_mae, 4))

    # Save the candidate and its metadata
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump({
        "model": best_model,
        "model_name": best_name,
        "baseline_mae": baseline_mae,
        "model_mae": best_mae,
        "target": "future_volatility"
    }, MODEL_PATH)

    if best_mae < baseline_mae:
        print("\nCandidate beats the baseline.")
    else:
        print("\nWARNING: No candidate beats the baseline.")
        print("Model saved for experimentation, not reliable deployment.")

    print("\nModel saved to:", MODEL_PATH)


if __name__ == "__main__":
    train_risk_model()
