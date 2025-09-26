# YouTube Channels API Contracts

## GET /channels
**Description**: Get all monitored channels for authenticated user

### Headers
```
Authorization: Bearer jwt_token_string
```

### Response 200 - Success
```json
{
  "channels": [
    {
      "channel_id": "UC_x5XG1OV2P6uZZ5FSM9Ttw",
      "channel_name": "Example Channel",
      "detection_method": "api_v3",
      "check_interval": 15,
      "download_folder": "/Users/user/Videos/YtDownloader/ExampleChannel",
      "video_format": "mp4",
      "is_active": true,
      "last_check": "2024-09-26T10:00:00Z",
      "last_video_id": "dQw4w9WgXcQ",
      "created_at": "2024-09-01T12:00:00Z"
    }
  ],
  "total_count": 1
}
```

## POST /channels
**Description**: Add new YouTube channel for monitoring

### Headers
```
Authorization: Bearer jwt_token_string
```

### Request
```json
{
  "channel_name": "Example Channel Name",
  "detection_method": "api_v3",
  "check_interval": 15,
  "download_folder": "/Users/user/Videos/YtDownloader",
  "video_format": "mp4",
  "processing_config": {
    "repeat_short_videos": true,
    "slowdown_medium_videos": true,
    "clip_long_videos": true,
    "slowdown_factor": 0.5,
    "add_line_overlay": false,
    "interlace_effect": false,
    "rotation_angle": 0
  },
  "telegram_config": {
    "chat_id": "123456789",
    "bot_token": "bot123:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
    "notify_on_detection": true,
    "notify_on_download_complete": true
  }
}
```

### Response 201 - Created
```json
{
  "channel_id": "UC_x5XG1OV2P6uZZ5FSM9Ttw",
  "channel_name": "Example Channel",
  "message": "Channel added successfully"
}
```

### Response 400 - Invalid Channel
```json
{
  "error": "invalid_channel",
  "message": "Could not resolve channel name to valid YouTube channel ID"
}
```

### Response 409 - Channel Already Exists
```json
{
  "error": "channel_exists",
  "message": "Channel is already being monitored",
  "existing_channel_id": "UC_x5XG1OV2P6uZZ5FSM9Ttw"
}
```

## PUT /channels/{channel_id}
**Description**: Update existing channel configuration

### Headers
```
Authorization: Bearer jwt_token_string
```

### Request
```json
{
  "detection_method": "api_v3",
  "check_interval": 30,
  "download_folder": "/Users/user/Videos/UpdatedFolder",
  "video_format": "webm",
  "processing_config": {
    "repeat_short_videos": false,
    "slowdown_medium_videos": true,
    "clip_long_videos": true,
    "slowdown_factor": 0.75
  },
  "is_active": true
}
```

### Response 200 - Success
```json
{
  "channel_id": "UC_x5XG1OV2P6uZZ5FSM9Ttw",
  "message": "Channel configuration updated successfully"
}
```

### Response 404 - Not Found
```json
{
  "error": "channel_not_found",
  "message": "Channel not found or not owned by user"
}
```

## DELETE /channels/{channel_id}
**Description**: Remove channel from monitoring

### Headers
```
Authorization: Bearer jwt_token_string
```

### Response 200 - Success
```json
{
  "message": "Channel removed successfully"
}
```

### Response 404 - Not Found
```json
{
  "error": "channel_not_found", 
  "message": "Channel not found or not owned by user"
}
```

## POST /channels/{channel_id}/check
**Description**: Manually trigger check for new videos

### Headers
```
Authorization: Bearer jwt_token_string
```

### Response 200 - Success
```json
{
  "message": "Check initiated successfully",
  "new_videos_found": 2,
  "download_sessions": [
    "session_abc123",
    "session_def456"
  ]
}
```

### Response 429 - Rate Limited
```json
{
  "error": "rate_limited",
  "message": "Manual check rate limit exceeded. Try again in 5 minutes.",
  "retry_after": 300
}
```