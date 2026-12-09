"""Audit trail viewer (admin). Shows who did what, never health values."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditLog, User
from app.services.security import require_roles

router = APIRouter()


@router.get("")
def list_audit(
    limit: int = Query(100, ge=1, le=500),
    _: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AuditLog, User.full_name, User.role)
        .outerjoin(User, User.id == AuditLog.actor_id)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "at": log.created_at.isoformat(),
            "actor": name or "—",
            "actor_role": role,
            "action": log.action,
            "detail": log.detail,
        }
        for log, name, role in rows
    ]
