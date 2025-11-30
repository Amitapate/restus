"""Database session management for Supabase."""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from backend.app.config import settings

# Create SQLAlchemy engine for direct PostgreSQL connection
# Supabase provides a direct PostgreSQL connection URL
# Use connect_args to prevent connection on import if URL is invalid
try:
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,  # Verify connections before using them
        pool_size=10,
        max_overflow=20,
        echo=settings.debug,  # Log SQL queries in debug mode
        connect_args={"connect_timeout": 5} if settings.database_url != "postgresql://user:password@localhost:5432/dbname" else {},
    )
except Exception:
    # Allow app to start even if database URL is invalid (for development)
    engine = None

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency for getting database session."""
    if engine is None:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection not configured. Please set DATABASE_URL in .env file and run database migrations.",
        )
    
    db = SessionLocal()
    try:
        # Test connection with a simple query
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        yield db
    except Exception as e:
        db.rollback()
        import traceback
        error_details = traceback.format_exc()
        print(f"\n=== Database Connection Error ===")
        print(f"Error: {e}")
        print(f"Details: {error_details}")
        print(f"Database URL (hidden): {settings.database_url[:50]}...")
        print("===================================\n")
        
        from fastapi import HTTPException, status
        # Provide user-friendly error message
        error_msg = str(e)
        if "authentication failed" in error_msg.lower():
            detail = "Database authentication failed. Please check your password in DATABASE_URL."
        elif "connection refused" in error_msg.lower() or "timeout" in error_msg.lower():
            detail = "Cannot connect to database. Check if Supabase project is active and DATABASE_URL is correct."
        elif "does not exist" in error_msg.lower() or "relation" in error_msg.lower():
            detail = f"Database error: {error_msg}. Please run database migrations in Supabase SQL Editor."
        else:
            detail = f"Database connection failed: {error_msg}. Check DATABASE_URL in .env file."
        
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
        )
    finally:
        db.close()

