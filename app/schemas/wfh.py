from pydantic import BaseModel
from datetime import date


class WFHCreate(BaseModel):
    start_date: date
    end_date: date
    reason: str | None = None


class DecisionRequest(BaseModel):
    comment: str
