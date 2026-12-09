"""Create demo users with 14 days of synthetic questionnaire history.

    cd backend
    python ../scripts/seed_demo.py

Demo password: DEMO_PASSWORD env var, or "Demo-2026-wellness" by default.
Only for local demos with synthetic data; never run it against real data.
"""
import os
import random
import sys
from datetime import datetime, time, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
sys.path.insert(0, os.getcwd())

from app.api.wellness import compute_risk  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import ActiveBreak, DailyQuestionnaire, User  # noqa: E402
from app.schemas import QuestionnaireIn  # noqa: E402
from app.services.security import hash_password  # noqa: E402

PASSWORD = os.getenv("DEMO_PASSWORD", "Demo-2026-wellness")
USERS = [
    ("demo.colaborador@example.com", "Laura Gómez", "colaborador", "Ventas"),
    ("demo.agente2@example.com", "Carlos Pérez", "colaborador", "Soporte"),
    ("demo.agente3@example.com", "Marta Ruiz", "colaborador", "Soporte"),
    ("demo.agente4@example.com", "Sofía Ramírez", "colaborador", "Cobranzas"),
    ("demo.agente5@example.com", "Diego Castro", "colaborador", "Ventas"),
    ("demo.agente6@example.com", "Paula Mejía", "colaborador", "Cobranzas"),
    ("demo.coordinador@example.com", "Andrés Torres", "coordinador", "Soporte"),
    ("demo.admin@example.com", "Admin Demo", "admin", "TI"),
]


def main() -> None:
    random.seed(7)
    db = SessionLocal()
    try:
        # Rebuild the demo data from scratch (cascades remove their history).
        db.query(User).filter(User.email.like("demo.%@example.com")).delete(synchronize_session=False)
        db.commit()
        for idx, (email, name, role, dept) in enumerate(USERS):
            user = User(
                email=email,
                password_hash=hash_password(PASSWORD),
                full_name=name,
                role=role,
                department=dept,
            )
            db.add(user)
            db.flush()
            if role != "colaborador":
                continue
            base = {k: random.uniform(2.0, 3.8) for k in ("s", "f", "e", "w")}
            # idx 0 (Laura) keeps today free so the questionnaire can be tried live
            first_day = 0 if idx in (1, 2, 3, 4) else 1
            for days_ago in range(first_day, 15):
                day = datetime.utcnow().date() - timedelta(days=days_ago)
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
                        user_id=user.id,
                        **data.model_dump(),
                        risk_score=score,
                        risk_category=category,
                        completed_at=datetime.combine(day, time(9, 0)),
                    )
                )
                if random.random() < 0.7:  # most days they also did an active break
                    when = datetime.combine(day, time(11, 0))
                    db.add(
                        ActiveBreak(
                            user_id=user.id,
                            break_type=random.choice(["estiramiento", "visual", "respiracion", "mental"]),
                            duration_minutes=10,
                            completed=True,
                            scheduled_at=when,
                            completed_at=when + timedelta(minutes=10),
                        )
                    )
        db.commit()
        print("Demo users ready.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
