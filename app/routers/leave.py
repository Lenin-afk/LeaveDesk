from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from app.database.connection import get_db
from app.models import User, LeaveRequest
from app.schemas import LeaveCreate
from app.core.security import get_current_user
from app.enums import (
    RequestStatus,
    LeaveType,
    DurationType,
    HalfDayPeriod
)

from app.repositories.leave_repository import (
    get_existing_leaves,
    create_leave,
    get_user_leaves,
    get_user_leave_by_id,
    cancel_leave as cancel_leave_repository
)

router = APIRouter(prefix="/leaves", tags=["Leaves"])


@router.post("")
def create_leave_request(
    data: LeaveCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if data.leave_type not in [item.value for item in LeaveType]:
        raise HTTPException(status_code=422, detail="Invalid leave type")

    if data.duration_type not in [item.value for item in DurationType]:
        raise HTTPException(status_code=422, detail="Invalid duration type")

    if data.duration_type == DurationType.FULL_DAY.value:
        if data.hours is not None or data.half is not None:
            raise HTTPException(
                status_code=422,
                detail="Cant have hours/Half for full day"
            )
        days_counted = 1.0

    elif data.duration_type == DurationType.HALF_DAY.value:
        if (
            data.half not in [item.value for item in HalfDayPeriod]
            or data.hours is not None
        ):
            raise HTTPException(
                status_code=422,
                detail="Invalid Half / Cant have hours"
            )
        days_counted = 0.5

    elif data.duration_type == DurationType.HOURS.value:
        if (
            data.hours is None
            or data.hours not in [1, 2, 3]
            or data.half is not None
        ):
            raise HTTPException(
                status_code=422,
                detail="Check hours / Cant have half"
            )
        days_counted = data.hours / 8

    existing = get_existing_leaves(db, current_user.id, data.date)

    for item in existing:
        if (
            item.duration_type == DurationType.FULL_DAY.value
            or data.duration_type == DurationType.FULL_DAY.value
        ):
            raise HTTPException(
                status_code=409,
                detail="Leave already exists for this date"
            )
        if (
            item.duration_type == DurationType.HALF_DAY.value
            and data.duration_type == DurationType.HALF_DAY.value
        ):
            if item.half == data.half:
                raise HTTPException(
                    status_code=409,
                    detail="Leave already exists for this half"
                )

            continue
        
        raise HTTPException(
            status_code=409,
            detail="Leave already exists for this date"
        )

    request = LeaveRequest(
        user_id=current_user.id,
        date=data.date,
        leave_type=data.leave_type,
        duration_type=data.duration_type,
        half=data.half,
        hours=data.hours,
        days_counted=days_counted,
        reason=data.reason
    )

    return create_leave(db, request)


@router.get("/me")
def get_my_leaves(
    status: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_user_leaves(
        db,
        current_user.id,
        status,
        from_date,
        to_date
    )


@router.post("/{leave_id}/cancel")
def cancel_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    request = get_user_leave_by_id(db, leave_id, current_user.id)

    if request is None:
        raise HTTPException(
            status_code=404,
            detail="No record / User not allowed"
        )

    if request.status != RequestStatus.PENDING.value:
        raise HTTPException(status_code=409, detail="Cannot cancel")

    return cancel_leave_repository(db, request)
