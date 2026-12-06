from src.database import create_table, get_latest_gold_price
from fastapi import FastAPI, HTTPException
from pathlib import Path
import pandas as pd
import joblib

app = FastAPI(
    title="Financial Intelligence Engine API",
    description="API for the Financial Intelligence Engine project",
    version="1.0.0",
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "risk_model.pkl"
VOLATILITY_PATH = PROJECT_ROOT / "data" / "gold_volatility.csv"

@app.get("/")
def home():
    return {
        "message": "Welcome to the Financial Intelligence Engine API!"
    }

@app.get("/gold/latest")
def latest_gold_price():
    result = get_latest_gold_price()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No gold price records found."
        )

    return result
    
@app.get("/risk/predict")
def predict_gold_risk():
    try:
        saved_model = joblib.load(MODEL_PATH)
        model = saved_model["model"]

        gold_df = pd.read_csv(VOLATILITY_PATH)

        gold_df["rolling_volatility"] = pd.to_numeric(
            gold_df["rolling_volatility"],
            errors="coerce"
        )

        latest_row = gold_df.dropna(
            subset=["rolling_volatility"]
        ).iloc[-1]

        current_volatility = float(
            latest_row["rolling_volatility"]
        )

        input_data = pd.DataFrame({
            "rolling_volatility": [current_volatility]
        })

        predicted_volatility = float(
            model.predict(input_data)[0]
        )

        return {
            "model": saved_model["model_name"],
            "target": "Future gold volatility (next 5 trading days)",
            "latest_gold_price": float(latest_row["price"]),
            "current_volatility": round(current_volatility, 4),
            "predicted_future_volatility": round(
                predicted_volatility, 4
            ),
            "unit": "Annualized volatility (%)",
            "status": "Experimental prediction; not a calibrated risk score."
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Model or gold volatility dataset not found."
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
        
@app.on_event("startup")
def initialize_database():
    create_table()
