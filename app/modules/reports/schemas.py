import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel


class DateRangeParams(BaseModel):
    start_date: date
    end_date: date
    restaurant_id: uuid.UUID
    branch_id: Optional[uuid.UUID] = None


class SalesReportRow(BaseModel):
    date: date
    order_count: int
    total_revenue: Decimal
    total_tax: Decimal
    average_order_value: Decimal


class SalesReport(BaseModel):
    restaurant_id: uuid.UUID
    start_date: date
    end_date: date
    total_orders: int
    total_revenue: Decimal
    total_tax: Decimal
    rows: List[SalesReportRow]


class GSTReportRow(BaseModel):
    invoice_number: str
    date: datetime
    customer_name: Optional[str]
    customer_gstin: Optional[str]
    subtotal: Decimal
    cgst: Decimal
    sgst: Decimal
    igst: Decimal
    total_tax: Decimal
    total_amount: Decimal


class GSTReport(BaseModel):
    restaurant_id: uuid.UUID
    start_date: date
    end_date: date
    rows: List[GSTReportRow]


class InventoryReportRow(BaseModel):
    ingredient_name: str
    unit: str
    current_stock: Decimal
    low_stock_threshold: Decimal
    is_low_stock: bool


class InventoryReport(BaseModel):
    restaurant_id: uuid.UUID
    rows: List[InventoryReportRow]
