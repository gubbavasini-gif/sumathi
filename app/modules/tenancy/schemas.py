import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_validator


class BranchBase(BaseModel):
    name: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str = 'India'
    pincode: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool = True


class BranchCreate(BranchBase):
    pass


class BranchUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None


class BranchResponse(BranchBase):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    created_at: datetime

    model_config = {'from_attributes': True}


class RestaurantSettingsBase(BaseModel):
    currency: str = 'INR'
    timezone: str = 'Asia/Kolkata'
    tax_enabled: bool = True
    service_charge_pct: float = 0.0
    gst_number: Optional[str] = None
    fssai_number: Optional[str] = None
    logo_url: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class RestaurantSettingsUpdate(BaseModel):
    currency: Optional[str] = None
    timezone: Optional[str] = None
    tax_enabled: Optional[bool] = None
    service_charge_pct: Optional[float] = None
    gst_number: Optional[str] = None
    fssai_number: Optional[str] = None
    logo_url: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class RestaurantSettingsResponse(RestaurantSettingsBase):
    id: uuid.UUID
    restaurant_id: uuid.UUID

    model_config = {'from_attributes': True}


class RestaurantBase(BaseModel):
    name: str
    slug: str
    plan: str = 'trial'


class RestaurantCreate(RestaurantBase):
    pass


class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None


class RestaurantResponse(RestaurantBase):
    id: uuid.UUID
    is_active: bool
    created_at: datetime
    settings: Optional[RestaurantSettingsResponse] = None
    branches: List[BranchResponse] = []

    model_config = {'from_attributes': True}
