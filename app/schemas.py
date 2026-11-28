"""
Pydantic Schemas for Request Validation and Response Serialization
Defines data contracts for Users, Tasks, and Authentication Tokens.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ==========================================
# USER SCHEMAS
# ==========================================

class UserBase(BaseModel):
    """Base user fields shared across requests and responses."""
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Unique username consisting of 3 to 50 characters",
        examples=["john_doe"],
    )
    email: EmailStr = Field(
        ...,
        description="Valid email address",
        examples=["john.doe@example.com"],
    )


class UserCreate(UserBase):
    """Schema for user registration requests."""
    password: str = Field(
        ...,
        min_length=6,
        max_length=100,
        description="Raw password with minimum 6 characters",
        examples=["SecurePass123!"],
    )


class UserLogin(BaseModel):
    """Schema for user login requests."""
    username: str = Field(..., description="User's username", examples=["john_doe"])
    password: str = Field(..., description="User's plain password", examples=["SecurePass123!"])


class UserResponse(UserBase):
    """
    Schema for user API responses.
    Notice hashed_password is intentionally omitted for security.
    """
    id: int
    created_at: datetime

    # Enable ORM mode to read data directly from SQLAlchemy model instances
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# TASK SCHEMAS
# ==========================================

class TaskBase(BaseModel):
    """Base task fields shared across task creation and responses."""
    title: str = Field(
        ...,
        min_length=1,
        max_length=150,
        description="Title of the task",
        examples=["Complete FastAPI Backend Project"],
    )
    description: Optional[str] = Field(
        default=None,
        description="Detailed description of the task",
        examples=["Follow all 10 modules and implement full test suite"],
    )
    completed: bool = Field(
        default=False,
        description="Completion status of the task",
        examples=[False],
    )


class TaskCreate(TaskBase):
    """Schema for creating a new task."""
    pass


class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task.
    All fields are optional to allow partial updates.
    """
    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=150,
        description="Updated title of the task",
    )
    description: Optional[str] = Field(
        default=None,
        description="Updated description of the task",
    )
    completed: Optional[bool] = Field(
        default=None,
        description="Updated status of the task",
    )


class TaskResponse(TaskBase):
    """Schema for returning task details in responses."""
    id: int
    created_at: datetime
    updated_at: datetime
    user_id: int

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# AUTHENTICATION TOKEN SCHEMAS
# ==========================================

class Token(BaseModel):
    """Schema for JWT access token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema representing the decoded payload of a JWT access token."""
    username: Optional[str] = None
    user_id: Optional[int] = None
