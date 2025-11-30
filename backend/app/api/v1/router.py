"""API v1 router."""
from fastapi import APIRouter

from backend.app.api.v1.endpoints import auth, urls, analytics, feedback

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(urls.router, prefix="/urls", tags=["urls"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])

