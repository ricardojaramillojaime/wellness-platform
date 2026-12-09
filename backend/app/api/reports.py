"""Reports (placeholder until phase 4.2)."""

from fastapi import APIRouter, Depends

from app.models import User
from app.services.security import require_roles

router = APIRouter()


@router.get("/wellness-summary")
def generate_wellness_report(
    _: User = Depends(require_roles("admin", "gerente", "coordinador")),
):
    return {"message": "Reporte generado exitosamente"}
