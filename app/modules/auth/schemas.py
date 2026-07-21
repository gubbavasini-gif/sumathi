import uuid
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import List, Optional
from datetime import datetime


# ── Role and Permission schemas ──────────────────────────────────────────────

class PermissionBase(BaseModel):
    name: str
    description: Optional[str] = None


class PermissionResponse(PermissionBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: datetime


class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None


class RoleResponse(RoleBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: datetime
    permissions: List[PermissionResponse] = []


# ── User schemas ─────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=2)
    phone: Optional[str] = None


class StaffRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=2)
    phone: Optional[str] = None
    role: str = Field(..., pattern="^(manager|cashier|waiter|kitchen)$")
    restaurant_id: Optional[uuid.UUID] = None
    branch_id: Optional[uuid.UUID] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str
    totp_code: Optional[str] = None  # for MFA


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    phone_verified: bool = False
    mfa_enabled: bool = False
    is_active: bool
    is_verified: bool
    restaurant_id: Optional[uuid.UUID] = None
    branch_id: Optional[uuid.UUID] = None
    created_at: datetime
    roles: List[RoleResponse] = []


# ── Token schemas ─────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenRefreshRequest(BaseModel):
    refresh_token: str


# ── OTP & Password Reset & MFA & Session schemas ────────────────────────────────

class PhoneOTPRequest(BaseModel):
    phone: str


class PhoneOTPVerify(BaseModel):
    phone: str
    otp: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordReset(BaseModel):
    email: EmailStr
    otp: str
    new_password: str = Field(..., min_length=6)


class EmailVerifyRequest(BaseModel):
    email: EmailStr


class EmailVerifyVerify(BaseModel):
    email: EmailStr
    otp: str



class MFASetupResponse(BaseModel):
    secret: str
    qr_uri: str


class MFAVerify(BaseModel):
    totp_code: str


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    is_active: bool
    created_at: datetime
    last_active: datetime