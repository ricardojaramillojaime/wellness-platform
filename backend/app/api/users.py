"""User administration (admin only)."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import RoleUpdate, UserOut
from app.services.security import require_roles

router = APIRouter()


@router.patch("/{user_id}/role", response_model=UserOut)
def update_role(
    user_id: UUID,
    payload: RoleUpdate,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if user.id == admin.id and payload.role != "admin":
        raise HTTPException(status_code=400, detail="No puedes quitarte el rol de admin")
    user.role = payload.role
    db.commit()
    db.refresh(user)
    return user
