"""
Authentication Route Handlers
Implements user registration, secure login, JWT issuance, and profile retrieval.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import models, schemas
from app.dependencies import get_current_user, get_db
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
def register(
    user_in: schemas.UserCreate,
    db: Session = Depends(get_db),
):
    """
    Register a new user:
    - Validates email and username uniqueness.
    - Hashes password using bcrypt.
    - Saves user to MySQL.
    - Returns user details without password hash.
    """
    # Check duplicate email
    if db.query(models.User).filter(models.User.email == user_in.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered.",
        )

    # Check duplicate username
    if db.query(models.User).filter(models.User.username == user_in.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username is already taken.",
        )

    # Hash the raw password securely
    hashed_password = hash_password(user_in.password)

    # Create new User model instance
    new_user = models.User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_password,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post(
    "/login",
    response_model=schemas.Token,
    status_code=status.HTTP_200_OK,
    summary="Log in and obtain a JWT access token",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    OAuth2 compatible login endpoint.
    - Accepts username (or email) and plain password via form-data.
    - Verifies credentials against stored bcrypt hash.
    - Returns a signed JWT access token with expiration.
    """
    # Allow login with either username or email
    user = (
        db.query(models.User)
        .filter(
            (models.User.username == form_data.username)
            | (models.User.email == form_data.username)
        )
        .first()
    )

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. Check your username and password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create JWT Access Token with subject and user_id payload
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id}
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.get(
    "/me",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get profile of currently logged-in user",
)
def get_current_user_profile(
    current_user: models.User = Depends(get_current_user),
):
    """
    Protected endpoint:
    Requires valid JWT Bearer token in the Authorization header.
    Returns the authenticated user's profile details.
    """
    return current_user
