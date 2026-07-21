import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.db import get_db
from app.core.deps import get_current_user, require_role, get_current_tenant
from app.modules.tenancy.schemas import (
    RestaurantCreate, RestaurantUpdate, RestaurantResponse,
    BranchCreate, BranchUpdate, BranchResponse,
    RestaurantSettingsUpdate, RestaurantSettingsResponse,
)
from app.modules.tenancy.service import TenancyService

router = APIRouter(prefix="/restaurants", tags=["Tenancy"])


@router.post("", response_model=RestaurantResponse, status_code=status.HTTP_201_CREATED)
async def create_restaurant(
    schema: RestaurantCreate,
    current_user=Depends(require_role("owner", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new restaurant tenant. Also creates a default branch and settings."""
    return await TenancyService.create_restaurant(db, schema, current_user.id)


@router.get("", response_model=List[RestaurantResponse])
async def list_restaurants(
    current_user=Depends(require_role("owner", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    """List all restaurants (super_admin sees all; owner sees theirs)."""
    return await TenancyService.list_restaurants(db)


@router.get("/me", response_model=RestaurantResponse)
async def get_restaurant(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await TenancyService.get_restaurant(db, current_tenant.id)


@router.patch("/me", response_model=RestaurantResponse)
async def update_restaurant(
    schema: RestaurantUpdate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await TenancyService.update_restaurant(db, current_tenant.id, schema)


@router.get("/settings", response_model=RestaurantSettingsResponse)
async def get_settings(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await TenancyService.get_or_create_settings(db, current_tenant.id)


@router.patch("/settings", response_model=RestaurantSettingsResponse)
async def update_settings(
    schema: RestaurantSettingsUpdate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await TenancyService.update_settings(db, current_tenant.id, schema)


@router.post("/branches", response_model=BranchResponse, status_code=status.HTTP_201_CREATED)
async def create_branch(
    schema: BranchCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await TenancyService.create_branch(db, current_tenant.id, schema)


@router.get("/branches", response_model=List[BranchResponse])
async def list_branches(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await TenancyService.list_branches(db, current_tenant.id)


@router.patch("/branches/{branch_id}", response_model=BranchResponse)
async def update_branch(
    branch_id: uuid.UUID,
    schema: BranchUpdate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role("owner", "manager", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    return await TenancyService.update_branch(db, branch_id, schema)
