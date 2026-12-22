
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pathlib import Path
import pandas as pd
import joblib
import time
import threading

from src.database import (
    create_table,
    get_latest_gold_price,
    restore_gold_prices,
    get_connection,
)

from src.ingestion.market_feed import (
    update_gold_price,
    rebuild_gold_volatility,
)


# ─────────────────────────── APP CONFIG ──────────────────────

app = FastAPI(
    title="Financial Intelligence Engine API",
    description="API for the Financial Intelligence Engine project",
    version="1.0.0"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = PROJECT_ROOT / "models" / "risk_model.pkl"
VOLATILITY_PATH = PROJECT_ROOT / "data" / "gold_volatility.csv"


# ─────────────────────────── NEWS CONFIG ─────────────────────

NEWS_REFRESH_INTERVAL = 1800

last_news_refresh = 0
news_refresh_running = False
news_refresh_status = "Not started"

# Database initialization status
database_initialization_status = "Not started"


# ─────────────────────────── VOLATILITY HELPER ───────────────

def refresh_volatility_dataset():
    """
    Rebuild volatility data from the PostgreSQL database.
    """

    try:
        refreshed = rebuild_gold_volatility()

        if not refreshed or not VOLATILITY_PATH.exists():
            raise RuntimeError("Volatility dataset could not be rebuilt.")

        return True

    except Exception as error:
        print("Volatility rebuild failed:", error)
        raise


# ─────────────────────────── BACKGROUND INITIALIZATION ───────

def background_initialization():
    global database_initialization_status

    try:
        print("Starting background database initialization...")

        restore_gold_prices()
        print("Gold price restoration completed.")

        refresh_volatility_dataset()
        print("Volatility dataset initialized successfully.")

        database_initialization_status = "Completed"

    except Exception as error:
        database_initialization_status = f"Failed: {error}"
        print("Background initialization failed:", error)


# ─────────────────────────── NEWS PIPELINE ───────────────────

def refresh_news_pipeline():
    global last_news_refresh
    global news_refresh_running
    global news_refresh_status

    if news_refresh_running:
        return

    news_refresh_running = True

    try:
        from src.ingestion.news_pipeline import collect_news
        from src.intelligence.classify_articles import classify_articles

        articles = collect_news()
        predictions = classify_articles()

        news_refresh_status = "Completed"
        last_news_refresh = time.time()

        print("News refresh completed.")
        print("Articles collected:", len(articles))
        print("Articles classified:", len(predictions))

    except Exception as error:
        news_refresh_status = f"Failed: {error}"
        print("News refresh failed:", error)

    finally:
        news_refresh_running = False


# ─────────────────────────── STARTUP ─────────────────────────

@app.on_event("startup")
def initialize_database():

    global database_initialization_status

    try:
        create_table()
        database_initialization_status = "Initializing"

        threading.Thread(
            target=background_initialization,
            daemon=True
        ).start()

        print("AURUM API startup completed.")

    except Exception as error:
        database_initialization_status = f"Failed: {error}"
        print("Database table initialization failed:", error)


# ─────────────────────────── HOME ─────────────────────────────

@app.get("/")
def home():
    return {
        "message": "Welcome to the Financial Intelligence Engine API!",
        "database_status": database_initialization_status
    }


# ─────────────────────────── GOLD PRICE ───────────────────────

@app.get("/gold/latest")
def latest_gold_price():

    try:
        refresh = update_gold_price()
        result = get_latest_gold_price()

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="No gold price records found."
            )

        return {
            **result,
            "source": "Gold prices database",
            "live_refresh_status": refresh["status"],
            "refresh_details": refresh
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ─────────────────────────── RISK PREDICTION ─────────────────

@app.get("/risk/predict")
def predict_gold_risk():

    try:
        if not MODEL_PATH.exists():
            raise FileNotFoundError("Risk model not found.")

        refresh = update_gold_price()
        latest_gold = get_latest_gold_price()

        if latest_gold is None:
            raise ValueError("No gold price records found.")

        refresh_volatility_dataset()

        saved_model = joblib.load(MODEL_PATH)
        model = saved_model["model"]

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
            "price_source": "XAU API / Gold database",
            "volatility_source": "gold_volatility.csv",
            "price_refresh_status": refresh["status"],
            "status": (
                "Experimental prediction; not a calibrated risk score."
            )
        }

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# ─────────────────────────── NEWS REFRESH ────────────────────

@app.post("/news/refresh")
def trigger_news_refresh(background_tasks: BackgroundTasks):

    global last_news_refresh

    if news_refresh_running:
        return {"status": "Already running"}

    if time.time() - last_news_refresh < NEWS_REFRESH_INTERVAL:
        return {
            "status": "Cooldown",
            "message": "News was recently refreshed."
        }

    background_tasks.add_task(refresh_news_pipeline)

    return {
        "status": "Started",
        "message": "News collection and classification started."
    }


# ─────────────────────────── VOLATILITY DATA ────────────────

@app.get("/gold/volatility")
def get_gold_volatility():

    try:
        refresh = update_gold_price()
        refresh_volatility_dataset()

        df = pd.read_csv(VOLATILITY_PATH)

        df = df.tail(365).copy()
        df = df.astype(object).where(pd.notna(df), None)

        return {
            "records": df.to_dict(orient="records"),
            "refresh_status": refresh["status"],
            "csv_refreshed": True
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load volatility data: {error}"
        )


# ─────────────────────────── LATEST NEWS ────────────────────

@app.get("/news/latest")
def get_latest_news(limit: int = 100):

    limit = max(1, min(limit, 500))

    conn = get_connection()

    try:
        query = """
            SELECT
                a.title,
                a.published,
                a.summary,
                a.source,
                a.url,
                c.category,
                c.confidence AS category_confidence,
                s.sentiment,
                s.confidence AS sentiment_confidence
            FROM financial_news_articles a
            LEFT JOIN news_classifications c
                ON a.id = c.article_id
            LEFT JOIN article_sentiments s
                ON a.id = s.article_id
            ORDER BY a.published DESC
            LIMIT %s
        """

        rows = conn.execute(query, (limit,)).fetchall()
        df = pd.DataFrame(rows)

        df = df.astype(object).where(pd.notna(df), None)

        return {
            "total": len(df),
            "articles": df.to_dict(orient="records")
        }

    finally:
        conn.close()
