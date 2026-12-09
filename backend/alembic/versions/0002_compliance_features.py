"""consents, audit log, shifts, weekly pulse, alert cases, SST role

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-09
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

UUID = postgresql.UUID(as_uuid=True)


def upgrade() -> None:
    # New role: occupational-health professional.
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('colaborador', 'coordinador', 'gerente', 'profesional_sst', 'admin')",
    )

    # Alerts become cases with a status and a confidential note.
    op.add_column("alerts", sa.Column("status", sa.String(20), nullable=False, server_default="abierta"))
    op.add_column("alerts", sa.Column("note", sa.Text))
    op.add_column("alerts", sa.Column("updated_at", sa.DateTime, server_default=sa.func.now()))
    op.create_check_constraint(
        "ck_alerts_status", "alerts", "status IN ('abierta', 'seguimiento', 'cerrada')"
    )

    op.create_table(
        "consents",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("user_id", UUID, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("policy_version", sa.String(20), nullable=False),
        sa.Column("granted", sa.Boolean, nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("ix_consents_user_id", "consents", ["user_id"])

    op.create_table(
        "audit_logs",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("actor_id", UUID, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("action", sa.String(60), nullable=False),
        sa.Column("target_user_id", UUID),
        sa.Column("detail", sa.String(255)),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("ix_audit_logs_actor_id", "audit_logs", ["actor_id"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])

    op.create_table(
        "shifts",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("user_id", UUID, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("weekday", sa.Integer, nullable=False),
        sa.Column("start_time", sa.Time, nullable=False),
        sa.Column("end_time", sa.Time, nullable=False),
        sa.UniqueConstraint("user_id", "weekday", name="uq_shift_user_weekday"),
        sa.CheckConstraint("weekday BETWEEN 0 AND 6", name="ck_shift_weekday"),
    )
    op.create_index("ix_shifts_user_id", "shifts", ["user_id"])

    op.create_table(
        "pulse_surveys",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("user_id", UUID, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("week", sa.String(10), nullable=False),
        *[sa.Column(f"q{i}", sa.Integer, nullable=False) for i in range(1, 6)],
        sa.Column("score_pct", sa.Integer, nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "week", name="uq_pulse_user_week"),
        *[sa.CheckConstraint(f"q{i} BETWEEN 0 AND 5", name=f"ck_pulse_q{i}") for i in range(1, 6)],
    )
    op.create_index("ix_pulse_surveys_user_id", "pulse_surveys", ["user_id"])


def downgrade() -> None:
    op.drop_table("pulse_surveys")
    op.drop_table("shifts")
    op.drop_table("audit_logs")
    op.drop_table("consents")
    op.drop_constraint("ck_alerts_status", "alerts", type_="check")
    op.drop_column("alerts", "updated_at")
    op.drop_column("alerts", "note")
    op.drop_column("alerts", "status")
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role", "users", "role IN ('colaborador', 'coordinador', 'gerente', 'admin')"
    )
