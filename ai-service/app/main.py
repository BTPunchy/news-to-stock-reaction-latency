from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class PredictInput(BaseModel):
    market_data: dict
    score: float

@app.post("/predict")
def predict_latency(input: PredictInput):
    return {"latency": 0}