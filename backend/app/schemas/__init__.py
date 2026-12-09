"""Pydantic request/response schemas."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Role = Literal["colaborador", "coordinador", "gerente", "profesional_sst", "admin"]
# Pause types tailored to call-center work: voice, headset/hearing, wrists, eyes, back/neck...
BreakType = Literal[
    "estiramiento", "munecas", "visual", "voz", "auditiva", "respiracion", "mental"
]
CaseStatus = Literal["abierta", "seguimiento", "cerrada"]
Score = Field(ge=1, le=5)


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    full_name: str
    role: str
    department: str | None = None


class UserAdminOut(UserOut):
    is_active: bool
    created_at: datetime | None = None


class RoleUpdate(BaseModel):
    role: Role


class StatusUpdate(BaseModel):
    is_active: bool


class QuestionnaireIn(BaseModel):
    stress_level: int = Score
    fatigue_level: int = Score
    emotional_state: int = Score
    workload_level: int = Score


class QuestionnaireOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    stress_level: int
    fatigue_level: int
    emotional_state: int
    workload_level: int
    risk_score: float | None
    risk_category: str | None
    completed_at: datetime


class BreakIn(BaseModel):
    break_type: BreakType
    duration_minutes: int = Field(default=10, ge=1, le=15)


class BreakOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    break_type: str
    duration_minutes: int
    completed: bool
    points_earned: int | None = None
    scheduled_at: datetime | None
    completed_at: datetime | None = None


class ConsentIn(BaseModel):
    granted: bool


class PulseIn(BaseModel):
    q1: int = Field(ge=0, le=5)
    q2: int = Field(ge=0, le=5)
    q3: int = Field(ge=0, le=5)
    q4: int = Field(ge=0, le=5)
    q5: int = Field(ge=0, le=5)


class PulseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    week: str
    score_pct: int
    created_at: datetime


class ShiftDay(BaseModel):
    weekday: int = Field(ge=0, le=6)
    start: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    end: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")


class ShiftsIn(BaseModel):
    days: list[ShiftDay] = Field(max_length=7)


class CaseUpdate(BaseModel):
    status: CaseStatus
    note: str | None = Field(default=None, max_length=2000)
