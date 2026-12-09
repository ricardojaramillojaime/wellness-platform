"""Audit trail and consent helpers."""

from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import AuditLog, Consent, User

POLICY_VERSION = "1.0"


def log_action(
    db: Session,
    actor: User | None,
    action: str,
    target_user_id: UUID | None = None,
    detail: str | None = None,
) -> None:
    """Record an access/change. Callers commit. Never put health values in `detail`."""
    db.add(
        AuditLog(
            actor_id=actor.id if actor else None,
            action=action,
            target_user_id=target_user_id,
            detail=detail,
        )
    )


def has_consent(db: Session, user_id: UUID) -> bool:
    latest = (
        db.query(Consent)
        .filter(Consent.user_id == user_id)
        .order_by(Consent.created_at.desc())
        .first()
    )
    return bool(latest and latest.granted)


def require_consent(db: Session, user: User) -> None:
    """Health data is only collected with prior, express consent (Ley 1581)."""
    if not has_consent(db, user.id):
        raise HTTPException(status_code=403, detail="consent_required")
