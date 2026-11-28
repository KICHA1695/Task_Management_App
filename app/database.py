"""
Database Configuration and Session Management
Configures SQLAlchemy engine, SessionLocal factory, declarative Base, and the get_db dependency.
Uses centralized settings from app.config.
"""
import urllib.parse
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

# URL-encode the password to safely handle special characters (@, :, /, #, etc.)
encoded_password = urllib.parse.quote_plus(settings.DB_PASSWORD)

# Construct MySQL SQLAlchemy Database URL
# Format: mysql+pymysql://<username>:<password>@<host>:<port>/<database_name>
SQLALCHEMY_DATABASE_URL = (
    f"mysql+pymysql://{settings.DB_USER}:{encoded_password}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
)

# Create the SQLAlchemy Engine
# pool_pre_ping=True checks connection health before checking out of pool
# pool_recycle=3600 drops and recreates idle connections after 1 hour
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Session factory for isolating database operations
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Declarative Base for ORM models
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that provides an isolated database session per request.
    Features automatic rollback on unhandled exceptions and guaranteed cleanup.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
