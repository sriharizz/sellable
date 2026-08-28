import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.db.base import Base
from app.db.models.merchant import Merchant, MerchantPolicy
from app.db.models.catalog import Product, ProductVariant, Inventory


@pytest.fixture(scope="function")
async def db_session() -> AsyncSession:
    test_engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(bind=test_engine, expire_on_commit=False)
    async with async_session() as session:
        # Seed test fixture
        merchant = Merchant(id="m_test", name="Test Merchant", currency="INR")
        session.add(merchant)
        
        policy = MerchantPolicy(
            merchant_id="m_test",
            objective="PROFITABLE_CONVERSION",
            min_margin_percent=20.0,
            max_discount_percent=10.0,
            never_exceed_buyer_budget=True,
            prefer_in_stock=True,
            prefer_bundles=True,
            protected_products=["SKU-PROTECTED-01"],
            bundle_rules=[],
            is_active=True,
        )
        session.add(policy)

        prod = Product(
            id="prod_test_01",
            merchant_id="m_test",
            title="Test Trail Runner",
            category="Footwear",
            base_price_inr=4000.0,
            cost_inr=3000.0,
            is_active=True,
        )
        session.add(prod)

        variant = ProductVariant(
            id="var_test_01",
            product_id="prod_test_01",
            sku="SKU-TEST-01",
            title="Test Variant Navy 10",
            price_inr=4000.0,
            cost_inr=3000.0,
            is_active=True,
        )
        session.add(variant)

        inv = Inventory(
            id="inv_test_01",
            variant_id="var_test_01",
            available_units=5,
            reserved_units=0,
        )
        session.add(inv)

        await session.commit()
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()
