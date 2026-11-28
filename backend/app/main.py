import csv
import logging
import os
from functools import lru_cache
from pathlib import Path

import psycopg2
from fastapi import FastAPI, HTTPException, Query
from app.db import list_articles, test_connection

app = FastAPI()
logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def load_predictions():
    default_path = Path(__file__).resolve().parents[2] / "Prediction - Time-series" / "predictions_A.csv"
    path = Path(os.getenv("PREDICTIONS_FILE", default_path))
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            return {
                row["article_id"]: {
                    "observed_soa": float(row["ground_truth_soa"]),
                    "predicted_soa": float(row["predicted_soa"]),
                }
                for row in csv.DictReader(file)
            }
    except FileNotFoundError:
        logger.warning("Time-series predictions file is unavailable")
        return {}


@app.get("/api/articles")
def read_articles(q: str = Query("", max_length=160), offset: int = Query(0, ge=0)):
    page_size = 12
    try:
        articles = list_articles(q.strip(), offset, page_size + 1)
    except psycopg2.Error as error:
        logger.warning("Article query failed (%s)", type(error).__name__)
        raise HTTPException(status_code=503, detail="News database is unavailable.") from error

    predictions = load_predictions()
    return {
        "articles": [
            {**article, "prediction": predictions.get(article["article_id"])}
            for article in articles[:page_size]
        ],
        "has_more": len(articles) > page_size,
    }

@app.get("/")
def read_root():
    return {"status": "backend running"}

@app.get("/test-db")
def test_db():
    if test_connection():
        return {"status": "success", "message": "Connected to PostgreSQL"}
    return {"status": "error", "message": "Cannot connected to PostgreSQL"}
