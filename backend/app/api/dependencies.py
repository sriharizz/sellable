from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.merchant import MerchantService
from app.db.models.merchant import Merchant


async def get_database_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db():
        yield session


async def get_current_merchant(
    db: AsyncSession = Depends(get_database_session),
) -> Merchant:
    return await MerchantService.get_or_create_merchant(db)
