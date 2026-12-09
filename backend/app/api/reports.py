"""Reports: evidence for the SG-SST (Res. 1843/2025 pauses, Res. 2764/2022 psychosocial follow-up)."""

from datetime import datetime, timedelta
from io import BytesIO

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.api.analytics import compliance_metrics, get_dashboard_metrics, get_trend
from app.database import get_db
from app.models import User
from app.services.audit import log_action
from app.services.security import require_roles

router = APIRouter()
report_roles = require_roles("gerente", "coordinador", "profesional_sst")


@router.get("/wellness-summary")
def wellness_summary(_: User = Depends(report_roles), db: Session = Depends(get_db)):
    return {"dashboard": get_dashboard_metrics(_, db), "compliance": compliance_metrics(db)}


def _table(rows, widths):
    t = Table(rows, colWidths=widths)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
            ]
        )
    )
    return t


@router.get("/wellness-summary.pdf")
def wellness_summary_pdf(
    days: int = Query(30, ge=7, le=90),
    user: User = Depends(report_roles),
    db: Session = Depends(get_db),
):
    metrics = get_dashboard_metrics(user, db)
    data = get_trend(days, user, db)
    comp = compliance_metrics(db)
    today = datetime.utcnow().date()

    styles = getSampleStyleSheet()
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)
    shown = lambda v: "Datos insuficientes" if v is None else str(v)  # noqa: E731

    story = [
        Paragraph("Informe agregado de bienestar laboral", styles["Title"]),
        Paragraph(
            f"Periodo: {today - timedelta(days=days - 1)} a {today} · Generado: {today} · "
            "Datos agregados; no incluye información individual.",
            styles["Normal"],
        ),
        Spacer(1, 14),
        Paragraph("1. Participación y estado del equipo", styles["Heading2"]),
        _table(
            [
                ["Indicador", "Valor"],
                ["Empleados activos", metrics["total_users"]],
                ["Respondieron hoy", metrics["active_today"]],
                ["Estrés promedio (1-5)", shown(metrics["average_stress"])],
                ["Fatiga promedio (1-5)", shown(metrics["average_fatigue"])],
                ["Bienestar semanal WHO-5 (0-100)", shown(data["wellbeing_pct"])],
            ],
            [10 * cm, 6 * cm],
        ),
        Spacer(1, 12),
        Paragraph("2. Distribución de riesgo (registros del periodo)", styles["Heading2"]),
        _table(
            [["Categoría", "Registros"]]
            + [[k.capitalize(), v] for k, v in data["risk_distribution"].items()],
            [10 * cm, 6 * cm],
        ),
        Spacer(1, 12),
        Paragraph("3. Cumplimiento normativo", styles["Heading2"]),
        _table(
            [
                ["Control", "Resultado"],
                ["Pausas activas completadas (7 días) · Res. 1843/2025", f"{comp['breaks_done_7d']} de {comp['breaks_expected_7d']} ({comp['breaks_pct']}%)"],
                ["Turnos sobre 42 h/semana · Ley 2101/2021", f"{comp['shifts_over_limit']} de {comp['shifts_defined']} turnos definidos"],
                ["Consentimiento vigente · Ley 1581/2012", f"{comp['consent_pct']}%"],
                ["Pulso semanal respondido", f"{comp['pulse_pct']}%"],
            ],
            [10 * cm, 6 * cm],
        ),
        Spacer(1, 16),
        Paragraph(
            "Aviso: este informe es complementario y no sustituye la aplicación de la batería de "
            "instrumentos de riesgo psicosocial (Res. 2764/2022) por un profesional licenciado. "
            f"Los promedios y distribuciones se ocultan cuando hay menos de {metrics['min_group']} personas.",
            styles["Italic"],
        ),
    ]
    doc.build(story)

    log_action(db, user, "report.pdf", detail=f"{days} days")
    db.commit()
    return Response(
        content=buf.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="informe-bienestar-{today}.pdf"'},
    )
