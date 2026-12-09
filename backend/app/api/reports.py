"""
Módulo de Reportes
"""

from fastapi import APIRouter, Depends # type: ignore

router = APIRouter()

@router.get("/wellness-summary")
async def generate_wellness_report():
    return {"message": "Reporte generado exitosamente"}