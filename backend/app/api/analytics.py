"""Analytics: aggregated team metrics.

Privacy rules (Ley 1581 de 2012, data minimisation):
- Only coordinators and managers see health aggregates; admins manage accounts only.
- k-anonymity: any average or distribution built from fewer than MIN_GROUP people is hidden.
- Nothing here exposes an individual answer.
"""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.shifts import WEEKLY_LIMIT_HOURS, weekly_hours
from app.database import get_db
from app.models import ActiveBreak, Consent, PulseSurvey, Shift, User
from app.models import DailyQuestionnaire as DQ
from app.services.security import require_roles

router = APIRouter()
team_roles = require_roles("gerente", "coordinador")
MIN_GROUP = 5
BREAKS_PER_DAY_GOAL = 2


def _employees(db: Session):
    return db.query(User).filter(User.is_active.is_(True), User.role == "colaborador")


@router.get("/dashboard")
def get_dashboard_metrics(_: User = Depends(team_roles), db: Session = Depends(get_db)):
    today = datetime.utcnow().date()
    since = today - timedelta(days=29)
    day = func.date(DQ.completed_at)

    total_users = _employees(db).count()
    active_today = db.query(func.count(func.distinct(DQ.user_id))).filter(day == today).scalar()
    respondents_30d = db.query(func.count(func.distinct(DQ.user_id))).filter(day >= since).scalar()

    safe_today = active_today >= MIN_GROUP
    safe_period = respondents_30d >= MIN_GROUP
    high_risk = (
        db.query(func.count(func.distinct(DQ.user_id)))
        .filter(day == today, DQ.risk_category == "alto")
        .scalar()
    )
    avg_stress = db.query(func.avg(DQ.stress_level)).filter(day >= since).scalar() or 0
    avg_fatigue = db.query(func.avg(DQ.fatigue_level)).filter(day >= since).scalar() or 0

    return {
        "min_group": MIN_GROUP,
        "total_users": total_users,
        "active_today": active_today,
        "high_risk_users": high_risk if safe_today else None,
        "average_stress": round(float(avg_stress), 2) if safe_period else None,
        "average_fatigue": round(float(avg_fatigue), 2) if safe_period else None,
        "insufficient_data": not safe_period,
    }


@router.get("/trend")
def get_trend(
    days: int = Query(14, ge=1, le=90),
    _: User = Depends(team_roles),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow().date() - timedelta(days=days - 1)
    day = func.date(DQ.completed_at)
    total_people = db.query(func.count(func.distinct(DQ.user_id))).filter(day >= since).scalar()
    safe = total_people >= MIN_GROUP

    rows = (
        db.query(
            day.label("day"),
            func.avg(DQ.stress_level),
            func.avg(DQ.fatigue_level),
            func.avg(DQ.emotional_state),
            func.count(func.distinct(DQ.user_id)),
        )
        .filter(day >= since)
        .group_by(day)
        .order_by(day)
        .all()
    )
    trend = [
        {
            "date": str(r[0]),
            "stress": round(float(r[1]), 2),
            "fatigue": round(float(r[2]), 2),
            "emotional": round(float(r[3]), 2),
            "responses": r[4],
        }
        for r in rows
        if r[4] >= MIN_GROUP  # a day with fewer than 5 people could identify someone
    ]

    distribution = {"bajo": 0, "medio": 0, "alto": 0}
    if safe:
        for category, count in (
            db.query(DQ.risk_category, func.count(DQ.id)).filter(day >= since).group_by(DQ.risk_category)
        ):
            if category in distribution:
                distribution[category] = count

    departments = []
    for dept, stress, fatigue, people in (
        db.query(
            User.department,
            func.avg(DQ.stress_level),
            func.avg(DQ.fatigue_level),
            func.count(func.distinct(DQ.user_id)),
        )
        .join(User, User.id == DQ.user_id)
        .filter(day >= since)
        .group_by(User.department)
    ):
        if people >= MIN_GROUP:
            departments.append(
                {"department": dept or "Sin área", "stress": round(float(stress), 2), "fatigue": round(float(fatigue), 2)}
            )

    pulse_people = (
        db.query(func.count(func.distinct(PulseSurvey.user_id)))
        .filter(PulseSurvey.created_at >= datetime.combine(since, datetime.min.time()))
        .scalar()
    )
    pulse_avg = db.query(func.avg(PulseSurvey.score_pct)).filter(
        PulseSurvey.created_at >= datetime.combine(since, datetime.min.time())
    ).scalar()

    return {
        "min_group": MIN_GROUP,
        "insufficient_data": not safe,
        "trend": trend,
        "risk_distribution": distribution,
        "departments": departments,
        "wellbeing_pct": round(float(pulse_avg)) if pulse_avg is not None and pulse_people >= MIN_GROUP else None,
    }


def compliance_metrics(db: Session) -> dict:
    """Live indicators behind the 'Cumplimiento normativo' panel. All aggregate, no health values."""
    employees = _employees(db).all()
    n = len(employees)
    ids = [u.id for u in employees]
    today = datetime.utcnow().date()

    consent_ok = 0
    for uid in ids:
        last = db.query(Consent).filter(Consent.user_id == uid).order_by(Consent.created_at.desc()).first()
        consent_ok += 1 if last and last.granted else 0

    week_start = datetime.combine(today - timedelta(days=6), datetime.min.time())
    done = (
        db.query(func.count(ActiveBreak.id))
        .filter(ActiveBreak.user_id.in_(ids), ActiveBreak.completed.is_(True), ActiveBreak.completed_at >= week_start)
        .scalar()
        if ids
        else 0
    )
    expected = n * 5 * BREAKS_PER_DAY_GOAL  # 5 working days
    shifts_by_user: dict = {}
    for s in db.query(Shift).filter(Shift.user_id.in_(ids)).all() if ids else []:
        shifts_by_user.setdefault(s.user_id, []).append(s)
    over_limit = sum(1 for lst in shifts_by_user.values() if weekly_hours(lst) > WEEKLY_LIMIT_HOURS)

    iso_week = f"{today.isocalendar()[0]}-W{today.isocalendar()[1]:02d}"
    pulse_done = (
        db.query(func.count(func.distinct(PulseSurvey.user_id)))
        .filter(PulseSurvey.user_id.in_(ids), PulseSurvey.week == iso_week)
        .scalar()
        if ids
        else 0
    )

    def pct(a, b):
        return round(100 * a / b) if b else 0

    return {
        "employees": n,
        "consent_pct": pct(consent_ok, n),
        "breaks_pct": min(100, pct(done, expected)),
        "breaks_done_7d": done,
        "breaks_expected_7d": expected,
        "shifts_defined": len(shifts_by_user),
        "shifts_over_limit": over_limit,
        "weekly_limit": WEEKLY_LIMIT_HOURS,
        "pulse_pct": pct(pulse_done, n),
    }


@router.get("/compliance")
def get_compliance(
    _: User = Depends(require_roles("gerente", "coordinador", "profesional_sst", "admin")),
    db: Session = Depends(get_db),
):
    return compliance_metrics(db)
