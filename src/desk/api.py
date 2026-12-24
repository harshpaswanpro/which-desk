"""A web address that other systems can send a message to.  uvicorn desk.api:app"""
from functools import lru_cache

from fastapi import FastAPI
from pydantic import BaseModel

from .messages import training
from .model import choose, train

app = FastAPI(title="Which desk")
SURE = 0.6


class Message(BaseModel):
    body: str


@lru_cache
def model():
    return train(training())


@app.post("/message")
def message(m: Message):
    desk, sure = choose(model(), m.body)
    return {"desk": desk if sure >= SURE else "person", "best_guess": desk, "sure": round(sure, 2)}
