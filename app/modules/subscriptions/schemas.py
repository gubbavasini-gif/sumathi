import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel


class SubscriptionPlanBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: Decimal
    billing_cycle: str = 'monthly'  # monthly, yearly
    max_branches: int = 1
    max_users: int = 5
    features: Optional[str] = None  # JSON string of feature flags

class SubscriptionPlanCreate(SubscriptionPlanBase): pass
class SubscriptionPlanResponse(SubscriptionPlanBase):
    id: uuid.UUID
    is_active: bool
    razorpay_plan_id: Optional[str] = None
    model_config = {'from_attributes': True}


class SubscriptionCreate(BaseModel):
    plan_id: uuid.UUID
    razorpay_subscription_id: Optional[str] = None

class SubscriptionResponse(BaseModel):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    plan_id: uuid.UUID
    status: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    razorpay_subscription_id: Optional[str] = None
    created_at: datetime
    model_config = {'from_attributes': True}


class RazorpayWebhookPayload(BaseModel):
    event: str
    payload: dict
