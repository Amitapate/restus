"""Rate limiting using SlowAPI."""
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from typing import Optional

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


def get_rate_limiter() -> Limiter:
    """Get the rate limiter instance."""
    return limiter


def get_user_identifier(request: Request) -> str:
    """Get user identifier for rate limiting (can be extended for authenticated users)."""
    # Try to get user ID from token if authenticated
    # For now, use IP address
    return get_remote_address(request)

