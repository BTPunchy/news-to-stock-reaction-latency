from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class NewsInput(BaseModel):
    text: str

@app.post("/")
def score_news(input: NewsInput):
    return {"score": 0.0}