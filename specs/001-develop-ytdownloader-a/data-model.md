# Data Model: YtDownloader Desktop Application

## Overview
Data entities and relationships for YouTube video monitoring, processing, and user management system.

## Core Entities

### User Account
Represents authenticated users with account tier management and device session tracking.

**Fields**:
- `user_id: str` - Unique Firebase Authentication ID (Primary Key)
- `email: str` - User's email address for authentication
- `account_tier: str` - Subscription level: "Basic" | "Pro" | "Premium"
- `expiration_date: datetime` - Account expiry date for subscription management
- `created_at: datetime` - Account creation timestamp
- `last_login: datetime` - Most recent login timestamp
- `active_device_id: str | None` - Currently logged-in device identifier
- `settings: UserSettings` - User preference configuration

**Validation Rules**:
- Email must be valid format and unique across system
- Account tier must be one of predefined values
- Expiration date must be future date for active accounts
- Device ID enforces single-device login policy

**State Transitions**:
- Active → Expired (when current_date >= expiration_date)
- Expired → Active (upon subscription renewal)
- Single device → Multi-device conflict (login attempt from new device)

### YouTube Channel
Represents monitored YouTube channels with configuration settings.

**Fields**:
- `channel_id: str` - YouTube channel identifier (Primary Key)
- `user_id: str` - Owner user reference (Foreign Key to User Account)
- `channel_name: str` - Human-readable channel name
- `detection_method: str` - "api_v3" | "rss_feed" | "web_scraping"
- `check_interval: int` - Minutes between new video checks
- `download_folder: str` - Local directory path for video storage
- `video_format: str` - Preferred download format (mp4, webm, etc.)
- `processing_config: VideoProcessingConfig` - Video editing settings
- `telegram_config: TelegramConfig | None` - Notification settings
- `last_check: datetime | None` - Most recent monitoring check timestamp
- `last_video_id: str | None` - Latest detected video for incremental checks
- `is_active: bool` - Channel monitoring enabled/disabled status
- `created_at: datetime` - Channel addition timestamp

**Validation Rules**:
- Channel ID must be valid YouTube format
- Check interval must be >= 5 minutes (API rate limiting)
- Download folder must be accessible local path
- Detection method determines available configuration options

**Relationships**:
- Many-to-One with User Account (user can have multiple channels)
- One-to-One embedded with VideoProcessingConfig
- One-to-One embedded with TelegramConfig

### Video Processing Config
Configuration for video editing and processing operations.

**Fields**:
- `repeat_short_videos: bool` - Auto-repeat videos < 30 seconds
- `slowdown_medium_videos: bool` - Slow down videos 30-60 seconds  
- `clip_long_videos: bool` - Clip videos > 5 minutes to 5 minutes
- `slowdown_factor: float` - Speed reduction multiplier (0.1 - 1.0)
- `add_line_overlay: bool` - Add horizontal line to center of video
- `line_color: str` - Overlay line color (hex format)
- `line_thickness: int` - Overlay line thickness in pixels
- `interlace_effect: bool` - Apply interlacing effect
- `rotation_angle: int` - Video rotation (0, 90, 180, 270 degrees)
- `blend_mode: str` - Video blending effect type
- `overlay_image_path: str | None` - Path to overlay image file
- `overlay_position: str` - "top_left" | "top_right" | "center" | "bottom_left" | "bottom_right"
- `color_overlay: str | None` - Semi-transparent color overlay (RGBA hex)
- `translation_target: str | None` - Target language for video translation
- `output_quality: str` - "high" | "medium" | "low" quality preset

**Validation Rules**:
- Slowdown factor must be between 0.1 and 1.0
- Rotation angle must be multiple of 90 degrees
- Color values must be valid hex format
- Overlay image path must exist if specified
- Translation target must be supported language code

### Telegram Configuration
Settings for Telegram bot notifications per channel.

**Fields**:
- `chat_id: str` - Telegram chat identifier for notifications
- `bot_token: str` - Telegram bot authentication token
- `notify_on_detection: bool` - Send notification when new video found
- `notify_on_download_start: bool` - Send notification when download begins
- `notify_on_download_complete: bool` - Send notification when processing done
- `notify_on_error: bool` - Send notification on processing errors
- `custom_message_template: str | None` - Custom notification message format

**Validation Rules**:
- Chat ID must be valid Telegram format
- Bot token must be valid Telegram bot token format
- At least one notification type must be enabled
- Custom message template must contain required placeholders

### Download Session
Represents individual video download and processing operations.

**Fields**:
- `session_id: str` - Unique session identifier (Primary Key)
- `channel_id: str` - Source channel reference (Foreign Key)
- `video_id: str` - YouTube video identifier
- `video_url: str` - Full YouTube video URL
- `video_title: str` - Video title from YouTube metadata
- `video_duration: int` - Video duration in seconds
- `original_file_path: str | None` - Downloaded video file location
- `processed_file_path: str | None` - Final processed video location
- `status: str` - "pending" | "downloading" | "processing" | "completed" | "failed"
- `progress_percentage: float` - Download/processing progress (0.0 - 100.0)
- `error_message: str | None` - Error details if status is "failed"
- `started_at: datetime` - Session start timestamp
- `completed_at: datetime | None` - Session completion timestamp
- `file_size_mb: float | None` - Final file size in megabytes
- `processing_applied: List[str]` - List of applied processing operations

**Validation Rules**:
- Video ID must be valid YouTube format
- Status must be one of predefined values
- Progress percentage must be 0.0-100.0 range
- File paths must be accessible if status is completed
- Completed timestamp required when status is "completed"

**State Transitions**:
- pending → downloading → processing → completed
- Any state → failed (with error_message)
- Progress updates throughout downloading and processing

## Relationships Diagram

```
User Account (1) ←→ (N) YouTube Channel
    ↓
YouTube Channel (1) ←→ (1) Video Processing Config
    ↓
YouTube Channel (1) ←→ (1) Telegram Configuration  
    ↓
YouTube Channel (1) ←→ (N) Download Session
```

## Data Storage Strategy

### Firebase Realtime Database Structure
```json
{
  "users": {
    "{user_id}": {
      "email": "user@example.com",
      "account_tier": "Pro",
      "expiration_date": "2024-12-31T23:59:59Z",
      "created_at": "2024-01-01T00:00:00Z",
      "last_login": "2024-09-26T10:30:00Z",
      "active_device_id": "device_abc123",
      "settings": {
        "auto_start_monitoring": true,
        "notification_sound": true,
        "theme": "dark"
      }
    }
  },
  "channels": {
    "{channel_id}": {
      "user_id": "user_123",
      "channel_name": "Example Channel",
      "detection_method": "api_v3",
      "check_interval": 15,
      "download_folder": "/Users/user/Videos/YtDownloader",
      "video_format": "mp4",
      "processing_config": { /* VideoProcessingConfig */ },
      "telegram_config": { /* TelegramConfig */ },
      "last_check": "2024-09-26T10:00:00Z",
      "last_video_id": "dQw4w9WgXcQ",
      "is_active": true,
      "created_at": "2024-09-01T12:00:00Z"
    }
  },
  "download_sessions": {
    "{session_id}": {
      "channel_id": "channel_456", 
      "video_id": "dQw4w9WgXcQ",
      "video_url": "https://youtube.com/watch?v=dQw4w9WgXcQ",
      "video_title": "Example Video Title",
      "video_duration": 180,
      "status": "completed",
      "progress_percentage": 100.0,
      "started_at": "2024-09-26T10:15:00Z",
      "completed_at": "2024-09-26T10:18:00Z",
      "file_size_mb": 25.6,
      "processing_applied": ["slowdown", "line_overlay"]
    }
  }
}
```

### Local File System
- **Video Files**: Stored in user-configured directories per channel
- **Temporary Files**: System temp directory during processing
- **Configuration Cache**: Local cache of user/channel settings for offline access
- **Log Files**: Application logs for debugging and monitoring

## Data Access Patterns

### Read Operations
- **User Authentication**: Frequent reads of user profile and settings
- **Channel Monitoring**: Periodic reads of channel configurations for background tasks
- **Download History**: User-initiated reads of download session history
- **Real-time Updates**: Live monitoring of download progress and status

### Write Operations  
- **User Login/Logout**: Updates to device tracking and login timestamps
- **Channel Configuration**: User modifications to monitoring settings
- **Download Progress**: Frequent updates during video processing
- **Session Completion**: Final updates when processing completes

### Caching Strategy
- **Local Cache**: Channel configurations cached locally for offline monitoring
- **Firebase Caching**: Built-in Firebase offline persistence for user data
- **File Metadata**: Local database for processed video file information
- **API Rate Limiting**: Cache YouTube API responses to respect quotas

## Security Considerations

### Data Protection
- **Encryption**: Sensitive fields (bot tokens, API keys) encrypted at rest
- **Access Control**: Firebase security rules enforce user data isolation
- **Input Sanitization**: All user inputs validated before database storage
- **Audit Trail**: User actions logged for security monitoring

### Privacy Compliance
- **Data Minimization**: Only necessary user data collected and stored
- **User Control**: Users can delete their data and export configurations
- **Retention Policy**: Automatic cleanup of old download sessions
- **Anonymization**: Error logs scrubbed of personal information