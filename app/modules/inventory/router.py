import uuid
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.core.db import get_db
from app.core.deps import get_current_user, require_role, get_current_tenant
from app.modules.inventory.schemas import (
    UnitCreate, UnitResponse,
    IngredientCreate, IngredientUpdate, IngredientResponse,
    StockAdjustment, StockLedgerResponse,
    RecipeCreate, RecipeResponse,
)
from app.modules.inventory.service import InventoryService

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.post("/units", response_model=UnitResponse, status_code=status.HTTP_201_CREATED)
async def create_unit(
    schema: UnitCreate,
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.create_unit(db, schema)


@router.get("/units", response_model=List[UnitResponse])
async def list_units(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.list_units(db)


@router.post("/ingredients", response_model=IngredientResponse, status_code=status.HTTP_201_CREATED)
async def create_ingredient(
    schema: IngredientCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.create_ingredient(db, current_tenant.id, schema)


@router.get("/ingredients", response_model=List[IngredientResponse])
async def list_ingredients(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.list_ingredients(db, current_tenant.id)


@router.get("/ingredients/{ingredient_id}", response_model=IngredientResponse)
async def get_ingredient(
    ingredient_id: uuid.UUID,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.get_ingredient(db, ingredient_id, current_tenant.id)


@router.patch("/ingredients/{ingredient_id}", response_model=IngredientResponse)
async def update_ingredient(
    ingredient_id: uuid.UUID,
    schema: IngredientUpdate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.update_ingredient(db, ingredient_id, current_tenant.id, schema)


@router.post("/stock/adjust", response_model=StockLedgerResponse, status_code=status.HTTP_201_CREATED)
async def adjust_stock(
    schema: StockAdjustment,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Manual stock adjustment (positive = restock, negative = wastage)."""
    return await InventoryService.adjust_stock(db, current_tenant.id, schema, current_user.id)


@router.get("/stock/ledger", response_model=List[StockLedgerResponse])
async def list_stock_ledger(
    ingredient_id: Optional[uuid.UUID] = Query(None),
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.list_stock_ledger(db, current_tenant.id, ingredient_id)


@router.post("/recipes", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
async def create_recipe(
    schema: RecipeCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.create_recipe(db, current_tenant.id, schema)


@router.get("/recipes", response_model=List[RecipeResponse])
async def list_recipes(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.list_recipes(db, current_tenant.id)


@router.get("/recipes/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(
    recipe_id: uuid.UUID,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await InventoryService.get_recipe(db, recipe_id, current_tenant.id)
