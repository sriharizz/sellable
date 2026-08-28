import os
import sys

# Ensure backend root is in PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))

from app.db.base import Base
from app.db.session import sync_engine, SyncSessionLocal
from app.db.models.merchant import Merchant, MerchantPolicy
from app.db.models.catalog import Product, ProductVariant, Inventory, DeliveryRule


def seed():
    print("[*] Initializing database schema...")
    Base.metadata.create_all(bind=sync_engine)

    with SyncSessionLocal() as session:
        # Check if already seeded
        existing = session.query(Merchant).filter_by(name="Urban Stride Footwear").first()
        if existing:
            print("[INFO] Database is already seeded with merchant data.")
            return

        print("[*] Seeding Merchant: Urban Stride Footwear...")
        merchant = Merchant(
            name="Urban Stride Footwear",
            currency="INR",
            is_active=True,
        )
        session.add(merchant)
        session.flush()

        print("[*] Seeding Merchant Policy...")
        policy = MerchantPolicy(
            merchant_id=merchant.id,
            objective="PROFITABLE_CONVERSION",
            min_margin_percent=22.0,
            max_discount_percent=10.0,
            never_exceed_buyer_budget=True,
            prefer_in_stock=True,
            prefer_bundles=True,
            protected_products=["SKU-APEX-CARBON-01"],
            bundle_rules=[
                {
                    "trigger_category": "Footwear",
                    "complement_category": "Accessories",
                    "bundle_discount_percent": 5.0,
                    "min_combined_margin_percent": 24.0,
                }
            ],
            is_active=True,
        )
        session.add(policy)

        # Products & Variants
        products_data = [
            {
                "title": "Swift Trail Runner",
                "description": "Lightweight breathable trail shoes with grip lugs.",
                "category": "Footwear",
                "base_price": 4200.0,
                "cost": 3100.0,
                "variants": [
                    {"sku": "SKU-SWIFT-NAVY-10", "title": "Navy / Size 10", "price": 4200.0, "cost": 3100.0, "stock": 5},
                    {"sku": "SKU-SWIFT-GREY-10", "title": "Stealth Grey / Size 10", "price": 4200.0, "cost": 3100.0, "stock": 8},
                ],
            },
            {
                "title": "Apex Carbon Trail (Flagship)",
                "description": "Carbon-plated marathon racer.",
                "category": "Footwear",
                "base_price": 5400.0,
                "cost": 4100.0,
                "variants": [
                    {"sku": "SKU-APEX-CARBON-01", "title": "Neon Flame / Size 10", "price": 5400.0, "cost": 4100.0, "stock": 3},
                ],
            },
            {
                "title": "Merino Performance Socks",
                "description": "Moisture-wicking anti-blister running socks.",
                "category": "Accessories",
                "base_price": 650.0,
                "cost": 350.0,
                "variants": [
                    {"sku": "SKU-SOCK-MERINO-M", "title": "Black / Medium", "price": 650.0, "cost": 350.0, "stock": 25},
                ],
            },
            {
                "title": "AeroVent Windbreaker",
                "description": "Ultralight water-resistant running jacket.",
                "category": "Apparel",
                "base_price": 2800.0,
                "cost": 1900.0,
                "variants": [
                    {"sku": "SKU-JACKET-AERO-L", "title": "Cobalt Blue / Large", "price": 2800.0, "cost": 1900.0, "stock": 10},
                ],
            },
        ]

        print("[*] Seeding Catalog Products & Real-time Inventory...")
        for p_data in products_data:
            p = Product(
                merchant_id=merchant.id,
                title=p_data["title"],
                description=p_data["description"],
                category=p_data["category"],
                tags=[p_data["category"].lower(), "running", "performance"],
                base_price_inr=p_data["base_price"],
                cost_inr=p_data["cost"],
                is_active=True,
            )
            session.add(p)
            session.flush()

            del_rule = DeliveryRule(
                product_id=p.id,
                pincode_zone="NATIONAL",
                estimated_days=2,
                shipping_cost_inr=0.0,
            )
            session.add(del_rule)

            for v_data in p_data["variants"]:
                v = ProductVariant(
                    product_id=p.id,
                    sku=v_data["sku"],
                    title=v_data["title"],
                    attributes={"sku": v_data["sku"]},
                    price_inr=v_data["price"],
                    cost_inr=v_data["cost"],
                    is_active=True,
                )
                session.add(v)
                session.flush()

                inv = Inventory(
                    variant_id=v.id,
                    available_units=v_data["stock"],
                    reserved_units=0,
                )
                session.add(inv)

        session.commit()
        print("[SUCCESS] Database successfully seeded with full merchant catalog and policies!")


if __name__ == "__main__":
    seed()
