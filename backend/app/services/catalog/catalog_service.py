from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.db.models.catalog import Product, ProductVariant, Inventory, DeliveryRule
from app.schemas.catalog import ProductCreate, ProductVariantCreate


class CatalogService:
    @staticmethod
    async def get_products_by_merchant(
        db: AsyncSession,
        merchant_id: str,
        category: Optional[str] = None,
    ) -> List[Product]:
        query = (
            select(Product)
            .where(Product.merchant_id == merchant_id, Product.is_active == True)
            .options(
                selectinload(Product.variants).selectinload(ProductVariant.inventory),
                selectinload(Product.delivery_rules),
            )
        )
        if category:
            query = query.where(Product.category == category)
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def get_variant_by_sku(
        db: AsyncSession,
        sku: str,
    ) -> Optional[ProductVariant]:
        query = (
            select(ProductVariant)
            .where(ProductVariant.sku == sku, ProductVariant.is_active == True)
            .options(selectinload(ProductVariant.inventory), selectinload(ProductVariant.product))
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_variant_by_id(
        db: AsyncSession,
        variant_id: str,
    ) -> Optional[ProductVariant]:
        query = (
            select(ProductVariant)
            .where(ProductVariant.id == variant_id)
            .options(selectinload(ProductVariant.inventory), selectinload(ProductVariant.product))
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def check_inventory(
        db: AsyncSession,
        variant_id: str,
        required_units: int = 1,
    ) -> bool:
        query = select(Inventory).where(Inventory.variant_id == variant_id)
        result = await db.execute(query)
        inv = result.scalar_one_or_none()
        if not inv:
            return False
        return (inv.available_units - inv.reserved_units) >= required_units
