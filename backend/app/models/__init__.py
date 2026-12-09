"""
Modelos de Base de Datos
"""

from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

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
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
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
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    break_type = Column(String(50), nullable=False)
    duration_minutes = Column(Integer, default=5)
    completed = Column(Boolean, default=False)
    points_earned = Column(Integer, default=10)
    scheduled_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    user = relationship("User", back_populates="breaks")

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    alert_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="alerts")

class Gamification(Base):
    __tablename__ = "gamification"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True)
    total_points = Column(Integer, default=0)
    weekly_points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    badges = Column(JSONB, default=list)
    last_reset = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="gamification")