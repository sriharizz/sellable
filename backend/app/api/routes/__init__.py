from fastapi import APIRouter
from app.api.routes.health import router as health_router
from app.api.routes.merchants import router as merchants_router
from app.api.routes.catalog import router as catalog_router
from app.api.routes.sessions import router as sessions_router
from app.api.routes.orders import router as orders_router
from app.api.routes.audit import router as audit_router
from app.api.routes.benchmark import router as benchmark_router
from app.api.routes.recommendations import router as recommendations_router
from app.api.routes.webhooks import router as webhooks_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(merchants_router)
api_router.include_router(catalog_router)
api_router.include_router(sessions_router)
api_router.include_router(orders_router)
api_router.include_router(audit_router)
api_router.include_router(benchmark_router)
api_router.include_router(recommendations_router)
api_router.include_router(webhooks_router)

__all__ = ["api_router"]
