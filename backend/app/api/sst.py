"""Occupational-health (SST) professional: risk alerts as confidential cases."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Alert, User
from app.schemas import CaseUpdate
from app.services.audit import log_action
from app.services.security import require_roles

router = APIRouter()
sst_only = require_roles("profesional_sst")


def _case(a: Alert, u: User) -> dict:
    return {
        "id": str(a.id),
        "employee": u.full_name,
        "department": u.department,
        "alert_type": a.alert_type,
        "severity": a.severity,
        "message": a.message,
        "status": a.status,
        "note": a.note,
        "created_at": a.created_at.isoformat(),
    }


@router.get("/cases")
def list_cases(
    status: str | None = Query(None, pattern="^(abierta|seguimiento|cerrada)$"),
    sst: User = Depends(sst_only),
    db: Session = Depends(get_db),
):
    q = db.query(Alert, User).join(User, User.id == Alert.user_id)
    if status:
        q = q.filter(Alert.status == status)
    rows = q.order_by(Alert.created_at.desc()).limit(100).all()
    # Reading individual cases is an access to health-related data: leave a trace.
    log_action(db, sst, "sst.cases.list", detail=f"{len(rows)} cases")
    db.commit()
    return [_case(a, u) for a, u in rows]


@router.patch("/cases/{case_id}")
def update_case(
    case_id: UUID,
    payload: CaseUpdate,
    sst: User = Depends(sst_only),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == case_id).first()
    if alert is None:
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    alert.status = payload.status
    alert.note = payload.note
    alert.is_read = True
    log_action(db, sst, "sst.case.update", alert.user_id, f"status={payload.status}")
    db.commit()
    user = db.query(User).filter(User.id == alert.user_id).first()
    return _case(alert, user)
