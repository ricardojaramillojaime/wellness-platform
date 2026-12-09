"""Create demo users and 14 days of SYNTHETIC history (questionnaires, breaks, pulses, shifts, cases).

    cd backend
    python ../scripts/seed_demo.py

Demo password: DEMO_PASSWORD env var, or "Demo-2026-wellness" by default.
Only for local demos; never run it against real data. Re-running rebuilds the demo data.
"""
import os
import random
import sys
from datetime import datetime, time, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
sys.path.insert(0, os.getcwd())

from app.api.wellness import _iso_week, compute_risk  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    ActiveBreak,
    Alert,
    AuditLog,
    Consent,
    DailyQuestionnaire,
    PulseSurvey,
    Shift,
    User,
)
from app.schemas import QuestionnaireIn  # noqa: E402
from app.services.audit import POLICY_VERSION  # noqa: E402
from app.services.security import hash_password  # noqa: E402

PASSWORD = os.getenv("DEMO_PASSWORD", "Demo-2026-wellness")

FIRST = ["Laura", "Carlos", "Marta", "Sofía", "Diego", "Paula", "Andrea", "Juan", "Camila", "Felipe",
         "Valentina", "Santiago", "Daniela", "Mateo", "Natalia", "Julián"]
LAST = ["Gómez", "Pérez", "Ruiz", "Ramírez", "Castro", "Mejía", "Rojas", "Vargas", "Moreno", "Ortiz",
        "Herrera", "Torres", "Silva", "Cardona", "Londoño", "Rueda"]
AREAS = ["Ventas", "Soporte", "Cobranzas"]
EMPLOYEES = [
    (
        "demo.colaborador@example.com" if i == 0 else f"demo.agente{i + 1}@example.com",
        f"{FIRST[i]} {LAST[i]}",
        "colaborador",
        AREAS[i % 3],
    )
    for i in range(16)
]
STAFF = [
    ("demo.coordinador@example.com", "Andrés Torres", "coordinador", "Soporte"),
    ("demo.sst@example.com", "Dra. Lucía Herrera", "profesional_sst", "SST"),
    ("demo.admin@example.com", "Admin Demo", "admin", "TI"),
]
BREAK_TYPES = ["estiramiento", "munecas", "visual", "voz", "auditiva", "respiracion", "mental"]


def main() -> None:
    random.seed(7)
    db = SessionLocal()
    try:
        # Rebuild the demo data from scratch (cascades remove their history).
        db.query(User).filter(User.email.like("demo.%@example.com")).delete(synchronize_session=False)
        db.commit()
        today = datetime.utcnow().date()

        for email, name, role, dept in STAFF:
            db.add(User(email=email, password_hash=hash_password(PASSWORD), full_name=name, role=role, department=dept))

        for idx, (email, name, role, dept) in enumerate(EMPLOYEES):
            user = User(email=email, password_hash=hash_password(PASSWORD), full_name=name, role=role, department=dept)
            db.add(user)
            db.flush()

            # The last employee never accepted the data policy (shows < 100% consent).
            if idx != 15:
                db.add(Consent(user_id=user.id, policy_version=POLICY_VERSION, granted=True,
                               created_at=datetime.utcnow() - timedelta(days=15)))

            # Weekly shifts: two people exceed 42 h, one works nights, the rest 40 h.
            if idx in (3, 9):
                days = [(d, time(8, 0), time(17, 0)) for d in range(5)]  # 45 h > 42 h
            elif idx == 6:
                days = [(d, time(22, 0), time(6, 0)) for d in range(5)]  # 40 h overnight
            else:
                days = [(d, time(7, 0), time(15, 0)) for d in range(5)]  # 40 h
            for weekday, start, end in days:
                db.add(Shift(user_id=user.id, weekday=weekday, start_time=start, end_time=end))

            if idx == 15:
                continue  # no consent -> no health data

            base = {k: random.uniform(2.0, 3.8) for k in ("s", "f", "e", "w")}
            # idx 0 (Laura) keeps today free so the questionnaire can be tried live.
            first_day = 1 if idx == 0 else 0
            for days_ago in range(first_day, 15):
                day = today - timedelta(days=days_ago)

                def pick(b):
                    return max(1, min(5, round(b + random.gauss(0, 0.6))))

                data = QuestionnaireIn(
                    stress_level=pick(base["s"]),
                    fatigue_level=pick(base["f"]),
                    emotional_state=pick(base["e"]),
                    workload_level=pick(base["w"]),
                )
                if days_ago == 0 and idx == 2:  # one high-risk answer today for the demo
                    data = QuestionnaireIn(stress_level=5, fatigue_level=4, emotional_state=2, workload_level=5)
                score, category = compute_risk(data)
                db.add(
                    DailyQuestionnaire(
                        user_id=user.id, **data.model_dump(), risk_score=score, risk_category=category,
                        completed_at=datetime.combine(day, time(9, 0)),
                    )
                )
                if days_ago == 0 and idx == 2:
                    db.add(Alert(user_id=user.id, alert_type="riesgo_alto", severity="alta",
                                 message="Cuestionario diario con riesgo alto."))
                if days_ago == 5 and idx == 7:
                    db.add(Alert(user_id=user.id, alert_type="tendencia_riesgo", severity="media",
                                 message="Tres días seguidos con riesgo medio o alto.",
                                 status="seguimiento", note="Se conversó con la persona; se ajustó la carga de la semana.",
                                 created_at=datetime.combine(day, time(9, 5))))
                for _ in range(random.choice([1, 2, 2])):  # 1-2 breaks per day, mostly completed
                    when = datetime.combine(day, time(random.choice([10, 11, 15]), 0))
                    done = random.random() < 0.85
                    minutes = random.choice([5, 10])
                    db.add(
                        ActiveBreak(
                            user_id=user.id, break_type=random.choice(BREAK_TYPES), duration_minutes=minutes,
                            completed=done, scheduled_at=when,
                            completed_at=when + timedelta(minutes=minutes) if done else None,
                        )
                    )

            # Weekly WHO-5 pulse for about 70% of people, this week.
            if idx % 10 < 7:
                q = [max(0, min(5, round(random.gauss(3.2, 1.0)))) for _ in range(5)]
                db.add(PulseSurvey(user_id=user.id, week=_iso_week(today), q1=q[0], q2=q[1], q3=q[2],
                                   q4=q[3], q5=q[4], score_pct=sum(q) * 4))
        db.add(AuditLog(action="seed.demo", detail="synthetic demo data created"))
        db.commit()
        print("Demo data ready (16 employees, coordinator, SST professional, admin).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
