from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from app.database.connection import get_db
from app.models import User
from app.core.security import require_role
from app.schemas import DecisionRequest
from app.enums import RequestStatus, UserRole

from app.repositories.leave_repository import (
    get_manager_leaves,
    get_manager_leave_by_id,
    get_leave_by_id,
    update_leave_decision
)

from app.repositories.wfh_repository import (
    get_manager_wfh_requests,
    get_manager_wfh_by_id,
    get_wfh_by_id,
    update_wfh_decision
)


router = APIRouter(prefix="/manager", tags=["Manager"])


@router.get("/requests")
def get_requests(
    status: str = RequestStatus.PENDING.value,
    employee_id: int | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER))
):
    leaves = get_manager_leaves(
        db, current_manager.id, status, employee_id, from_date, to_date
    )

    wfh = get_manager_wfh_requests(
        db, current_manager.id, status, employee_id, from_date, to_date
    )

    return {
        "leaves": leaves,
        "wfh": wfh
    }


def get_leave_for_decision(db: Session, leave_id: int, manager_id: int):
    leave = get_manager_leave_by_id(db, leave_id, manager_id)

    if not leave:
        exists = get_leave_by_id(db, leave_id)

        if not exists:
            raise HTTPException(status_code=404, detail="Request not found")

        raise HTTPException(status_code=403, detail="Not your employee")

    if leave.status != RequestStatus.PENDING.value:
        raise HTTPException(
            status_code=409,
            detail="Request already processed"
        )

    return leave


def get_wfh_for_decision(db: Session, wfh_id: int, manager_id: int):
    wfh = get_manager_wfh_by_id(db, wfh_id, manager_id)

    if not wfh:
        exists = get_wfh_by_id(db, wfh_id)

        if not exists:
            raise HTTPException(status_code=404, detail="Request not found")

        raise HTTPException(status_code=403, detail="Not your employee")

    if wfh.status != RequestStatus.PENDING.value:
        raise HTTPException(
            status_code=409,
            detail="Request already processed"
        )

    return wfh


@router.post("/leaves/{leave_id}/approve")
def approve_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER))
):
    leave = get_leave_for_decision(db, leave_id, current_manager.id)

    return update_leave_decision(
        db, leave, current_manager.id, RequestStatus.APPROVED.value
    )


@router.post("/leaves/{leave_id}/reject")
def reject_leave(
    leave_id: int,
    data: DecisionRequest,
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER))
):
    if len(data.comment.strip()) < 5:
        raise HTTPException(
            status_code=422,
            detail="Comment must be at least 5 characters"
        )

    leave = get_leave_for_decision(db, leave_id, current_manager.id)

    return update_leave_decision(
        db, leave, current_manager.id, RequestStatus.REJECTED.value, data.comment
    )


@router.post("/wfh/{wfh_id}/approve")
def approve_wfh(
    wfh_id: int,
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER))
):
    wfh = get_wfh_for_decision(db, wfh_id, current_manager.id)

    return update_wfh_decision(
        db, wfh, current_manager.id, RequestStatus.APPROVED.value
    )


@router.post("/wfh/{wfh_id}/reject")
def reject_wfh(
    wfh_id: int,
    data: DecisionRequest,
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER))
):
    if len(data.comment.strip()) < 5:
        raise HTTPException(
            status_code=422,
            detail="Comment must be at least 5 characters"
        )

    wfh = get_wfh_for_decision(db, wfh_id, current_manager.id)

    return update_wfh_decision(
        db, wfh, current_manager.id, RequestStatus.REJECTED.value, data.comment
    )
