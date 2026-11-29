from pydantic import BaseModel
from datetime import date

from app.enums import LeaveType, DurationType, HalfDayPeriod


class LeaveCreate(BaseModel):
    date: date
    leave_type: LeaveType
    duration_type: DurationType
    half: HalfDayPeriod | None = None
    hours: int | None = None
    reason: str | None = None
