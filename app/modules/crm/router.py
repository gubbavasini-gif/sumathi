import uuid
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.db import get_db
from app.core.deps import require_role, get_current_tenant, get_tenant_public
from app.core.limiter import limiter
from app.modules.crm.schemas import (
    CustomerCreate, CustomerResponse, FeedbackCreate, FeedbackResponse,
    RedeemPointsRequest, LoyaltyTransactionResponse,
)
from app.modules.crm.service import CRMService

router = APIRouter(prefix='/crm', tags=['CRM & Loyalty'])



@router.get('/customers', response_model=List[CustomerResponse])
async def list_customers(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role('owner', 'manager', 'super_admin')),
    db: AsyncSession = Depends(get_db),
):
    return await CRMService.list_customers(db, current_tenant.id)


@router.get('/customers/{customer_id}', response_model=CustomerResponse)
async def get_customer(
    customer_id: uuid.UUID,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role('owner', 'manager', 'cashier', 'super_admin')),
    db: AsyncSession = Depends(get_db),
):
    return await CRMService.get_customer(db, customer_id, current_tenant.id)


@router.post('/customers/lookup', response_model=CustomerResponse)
async def lookup_or_create_customer(
    schema: CustomerCreate,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role('cashier', 'manager', 'owner', 'super_admin')),
    db: AsyncSession = Depends(get_db),
):
    """Look up customer by phone or auto-create."""
    return await CRMService.get_or_create_customer(
        db, current_tenant.id, schema.phone, schema.name, schema.email
    )


@router.post('/loyalty/redeem')
async def redeem_points(
    schema: RedeemPointsRequest,
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role('cashier', 'manager', 'owner', 'super_admin')),
    db: AsyncSession = Depends(get_db),
):
    discount = await CRMService.redeem_points(
        db, schema.customer_id, current_tenant.id, schema.points_to_redeem, schema.order_id
    )
    return {'discount_amount': float(discount), 'message': f'Rs.{discount} discount applied'}


@router.post('/feedback', response_model=FeedbackResponse, status_code=201)
@limiter.limit("5/minute")
async def submit_feedback(
    request: Request,
    schema: FeedbackCreate,
    current_tenant=Depends(get_tenant_public),
    db: AsyncSession = Depends(get_db),
):
    """
    Anyone can submit feedback (no auth required for QR-based flows).
    Rate-limited to 5 requests per minute per IP to prevent spam.
    Validates that the order_id belongs to this restaurant before saving.
    """
    return await CRMService.add_feedback(db, current_tenant.id, schema)



@router.get('/feedback', response_model=List[FeedbackResponse])
async def list_feedbacks(
    current_tenant=Depends(get_current_tenant),
    current_user=Depends(require_role('owner', 'manager', 'super_admin')),
    db: AsyncSession = Depends(get_db),
):
    return await CRMService.list_feedbacks(db, current_tenant.id)
