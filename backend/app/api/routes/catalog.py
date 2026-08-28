from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_database_session, get_current_merchant
from app.db.models.merchant import Merchant
from app.schemas.catalog import ProductResponse
from app.services.catalog import CatalogService

router = APIRouter(prefix="/catalog", tags=["Catalog"])


@router.get("/products", response_model=List[ProductResponse])
async def list_products(
    category: Optional[str] = Query(None),
    merchant: Merchant = Depends(get_current_merchant),
    db: AsyncSession = Depends(get_database_session),
):
    products = await CatalogService.get_products_by_merchant(db, merchant.id, category=category)
    return products
