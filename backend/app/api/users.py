"""User administration (admin only)."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import RoleUpdate, StatusUpdate, UserAdminOut
from app.services.security import require_roles

router = APIRouter()
admin_only = require_roles("admin")


def _get_user(db: Session, user_id: UUID) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user


@router.get("", response_model=list[UserAdminOut])
def list_users(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/{user_id}/role", response_model=UserAdminOut)
def update_role(
    user_id: UUID,
    payload: RoleUpdate,
    admin: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    user = _get_user(db, user_id)
    if user.id == admin.id and payload.role != "admin":
        raise HTTPException(status_code=400, detail="No puedes quitarte el rol de admin")
    user.role = payload.role
    db.commit()
    db.refresh(user)
    return user


@router.patch("/{user_id}/status", response_model=UserAdminOut)
def update_status(
    user_id: UUID,
    payload: StatusUpdate,
    admin: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    user = _get_user(db, user_id)
    if user.id == admin.id and not payload.is_active:
        raise HTTPException(status_code=400, detail="No puedes desactivarte a ti mismo")
    user.is_active = payload.is_active
    db.commit()
    db.refresh(user)
    return user
