import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel
from app.modules.orders.models import OrderType, OrderStatus


class OrderAddonCreate(BaseModel):
    addon_id: uuid.UUID
    addon_name: str
    price: Decimal


class OrderAddonResponse(BaseModel):
    id: uuid.UUID
    addon_id: uuid.UUID
    addon_name: str
    price: Decimal
    model_config = {'from_attributes': True}


class OrderItemCreate(BaseModel):
    menu_item_id: uuid.UUID
    variant_id: Optional[uuid.UUID] = None
    item_name: str
    quantity: int
    unit_price: Decimal
    notes: Optional[str] = None
    addons: List[OrderAddonCreate] = []


class OrderItemResponse(BaseModel):
    id: uuid.UUID
    menu_item_id: uuid.UUID
    variant_id: Optional[uuid.UUID] = None
    item_name: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    notes: Optional[str] = None
    addons: List[OrderAddonResponse] = []
    model_config = {'from_attributes': True}


class OrderCreate(BaseModel):
    order_type: OrderType
    branch_id: Optional[uuid.UUID] = None
    table_id: Optional[uuid.UUID] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    notes: Optional[str] = None
    idempotency_key: Optional[str] = None
    items: List[OrderItemCreate]


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    notes: Optional[str] = None


class StatusHistoryResponse(BaseModel):
    id: uuid.UUID
    old_status: Optional[str] = None
    new_status: str
    notes: Optional[str] = None
    created_at: datetime
    model_config = {'from_attributes': True}


class KotTicketResponse(BaseModel):
    id: uuid.UUID
    ticket_number: str
    status: str
    items_json: str
    created_at: datetime
    model_config = {'from_attributes': True}


class OrderResponse(BaseModel):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    branch_id: Optional[uuid.UUID] = None
    order_number: str
    order_type: OrderType
    status: OrderStatus
    table_id: Optional[uuid.UUID] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    notes: Optional[str] = None
    subtotal: Decimal
    tax_amount: Decimal
    discount_amount: Decimal
    tip_amount: Decimal
    total_amount: Decimal
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []
    status_history: List[StatusHistoryResponse] = []
    kot_tickets: List[KotTicketResponse] = []
    model_config = {'from_attributes': True}
