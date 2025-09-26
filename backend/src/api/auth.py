"""
Authentication API endpoints.

This module implements the authentication endpoints for login, logout,
and token validation as specified in the contract tests.
"""

import logging
from datetime import datetime
from typing import Annotated, Optional

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from ..services.auth_service import get_auth_service, AuthenticationError
from ..models.user import UserAccount


logger = logging.getLogger(__name__)
security = HTTPBearer()

# Create router
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
    responses={
        401: {"description": "Authentication failed"},
        403: {"description": "Access forbidden"},
        500: {"description": "Internal server error"}
    }
)


# Request/Response models
class LoginRequest(BaseModel):
    """Login request model with validation."""
    email: str = Field(
        ..., 
        description="User email address", 
        example="user1@test.com",
        pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    password: str = Field(
        ..., 
        description="User password (min 8 characters)", 
        example="testpass123",
        min_length=8
    )
    device_id: str = Field(
        ..., 
        description="Unique device identifier for session management", 
        example="desktop_app_v1.0_12345",
        min_length=1,
        max_length=100
    )
    device_name: Optional[str] = Field(None, description="Human-readable device name")


class LoginResponse(BaseModel):
    """Login response model."""
    access_token: str = Field(..., description="JWT access token")
    user_id: str = Field(..., description="User ID")
    account_tier: str = Field(..., description="Account tier (Basic/Pro/Premium)")
    expiration_date: str = Field(..., description="Token expiration date")
    device_conflict: bool = Field(False, description="Whether device conflict occurred")


class LogoutRequest(BaseModel):
    """Logout request model."""
    device_id: str = Field(..., description="Device ID to logout")


class LogoutResponse(BaseModel):
    """Logout response model."""
    success: bool = Field(True, description="Logout success status")
    message: str = Field("Logout successful", description="Response message")


class StatusResponse(BaseModel):
    """Status response model."""
    user_id: str = Field(..., description="User ID")
    account_tier: str = Field(..., description="Account tier (Basic/Pro/Premium)")
    is_authenticated: bool = Field(True, description="Authentication status")
    expiration_date: str = Field(..., description="Token expiration date")


# Authentication dependency
async def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]) -> dict:
    """
    Dependency to get current authenticated user.
    
    Args:
        credentials: HTTP Authorization credentials
        
    Returns:
        dict: User payload from JWT token
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        auth_service = get_auth_service()
        payload = auth_service.verify_token(credentials.credentials)
        return payload
        
    except Exception as e:
        logger.warning(f"Authentication failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.post(
    "/login", 
    response_model=LoginResponse, 
    status_code=200,
    summary="Authenticate User",
    description="""
    Authenticate a user with email and password, returning a JWT access token.
    
    **Features:**
    - JWT token generation with 24-hour expiration
    - Device conflict detection and management
    - Account tier validation (Basic/Pro/Premium)
    - Automatic user session tracking
    
    **Demo Users Available:**
    - user1@test.com / testpass123 (Basic)
    - user2@test.com / testpass456 (Pro) 
    - user3@test.com / testpass789 (Premium)
    """,
    responses={
        200: {
            "description": "Login successful",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                        "user_id": "user_user1",
                        "account_tier": "Basic",
                        "expiration_date": "2025-09-27T12:25:37.504177",
                        "device_conflict": False
                    }
                }
            }
        },
        401: {
            "description": "Invalid credentials",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid email or password"}
                }
            }
        }
    }
)
async def login(request: LoginRequest) -> LoginResponse:
    """
    Authenticate user and return JWT token.
    
    This endpoint handles user login with device tracking as specified
    in the contract tests. It validates credentials and manages device sessions.
    
    Args:
        request: Login request with credentials and device info
        
    Returns:
        LoginResponse: JWT token and user information
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        auth_service = get_auth_service()
        
        # Perform login
        result = await auth_service.login(
            email=request.email,
            password=request.password,
            device_id=request.device_id
        )
        
        logger.info(f"User {request.email} logged in successfully from device {request.device_id}")
        
        return LoginResponse(
            access_token=result["token"],
            user_id=result["user"]["user_id"],
            account_tier=result["user"]["account_tier"],
            expiration_date=result["expires_at"],
            device_conflict=result.get("device_conflict", False)
        )
        
    except AuthenticationError as e:
        logger.warning(f"Login failed for {request.email}: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Login error for {request.email}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication service error"
        )


@router.post("/logout", response_model=LogoutResponse, status_code=200)
async def logout(
    request: LogoutRequest,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> LogoutResponse:
    """
    Logout user from specific device.
    
    This endpoint handles user logout with device session cleanup
    as specified in the contract tests.
    
    Args:
        request: Logout request with device ID
        current_user: Current authenticated user from JWT token
        
    Returns:
        LogoutResponse: Logout confirmation
        
    Raises:
        HTTPException: If logout fails
    """
    try:
        auth_service = get_auth_service()
        
        # Perform logout
        await auth_service.logout(
            user_id=current_user["user_id"],
            device_id=request.device_id
        )
        
        logger.info(f"User {current_user['user_id']} logged out from device {request.device_id}")
        
        return LogoutResponse(
            success=True,
            message="Logout successful"
        )
        
    except Exception as e:
        logger.error(f"Logout error for user {current_user['user_id']}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout service error"
        )


@router.get(
    "/status",
    response_model=StatusResponse,
    status_code=200,
    summary="Get Authentication Status",
    description="""
    Get the current user's authentication status and account information.
    
    **Requires:** Valid JWT Bearer token in Authorization header
    
    **Returns:**
    - User ID and account tier
    - Authentication status 
    - Token expiration date
    """,
    responses={
        200: {
            "description": "Authentication status retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "user_id": "user_user1",
                        "account_tier": "Basic",
                        "is_authenticated": True,
                        "expiration_date": "2025-09-26T19:55:37"
                    }
                }
            }
        },
        401: {
            "description": "Invalid or expired token",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid or expired token"}
                }
            }
        }
    }
)
async def get_auth_status(
    current_user: Annotated[dict, Depends(get_current_user)]
) -> StatusResponse:
    """
    Get current authentication status.
    
    This endpoint returns the current user's authentication status
    and token information as specified in the contract tests.
    
    Args:
        current_user: Current authenticated user from JWT token
        
    Returns:
        StatusResponse: Authentication status and user info
    """
    try:
        return StatusResponse(
            user_id=current_user["sub"],  # JWT standard uses 'sub' for user ID
            account_tier=current_user.get("account_tier", "Basic"),
            is_authenticated=True,
            expiration_date=datetime.fromtimestamp(current_user["exp"]).isoformat()
        )
        
    except Exception as e:
        logger.error(f"Status error for user {current_user.get('user_id')}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Status service error"
        )