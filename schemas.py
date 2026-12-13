from datetime import date
from typing import Literal
from pydantic import BaseModel, Field


class RecordCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    amount: float = Field(..., gt=0)
    type: Literal["income", "expense"]
    date: date
    category: str = Field(..., min_length=1)


class RecordResponse(RecordCreate):
    id: int