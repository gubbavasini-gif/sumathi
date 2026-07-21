import asyncio
from app.core.db import AsyncSessionLocal
from app.modules.auth.service import AuthService
from app.modules.auth.schemas import UserRegister
# Import all models to compile relationships
from app.modules.auth.models import User, Role, Permission, UserSession
from app.modules.tenancy.models import Restaurant, Branch, RestaurantSettings
from app.modules.menu.models import MenuCategory, MenuItem, ItemVariant, ItemAddon, MenuAvailability, MenuItemBranchPrice
from app.modules.orders.models import Order, OrderItem, OrderAddon, OrderStatusHistory, KotTicket
from app.modules.billing.models import Invoice, InvoiceItem, Payment, Refund, HsnCode, GSTRate, GSTTransaction
from app.modules.inventory.models import Unit, Ingredient, StockLedger, Recipe, RecipeIngredient
from app.modules.operations.models import Floor, TableSection, DiningTable, Tip, TipAllocation
from app.modules.system.models import AuditLog
from app.modules.crm.models import Customer, LoyaltyTransaction, Feedback


async def main():
    async with AsyncSessionLocal() as session:
        schema = UserRegister(
            email="test-debug-register@demo.com",
            password="DemoPassword123",
            full_name="Debug Tester",
            phone="+919876543210"
        )
        try:
            user = await AuthService.register_user(session, schema)
            print("SUCCESS! Registered user:", user.email)
        except Exception as e:
            print("ERROR:")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
