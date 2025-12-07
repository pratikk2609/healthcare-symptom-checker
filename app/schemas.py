# app/schemas.py

from typing import List
from pydantic import BaseModel


class SymptomRequest(BaseModel):
    symptoms: str


class Condition(BaseModel):
    name: str
    likelihood: str
    explanation: str


class NextStep(BaseModel):
    title: str
    description: str


class SymptomResponse(BaseModel):
    disclaimer: str
    possible_conditions: List[Condition]
    recommended_next_steps: List[NextStep]
