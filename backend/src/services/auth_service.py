"""
Authentication service with Firebase Auth integration.

This module provides authentication services including login, logout,
device management, and JWT token handling using Firebase Authentication.
"""

import logging
from datetime import datetime, timedelta, timedelta
from typing import Optional, Dict, Any, Tuple
from jose import jwt, JWTError
from passlib.context import CryptContext
from firebase_admin import auth

from ..models.user import UserAccount, PREDEFINED_USERS, AccountTier
from ..config.firebase_config import get_firebase_manager


logger = logging.getLogger(__name__)

# Password hashing configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
SECRET_KEY = "your-secret-key-change-in-production"  # TODO: Move to environment variables
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


class AuthenticationError(Exception):
    """Base exception for authentication errors."""
    pass


class InvalidCredentialsError(AuthenticationError):
    """Raised when login credentials are invalid."""
    pass


class AccountExpiredError(AuthenticationError):
    """Raised when user account has expired."""
    pass


class DeviceConflictError(AuthenticationError):
    """Raised when device conflict is detected."""
    
    def __init__(self, message: str, current_device_id: str):
        super().__init__(message)
        self.current_device_id = current_device_id


class AuthenticationService:
    """
    Authentication service for user login, logout, and device management.
    
    Integrates with Firebase Authentication and manages device sessions,
    account expiration, and JWT token generation/validation.
    """
    
    def __init__(self):
        """Initialize the authentication service."""
        self.firebase_manager = get_firebase_manager()
        self._initialized = False
    
    def _ensure_initialized(self) -> None:
        """Ensure Firebase is initialized."""
        if not self._initialized:
            try:
                self.firebase_manager.initialize()
                self._initialized = True
            except Exception as e:
                logger.error(f"Failed to initialize Firebase for authentication: {e}")
                raise AuthenticationError(f"Authentication service initialization failed: {e}")
    
    async def login(self, email: str, password: str, device_id: str) -> Dict[str, Any]:
        """
        Authenticate user and manage single-device login policy.
        
        Args:
            email: User's email address
            password: User's password
            device_id: Device identifier for session management
            
        Returns:
            Dict[str, Any]: Authentication response with token and user info
            
        Raises:
            InvalidCredentialsError: If credentials are invalid
            AccountExpiredError: If account has expired
            DeviceConflictError: If device conflict is detected
        """
        self._ensure_initialized()
        
        try:
            # Verify credentials against predefined users
            user_account = await self._verify_credentials(email, password)
            
            # Check account expiration
            if user_account.is_expired:
                logger.warning(f"Login attempt with expired account: {email}")
                raise AccountExpiredError(f"Account subscription has expired on {user_account.expiration_date}")
            
            # Handle device login
            success, conflicting_device = user_account.login_device(device_id)
            if not success:
                logger.warning(f"Device conflict for user {email}: current={conflicting_device}, attempting={device_id}")
                raise DeviceConflictError(
                    "Account already logged in on another device",
                    conflicting_device
                )
            
            # Update user in Firebase
            await self._save_user_to_firebase(user_account)
            
            # Generate JWT token
            account_tier_val = user_account.account_tier.value if hasattr(user_account.account_tier, 'value') else user_account.account_tier
            access_token = self._create_access_token({
                "sub": user_account.user_id, 
                "email": email,
                "account_tier": account_tier_val
            })
            
            logger.info(f"Successful login for user {email} from device {device_id}")
            
            return {
                "token": access_token,
                "user": {
                    "user_id": user_account.user_id,
                    "account_tier": user_account.account_tier.value if hasattr(user_account.account_tier, 'value') else user_account.account_tier,
                },
                "expires_at": (datetime.utcnow() + timedelta(hours=24)).isoformat(),
                "device_conflict": False
            }
            
        except (InvalidCredentialsError, AccountExpiredError, DeviceConflictError):
            raise
        except Exception as e:
            logger.error(f"Unexpected error during login for {email}: {e}")
            raise AuthenticationError(f"Login failed: {e}")
    
    async def logout(self, user_id: str, device_id: str) -> Dict[str, Any]:
        """
        Logout user from specific device.
        
        Args:
            user_id: User identifier from JWT token
            device_id: Device identifier to logout
            
        Returns:
            Dict[str, Any]: Logout response
            
        Raises:
            AuthenticationError: If logout fails
        """
        self._ensure_initialized()
        
        try:
            # Load user from Firebase
            user_account = await self._load_user_from_firebase(user_id)
            if not user_account:
                raise AuthenticationError("User not found")
            
            # Attempt device logout
            success = user_account.logout_device(device_id)
            if not success:
                raise AuthenticationError("Device mismatch - cannot logout from different device")
            
            # Update user in Firebase
            await self._save_user_to_firebase(user_account)
            
            logger.info(f"Successful logout for user {user_id} from device {device_id}")
            
            return {
                "message": "Successfully logged out",
                "logged_out": True,
                "device_id": device_id
            }
            
        except Exception as e:
            logger.error(f"Logout failed for user {user_id}, device {device_id}: {e}")
            raise AuthenticationError(f"Logout failed: {e}")
    
    async def get_user_status(self, user_id: str) -> Dict[str, Any]:
        """
        Get current user authentication status and account information.
        
        Args:
            user_id: User identifier from JWT token
            
        Returns:
            Dict[str, Any]: User status information
            
        Raises:
            AuthenticationError: If user not found
        """
        self._ensure_initialized()
        
        try:
            user_account = await self._load_user_from_firebase(user_id)
            if not user_account:
                raise AuthenticationError("User not found")
            
            return {
                "user_id": user_account.user_id,
                "account_tier": user_account.account_tier.value,
                "expiration_date": user_account.expiration_date.isoformat(),
                "is_expired": user_account.is_expired,
                "days_remaining": user_account.days_remaining,
                "active_device_id": user_account.active_device_id
            }
            
        except Exception as e:
            logger.error(f"Failed to get user status for {user_id}: {e}")
            raise AuthenticationError(f"Failed to get user status: {e}")
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Verify JWT token and extract user information.
        
        Args:
            token: JWT token to verify
            
        Returns:
            Dict[str, Any]: Token payload if valid
            
        Raises:
            JWTError: If token is invalid or expired
        """
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError as e:
            logger.warning(f"JWT token verification failed: {e}")
            raise
    
    async def _verify_credentials(self, email: str, password: str) -> UserAccount:
        """
        Verify user credentials against predefined users.
        
        Args:
            email: User's email
            password: User's password
            
        Returns:
            UserAccount: User account if credentials are valid
            
        Raises:
            InvalidCredentialsError: If credentials are invalid
        """
        if email not in PREDEFINED_USERS:
            raise InvalidCredentialsError("Invalid email or password")
        
        user_data = PREDEFINED_USERS[email]
        if password != user_data["password"]:
            raise InvalidCredentialsError("Invalid email or password")
        
        # Create or load user account
        user_account = await self._load_user_from_firebase_by_email(email)
        if not user_account:
            # Create new user account
            user_account = UserAccount(
                user_id=f"user_{email.split('@')[0]}",
                email=email,
                account_tier=user_data["account_tier"],
                expiration_date=user_data["expiration_date"]
            )
        
        return user_account
    
    async def _load_user_from_firebase(self, user_id: str) -> Optional[UserAccount]:
        """Load user account from Firebase by user ID (demo mode)."""
        # In demo mode, always return None
        return None
    
    async def _load_user_from_firebase_by_email(self, email: str) -> Optional[UserAccount]:
        """Load user account from Firebase by email (demo mode)."""
        # In demo mode, always return None to create fresh users
        return None
    
    async def _save_user_to_firebase(self, user_account: UserAccount) -> None:
        """Save user account to Firebase (demo mode)."""
        # In demo mode, just log the operation
        logger.info(f"Demo mode: User {user_account.user_id} would be saved to Firebase")
    
    def _create_access_token(self, data: Dict[str, Any]) -> str:
        """
        Create JWT access token.
        
        Args:
            data: Payload data to encode in token
            
        Returns:
            str: Encoded JWT token
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# Singleton instance
_auth_service: Optional[AuthenticationService] = None


def get_auth_service() -> AuthenticationService:
    """Get the global authentication service instance."""
    global _auth_service
    if _auth_service is None:
        _auth_service = AuthenticationService()
    return _auth_service