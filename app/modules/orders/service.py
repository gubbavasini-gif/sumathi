import uuid
import json
from datetime import datetime
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.modules.orders.models import Order, OrderItem, OrderAddon, OrderStatusHistory, KotTicket, OrderStatus
from app.modules.orders.schemas import OrderCreate, OrderStatusUpdate
from app.common.exceptions import NotFoundError, ConflictError
from app.common.pagination import PaginationParams

import logging
logger = logging.getLogger(__name__)

# ── Allowed status transitions ────────────────────────────────────────────────
ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PLACED:     {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED:  {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING:  {OrderStatus.READY, OrderStatus.CANCELLED},
    OrderStatus.READY:      {OrderStatus.SERVED, OrderStatus.CANCELLED},
    OrderStatus.SERVED:     {OrderStatus.BILLED},
    OrderStatus.BILLED:     set(),
    OrderStatus.CANCELLED:  set(),
}


class OrderService:

    @staticmethod
    def _generate_order_number() -> str:
        now = datetime.utcnow()
        return f"ORD-{now.strftime('%Y%m%d')}-{str(uuid.uuid4())[:6].upper()}"

    @staticmethod
    async def _load_order(
        db: AsyncSession,
        order_id: uuid.UUID,
        restaurant_id: Optional[uuid.UUID] = None,
    ) -> Order:
        q = (
            select(Order)
            .options(
                selectinload(Order.items).selectinload(OrderItem.addons),
                selectinload(Order.status_history),
                selectinload(Order.kot_tickets),
            )
            .where(Order.id == order_id)
        )
        # Enforce tenant isolation on every single-resource lookup
        if restaurant_id is not None:
            q = q.where(Order.restaurant_id == restaurant_id)

        result = await db.execute(q)
        order = result.scalar_one_or_none()
        if not order:
            raise NotFoundError("Order not found")
        return order

    @staticmethod
    async def create_order(
        db: AsyncSession,
        restaurant_id: uuid.UUID,
        schema: OrderCreate,
        waiter_id: Optional[uuid.UUID] = None,
    ) -> Order:
        if schema.idempotency_key:
            existing = await db.execute(
                select(Order).where(
                    Order.idempotency_key == schema.idempotency_key,
                    Order.restaurant_id == restaurant_id,
                )
            )
            if existing.scalar_one_or_none():
                raise ConflictError("Duplicate order: idempotency key already used")


        subtotal = Decimal("0")
        tax_amount = Decimal("0")
        for it in schema.items:
            addon_total = sum(a.price for a in it.addons)
            item_subtotal = (it.unit_price + addon_total) * it.quantity
            subtotal += item_subtotal
            # Compute approximate GST for order-level tax tracking.
            # Exact per-invoice GST is recomputed at billing time.
            # We use a default 5% estimate here; BillingService overrides with real rates.
            tax_amount += (item_subtotal * Decimal("5") / 100).quantize(Decimal("0.01"))

        order = Order(
            restaurant_id=restaurant_id,
            branch_id=schema.branch_id,
            order_number=OrderService._generate_order_number(),
            order_type=schema.order_type,
            table_id=schema.table_id,
            waiter_id=waiter_id,
            customer_name=schema.customer_name,
            customer_phone=schema.customer_phone,
            notes=schema.notes,
            idempotency_key=schema.idempotency_key,
            subtotal=subtotal,
            tax_amount=tax_amount,
            total_amount=subtotal + tax_amount,
        )
        db.add(order)
        await db.flush()

        kot_items = []
        for it in schema.items:
            addon_total = sum(a.price for a in it.addons)
            total_price = (it.unit_price + addon_total) * it.quantity
            order_item = OrderItem(
                order_id=order.id,
                menu_item_id=it.menu_item_id,
                variant_id=it.variant_id,
                item_name=it.item_name,
                quantity=it.quantity,
                unit_price=it.unit_price,
                total_price=total_price,
                notes=it.notes,
            )
            db.add(order_item)
            await db.flush()

            for addon in it.addons:
                db.add(OrderAddon(
                    order_item_id=order_item.id,
                    addon_id=addon.addon_id,
                    addon_name=addon.addon_name,
                    price=addon.price,
                ))

            kot_items.append({'name': it.item_name, 'qty': it.quantity, 'notes': it.notes})

        # Create KOT ticket
        kot = KotTicket(
            order_id=order.id,
            restaurant_id=restaurant_id,
            branch_id=schema.branch_id,
            ticket_number=f"KOT-{order.order_number}",
            items_json=json.dumps(kot_items),
        )
        db.add(kot)

        # Status history
        db.add(OrderStatusHistory(
            order_id=order.id,
            new_status=OrderStatus.PLACED.value,
            changed_by=waiter_id,
        ))

        await db.commit()
        return await OrderService._load_order(db, order.id, restaurant_id)

    @staticmethod
    async def list_orders(
        db: AsyncSession,
        restaurant_id: uuid.UUID,
        status_filter: Optional[str] = None,
        pagination: Optional[PaginationParams] = None,
    ) -> List[Order]:
        q = (
            select(Order)
            .options(
                selectinload(Order.items).selectinload(OrderItem.addons),
                selectinload(Order.status_history),
                selectinload(Order.kot_tickets),
            )
            .where(Order.restaurant_id == restaurant_id)
        )
        if status_filter:
            q = q.where(Order.status == status_filter)
        q = q.order_by(Order.created_at.desc())
        if pagination:
            q = q.offset(pagination.offset).limit(pagination.page_size)
        result = await db.execute(q)
        return list(result.scalars().all())

    @staticmethod
    async def get_order(
        db: AsyncSession,
        order_id: uuid.UUID,
        restaurant_id: Optional[uuid.UUID] = None,
    ) -> Order:
        return await OrderService._load_order(db, order_id, restaurant_id)

    @staticmethod
    async def update_status(
        db: AsyncSession,
        order_id: uuid.UUID,
        restaurant_id: uuid.UUID,
        schema: OrderStatusUpdate,
        changed_by: Optional[uuid.UUID] = None,
    ) -> Order:
        # Load order with a row lock to prevent race conditions during state transitions
        q = (
            select(Order)
            .options(
                selectinload(Order.items).selectinload(OrderItem.addons),
                selectinload(Order.status_history),
                selectinload(Order.kot_tickets),
            )
            .where(Order.id == order_id, Order.restaurant_id == restaurant_id)
            .with_for_update()
        )
        result = await db.execute(q)
        order = result.scalar_one_or_none()
        if not order:
            raise NotFoundError("Order not found")

        current_status = order.status

        # ── Enforce state machine ────────────────────────────────────────────
        allowed = ALLOWED_TRANSITIONS.get(current_status, set())
        if schema.status not in allowed:
            raise ConflictError(
                f"Cannot transition order from '{current_status.value}' to '{schema.status.value}'. "
                f"Allowed: {[s.value for s in allowed]}"
            )

        old_status = current_status.value
        order.status = schema.status
        db.add(OrderStatusHistory(
            order_id=order.id,
            old_status=old_status,
            new_status=schema.status.value,
            changed_by=changed_by,
            notes=schema.notes,
        ))
        await db.commit()

        # Auto-deduct stock when order is SERVED
        if schema.status == OrderStatus.SERVED:
            await OrderService._deduct_inventory(db, order)

        # Publish to Redis for KDS
        try:
            from app.core.redis import get_redis
            redis = await get_redis()
            if redis:
                await redis.publish(
                    f"kds:{order.restaurant_id}",
                    json.dumps({'order_id': str(order.id), 'status': schema.status.value, 'order_number': order.order_number})
                )
        except Exception:
            pass  # Redis publish failure should not break the HTTP response

        return await OrderService._load_order(db, order_id, restaurant_id)

    @staticmethod
    async def _deduct_inventory(db: AsyncSession, order: Order) -> None:
        """
        Deduct ingredient stock for every item in the order using its Recipe.
        Uses SELECT FOR UPDATE to prevent race conditions on concurrent served events.
        Guards against double-deduction via the persisted `inventory_deducted` DB column.
        """
        # Guard: skip if already deducted for this order (durable — survives process restarts)
        if order.inventory_deducted:
            logger.warning(f"Inventory already deducted for order {order.id}, skipping.")
            return

        try:
            from app.modules.inventory.models import Recipe, Ingredient, StockLedger
            for oi in order.items:
                recipe_result = await db.execute(
                    select(Recipe)
                    .options(selectinload(Recipe.ingredients))
                    .where(Recipe.menu_item_id == oi.menu_item_id, Recipe.is_active == True)
                )
                recipe = recipe_result.scalar_one_or_none()
                if not recipe:
                    continue

                for ri in recipe.ingredients:
                    # SELECT FOR UPDATE — locks the row to prevent concurrent stock corruption
                    ing_result = await db.execute(
                        select(Ingredient)
                        .where(Ingredient.id == ri.ingredient_id)
                        .with_for_update()
                    )
                    ing = ing_result.scalar_one_or_none()
                    if not ing:
                        continue

                    qty_to_deduct = ri.quantity * oi.quantity
                    qty_before = ing.current_stock

                    # Prevent stock from going negative
                    if qty_before < qty_to_deduct:
                        logger.warning(
                            f"Insufficient stock for ingredient '{ing.name}' "
                            f"(have {qty_before}, need {qty_to_deduct}). Clamping to 0."
                        )
                        qty_to_deduct = qty_before  # clamp — never go below zero

                    qty_after = qty_before - qty_to_deduct
                    ing.current_stock = qty_after

                    db.add(StockLedger(
                        restaurant_id=order.restaurant_id,
                        ingredient_id=ing.id,
                        quantity_change=-qty_to_deduct,
                        quantity_before=qty_before,
                        quantity_after=qty_after,
                        reason='order_served',
                        reference_type='order',
                        reference_id=order.id,
                    ))

                    if qty_after <= ing.low_stock_threshold:
                        try:
                            from app.workers.tasks import notify_low_stock
                            notify_low_stock.delay(str(ing.id), str(order.restaurant_id))
                        except Exception:
                            pass

            # Mark order so we never deduct twice
            order.inventory_deducted = True
            await db.commit()
        except Exception as e:
            logger.error(f'Stock deduction failed for order {order.id}: {e}')
