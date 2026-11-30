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


EXPERIMENTS = ("A", "B", "C", "D")


@lru_cache(maxsize=len(EXPERIMENTS))
def load_predictions(experiment):
    default_dir = Path(__file__).resolve().parents[2] / "Prediction - Time-series"
    directory = Path(os.getenv("PREDICTIONS_DIR", default_dir))
    path = directory / f"predictions_{experiment}.csv"
    if experiment == "A" and os.getenv("PREDICTIONS_FILE"):
        path = Path(os.environ["PREDICTIONS_FILE"])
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
        logger.warning("Time-series predictions file %s is unavailable", path.name)
        return {}


@app.get("/api/articles")
def read_articles(q: str = Query("", max_length=160), offset: int = Query(0, ge=0)):
    page_size = 12
    try:
        articles = list_articles(q.strip(), offset, page_size + 1)
    except psycopg2.Error as error:
        logger.warning("Article query failed (%s)", type(error).__name__)
        raise HTTPException(status_code=503, detail="News database is unavailable.") from error

    predictions = {experiment: load_predictions(experiment) for experiment in EXPERIMENTS}
    return {
        "articles": [
            {
                **article,
                "prediction": predictions["A"].get(article["article_id"]),
                "experiments": {
                    experiment: rows[article["article_id"]]
                    for experiment, rows in predictions.items()
                    if article["article_id"] in rows
                },
            }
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
