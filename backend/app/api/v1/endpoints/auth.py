"""Authentication endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.core.security import verify_password, get_password_hash, create_access_token
from backend.app.core.dependencies import get_current_active_user
from backend.app.models.user import User
from backend.app.api.v1.schemas.auth import UserCreate, UserResponse, Login, Token
from backend.app.config import settings

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    """Register a new user."""
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        
        # Check username if provided
        if user_data.username:
            existing_username = db.query(User).filter(User.username == user_data.username).first()
            if existing_username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken",
                )
        
        # Create new user
        hashed_password = get_password_hash(user_data.password)
        
        # Prepare user data, ensuring None for optional fields instead of empty strings
        user_dict = {
            "email": user_data.email,
            "username": user_data.username if user_data.username else None,
            "password_hash": hashed_password,
            "full_name": user_data.full_name if user_data.full_name else None,
            "role": "user",
            "is_active": True,
            "is_verified": False,
        }
        
        new_user = User(**user_dict)
        
        db.add(new_user)
        try:
            db.commit()
            db.refresh(new_user)
        except Exception as commit_error:
            db.rollback()
            import traceback
            print(f"\n=== Registration Commit Error ===")
            print(f"Error: {commit_error}")
            print(f"Error type: {type(commit_error).__name__}")
            print(traceback.format_exc())
            print("===================================\n")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create user: {str(commit_error)}. Check database constraints and connection.",
            )
        
        return new_user
    except HTTPException:
        raise
    except Exception as e:
        # Log the actual error for debugging
        import traceback
        print(f"\n=== Registration Error ===")
        print(f"Error: {e}")
        print(f"Error type: {type(e).__name__}")
        print(traceback.format_exc())
        print("===========================\n")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}. Please check database connection and tables.",
        )


@router.post("/login", response_model=Token)
async def login(
    credentials: Login,
    db: Session = Depends(get_db),
):
    """Login and get access token."""
    # Find user by email
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account",
        )
    
    # Update last login
    from datetime import datetime
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user),
):
    """Get current user information."""
    return current_user

