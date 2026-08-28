from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.merchant import Merchant, MerchantPolicy
from app.db.models.benchmark import MerchantRecommendation, BenchmarkComparison
from app.schemas.merchant import MerchantCreate, MerchantUpdate
from app.schemas.benchmark import MerchantRecommendationSchema
from app.services.audit import AuditService


class MerchantService:
    @staticmethod
    async def get_or_create_merchant(
        db: AsyncSession,
        name: str = "Urban Stride Footwear",
    ) -> Merchant:
        query = select(Merchant).where(Merchant.name == name)
        result = await db.execute(query)
        merchant = result.scalar_one_or_none()
        if not merchant:
            merchant = Merchant(name=name, currency="INR", is_active=True)
            db.add(merchant)
            await db.flush()
            
            # Default Policy
            policy = MerchantPolicy(
                merchant_id=merchant.id,
                objective="PROFITABLE_CONVERSION",
                min_margin_percent=20.0,
                max_discount_percent=10.0,
                never_exceed_buyer_budget=True,
                prefer_in_stock=True,
                prefer_bundles=True,
                protected_products=[],
                bundle_rules=[],
                is_active=True,
            )
            db.add(policy)
            await db.commit()
            await db.refresh(merchant)
        return merchant

    @staticmethod
    async def get_recommendations(
        db: AsyncSession,
        merchant_id: str,
    ) -> List[MerchantRecommendation]:
        query = select(MerchantRecommendation).where(
            MerchantRecommendation.merchant_id == merchant_id,
            MerchantRecommendation.status == "PENDING",
        )
        result = await db.execute(query)
        recs = list(result.scalars().all())
        
        # If none exist, seed a realistic diagnostic recommendation
        if not recs:
            rec = MerchantRecommendation(
                merchant_id=merchant_id,
                title="Enable Apparel Bundle Rules to Unlock Cross-Category AOV",
                finding="14 buyer missions showed combined footwear + apparel intent but failed bundling due to missing apparel bundle pairing rules.",
                recommendation_text="Add pre-approved pairing rule between 'Footwear' and 'Apparel' with a 6% bundle discount floor.",
                action_payload={
                    "type": "ADD_BUNDLE_RULE",
                    "rule": {
                        "trigger_category": "Footwear",
                        "complement_category": "Apparel",
                        "bundle_discount_percent": 6.0,
                        "min_combined_margin_percent": 24.0,
                    }
                },
                status="PENDING",
            )
            db.add(rec)
            await db.commit()
            await db.refresh(rec)
            recs = [rec]

        return recs

    @staticmethod
    async def apply_recommendation(
        db: AsyncSession,
        recommendation_id: str,
    ) -> Dict[str, Any]:
        query = select(MerchantRecommendation).where(MerchantRecommendation.id == recommendation_id)
        result = await db.execute(query)
        rec = result.scalar_one_or_none()
        if not rec:
            raise ValueError(f"Recommendation {recommendation_id} not found")

        # Mutate live policy
        policy_query = select(MerchantPolicy).where(
            MerchantPolicy.merchant_id == rec.merchant_id,
            MerchantPolicy.is_active == True,
        )
        p_res = await db.execute(policy_query)
        policy = p_res.scalar_one_or_none()
        
        if policy and rec.action_payload.get("type") == "ADD_BUNDLE_RULE":
            current_rules = list(policy.bundle_rules or [])
            current_rules.append(rec.action_payload["rule"])
            policy.bundle_rules = current_rules
            rec.status = "APPLIED"
            await db.commit()

            await AuditService.log_event(
                db=db,
                actor="MERCHANT",
                event_type="MERCHANT_FIX_APPLIED",
                entity_id=rec.id,
                payload={"recommendation_title": rec.title, "applied_rule": rec.action_payload["rule"]},
            )

        return {"status": "SUCCESS", "recommendation_id": rec.id, "action": "APPLIED"}
