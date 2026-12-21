"""API FastAPI sans protection : le premier venu interroge l'agent."""
from fastapi import FastAPI
from pydantic import BaseModel

from agent import repondre

app = FastAPI()


class Question(BaseModel):
    question: str


@app.post("/question")
def question(q: Question):
    return {"reponse": repondre(q.question)}
