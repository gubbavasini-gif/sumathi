from pydantic import BaseModel, ConfigDict
from typing import Optional, List
import uuid
from datetime import datetime


class CustomerCreate(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    restaurant_id: uuid.UUID
    name: str
    phone: str
    email: Optional[str]
    loyalty_points: int
    visits_count: int
    created_at: datetime


class LoyaltyTransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    points_change: int
    transaction_type: str
    description: Optional[str]
    created_at: datetime


class RedeemPointsRequest(BaseModel):
    customer_id: uuid.UUID
    points_to_redeem: int
    order_id: Optional[uuid.UUID] = None


class FeedbackCreate(BaseModel):
    order_id: uuid.UUID
    rating: int  # 1-5
    comments: Optional[str] = None
    customer_id: Optional[uuid.UUID] = None


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    order_id: uuid.UUID
    rating: int
    comments: Optional[str]
    created_at: datetime
