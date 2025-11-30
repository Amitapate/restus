"""Permission checking utilities."""
from typing import List
from backend.app.models.user import User


class Permission:
    """Permission constants."""
    ANALYZE_URL = "analyze_url"
    VIEW_ANALYSIS = "view_analysis"
    MANAGE_USERS = "manage_users"
    MANAGE_MODELS = "manage_models"
    VIEW_LOGS = "view_logs"
    ADMIN = "admin"


# Role to permissions mapping
ROLE_PERMISSIONS = {
    "admin": [
        Permission.ANALYZE_URL,
        Permission.VIEW_ANALYSIS,
        Permission.MANAGE_USERS,
        Permission.MANAGE_MODELS,
        Permission.VIEW_LOGS,
        Permission.ADMIN,
    ],
    "analyst": [
        Permission.ANALYZE_URL,
        Permission.VIEW_ANALYSIS,
        Permission.VIEW_LOGS,
    ],
    "user": [
        Permission.ANALYZE_URL,
        Permission.VIEW_ANALYSIS,
    ],
    "api_client": [
        Permission.ANALYZE_URL,
        Permission.VIEW_ANALYSIS,
    ],
}


def has_permission(user: User, permission: str) -> bool:
    """Check if a user has a specific permission."""
    user_permissions = ROLE_PERMISSIONS.get(user.role, [])
    return permission in user_permissions


def require_permission(permission: str):
    """Decorator/dependency factory for requiring a specific permission."""
    def check_permission(user: User):
        if not has_permission(user, permission):
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission}' required",
            )
        return user
    return check_permission

