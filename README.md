# Financial Intelligence Engine – Gold Market Risk Prediction

An end-to-end data science project that combines gold market data, financial news analysis, NLP-based sentiment classification, and machine learning to estimate future gold-market volatility.

## Project Overview

The Financial Intelligence Engine analyzes gold price movements and financial news to generate market insights and experimental volatility predictions.

The project integrates data collection, data processing, NLP, machine learning, a REST API, and an interactive dashboard.

## Key Features

- **Gold Market Data:** Collects and analyzes historical gold price data.
- **Financial News Analysis:** Collects financial news from multiple sources.
- **News Classification:** Uses a transformer-based model to categorize financial news.
- **Sentiment Analysis:** Uses FinBERT to classify financial news sentiment as positive, negative, or neutral.
- **Volatility Analysis:** Calculates rolling annualized volatility from gold returns.
- **Machine Learning:** Uses Ridge Regression to estimate future gold volatility.
- **REST API:** Provides gold price and volatility prediction endpoints through FastAPI.
- **Interactive Dashboard:** Presents market indicators, volatility trends, news sentiment, and financial news categories using Streamlit.

## Project Architecture

```text
Financial Intelligence Engine
│
├── Data Collection
│   ├── Gold Market Data
│   ├── Google News RSS
│   └── GDELT
│
├── Data Processing
│   ├── News Cleaning
│   ├── Duplicate Removal
│   └── Database Storage
│
├── NLP Analysis
│   ├── Financial News Classification
│   └── FinBERT Sentiment Analysis
│
├── Risk Analysis
│   ├── Gold Volatility Calculation
│   ├── News and Gold Data Alignment
│   └── Future Volatility Dataset
│
├── Machine Learning
│   └── Ridge Regression
│
├── Backend
│   └── FastAPI
│
└── Dashboard
    └── Streamlit
```

## Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| NLP | Transformers, FinBERT, PyTorch |
| Database | SQLite |
| API | FastAPI, Uvicorn |
| Dashboard | Streamlit |
| Visualization | Plotly, Matplotlib |
| Data Sources | GDELT, Google News RSS, Gold Market Data |

## Machine Learning Approach

The project uses Ridge Regression to estimate future gold volatility over a five-trading-day horizon.

The selected model uses current rolling volatility as its input feature.

### Model Evaluation

Chronological train-test split with a five-record gap:

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Mean Baseline | 6.3536 | 7.5530 | -1.2684 |
| Ridge – Market Only | 6.2792 | 7.4882 | -1.2296 |
| Ridge – Market + News | 7.1378 | 8.3269 | -1.7570 |

The market-only Ridge model performed slightly better than the mean baseline on the test set. Adding news features did not improve the results.

**Model limitation:** The negative R² indicates that predictive performance remains weak. The model is an experimental volatility estimator, not a calibrated financial risk score or investment recommendation.

## API Endpoints

The FastAPI application currently provides:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/gold/latest` | Retrieves the latest gold price |
| GET | `/risk/predict` | Estimates future gold volatility |

Interactive API documentation is available at `/docs` when the API is running.

## Run Locally

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Financial-intelligence-engine
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the Streamlit dashboard

Open another terminal:

```bash
streamlit run dashboard.py
```

The dashboard will be available at:

```text
http://localhost:8501
```

## Repository Structure

```text
Financial-intelligence-engine/
│
├── app/
│   └── main.py
│
├── data/
│   ├── gold_volatility.csv
│   ├── news_gold_aligned.csv
│   └── news_risk_features.csv
│
├── models/
│   └── risk_model.pkl
│
├── src/
│   ├── ingestion/
│   ├── intelligence/
│   ├── processing/
│   ├── risk/
│   ├── sentiment/
│   └── database.py
│
├── dashboard.py
├── requirements.txt
└── README.md
```

## Future Improvements

- Improve volatility prediction using a larger historical dataset.
- Evaluate additional time-series forecasting approaches.
- Improve the integration of financial news features.
- Add automated data updates and scheduled model retraining.
- Introduce market alerts and richer dashboard analytics.

## Disclaimer

This project is developed for educational and research purposes. Its predictions are experimental and should not be used as financial or investment advice.
