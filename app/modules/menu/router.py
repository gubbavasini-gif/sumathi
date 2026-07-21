import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.core.db import get_db
from app.core.deps import get_current_user, require_role, get_current_tenant
from app.modules.menu.schemas import (
    MenuCategoryCreate, MenuCategoryUpdate, MenuCategoryResponse,
    MenuItemCreate, MenuItemUpdate, MenuItemResponse,
    ItemVariantCreate, ItemAddonCreate, AvailabilityToggle,
    MenuItemBranchPriceCreate, MenuItemBranchPriceResponse,
)
from app.modules.menu.service import MenuService

router = APIRouter(prefix="/menu", tags=["Menu"])


@router.post("/categories", response_model=MenuCategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    schema: MenuCategoryCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.create_category(db, current_tenant.id, schema)


@router.get("/categories", response_model=List[MenuCategoryResponse])
async def list_categories(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.list_categories(db, current_tenant.id)


@router.patch("/categories/{category_id}", response_model=MenuCategoryResponse)
async def update_category(
    category_id: uuid.UUID,
    schema: MenuCategoryUpdate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.update_category(db, category_id, current_tenant.id, schema)


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: uuid.UUID,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    await MenuService.delete_category(db, category_id, current_tenant.id)


@router.post("/items", response_model=MenuItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    schema: MenuItemCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.create_item(db, current_tenant.id, schema)


@router.get("/items", response_model=List[MenuItemResponse])
async def list_items(
    category_id: Optional[uuid.UUID] = None,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.list_items(db, current_tenant.id, category_id)


@router.patch("/items/{item_id}", response_model=MenuItemResponse)
async def update_item(
    item_id: uuid.UUID,
    schema: MenuItemUpdate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.update_item(db, item_id, current_tenant.id, schema)


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: uuid.UUID,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    await MenuService.delete_item(db, item_id, current_tenant.id)


@router.patch("/items/{item_id}/availability", response_model=MenuItemResponse)
async def toggle_availability(
    item_id: uuid.UUID,
    toggle: AvailabilityToggle,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "cashier", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.toggle_availability(db, item_id, current_tenant.id, toggle)


@router.post("/items/{item_id}/variants", response_model=MenuItemResponse, status_code=status.HTTP_201_CREATED)
async def add_variant(
    item_id: uuid.UUID,
    schema: ItemVariantCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.add_variant(db, item_id, current_tenant.id, schema)


@router.post("/items/{item_id}/addons", response_model=MenuItemResponse, status_code=status.HTTP_201_CREATED)
async def add_addon(
    item_id: uuid.UUID,
    schema: ItemAddonCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await MenuService.add_addon(db, item_id, current_tenant.id, schema)


@router.post("/branch-prices", response_model=MenuItemBranchPriceResponse, status_code=status.HTTP_201_CREATED)
async def set_branch_price(
    schema: MenuItemBranchPriceCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Set or update menu item price for a specific branch."""
    return await MenuService.set_branch_price(db, current_tenant.id, schema)


@router.get("/branch-prices/{branch_id}", response_model=List[MenuItemBranchPriceResponse])
async def get_branch_prices(
    branch_id: uuid.UUID,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all custom branch pricing overrides for a given branch."""
    return await MenuService.get_branch_prices(db, branch_id, current_tenant.id)
