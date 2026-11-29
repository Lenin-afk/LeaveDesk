from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import date, datetime, timezone

from app.enums import RequestStatus
from app.models import LeaveRequest, User


def get_existing_leaves(db: Session, user_id: int, leave_date: date):
    return db.query(LeaveRequest).filter(
        LeaveRequest.user_id == user_id,
        LeaveRequest.date == leave_date,
        LeaveRequest.status.in_([
            RequestStatus.PENDING.value,
            RequestStatus.APPROVED.value
        ])
    ).all()


def create_leave(db: Session, leave_request: LeaveRequest):
    db.add(leave_request)
    db.commit()
    db.refresh(leave_request)
    return leave_request


def get_user_leaves(
    db: Session,
    user_id: int,
    status: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None
):
    query = db.query(LeaveRequest).filter(
        LeaveRequest.user_id == user_id
    )

    if status:
        query = query.filter(LeaveRequest.status == status)

    if from_date:
        query = query.filter(LeaveRequest.date >= from_date)

    if to_date:
        query = query.filter(LeaveRequest.date <= to_date)

    return query.order_by(LeaveRequest.created_at.desc()).all()


def get_user_leave_by_id(db: Session, leave_id: int, user_id: int):
    return db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id,
        LeaveRequest.user_id == user_id
    ).first()


def cancel_leave(db: Session, leave_request: LeaveRequest):
    leave_request.status = RequestStatus.CANCELLED.value
    db.commit()
    db.refresh(leave_request)
    return leave_request


def get_manager_leaves(
    db: Session,
    manager_id: int,
    status: str = RequestStatus.PENDING.value,
    employee_id: int | None = None,
    from_date: date | None = None,
    to_date: date | None = None
):
    query = db.query(LeaveRequest).join(
        User, LeaveRequest.user_id == User.id
    ).filter(
        or_(
            User.manager_id == manager_id,
            User.id == manager_id
        )
    )

    if status:
        query = query.filter(LeaveRequest.status == status)

    if employee_id:
        query = query.filter(LeaveRequest.user_id == employee_id)

    if from_date:
        query = query.filter(LeaveRequest.date >= from_date)

    if to_date:
        query = query.filter(LeaveRequest.date <= to_date)

    return query.all()


def get_manager_leave_by_id(db: Session, leave_id: int, manager_id: int):
    return db.query(LeaveRequest).join(
        User, LeaveRequest.user_id == User.id
    ).filter(
        LeaveRequest.id == leave_id,
        or_(
            User.manager_id == manager_id,
            User.id == manager_id
        )
    ).first()


def get_leave_by_id(db: Session, leave_id: int):
    return db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id
    ).first()


def update_leave_decision(
    db: Session,
    leave: LeaveRequest,
    manager_id: int,
    status: str,
    comment: str | None = None
):
    leave.status = status
    leave.decided_by = manager_id
    leave.decided_at = datetime.now(timezone.utc)
    leave.decision_comment = comment

    db.commit()
    db.refresh(leave)
    return leave
