"""
User Account model with Firebase integration.

This module defines the User Account entity with account tier management,
device session tracking, and Firebase Realtime Database integration.
Implements validation rules and state transitions per the data model specification.
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict
from pydantic import BaseModel, Field, validator, EmailStr


class AccountTier(str, Enum):
    """Account subscription tiers with channel limits."""
    BASIC = "Basic"
    PRO = "Pro"
    PREMIUM = "Premium"


class UserSettings(BaseModel):
    """User preference configuration settings."""
    
    # UI preferences
    theme: str = Field(default="light", pattern="^(light|dark)$")
    language: str = Field(default="en", min_length=2, max_length=5)
    
    # Notification preferences
    desktop_notifications: bool = Field(default=True)
    sound_notifications: bool = Field(default=True)
    
    # Download preferences
    default_download_folder: str = Field(default="", min_length=0)
    default_video_format: str = Field(default="mp4", pattern="^(mp4|webm|mkv|avi)$")
    
    # Performance preferences
    max_concurrent_downloads: int = Field(default=3, ge=1, le=10)
    check_interval_minutes: int = Field(default=60, ge=1, le=1440)


class UserAccount(BaseModel):
    """
    User Account entity with Firebase integration.
    
    Represents authenticated users with account tier management and device session tracking.
    Implements single-device login enforcement and subscription expiration handling.
    """
    
    # Identity and authentication
    user_id: str = Field(..., min_length=1, description="Unique Firebase Authentication ID")
    email: EmailStr = Field(..., description="User's email address for authentication")
    
    # Account management
    account_tier: AccountTier = Field(default=AccountTier.BASIC, description="Subscription level")
    expiration_date: datetime = Field(..., description="Account expiry date for subscription management")
    created_at: datetime = Field(default_factory=datetime.now, description="Account creation timestamp")
    last_login: datetime = Field(default_factory=datetime.now, description="Most recent login timestamp")
    
    # Device session management
    active_device_id: Optional[str] = Field(default=None, description="Currently logged-in device identifier")
    
    # User preferences
    settings: UserSettings = Field(default_factory=UserSettings, description="User preference configuration")
    
    # Status flags
    is_active: bool = Field(default=True, description="Account active status")
    
    class Config:
        """Pydantic configuration for the UserAccount model."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    @property
    def channel_limit(self) -> int:
        """Get the channel limit based on account tier."""
        tier_limits = {
            AccountTier.BASIC: 5,
            AccountTier.PRO: 10, 
            AccountTier.PREMIUM: 20
        }
        return tier_limits[self.account_tier]
    
    @property
    def is_expired(self) -> bool:
        """Check if the account subscription has expired."""
        return datetime.now() > self.expiration_date
    
    @property
    def days_remaining(self) -> int:
        """Calculate days remaining until expiration."""
        if self.is_expired:
            return 0
        delta = self.expiration_date - datetime.now()
        return max(0, delta.days)
    
    def can_add_channel(self, current_count: int) -> bool:
        """
        Check if user can add another channel.
        
        Args:
            current_count: Current number of channels for this user
            
        Returns:
            bool: True if user can add another channel, False otherwise
        """
        return (
            not self.is_expired and
            self.is_active and
            current_count < self.channel_limit
        )
    
    def login_device(self, device_id: str) -> tuple[bool, Optional[str]]:
        """
        Attempt to log in from a specific device.
        
        Args:
            device_id: The device identifier attempting to log in
            
        Returns:
            tuple[bool, Optional[str]]: (success, conflicting_device_id)
        """
        if self.active_device_id is None:
            # No device currently logged in
            self.active_device_id = device_id
            self.last_login = datetime.now()
            return True, None
        
        if self.active_device_id == device_id:
            # Same device logging in again
            self.last_login = datetime.now()
            return True, None
        
        # Different device - conflict detected
        return False, self.active_device_id
    
    def logout_device(self, device_id: str) -> bool:
        """
        Logout from a specific device.
        
        Args:
            device_id: The device identifier attempting to log out
            
        Returns:
            bool: True if logout successful, False if device mismatch
        """
        if self.active_device_id == device_id:
            self.active_device_id = None
            return True
        return False
    
    def extend_subscription(self, days: int) -> None:
        """
        Extend the account subscription by specified days.
        
        Args:
            days: Number of days to extend the subscription
        """
        if self.is_expired:
            # If already expired, extend from current date
            self.expiration_date = datetime.now() + timedelta(days=days)
        else:
            # If still active, extend from current expiration
            self.expiration_date += timedelta(days=days)
    
    def upgrade_tier(self, new_tier: AccountTier) -> bool:
        """
        Upgrade account to a higher tier.
        
        Args:
            new_tier: The new account tier
            
        Returns:
            bool: True if upgrade successful, False if downgrade attempted
        """
        tier_hierarchy = {
            AccountTier.BASIC: 0,
            AccountTier.PRO: 1,
            AccountTier.PREMIUM: 2
        }
        
        current_level = tier_hierarchy[self.account_tier]
        new_level = tier_hierarchy[new_tier]
        
        if new_level > current_level:
            self.account_tier = new_tier
            return True
        
        return False
    
    def to_firebase_dict(self) -> Dict[str, Any]:
        """
        Convert user account to Firebase-compatible dictionary.
        
        Returns:
            Dict[str, Any]: Firebase-compatible representation
        """
        data = self.dict()
        
        # Convert datetime objects to ISO strings for Firebase
        data['expiration_date'] = self.expiration_date.isoformat()
        data['created_at'] = self.created_at.isoformat()
        data['last_login'] = self.last_login.isoformat()
        
        return data
    
    @classmethod
    def from_firebase_dict(cls, data: Dict[str, Any]) -> 'UserAccount':
        """
        Create UserAccount instance from Firebase dictionary.
        
        Args:
            data: Firebase document data
            
        Returns:
            UserAccount: Constructed user account instance
        """
        # Convert ISO strings back to datetime objects
        if isinstance(data.get('expiration_date'), str):
            data['expiration_date'] = datetime.fromisoformat(data['expiration_date'])
        if isinstance(data.get('created_at'), str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if isinstance(data.get('last_login'), str):
            data['last_login'] = datetime.fromisoformat(data['last_login'])
        
        return cls(**data)
    
    @validator('expiration_date')
    def validate_expiration_date(cls, v: datetime) -> datetime:
        """Validate that expiration date is reasonable."""
        # Allow some flexibility for testing, but prevent obviously invalid dates
        min_date = datetime.now() - timedelta(days=365)  # Allow up to 1 year in past for testing
        max_date = datetime.now() + timedelta(days=365 * 5)  # Allow up to 5 years in future
        
        if v < min_date or v > max_date:
            raise ValueError(f"Expiration date must be between {min_date} and {max_date}")
        
        return v
    
    @validator('account_tier')
    def validate_account_tier(cls, v: str) -> str:
        """Validate account tier is one of the allowed values."""
        if v not in [tier.value for tier in AccountTier]:
            raise ValueError(f"Account tier must be one of: {[tier.value for tier in AccountTier]}")
        return v


class UserAccountCreate(BaseModel):
    """Request model for creating a new user account."""
    
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8, description="User's password")
    account_tier: AccountTier = Field(default=AccountTier.BASIC, description="Initial account tier")
    device_id: str = Field(..., min_length=1, description="Initial device identifier")


class UserAccountResponse(BaseModel):
    """Response model for user account data."""
    
    user_id: str
    email: str
    account_tier: str
    channel_limit: int
    expiration_date: datetime
    is_expired: bool
    days_remaining: int
    active_device_id: Optional[str]
    last_login: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Predefined test users as specified in requirements
PREDEFINED_USERS = {
    "user1@test.com": {
        "password": "testpass123",
        "account_tier": AccountTier.BASIC,
        "expiration_date": datetime.now() + timedelta(days=30)
    },
    "user2@test.com": {
        "password": "testpass123", 
        "account_tier": AccountTier.PRO,
        "expiration_date": datetime.now() + timedelta(days=30)
    },
    "user3@test.com": {
        "password": "testpass123",
        "account_tier": AccountTier.PREMIUM,
        "expiration_date": datetime.now() + timedelta(days=30)
    }
}