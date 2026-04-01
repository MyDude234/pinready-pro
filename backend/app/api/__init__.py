from fastapi import APIRouter

from app.api import discover, pins, pinterest, products, settings as settings_routes

api_router = APIRouter()
api_router.include_router(settings_routes.router, prefix="/settings", tags=["settings"])
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(pins.router, prefix="/pins", tags=["pins"])
api_router.include_router(pinterest.router, prefix="/pinterest", tags=["pinterest"])
api_router.include_router(discover.router, prefix="/discover", tags=["discover"])
