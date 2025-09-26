# Quickstart Guide: YtDownloader Desktop Application

## Overview
This quickstart guide demonstrates the core functionality of YtDownloader through step-by-step scenarios that validate the primary user stories and acceptance criteria.

## Prerequisites
- Python 3.11+ installed
- PySide6 desktop application running
- FastAPI backend server running
- Firebase Realtime Database configured
- FFmpeg installed for video processing
- Valid YouTube API key (for API detection method)
- Test Telegram bot configured

## Scenario 1: Initial User Authentication and Setup

### Step 1: First-Time Application Launch
1. **Action**: Launch YtDownloader desktop application
2. **Expected**: Login dialog appears requesting email and password
3. **Validation**: 
   - Login form displays with email/password fields
   - "Remember Device" checkbox present
   - Application startup time < 3 seconds (Performance Requirement)

### Step 2: User Authentication - Valid Login
1. **Action**: Enter valid credentials (email: `user1@test.com`, password: `test123`)
2. **Expected**: Successful login, main application window opens
3. **Validation**:
   - Main window displays with empty channel list
   - User profile shows account tier and expiration date
   - Status bar shows "Logged in as user1@test.com"

### Step 3: Account Tier Verification
1. **Action**: Check account status in profile menu
2. **Expected**: Display account tier (Basic/Pro/Premium) and days until expiration
3. **Validation**:
   - Profile dialog shows correct account tier
   - Expiration date is future date for active account
   - Account features match tier limitations

## Scenario 2: Single-Device Login Enforcement

### Step 4: Multi-Device Login Attempt
1. **Action**: Attempt login from second device with same credentials
2. **Expected**: Device conflict dialog appears
3. **Validation**:
   - Dialog shows "Account already logged in on another device"
   - Options: "Force logout other device" or "Cancel"
   - Current device ID displayed in conflict message

### Step 5: Force Logout Previous Device
1. **Action**: Select "Force logout other device" and confirm
2. **Expected**: Login succeeds, previous device session terminated
3. **Validation**:
   - New device successfully logged in
   - Previous device shows "Session expired" message
   - Database shows updated active_device_id

## Scenario 3: YouTube Channel Management

### Step 6: Add YouTube Channel
1. **Action**: Click "Add YouTube Channel" button in main window
2. **Expected**: Channel configuration dialog opens
3. **Validation**:
   - Dialog contains all required configuration fields
   - Channel name input field
   - Detection method dropdown (API v3, RSS Feed, Web Scraping)
   - Interval selection for API method
   - Folder picker for download location
   - Video format selection

### Step 7: Configure Channel Settings
1. **Action**: Fill channel configuration:
   - Channel Name: "Test Channel"
   - Detection Method: "YouTube API v3"
   - Check Interval: 15 minutes
   - Download Folder: "/Users/test/Downloads/YtDownloader"
   - Video Format: "mp4"
2. **Expected**: Form validates inputs and enables Accept button
3. **Validation**:
   - All fields accept valid input
   - Folder path validation works
   - Interval minimum 5 minutes enforced

### Step 8: Video Processing Configuration
1. **Action**: Configure video processing options:
   - Enable "Repeat videos < 30 seconds"
   - Enable "Slow down videos 30-60 seconds" (factor: 0.5x)
   - Enable "Clip videos > 5 minutes to 5 minutes"
   - Add line overlay in center (red color, 3px thickness)
2. **Expected**: Processing options saved with channel
3. **Validation**:
   - All processing toggles functional
   - Slowdown factor slider works (0.1 - 1.0 range)
   - Color picker for line overlay functional

### Step 9: Telegram Notification Setup
1. **Action**: Configure Telegram notifications:
   - Chat ID: "123456789"
   - Bot Token: "1234567890:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
   - Enable "Notify on new video detection"
   - Enable "Notify on download complete"
2. **Expected**: Telegram configuration saved
3. **Validation**:
   - Bot token format validation works
   - Chat ID accepts numeric input
   - Notification preferences saved correctly

### Step 10: Channel Name to ID Translation
1. **Action**: Click "Accept" button to add channel
2. **Expected**: Channel name resolved to YouTube channel ID automatically
3. **Validation**:
   - API call to YouTube successfully resolves channel name
   - Channel added to main window list with resolved ID
   - Channel appears in monitoring list immediately

## Scenario 4: Video Monitoring and Processing

### Step 11: Manual Video Check
1. **Action**: Double-click channel row, then click "Check Now" button
2. **Expected**: Manual check initiates, new videos detected (if available)
3. **Validation**:
   - Progress indicator shows during check
   - New videos appear in download queue
   - Status updates in real-time

### Step 12: Automatic Video Download - Short Video (<30s)
1. **Action**: Ensure test video < 30 seconds duration is available
2. **Expected**: Video downloads and repeats automatically
3. **Validation**:
   - Download progress bar appears
   - Original video downloaded to specified folder
   - Processed video created with repeat effect
   - File size larger than original (due to repetition)

### Step 13: Automatic Video Download - Medium Video (30-60s)
1. **Action**: Trigger download of video 30-60 seconds duration
2. **Expected**: Video downloads and slows down automatically
3. **Validation**:
   - Original video downloaded
   - Processed video has slower playback speed
   - Duration increased by slowdown factor (2x longer at 0.5x speed)
   - Line overlay added if configured

### Step 14: Automatic Video Download - Long Video (>5min)
1. **Action**: Trigger download of video > 5 minutes duration
2. **Expected**: Video downloads and clips to 5 minutes
3. **Validation**:
   - Original video downloaded completely
   - Processed video exactly 5 minutes duration
   - Quality maintained in clipped version
   - Processing time reasonable for file size

### Step 15: Video Processing Progress Monitoring
1. **Action**: Monitor download progress in UI during processing
2. **Expected**: Real-time progress updates displayed
3. **Validation**:
   - Progress bar shows download percentage
   - Processing stage indicators (download → process → complete)
   - Memory usage stays < 500MB during processing
   - UI remains responsive at 60fps

## Scenario 5: Telegram Notifications

### Step 16: New Video Detection Notification
1. **Action**: Wait for or trigger new video detection
2. **Expected**: Telegram notification sent when new video found
3. **Validation**:
   - Telegram bot sends message to configured chat
   - Message contains video title and channel name
   - Notification sent immediately upon detection

### Step 17: Download Complete Notification
1. **Action**: Wait for video processing to complete
2. **Expected**: Telegram notification sent when processing finished
3. **Validation**:
   - Completion notification includes processing details
   - File size and processing time included
   - Any applied effects mentioned in message

## Scenario 6: Channel Configuration Management

### Step 18: Edit Channel Configuration
1. **Action**: Double-click existing channel in main window list
2. **Expected**: Edit dialog opens with current settings populated
3. **Validation**:
   - All current settings displayed correctly
   - Same dialog as "Add Channel" with different title
   - Changes saved when Accept clicked

### Step 19: Disable/Enable Channel Monitoring
1. **Action**: Toggle "Active" checkbox in channel configuration
2. **Expected**: Channel monitoring starts/stops accordingly
3. **Validation**:
   - Inactive channels show different visual state in list
   - No new video checks performed for inactive channels
   - Can re-enable monitoring by toggling back

## Scenario 7: Account Expiration Handling

### Step 20: Account Expiration Simulation
1. **Action**: Simulate account expiration (modify expiration date in database)
2. **Expected**: Account extension dialog appears on next login
3. **Validation**:
   - Cannot access main functionality until renewal
   - Dialog shows expiration date and renewal options
   - Account tiers (Basic/Pro/Premium) displayed with pricing

### Step 21: Account Extension Flow
1. **Action**: Select account tier and simulate extension
2. **Expected**: Account renewed, full functionality restored
3. **Validation**:
   - New expiration date set in future
   - All monitoring functionality re-enabled
   - User redirected to main application window

## Performance Validation

### Step 22: Application Startup Performance
1. **Action**: Close and restart application multiple times
2. **Expected**: Startup consistently < 3 seconds
3. **Validation**:
   - Time from launch to login dialog < 1 second
   - Time from login to main window < 2 seconds
   - Cold start vs warm start performance acceptable

### Step 23: Memory Usage During Video Processing
1. **Action**: Process multiple videos simultaneously
2. **Expected**: Memory usage stays < 500MB
3. **Validation**:
   - Monitor memory usage during concurrent processing
   - No memory leaks during extended operation
   - Performance degrades gracefully under load

### Step 24: Database Query Performance
1. **Action**: Load channel list with many channels configured
2. **Expected**: Channel list loads < 200ms
3. **Validation**:
   - Large channel lists load quickly
   - Real-time updates don't cause UI lag
   - Firebase queries optimized for performance

## Error Handling Validation

### Step 25: Network Connectivity Issues
1. **Action**: Disconnect internet during video download
2. **Expected**: Graceful error handling with retry mechanisms
3. **Validation**:
   - Download pauses with network error message
   - Automatic retry when connection restored
   - No data corruption or partial files

### Step 26: Invalid YouTube URL/Channel
1. **Action**: Enter non-existent channel name in add dialog
2. **Expected**: User-friendly error message displayed
3. **Validation**:
   - Clear error message explaining issue
   - Suggests corrective action
   - Form remains in editable state for correction

### Step 27: Insufficient Storage Space
1. **Action**: Configure download folder with limited space
2. **Expected**: Appropriate error handling when space exhausted
3. **Validation**:
   - Pre-download space check if possible
   - Clear error message when download fails due to space
   - Partial downloads cleaned up automatically

## Success Criteria
- All scenarios complete successfully without crashes
- Performance requirements met consistently
- Error handling provides clear, actionable feedback
- UI remains responsive during all operations
- Data persistence works correctly across application restarts
- Cross-platform functionality verified on Windows/macOS/Linux