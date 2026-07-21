import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock

from app.modules.orders.service import OrderService
from app.modules.menu.service import MenuService
from app.modules.crm.service import CRMService
from app.modules.billing.service import BillingService
from app.modules.inventory.service import InventoryService
from app.modules.operations.service import OperationsService
from app.common.exceptions import NotFoundError

@pytest.fixture
def mock_db():
    db = AsyncMock()
    mock_result = MagicMock()
    # Simulate DB finding nothing (which is what happens when restaurant_id doesn't match)
    mock_result.scalar_one_or_none.return_value = None
    db.execute.return_value = mock_result
    return db

@pytest.mark.asyncio
async def test_order_cross_tenant_returns_404(mock_db):
    with pytest.raises(NotFoundError):
        await OrderService.get_order(mock_db, order_id=uuid.uuid4(), restaurant_id=uuid.uuid4())

@pytest.mark.asyncio
async def test_menu_cross_tenant_returns_404(mock_db):
    with pytest.raises(NotFoundError):
        await MenuService.delete_item(mock_db, item_id=uuid.uuid4(), restaurant_id=uuid.uuid4())

@pytest.mark.asyncio
async def test_crm_cross_tenant_returns_404(mock_db):
    with pytest.raises(NotFoundError):
        await CRMService.get_customer(mock_db, customer_id=uuid.uuid4(), restaurant_id=uuid.uuid4())

@pytest.mark.asyncio
async def test_billing_cross_tenant_returns_404(mock_db):
    with pytest.raises(NotFoundError):
        await BillingService.get_invoice(mock_db, invoice_id=uuid.uuid4(), restaurant_id=uuid.uuid4())

@pytest.mark.asyncio
async def test_inventory_cross_tenant_returns_404(mock_db):
    with pytest.raises(NotFoundError):
        await InventoryService.get_ingredient(mock_db, ingredient_id=uuid.uuid4(), restaurant_id=uuid.uuid4())

@pytest.mark.asyncio
async def test_operations_cross_tenant_returns_404(mock_db):
    # For operations, tables check
    from app.modules.operations.schemas import DiningTableUpdate
    with pytest.raises(NotFoundError):
        await OperationsService.update_table(mock_db, table_id=uuid.uuid4(), restaurant_id=uuid.uuid4(), schema=DiningTableUpdate())
