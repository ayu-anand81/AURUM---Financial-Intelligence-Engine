
from fastapi import FastAPI, HTTPException
from pathlib import Path
import pandas as pd
import joblib

from src.database import (
    create_table,
    get_latest_gold_price,
    restore_gold_prices
)

# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Financial Intelligence Engine API",
    description="API for the Financial Intelligence Engine project",
    version="1.0.0",
)

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = PROJECT_ROOT / "models" / "risk_model.pkl"
VOLATILITY_PATH = PROJECT_ROOT / "data" / "gold_volatility.csv"

# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

@app.on_event("startup")
def initialize_database():
    create_table()
    restore_gold_prices()

# --------------------------------------------------
# 1. HOME ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to the Financial Intelligence Engine API!"
    }

# --------------------------------------------------
# 2. LATEST GOLD PRICE ENDPOINT
# --------------------------------------------------

@app.get("/gold/latest")
def latest_gold_price():
    try:
        result = get_latest_gold_price()

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="No gold price records found."
            )

        return result

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --------------------------------------------------
# 3. GOLD RISK PREDICTION ENDPOINT
# --------------------------------------------------

@app.get("/risk/predict")
def predict_gold_risk():
    try:
        if not MODEL_PATH.exists():
            raise FileNotFoundError("Risk model not found.")

        if not VOLATILITY_PATH.exists():
            raise FileNotFoundError("Gold volatility dataset not found.")

        # Get latest gold price from database
        latest_gold = get_latest_gold_price()

        if latest_gold is None:
            raise ValueError("No gold price records found in database.")

        # Load trained model
        saved_model = joblib.load(MODEL_PATH)
        model = saved_model["model"]

        # Load volatility dataset
        gold_df = pd.read_csv(VOLATILITY_PATH)

        gold_df["rolling_volatility"] = pd.to_numeric(
            gold_df["rolling_volatility"],
            errors="coerce"
        )

        valid_data = gold_df.dropna(
            subset=["rolling_volatility"]
        )

        if valid_data.empty:
            raise ValueError("No valid volatility records found.")

        latest_row = valid_data.iloc[-1]

        current_volatility = float(
            latest_row["rolling_volatility"]
        )

        # Predict future volatility
        input_data = pd.DataFrame({
            "rolling_volatility": [current_volatility]
        })

        predicted_volatility = float(
            model.predict(input_data)[0]
        )

        return {
            "model": saved_model["model_name"],
            "target": "Future gold volatility (next 5 trading days)",
            "latest_gold_price": latest_gold["price"],
            "gold_price_date": latest_gold["date"],
            "current_volatility": round(current_volatility, 4),
            "predicted_future_volatility": round(
                predicted_volatility, 4
            ),
            "unit": "Annualized volatility (%)",
            "price_source": "Gold prices database",
            "volatility_source": "gold_volatility.csv",
            "status": "Experimental prediction; not a calibrated risk score."
        }

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
