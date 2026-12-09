"""Analytics: aggregated team metrics. Coordinators and managers only.

Admins manage accounts but do not see health data (data minimisation, Ley 1581).
Everything here is aggregated: no individual answers are exposed.
"""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DailyQuestionnaire as DQ
from app.models import User
from app.services.security import require_roles

router = APIRouter()
team_roles = require_roles("gerente", "coordinador")


@router.get("/dashboard")
def get_dashboard_metrics(_: User = Depends(team_roles), db: Session = Depends(get_db)):
    today = datetime.utcnow().date()
    today_filter = func.date(DQ.completed_at) == today

    total_users = (
        db.query(func.count(User.id))
        .filter(User.is_active.is_(True), User.role == "colaborador")
        .scalar()
    )
    active_today = db.query(func.count(func.distinct(DQ.user_id))).filter(today_filter).scalar()
    high_risk = (
        db.query(func.count(func.distinct(DQ.user_id)))
        .filter(today_filter, DQ.risk_category == "alto")
        .scalar()
    )
    avg_stress = db.query(func.avg(DQ.stress_level)).scalar() or 0
    avg_fatigue = db.query(func.avg(DQ.fatigue_level)).scalar() or 0

    return {
        "total_users": total_users,
        "active_today": active_today,
        "average_stress": round(float(avg_stress), 2),
        "average_fatigue": round(float(avg_fatigue), 2),
        "high_risk_users": high_risk,
    }


@router.get("/trend")
def get_trend(
    days: int = Query(14, ge=1, le=90),
    _: User = Depends(team_roles),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow().date() - timedelta(days=days - 1)
    day = func.date(DQ.completed_at)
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
    ]

    dist_rows = (
        db.query(DQ.risk_category, func.count(DQ.id)).filter(day >= since).group_by(DQ.risk_category).all()
    )
    distribution = {"bajo": 0, "medio": 0, "alto": 0}
    for category, count in dist_rows:
        if category in distribution:
            distribution[category] = count

    dept_rows = (
        db.query(User.department, func.avg(DQ.stress_level), func.avg(DQ.fatigue_level))
        .join(User, User.id == DQ.user_id)
        .filter(day >= since)
        .group_by(User.department)
        .all()
    )
    departments = [
        {"department": d or "Sin área", "stress": round(float(s), 2), "fatigue": round(float(f), 2)}
        for d, s, f in dept_rows
    ]
    return {"trend": trend, "risk_distribution": distribution, "departments": departments}
