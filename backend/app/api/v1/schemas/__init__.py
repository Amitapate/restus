"""API schemas."""
from backend.app.api.v1.schemas.auth import Token, UserCreate, UserResponse, Login
from backend.app.api.v1.schemas.url import URLSubmit, URLAnalysis, AnalysisResult

__all__ = [
    "Token",
    "UserCreate",
    "UserResponse",
    "Login",
    "URLSubmit",
    "URLAnalysis",
    "AnalysisResult",
]

