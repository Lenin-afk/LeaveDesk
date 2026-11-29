from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import date, datetime, timezone

from app.enums import RequestStatus, DurationType
from app.models import WFHRequest, LeaveRequest, User


def get_existing_wfh_requests(db: Session, user_id: int):
    return db.query(WFHRequest).filter(
        WFHRequest.user_id == user_id,
        WFHRequest.status.in_([
            RequestStatus.PENDING.value,
            RequestStatus.APPROVED.value
        ])
    ).all()


def get_overlapping_full_day_leaves(
    db: Session,
    user_id: int,
    start_date: date,
    end_date: date
):
    return db.query(LeaveRequest).filter(
        LeaveRequest.user_id == user_id,
        LeaveRequest.status.in_([
            RequestStatus.PENDING.value,
            RequestStatus.APPROVED.value
        ]),
        LeaveRequest.duration_type == DurationType.FULL_DAY.value,
        LeaveRequest.date >= start_date,
        LeaveRequest.date <= end_date
    ).all()


def create_wfh(db: Session, wfh_request: WFHRequest):
    db.add(wfh_request)
    db.commit()
    db.refresh(wfh_request)
    return wfh_request


def get_user_wfh_requests(
    db: Session,
    user_id: int,
    status: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None
):
    query = db.query(WFHRequest).filter(
        WFHRequest.user_id == user_id
    )

    if status:
        query = query.filter(WFHRequest.status == status)

    if from_date:
        query = query.filter(WFHRequest.start_date >= from_date)

    if to_date:
        query = query.filter(WFHRequest.end_date <= to_date)

    return query.order_by(WFHRequest.created_at.desc()).all()


def get_user_wfh_by_id(db: Session, wfh_id: int, user_id: int):
    return db.query(WFHRequest).filter(
        WFHRequest.id == wfh_id,
        WFHRequest.user_id == user_id
    ).first()


def cancel_wfh(db: Session, wfh_request: WFHRequest):
    wfh_request.status = RequestStatus.CANCELLED.value
    db.commit()
    db.refresh(wfh_request)
    return wfh_request


def get_manager_wfh_requests(
    db: Session,
    manager_id: int,
    status: str = RequestStatus.PENDING.value,
    employee_id: int | None = None,
    from_date: date | None = None,
    to_date: date | None = None
):
    query = db.query(WFHRequest).join(
        User, WFHRequest.user_id == User.id
    ).filter(
        or_(
            User.manager_id == manager_id,
            User.id == manager_id
        )
    )

    if status:
        query = query.filter(WFHRequest.status == status)

    if employee_id:
        query = query.filter(WFHRequest.user_id == employee_id)

    if from_date:
        query = query.filter(WFHRequest.end_date >= from_date)

    if to_date:
        query = query.filter(WFHRequest.start_date <= to_date)

    return query.all()


def get_manager_wfh_by_id(db: Session, wfh_id: int, manager_id: int):
    return db.query(WFHRequest).join(
        User, WFHRequest.user_id == User.id
    ).filter(
        WFHRequest.id == wfh_id,
        or_(
            User.manager_id == manager_id,
            User.id == manager_id
        )
    ).first()


def get_wfh_by_id(db: Session, wfh_id: int):
    return db.query(WFHRequest).filter(
        WFHRequest.id == wfh_id
    ).first()


def update_wfh_decision(
    db: Session,
    wfh: WFHRequest,
    manager_id: int,
    status: str,
    comment: str | None = None
):
    wfh.status = status
    wfh.decided_by = manager_id
    wfh.decided_at = datetime.now(timezone.utc)
    wfh.decision_comment = comment

    db.commit()
    db.refresh(wfh)
    return wfh
