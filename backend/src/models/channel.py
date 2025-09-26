"""
YouTube Channel model with validation.

This module defines the YouTube Channel entity for monitoring configuration,
video processing settings, and channel management per the data model specification.
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
import re


class DetectionMethod(str, Enum):
    """Methods for detecting new videos from YouTube channels."""
    YOUTUBE_API_V3 = "youtube_api_v3"
    RSS_FEED = "rss_feed"
    WEB_SCRAPING = "web_scraping"


class VideoFormat(str, Enum):
    """Supported video download formats."""
    MP4 = "mp4"
    WEBM = "webm"
    MKV = "mkv"
    AVI = "avi"
    BEST = "best"


class VideoProcessingConfig(BaseModel):
    """Configuration for video editing and processing operations."""
    
    # Duration-based processing (core requirements)
    repeat_short_videos: bool = Field(default=True, description="Auto-repeat videos < 30 seconds to 61s")
    slowdown_medium_videos: bool = Field(default=True, description="Slow down videos 30-60s to 61s")
    clip_long_videos: bool = Field(default=True, description="Clip videos > 5 minutes to 5 minutes")
    leave_normal_unchanged: bool = Field(default=True, description="Leave videos 60s-5min unchanged")
    
    # Advanced editing options
    add_line_overlay: bool = Field(default=False, description="Add horizontal line to center of video")
    line_color: str = Field(default="#FFFFFF", pattern=r"^#[0-9A-Fa-f]{6}$", description="Overlay line color (hex)")
    line_thickness: int = Field(default=2, ge=1, le=20, description="Overlay line thickness in pixels")
    
    interlace_effect: bool = Field(default=False, description="Apply interlacing effect")
    rotation_angle: int = Field(default=0, description="Video rotation degrees")
    blend_mode: Optional[str] = Field(default=None, description="Video blending effect type")
    
    # Overlay settings
    overlay_image_path: Optional[str] = Field(default=None, description="Path to overlay image file")
    overlay_position: str = Field(default="center", description="Overlay position")
    color_overlay: Optional[str] = Field(default=None, pattern=r"^#[0-9A-Fa-f]{8}$", description="RGBA color overlay")
    
    # Translation
    translation_enabled: bool = Field(default=False, description="Enable video translation")
    translation_target: Optional[str] = Field(default=None, min_length=2, max_length=5, description="Target language code")
    
    # Quality settings
    output_quality: str = Field(default="high", pattern="^(high|medium|low)$", description="Output quality preset")
    
    @validator('rotation_angle')
    def validate_rotation_angle(cls, v: int) -> int:
        """Validate rotation angle is one of the allowed values."""
        if v not in [0, 90, 180, 270]:
            raise ValueError("Rotation angle must be 0, 90, 180, or 270 degrees")
        return v
    
    @validator('overlay_position')
    def validate_overlay_position(cls, v: str) -> str:
        """Validate overlay position is one of the allowed values."""
        allowed_positions = ["top_left", "top_right", "center", "bottom_left", "bottom_right"]
        if v not in allowed_positions:
            raise ValueError(f"Overlay position must be one of: {allowed_positions}")
        return v


class TelegramConfig(BaseModel):
    """Configuration for Telegram notifications."""
    
    # Multiple chat/bot pairs supported
    notification_pairs: List[Dict[str, str]] = Field(default_factory=list, description="Chat ID and bot token pairs")
    
    # Notification preferences
    notify_on_video_detected: bool = Field(default=True, description="Send notification when new video detected")
    notify_on_download_complete: bool = Field(default=True, description="Send notification when download completes")
    notification_format: str = Field(default="detailed", pattern="^(basic|detailed)$", description="Notification detail level")
    
    # Status
    is_enabled: bool = Field(default=True, description="Telegram notifications enabled")
    last_notification_sent: Optional[datetime] = Field(default=None, description="Last notification timestamp")
    
    def add_notification_pair(self, chat_id: str, bot_token: str) -> None:
        """Add a new chat ID and bot token pair."""
        self.notification_pairs.append({
            "chat_id": chat_id,
            "bot_token": bot_token
        })
    
    def get_notification_message(self, event_type: str, video_data: Dict[str, Any]) -> str:
        """
        Generate formatted notification message.
        
        Args:
            event_type: Type of event ("video_detected" or "download_complete")
            video_data: Dictionary containing video information
            
        Returns:
            str: Formatted notification message
        """
        if event_type == "video_detected":
            return f"📺 New video detected from {video_data['channel_name']}: {video_data['title']}"
        
        elif event_type == "download_complete":
            if self.notification_format == "detailed":
                return (
                    f"✅ Download completed: {video_data['title']}\n"
                    f"Duration: {video_data['duration']}s\n"
                    f"Processing: {video_data['processing_applied']}\n"
                    f"Time: {video_data['download_time']}"
                )
            else:
                return f"✅ Download completed: {video_data['title']}"
        
        return f"YtDownloader notification: {event_type}"


class YouTubeChannel(BaseModel):
    """
    YouTube Channel entity for monitoring configuration.
    
    Represents monitored YouTube channels with processing configuration,
    validation rules, and state management per the data model specification.
    """
    
    # Identity
    channel_id: str = Field(..., min_length=1, description="YouTube channel identifier")
    user_id: str = Field(..., min_length=1, description="Owner user reference")
    channel_name: str = Field(..., min_length=1, max_length=100, description="Human-readable channel name")
    
    # Monitoring configuration
    detection_method: DetectionMethod = Field(default=DetectionMethod.YOUTUBE_API_V3, description="Video detection method")
    check_interval_minutes: int = Field(default=60, ge=1, le=1440, description="Minutes between checks")
    
    # Download configuration
    download_folder: str = Field(..., min_length=1, description="Local directory path for video storage")
    video_format: VideoFormat = Field(default=VideoFormat.MP4, description="Preferred download format")
    
    # Processing configuration
    processing_enabled: bool = Field(default=True, description="Enable video processing")
    video_editing_options: VideoProcessingConfig = Field(default_factory=VideoProcessingConfig, description="Video editing settings")
    
    # Notification configuration
    telegram_config: Optional[TelegramConfig] = Field(default=None, description="Telegram notification settings")
    
    # State tracking
    last_check: Optional[datetime] = Field(default=None, description="Most recent monitoring check timestamp")
    last_video_detected: Optional[str] = Field(default=None, description="Latest detected video ID")
    
    # Status
    is_active: bool = Field(default=True, description="Channel monitoring enabled/disabled status")
    created_at: datetime = Field(default_factory=datetime.now, description="Channel addition timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    
    class Config:
        """Pydantic configuration for the YouTubeChannel model."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
    
    def should_check_now(self) -> bool:
        """
        Determine if the channel should be checked for new videos now.
        
        Returns:
            bool: True if enough time has passed since last check
        """
        if not self.is_active:
            return False
        
        if self.last_check is None:
            return True
        
        next_check_time = self.last_check + timedelta(minutes=self.check_interval_minutes)
        return datetime.now() >= next_check_time
    
    def update_last_check(self, video_id: Optional[str] = None) -> None:
        """
        Update the last check timestamp and optionally the last detected video.
        
        Args:
            video_id: ID of the latest video detected (if any)
        """
        self.last_check = datetime.now()
        self.updated_at = datetime.now()
        
        if video_id:
            self.last_video_detected = video_id
    
    def is_new_video(self, video_id: str) -> bool:
        """
        Check if a video ID represents a new video for this channel.
        
        Args:
            video_id: YouTube video ID to check
            
        Returns:
            bool: True if this is a new video
        """
        return video_id != self.last_video_detected
    
    def get_next_check_time(self) -> Optional[datetime]:
        """
        Calculate when the next check should occur.
        
        Returns:
            Optional[datetime]: Next check time, or None if never checked
        """
        if self.last_check is None:
            return None
        
        return self.last_check + timedelta(minutes=self.check_interval_minutes)
    
    def to_firebase_dict(self) -> Dict[str, Any]:
        """
        Convert channel to Firebase-compatible dictionary.
        
        Returns:
            Dict[str, Any]: Firebase-compatible representation
        """
        data = self.dict()
        
        # Convert datetime objects to ISO strings for Firebase
        if self.last_check:
            data['last_check'] = self.last_check.isoformat()
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        
        return data
    
    @classmethod
    def from_firebase_dict(cls, data: Dict[str, Any]) -> 'YouTubeChannel':
        """
        Create YouTubeChannel instance from Firebase dictionary.
        
        Args:
            data: Firebase document data
            
        Returns:
            YouTubeChannel: Constructed channel instance
        """
        # Convert ISO strings back to datetime objects
        if data.get('last_check') and isinstance(data['last_check'], str):
            data['last_check'] = datetime.fromisoformat(data['last_check'])
        if isinstance(data.get('created_at'), str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if isinstance(data.get('updated_at'), str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        
        return cls(**data)
    
    @validator('channel_id')
    def validate_channel_id(cls, v: str) -> str:
        """Validate YouTube channel ID format."""
        # YouTube channel IDs typically start with UC and are 24 characters long
        if not re.match(r'^UC[a-zA-Z0-9_-]{22}$', v):
            # Also allow channel names for conversion later
            if not re.match(r'^[a-zA-Z0-9._-]+$', v):
                raise ValueError("Invalid YouTube channel ID or name format")
        return v
    
    @validator('check_interval_minutes')
    def validate_check_interval(cls, v: int) -> int:
        """Validate check interval is within reasonable bounds."""
        if v < 1:
            raise ValueError("Check interval must be at least 1 minute")
        if v > 1440:  # 24 hours
            raise ValueError("Check interval cannot exceed 1440 minutes (24 hours)")
        return v


class YouTubeChannelCreate(BaseModel):
    """Request model for creating a new YouTube channel monitoring configuration."""
    
    channel_name: str = Field(..., min_length=1, max_length=100, description="YouTube channel name")
    detection_method: DetectionMethod = Field(default=DetectionMethod.YOUTUBE_API_V3, description="Video detection method")
    check_interval_minutes: int = Field(default=60, ge=1, le=1440, description="Minutes between checks")
    download_folder: str = Field(..., min_length=1, description="Download directory path")
    video_format: VideoFormat = Field(default=VideoFormat.MP4, description="Video format")
    processing_enabled: bool = Field(default=True, description="Enable video processing")
    video_editing_options: Optional[VideoProcessingConfig] = Field(default=None, description="Video processing configuration")
    telegram_config: Optional[TelegramConfig] = Field(default=None, description="Telegram notification configuration")


class YouTubeChannelUpdate(BaseModel):
    """Request model for updating YouTube channel configuration."""
    
    channel_name: Optional[str] = Field(default=None, min_length=1, max_length=100, description="Channel name")
    detection_method: Optional[DetectionMethod] = Field(default=None, description="Detection method")
    check_interval_minutes: Optional[int] = Field(default=None, ge=1, le=1440, description="Check interval")
    download_folder: Optional[str] = Field(default=None, min_length=1, description="Download folder")
    video_format: Optional[VideoFormat] = Field(default=None, description="Video format")
    processing_enabled: Optional[bool] = Field(default=None, description="Processing enabled")
    video_editing_options: Optional[VideoProcessingConfig] = Field(default=None, description="Video processing config")
    telegram_config: Optional[TelegramConfig] = Field(default=None, description="Telegram config")
    is_active: Optional[bool] = Field(default=None, description="Active status")


class YouTubeChannelResponse(BaseModel):
    """Response model for YouTube channel data."""
    
    channel_id: str
    channel_name: str
    detection_method: str
    check_interval_minutes: int
    download_folder: str
    video_format: str
    processing_enabled: bool
    is_active: bool
    last_check: Optional[datetime]
    last_video_detected: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }