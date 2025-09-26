# Video Downloads API Contracts

## GET /downloads
**Description**: Get download history and active sessions for user

### Headers
```
Authorization: Bearer jwt_token_string
```

### Query Parameters
- `status` (optional): Filter by status ("pending", "downloading", "processing", "completed", "failed")
- `channel_id` (optional): Filter by specific channel
- `limit` (optional): Number of results (default: 50, max: 100)
- `offset` (optional): Pagination offset (default: 0)

### Response 200 - Success
```json
{
  "downloads": [
    {
      "session_id": "session_abc123",
      "channel_id": "UC_x5XG1OV2P6uZZ5FSM9Ttw",
      "video_id": "dQw4w9WgXcQ", 
      "video_url": "https://youtube.com/watch?v=dQw4w9WgXcQ",
      "video_title": "Never Gonna Give You Up",
      "video_duration": 213,
      "status": "completed",
      "progress_percentage": 100.0,
      "started_at": "2024-09-26T10:15:00Z",
      "completed_at": "2024-09-26T10:18:00Z",
      "file_size_mb": 25.6,
      "original_file_path": "/Users/user/Videos/original.mp4",
      "processed_file_path": "/Users/user/Videos/processed.mp4",
      "processing_applied": ["slowdown", "line_overlay"]
    }
  ],
  "total_count": 1,
  "active_downloads": 0
}
```

## GET /downloads/{session_id}
**Description**: Get specific download session details

### Headers
```
Authorization: Bearer jwt_token_string
```

### Response 200 - Success
```json
{
  "session_id": "session_abc123",
  "channel_id": "UC_x5XG1OV2P6uZZ5FSM9Ttw",
  "video_id": "dQw4w9WgXcQ",
  "video_url": "https://youtube.com/watch?v=dQw4w9WgXcQ", 
  "video_title": "Never Gonna Give You Up",
  "video_duration": 213,
  "status": "downloading",
  "progress_percentage": 45.2,
  "started_at": "2024-09-26T10:15:00Z",
  "error_message": null,
  "processing_log": [
    {
      "timestamp": "2024-09-26T10:15:00Z",
      "stage": "download_start",
      "message": "Starting video download"
    },
    {
      "timestamp": "2024-09-26T10:15:30Z", 
      "stage": "download_progress",
      "message": "Downloaded 45.2% (11.5MB / 25.4MB)"
    }
  ]
}
```

### Response 404 - Not Found
```json
{
  "error": "session_not_found",
  "message": "Download session not found or not owned by user"
}
```

## POST /downloads/{session_id}/cancel
**Description**: Cancel active download session

### Headers
```
Authorization: Bearer jwt_token_string
```

### Response 200 - Success
```json
{
  "message": "Download session cancelled successfully",
  "session_id": "session_abc123"
}
```

### Response 400 - Cannot Cancel
```json
{
  "error": "cannot_cancel",
  "message": "Cannot cancel completed or failed download session",
  "current_status": "completed"
}
```

## DELETE /downloads/{session_id}
**Description**: Delete download session and associated files

### Headers
```
Authorization: Bearer jwt_token_string
```

### Query Parameters
- `delete_files` (optional): Whether to delete video files (default: false)

### Response 200 - Success
```json
{
  "message": "Download session deleted successfully",
  "files_deleted": true
}
```

## GET /downloads/stats
**Description**: Get download statistics for user

### Headers
```
Authorization: Bearer jwt_token_string
```

### Response 200 - Success
```json
{
  "total_downloads": 156,
  "completed_downloads": 142,
  "failed_downloads": 8,
  "active_downloads": 2,
  "total_size_gb": 12.7,
  "average_processing_time_seconds": 45.3,
  "channels_monitored": 8,
  "downloads_today": 3,
  "downloads_this_week": 21,
  "downloads_this_month": 87
}
```

## WebSocket /downloads/live
**Description**: Real-time updates for download progress

### Connection
```
ws://api.example.com/downloads/live?token=jwt_token_string
```

### Messages Received
```json
{
  "type": "progress_update",
  "session_id": "session_abc123",
  "progress_percentage": 67.5,
  "stage": "downloading",
  "bytes_downloaded": 17234567,
  "total_bytes": 25567890,
  "download_speed_kbps": 1250.5,
  "eta_seconds": 120
}
```

```json
{
  "type": "session_complete",
  "session_id": "session_abc123", 
  "status": "completed",
  "final_file_path": "/Users/user/Videos/processed.mp4",
  "processing_applied": ["clip_to_5min", "add_overlay"],
  "total_time_seconds": 180
}
```

```json
{
  "type": "session_error",
  "session_id": "session_abc123",
  "status": "failed", 
  "error_code": "youtube_unavailable",
  "error_message": "Video is private or unavailable"
}
```