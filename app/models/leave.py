from datetime import date as DateType, datetime
from sqlalchemy import (
    String, ForeignKey, Date, DateTime,
    Integer, Float, Text, text
)
from sqlalchemy.orm import Mapped, mapped_column

from app.enums import RequestStatus
from app.database.connection import Base


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    date: Mapped[DateType] = mapped_column(Date)

    leave_type: Mapped[str] = mapped_column(String(20))
    duration_type: Mapped[str] = mapped_column(String(20))

    half: Mapped[str | None] = mapped_column(
        String(20), nullable=True
    )
    hours: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    days_counted: Mapped[float] = mapped_column(Float)

    status: Mapped[str] = mapped_column(
        String(20),
        default=RequestStatus.PENDING.value
    )

    reason: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP")
    )

    decided_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )

    decided_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    decision_comment: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
