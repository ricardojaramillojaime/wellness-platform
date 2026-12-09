"""Shifts: weekly schedule, 42-hour control (Ley 2101/2021) and on-shift check (Ley 2191/2022)."""

from datetime import datetime, time, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Shift, User
from app.schemas import ShiftsIn
from app.services.audit import log_action
from app.services.security import get_current_user, require_roles

router = APIRouter()

WEEKLY_LIMIT_HOURS = 42
COLOMBIA = timezone(timedelta(hours=-5))  # no daylight saving in Colombia
team_leads = require_roles("coordinador", "gerente")


def _hours(shift: Shift) -> float:
    start = shift.start_time.hour * 60 + shift.start_time.minute
    end = shift.end_time.hour * 60 + shift.end_time.minute
    minutes = end - start if end > start else end + 24 * 60 - start  # overnight shift
    return minutes / 60


def weekly_hours(shifts: list[Shift]) -> float:
    return round(sum(_hours(s) for s in shifts), 2)


def is_on_shift(shifts: list[Shift], now: datetime | None = None) -> bool:
    now = now or datetime.now(COLOMBIA)
    t, today = now.time(), now.weekday()
    for s in shifts:
        overnight = s.end_time <= s.start_time
        if s.weekday == today and (t >= s.start_time if overnight else s.start_time <= t < s.end_time):
            return True
        if overnight and s.weekday == (today - 1) % 7 and t < s.end_time:
            return True
    return False


def _serialize(shifts: list[Shift]) -> dict:
    hours = weekly_hours(shifts)
    return {
        "days": [
            {"weekday": s.weekday, "start": s.start_time.strftime("%H:%M"), "end": s.end_time.strftime("%H:%M")}
            for s in sorted(shifts, key=lambda x: x.weekday)
        ],
        "weekly_hours": hours,
        "limit": WEEKLY_LIMIT_HOURS,
        "over_limit": hours > WEEKLY_LIMIT_HOURS,
        "on_shift": is_on_shift(shifts),
    }


@router.get("/me")
def my_shifts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _serialize(db.query(Shift).filter(Shift.user_id == current_user.id).all())


@router.get("/team")
def team_shifts(_: User = Depends(team_leads), db: Session = Depends(get_db)):
    employees = (
        db.query(User)
        .filter(User.role == "colaborador", User.is_active.is_(True))
        .order_by(User.full_name)
        .all()
    )
    by_user: dict = {}
    for s in db.query(Shift).all():
        by_user.setdefault(s.user_id, []).append(s)
    return [
        {"id": str(u.id), "name": u.full_name, "department": u.department, **_serialize(by_user.get(u.id, []))}
        for u in employees
    ]


@router.put("/{user_id}")
def set_shifts(
    user_id: UUID,
    payload: ShiftsIn,
    lead: User = Depends(team_leads),
    db: Session = Depends(get_db),
):
    employee = db.query(User).filter(User.id == user_id, User.role == "colaborador").first()
    if employee is None:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    weekdays = [d.weekday for d in payload.days]
    if len(set(weekdays)) != len(weekdays):
        raise HTTPException(status_code=422, detail="Un solo turno por día")
    if any(d.start == d.end for d in payload.days):
        raise HTTPException(status_code=422, detail="El turno debe tener duración")

    db.query(Shift).filter(Shift.user_id == user_id).delete()
    for d in payload.days:
        db.add(
            Shift(
                user_id=user_id,
                weekday=d.weekday,
                start_time=time.fromisoformat(d.start),
                end_time=time.fromisoformat(d.end),
            )
        )
    log_action(db, lead, "shifts.update", user_id)
    db.commit()
    return _serialize(db.query(Shift).filter(Shift.user_id == user_id).all())
