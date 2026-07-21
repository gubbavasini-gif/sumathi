import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel


class UnitBase(BaseModel):
    name: str
    abbreviation: str

class UnitCreate(UnitBase):
    pass

class UnitResponse(UnitBase):
    id: uuid.UUID
    model_config = {'from_attributes': True}


class IngredientBase(BaseModel):
    name: str
    unit_id: uuid.UUID
    current_stock: Decimal = Decimal('0')
    low_stock_threshold: Decimal = Decimal('0')
    cost_per_unit: Decimal = Decimal('0')

class IngredientCreate(IngredientBase):
    pass

class IngredientUpdate(BaseModel):
    name: Optional[str] = None
    current_stock: Optional[Decimal] = None
    low_stock_threshold: Optional[Decimal] = None
    cost_per_unit: Optional[Decimal] = None

class IngredientResponse(IngredientBase):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    is_active: bool
    created_at: datetime
    model_config = {'from_attributes': True}


class StockAdjustment(BaseModel):
    ingredient_id: uuid.UUID
    quantity_change: Decimal
    reason: str
    reference_type: Optional[str] = None
    reference_id: Optional[uuid.UUID] = None

class StockLedgerResponse(BaseModel):
    id: uuid.UUID
    ingredient_id: uuid.UUID
    quantity_change: Decimal
    quantity_before: Decimal
    quantity_after: Decimal
    reason: str
    reference_type: Optional[str] = None
    reference_id: Optional[uuid.UUID] = None
    created_at: datetime
    model_config = {'from_attributes': True}


class RecipeIngredientCreate(BaseModel):
    ingredient_id: uuid.UUID
    quantity: Decimal
    unit_id: uuid.UUID

class RecipeIngredientResponse(RecipeIngredientCreate):
    id: uuid.UUID
    recipe_id: uuid.UUID
    model_config = {'from_attributes': True}

class RecipeCreate(BaseModel):
    menu_item_id: uuid.UUID
    name: str
    yield_quantity: Decimal = Decimal('1.0')
    ingredients: List[RecipeIngredientCreate] = []

class RecipeResponse(BaseModel):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    menu_item_id: uuid.UUID
    name: str
    yield_quantity: Decimal
    ingredients: List[RecipeIngredientResponse] = []
    model_config = {'from_attributes': True}
