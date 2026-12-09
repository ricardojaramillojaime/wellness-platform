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
from app.models import DailyQuestionnaire, User  # noqa: E402
from app.schemas import QuestionnaireIn  # noqa: E402
from app.services.security import hash_password  # noqa: E402

PASSWORD = os.getenv("DEMO_PASSWORD", "Demo-2026-wellness")
USERS = [
    ("demo.colaborador@example.com", "Laura Gómez", "colaborador", "Ventas"),
    ("demo.agente2@example.com", "Carlos Pérez", "colaborador", "Soporte"),
    ("demo.agente3@example.com", "Marta Ruiz", "colaborador", "Soporte"),
    ("demo.coordinador@example.com", "Andrés Torres", "coordinador", "Soporte"),
]


def main() -> None:
    random.seed(7)
    db = SessionLocal()
    try:
        for email, name, role, dept in USERS:
            if db.query(User).filter(User.email == email).first():
                continue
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
            for days_ago in range(1, 15):  # history only for past days, today stays free
                day = datetime.utcnow().date() - timedelta(days=days_ago)
                data = QuestionnaireIn(
                    stress_level=random.randint(1, 5),
                    fatigue_level=random.randint(1, 5),
                    emotional_state=random.randint(2, 5),
                    workload_level=random.randint(2, 5),
                )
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
        db.commit()
        print("Demo users ready.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
