"""
Application Configuration Settings
Loads and validates environment variables using Pydantic Settings.
Configured for SQLite database and JWT authentication.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings
    Automatically parses environment variables and .env file with type validation.
    """
    APP_NAME: str = "Task Management REST API"
    DEBUG: bool = False

    # Database Configuration (SQLite default for zero-cost deployment)
    DATABASE_URL: str = "sqlite:///./task_management.db"

    # Security & JWT Configuration
    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
