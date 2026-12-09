"""Database models."""

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    Time,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, index=True)
    department = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    questionnaires = relationship("DailyQuestionnaire", back_populates="user")
    breaks = relationship("ActiveBreak", back_populates="user")
    alerts = relationship("Alert", back_populates="user")
    gamification = relationship("Gamification", back_populates="user", uselist=False)


class DailyQuestionnaire(Base):
    __tablename__ = "daily_questionnaires"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    stress_level = Column(Integer, nullable=False)
    fatigue_level = Column(Integer, nullable=False)
    emotional_state = Column(Integer, nullable=False)
    workload_level = Column(Integer, nullable=False)
    risk_score = Column(Float)
    risk_category = Column(String(20))
    completed_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="questionnaires")


class ActiveBreak(Base):
    __tablename__ = "active_breaks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    break_type = Column(String(50), nullable=False)
    duration_minutes = Column(Integer, default=5)
    completed = Column(Boolean, default=False)
    points_earned = Column(Integer, default=10)
    scheduled_at = Column(DateTime)
    completed_at = Column(DateTime)

    user = relationship("User", back_populates="breaks")


class Alert(Base):
    """Risk alert for the occupational-health professional (SST). One case per alert."""

    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    alert_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    status = Column(String(20), nullable=False, default="abierta")
    note = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="alerts")


class Gamification(Base):
    __tablename__ = "gamification"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    total_points = Column(Integer, default=0)
    weekly_points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    badges = Column(JSONB, default=list)
    last_reset = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="gamification")


class Consent(Base):
    """Append-only log of data-processing consents (Ley 1581 de 2012). Latest row wins."""

    __tablename__ = "consents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    policy_version = Column(String(20), nullable=False)
    granted = Column(Boolean, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    """Who accessed or changed what. Never stores health values."""

    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action = Column(String(60), nullable=False)
    target_user_id = Column(UUID(as_uuid=True))
    detail = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class Shift(Base):
    """One work shift per user per weekday (0 = Monday)."""

    __tablename__ = "shifts"
    __table_args__ = (UniqueConstraint("user_id", "weekday", name="uq_shift_user_weekday"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    weekday = Column(Integer, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)


class PulseSurvey(Base):
    """Weekly WHO-5 well-being index. One per user per ISO week."""

    __tablename__ = "pulse_surveys"
    __table_args__ = (UniqueConstraint("user_id", "week", name="uq_pulse_user_week"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    week = Column(String(10), nullable=False)
    q1 = Column(Integer, nullable=False)
    q2 = Column(Integer, nullable=False)
    q3 = Column(Integer, nullable=False)
    q4 = Column(Integer, nullable=False)
    q5 = Column(Integer, nullable=False)
    score_pct = Column(Integer, nullable=False)  # raw 0-25 multiplied by 4
    created_at = Column(DateTime, default=datetime.utcnow)
