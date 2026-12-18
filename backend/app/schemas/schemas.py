from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator

class ValidatedModel(BaseModel):
    model_config = ConfigDict()

    @field_validator("full_name", "name", "venue", "city", check_fields=False)
    @classmethod
    def meaningful_text(cls, value):
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Enter at least two non-whitespace characters")
        return value



class RegisterIn(ValidatedModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=72)

    @field_validator("password")
    @classmethod
    def password_bytes(cls, value):
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 UTF-8 bytes")
        return value
    full_name: str = Field(min_length=2, max_length=255)
    role: str = Field(default="volunteer", pattern="^(organiser|volunteer)$")
    organisation: Optional[str] = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class DriveCreate(ValidatedModel):
    name: str = Field(min_length=2, max_length=255)
    date: datetime
    venue: str = Field(min_length=2, max_length=255)
    city: str = Field(min_length=2, max_length=100)
    target_count: int = Field(default=100, ge=1, le=100000)
    screening_info_link: Optional[str] = None


class DriveOut(BaseModel):
    id: int
    name: str
    date: datetime
    venue: str
    city: str
    target_count: int
    screening_info_link: Optional[str]
    share_token: str
    status: str
    registration_count: int = 0

    class Config:
        from_attributes = True


class DonorRegisterIn(ValidatedModel):
    full_name: str = Field(min_length=2, max_length=255)
    phone: str = Field(pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    preferred_language: str = "en"
    consent_current_drive: bool = True
    consent_future_drives: bool = False


class ConsentPatch(BaseModel):
    consent_current_drive: Optional[bool] = None
    consent_future_drives: Optional[bool] = None


class SignalIn(BaseModel):
    drive_id: Optional[int] = Field(default=None, gt=0)
    signal_type: str = Field(pattern="^(confirm|open|reply|ignore|remind)$")
    channel: str = Field(default="sms", pattern="^(sms|whatsapp|email|call)$")
    payload: Optional[str] = None


class CheckInIn(BaseModel):
    drive_id: int


class DashboardStats(BaseModel):
    total_registrations: int
    confirmed_participants: int
    pending_confirmations: int
    predicted_attendance: Optional[float]
    actual_attendance: int
    target_count: int


class AuditOut(BaseModel):
    id: int
    action: str
    entity_type: str
    entity_id: Optional[int]
    actor_role: Optional[str]
    detail: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
