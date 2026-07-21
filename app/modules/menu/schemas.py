import uuid
from datetime import datetime, time
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel


class ItemVariantBase(BaseModel):
    name: str
    price: Decimal
    is_available: bool = True


class ItemVariantCreate(ItemVariantBase):
    pass


class ItemVariantResponse(ItemVariantBase):
    id: uuid.UUID
    item_id: uuid.UUID
    model_config = {'from_attributes': True}


class ItemAddonBase(BaseModel):
    name: str
    price: Decimal
    is_available: bool = True


class ItemAddonCreate(ItemAddonBase):
    pass


class ItemAddonResponse(ItemAddonBase):
    id: uuid.UUID
    item_id: uuid.UUID
    model_config = {'from_attributes': True}


class MenuItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    base_price: Decimal
    image_url: Optional[str] = None
    is_veg: bool = True
    is_vegan: bool = False
    is_available: bool = True
    hsn_code: Optional[str] = None
    gst_rate: Optional[Decimal] = None
    sort_order: int = 0
    category_id: uuid.UUID


class MenuItemCreate(MenuItemBase):
    variants: List[ItemVariantCreate] = []
    addons: List[ItemAddonCreate] = []


class MenuItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    base_price: Optional[Decimal] = None
    image_url: Optional[str] = None
    is_veg: Optional[bool] = None
    is_vegan: Optional[bool] = None
    is_available: Optional[bool] = None
    hsn_code: Optional[str] = None
    gst_rate: Optional[Decimal] = None
    sort_order: Optional[int] = None
    category_id: Optional[uuid.UUID] = None


class MenuItemResponse(MenuItemBase):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    created_at: datetime
    variants: List[ItemVariantResponse] = []
    addons: List[ItemAddonResponse] = []
    model_config = {'from_attributes': True}


class MenuCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: int = 0
    is_active: bool = True


class MenuCategoryCreate(MenuCategoryBase):
    pass


class MenuCategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class MenuCategoryResponse(MenuCategoryBase):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    created_at: datetime
    items: List[MenuItemResponse] = []
    model_config = {'from_attributes': True}


class AvailabilityToggle(BaseModel):
    is_available: bool


class MenuItemBranchPriceCreate(BaseModel):
    menu_item_id: uuid.UUID
    branch_id: uuid.UUID
    price: Decimal


class MenuItemBranchPriceResponse(BaseModel):
    id: uuid.UUID
    menu_item_id: uuid.UUID
    branch_id: uuid.UUID
    price: Decimal
    created_at: datetime
    model_config = {'from_attributes': True}

