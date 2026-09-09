from fastapi import FastAPI
from app.db import test_connection

app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "backend running"}

@app.get("/test-db")
def test_db():
    if test_connection():
        return {"status": "success", "message": "Connected to PostgreSQL"}
    return {"status": "error", "message": "Cannot connected to PostgreSQL"}