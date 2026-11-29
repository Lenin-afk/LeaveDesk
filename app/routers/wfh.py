from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.database.connection import get_db
from app.models import User, WFHRequest
from app.schemas import WFHCreate
from app.core.security import get_current_user
from app.enums import RequestStatus

from app.repositories.wfh_repository import (
    get_existing_wfh_requests,
    get_overlapping_full_day_leaves,
    create_wfh,
    get_user_wfh_requests,
    get_user_wfh_by_id,
    cancel_wfh as cancel_wfh_repository
)

router = APIRouter(prefix="/wfh", tags=["WFH"])


@router.post("")
def create_wfh_request(
    data: WFHCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if data.start_date > data.end_date:
        raise HTTPException(
            status_code=422,
            detail="Start date cannot be after end date"
        )

    working_days = 0
    current_date = data.start_date

    while current_date <= data.end_date:
        if current_date.weekday() < 5:
            working_days += 1
        current_date += timedelta(days=1)

    if working_days == 0:
        raise HTTPException(
            status_code=422,
            detail="WFH must include at least one working day"
        )

    if working_days > 2:
        raise HTTPException(
            status_code=422,
            detail="WFH exceeds two working days"
        )

    existing_requests = get_existing_wfh_requests(db, current_user.id)

    for existing in existing_requests:
        if existing.start_date <= data.end_date and existing.end_date >= data.start_date:
            raise HTTPException(
                status_code=409,
                detail="WFH dates overlaps"
            )

    existing_leaves = get_overlapping_full_day_leaves(
        db,
        current_user.id,
        data.start_date,
        data.end_date
    )

    if existing_leaves:
        raise HTTPException(
            status_code=409,
            detail="WFH overlaps with full day leave"
        )

    request = WFHRequest(
        user_id=current_user.id,
        start_date=data.start_date,
        end_date=data.end_date,
        reason=data.reason
    )

    return create_wfh(db, request)


@router.get("/me")
def get_my_wfh(
    status: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_user_wfh_requests(
        db,
        current_user.id,
        status,
        from_date,
        to_date
    )


@router.post("/{wfh_id}/cancel")
def cancel_wfh_request(
    wfh_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    request = get_user_wfh_by_id(db, wfh_id, current_user.id)

    if request is None:
        raise HTTPException(
            status_code=404,
            detail="No record / User not allowed"
        )

    if request.status != RequestStatus.PENDING.value:
        raise HTTPException(
            status_code=409,
            detail="Cannot cancel"
        )

    return cancel_wfh_repository(db, request)
