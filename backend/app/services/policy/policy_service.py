from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.merchant import MerchantPolicy
from app.schemas.policy import MerchantPolicyCreate, MerchantPolicyUpdate, MerchantPolicyResponse
from app.ai.providers import get_ai_provider
from app.core.logging import logger


class PolicyService:
    @staticmethod
    async def get_active_policy(
        db: AsyncSession,
        merchant_id: str,
    ) -> Optional[MerchantPolicy]:
        query = (
            select(MerchantPolicy)
            .where(MerchantPolicy.merchant_id == merchant_id, MerchantPolicy.is_active == True)
            .order_by(MerchantPolicy.updated_at.desc())
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create_or_update_policy(
        db: AsyncSession,
        merchant_id: str,
        policy_in: MerchantPolicyCreate | MerchantPolicyUpdate,
    ) -> MerchantPolicy:
        existing = await PolicyService.get_active_policy(db, merchant_id)
        if existing:
            update_data = policy_in.model_dump(exclude_unset=True)
            for key, val in update_data.items():
                setattr(existing, key, val)
            policy = existing
        else:
            data = policy_in.model_dump()
            data["merchant_id"] = merchant_id
            policy = MerchantPolicy(**data)
            db.add(policy)

        await db.commit()
        await db.refresh(policy)
        logger.info(f"Updated policy for merchant {merchant_id}: obj={policy.objective} margin={policy.min_margin_percent}%")
        return policy

    @staticmethod
    async def compile_from_natural_language(
        db: AsyncSession,
        merchant_id: str,
        nl_text: str,
    ) -> MerchantPolicy:
        ai = get_ai_provider()
        compiled = await ai.compile_merchant_policy(nl_text)
        
        # Deterministic sanity checks
        min_margin = max(5.0, min(compiled.min_margin_percent, 80.0))
        max_discount = max(0.0, min(compiled.max_discount_percent, 40.0))

        policy_create = MerchantPolicyCreate(
            merchant_id=merchant_id,
            objective=compiled.objective,
            min_margin_percent=min_margin,
            max_discount_percent=max_discount,
            never_exceed_buyer_budget=compiled.never_exceed_buyer_budget,
            prefer_in_stock=compiled.prefer_in_stock,
            prefer_bundles=compiled.prefer_bundles,
            protected_products=compiled.protected_products,
            bundle_rules=[],
            is_active=True,
        )
        return await PolicyService.create_or_update_policy(db, merchant_id, policy_create)
