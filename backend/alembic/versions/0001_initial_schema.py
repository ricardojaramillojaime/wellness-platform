"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-12-09
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("role", sa.String(50), nullable=False),
        sa.Column("department", sa.String(100)),
        sa.Column("is_active", sa.Boolean, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now()),
        sa.CheckConstraint(
            "role IN ('colaborador', 'coordinador', 'gerente', 'admin')",
            name="ck_users_role",
        ),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role", "users", ["role"])

    op.create_table(
        "daily_questionnaires",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("stress_level", sa.Integer, nullable=False),
        sa.Column("fatigue_level", sa.Integer, nullable=False),
        sa.Column("emotional_state", sa.Integer, nullable=False),
        sa.Column("workload_level", sa.Integer, nullable=False),
        sa.Column("risk_score", sa.Float),
        sa.Column("risk_category", sa.String(20)),
        sa.Column("completed_at", sa.DateTime, server_default=sa.func.now()),
        sa.CheckConstraint("stress_level BETWEEN 1 AND 5", name="ck_dq_stress"),
        sa.CheckConstraint("fatigue_level BETWEEN 1 AND 5", name="ck_dq_fatigue"),
        sa.CheckConstraint("emotional_state BETWEEN 1 AND 5", name="ck_dq_emotional"),
        sa.CheckConstraint("workload_level BETWEEN 1 AND 5", name="ck_dq_workload"),
        sa.CheckConstraint(
            "risk_category IN ('bajo', 'medio', 'alto')", name="ck_dq_risk_category"
        ),
    )
    op.create_index(
        "ix_questionnaires_user_date", "daily_questionnaires", ["user_id", "completed_at"]
    )
    # One questionnaire per user per day (the old inline UNIQUE with DATE() was invalid SQL).
    op.execute(
        "CREATE UNIQUE INDEX uq_questionnaire_user_day "
        "ON daily_questionnaires (user_id, (CAST(completed_at AS date)))"
    )

    op.create_table(
        "active_breaks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("break_type", sa.String(50), nullable=False),
        sa.Column("duration_minutes", sa.Integer, server_default="5"),
        sa.Column("completed", sa.Boolean, server_default=sa.false()),
        sa.Column("points_earned", sa.Integer, server_default="10"),
        sa.Column("scheduled_at", sa.DateTime),
        sa.Column("completed_at", sa.DateTime),
    )
    op.create_index("ix_breaks_user", "active_breaks", ["user_id"])

    op.create_table(
        "alerts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("alert_type", sa.String(50), nullable=False),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column("message", sa.String, nullable=False),
        sa.Column("is_read", sa.Boolean, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.CheckConstraint("severity IN ('baja', 'media', 'alta')", name="ck_alerts_severity"),
    )
    op.create_index("ix_alerts_user_read", "alerts", ["user_id", "is_read"])

    op.create_table(
        "gamification",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            unique=True,
        ),
        sa.Column("total_points", sa.Integer, server_default="0"),
        sa.Column("weekly_points", sa.Integer, server_default="0"),
        sa.Column("level", sa.Integer, server_default="1"),
        sa.Column("badges", postgresql.JSONB, server_default=sa.text("'[]'::jsonb")),
        sa.Column("last_reset", sa.DateTime, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("gamification")
    op.drop_table("alerts")
    op.drop_table("active_breaks")
    op.execute("DROP INDEX IF EXISTS uq_questionnaire_user_day")
    op.drop_table("daily_questionnaires")
    op.drop_table("users")
