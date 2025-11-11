"""
Authentication and authorization module.

This module provides:
- Password hashing and verification
- JWT token generation and validation
- User authentication
- Permission checking
- Session management
"""

import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from core import crud, models, schemas
from core.database import get_db

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


# Password utilities

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.

    Args:
        password: Plain text password

    Returns:
        Hashed password
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.

    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against

    Returns:
        True if password matches
    """
    return pwd_context.verify(plain_password, hashed_password)


# JWT token utilities

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.

    Args:
        data: Data to encode in the token
        expires_delta: Token expiration time (default: 30 minutes)

    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def decode_access_token(token: str) -> Optional[schemas.TokenData]:
    """
    Decode and validate a JWT token.

    Args:
        token: JWT token to decode

    Returns:
        TokenData with user information or None if invalid
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")

        if username is None or user_id is None:
            return None

        return schemas.TokenData(username=username, user_id=user_id)
    except JWTError:
        return None


# Authentication functions

def authenticate_user(db: Session, username: str, password: str) -> Optional[models.User]:
    """
    Authenticate a user with username and password.

    Args:
        db: Database session
        username: Username or email
        password: Plain text password

    Returns:
        User object if authentication successful, None otherwise
    """
    # Try to find user by username or email
    user = crud.get_user_by_username(db, username)
    if not user:
        user = crud.get_user_by_email(db, username)

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    # Update last login
    crud.update_user_last_login(db, user.id)

    return user


def create_user_token(user: models.User) -> str:
    """
    Create an access token for a user.

    Args:
        user: User object

    Returns:
        JWT access token
    """
    token_data = {
        "sub": user.username,
        "user_id": user.id,
        "email": user.email,
        "is_superuser": user.is_superuser,
    }
    return create_access_token(token_data)


# Dependency functions for FastAPI

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    """
    Get current authenticated user from JWT token.

    Args:
        token: JWT token from request
        db: Database session

    Returns:
        Current user

    Raises:
        HTTPException: If authentication fails
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token_data = decode_access_token(token)
    if token_data is None or token_data.user_id is None:
        raise credentials_exception

    user = crud.get_user(db, user_id=token_data.user_id)
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )

    return user


async def get_current_active_user(
    current_user: models.User = Depends(get_current_user),
) -> models.User:
    """
    Get current active user.

    Args:
        current_user: Current user from get_current_user

    Returns:
        Current active user

    Raises:
        HTTPException: If user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    return current_user


async def get_current_superuser(
    current_user: models.User = Depends(get_current_user),
) -> models.User:
    """
    Get current superuser.

    Args:
        current_user: Current user from get_current_user

    Returns:
        Current superuser

    Raises:
        HTTPException: If user is not a superuser
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    return current_user


# Authorization utilities

def check_project_access(
    db: Session,
    project_id: int,
    user: models.User,
) -> bool:
    """
    Check if user has access to a project.

    Args:
        db: Database session
        project_id: Project ID
        user: User object

    Returns:
        True if user has access
    """
    # Superusers have access to everything
    if user.is_superuser:
        return True

    # Check if user owns the project
    project = crud.get_project(db, project_id)
    if not project:
        return False

    return project.owner_id == user.id


def require_project_access(
    db: Session,
    project_id: int,
    user: models.User,
) -> None:
    """
    Require user to have access to a project.

    Args:
        db: Database session
        project_id: Project ID
        user: User object

    Raises:
        HTTPException: If user doesn't have access
    """
    if not check_project_access(db, project_id, user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this project",
        )


def check_user_access(
    target_user_id: int,
    current_user: models.User,
) -> bool:
    """
    Check if user can access another user's data.

    Args:
        target_user_id: Target user ID
        current_user: Current user

    Returns:
        True if user has access
    """
    # Superusers can access all users
    if current_user.is_superuser:
        return True

    # Users can access their own data
    return target_user_id == current_user.id


def require_user_access(
    target_user_id: int,
    current_user: models.User,
) -> None:
    """
    Require user to have access to another user's data.

    Args:
        target_user_id: Target user ID
        current_user: Current user

    Raises:
        HTTPException: If user doesn't have access
    """
    if not check_user_access(target_user_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this user",
        )


# Registration utilities

def register_user(db: Session, user_data: schemas.UserCreate) -> models.User:
    """
    Register a new user.

    Args:
        db: Database session
        user_data: User registration data

    Returns:
        Created user

    Raises:
        HTTPException: If username or email already exists
    """
    # Check if username exists
    existing_user = crud.get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered",
        )

    # Check if email exists
    existing_email = crud.get_user_by_email(db, user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Hash password and create user
    hashed_password = hash_password(user_data.password)
    user = crud.create_user(db, user_data, hashed_password)

    return user


# Password reset utilities (basic implementation)

def verify_reset_token(token: str) -> Optional[str]:
    """
    Verify a password reset token.

    Args:
        token: Password reset token

    Returns:
        Email address if valid, None otherwise
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("email")
        return email
    except JWTError:
        return None


def create_reset_token(email: str, expires_delta: timedelta = timedelta(hours=1)) -> str:
    """
    Create a password reset token.

    Args:
        email: User email
        expires_delta: Token expiration time

    Returns:
        Reset token
    """
    expire = datetime.utcnow() + expires_delta
    to_encode = {"email": email, "exp": expire, "type": "password_reset"}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def reset_password(db: Session, token: str, new_password: str) -> bool:
    """
    Reset user password using a reset token.

    Args:
        db: Database session
        token: Password reset token
        new_password: New password

    Returns:
        True if password reset successful

    Raises:
        HTTPException: If token is invalid or user not found
    """
    email = verify_reset_token(token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Update password
    hashed_password = hash_password(new_password)
    user.hashed_password = hashed_password
    db.commit()

    return True
