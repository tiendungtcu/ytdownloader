# Feature Specification: YtDownloader Desktop Application

**Feature Branch**: `001-develop-ytdownloader-a`  
**Created**: 2025-09-26  
**Status**: Draft  
**Input**: User description: "Develop Ytdownloader, a cross-platform desktop graphical user interface application for checking and downloading newest video from multiple Youtube channels then repeat the video if its duration less than 30 seconds, slowdown the video if its duration from 30 seconds to 60 seconds and clip the video to 5 minutes if its duration more than 5 minutes, otherwise keep the video as it is..."



## User Scenarios & Testing *(mandatory)*

### Primary User Story
A content creator wants to automatically monitor multiple YouTube channels for new video uploads, download them with specific processing rules (repeat short videos, slow down medium videos, clip long videos), and receive notifications via Telegram when new content is detected or processed.

### Acceptance Scenarios
1. **Given** user has logged into YtDownloader with valid credentials, **When** they click "Add YouTube Channel" and enter a channel name with processing preferences, **Then** the channel is added to the monitoring list and begins checking for new videos at the specified interval
2. **Given** a new video is detected from a monitored channel, **When** the video duration is less than 30 seconds, **Then** the system downloads and repeats the video automatically
3. **Given** a new video is detected with duration between 30-60 seconds, **When** the download completes, **Then** the system applies slowdown processing and saves to the specified folder
4. **Given** a new video is detected with duration over 5 minutes, **When** the download completes, **Then** the system clips the video to 5 minutes and applies any configured video editing options
5. **Given** user has configured Telegram notifications, **When** a new video is detected or downloaded, **Then** a notification is sent to the configured Telegram chat
6. **Given** user double-clicks a channel row in the main window, **When** the edit dialog opens, **Then** they can modify channel settings including interval, folder, format, and video editing options

### Edge Cases
- What happens when YouTube API rate limits are reached during channel monitoring?
- How does system handle network connectivity issues during video download?
- What occurs when user account expires during active video processing?
- How does system behave when target download folder becomes unavailable or full?
- What happens when multiple devices attempt to login with the same account simultaneously?

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST provide cross-platform desktop GUI application supporting Windows, macOS, and Linux
- **FR-002**: System MUST authenticate users via email and password with predefined user accounts
- **FR-003**: System MUST enforce single-device login per user account with logout confirmation dialog
- **FR-004**: System MUST support three user account tiers with 30-day expiration: Basic (up to 5 channels), Pro (up to 10 channels), Premium (up to 20 channels)
- **FR-005**: System MUST display account extension dialog when user account expires
- **FR-006**: System MUST provide "Add YouTube Channel" dialog with channel name input and configuration options
- **FR-007**: System MUST translate YouTube channel names to channel IDs automatically
- **FR-008**: System MUST support multiple video detection methods including YouTube API v3 with user-configurable intervals (1-1440 minutes)
- **FR-009**: System MUST allow users to configure download folder, video format, and processing options per channel
- **FR-010**: System MUST provide video editing options including line overlay, interlacing, rotation, blending, color/image overlay, and translation
- **FR-011**: System MUST automatically repeat videos shorter than 30 seconds until total duration reaches exactly 61 seconds
- **FR-012**: System MUST automatically slow down videos between 30-60 seconds to exactly 61 seconds duration (speed factor = original_duration / 61)
- **FR-013**: System MUST automatically clip videos longer than 5 minutes to 5-minute duration
- **FR-014**: System MUST leave videos between 60 seconds and 5 minutes unchanged
- **FR-015**: System MUST support multiple Telegram chat ID and bot token pairs for notifications
- **FR-016**: System MUST send detailed Telegram notifications when new videos are detected including video title and channel name
- **FR-017**: System MUST send detailed Telegram notifications when video downloads complete including title, duration, processing applied, and download time
- **FR-018**: System MUST support cookie file uploads for YouTube video downloading
- **FR-019**: System MUST display monitored channels in a main window list with channel ID, interval, and options
- **FR-020**: System MUST allow double-click editing of channel configurations via same dialog as adding
- **FR-021**: System MUST persist user settings and channel configurations between sessions
- **FR-022**: System MUST process only the single most recent video per channel during each monitoring cycle

## Clarifications

### Session 2025-09-26
- Q: How should the three account tiers (Basic, Pro, Premium) be distributed and what are their specific channel limits and expiration timeframes? → A: Basic package: can add and edit up to 5 youtube channels, Pro package: can add and edit up to 10 youtube channel, Premium package: can add and edit upto 20 youtube channels. All packages should be expired in 30 days
- Q: What slowdown multiplier should be applied to videos between 30-60 seconds? → A: equal duration/61, slowdown to ensure video duration = 61 second
- Q: For videos shorter than 30 seconds that need to be repeated, how should the repetition work to achieve the desired final duration? → A: Repeat until exactly 61 seconds total duration (matching slowdown target)
- Q: What should be the available interval options for checking YouTube channels for new videos? → A: User-defined: Any value in minutes (1-1440 range)
- Q: When the system detects a new video from a monitored channel, should it process ALL new videos found or only the most recent one per check cycle? → A: Process only the single most recent video per channel
- Q: What information should be included in the Telegram notification messages? → A: Detailed: Include video title, duration, processing applied, and download time

### Key Entities *(include if feature involves data)*
- **User Account**: Represents authenticated user with email, password, account tier (Basic: 5 channels/Pro: 10 channels/Premium: 20 channels), and 30-day expiration date
- **YouTube Channel**: Represents monitored channel with channel ID, name, detection method, check interval, and processing settings  
- **Video Processing Config**: Represents video editing options including overlay, effects, format, and output folder settings
- **Telegram Configuration**: Represents notification settings with chat ID and bot token pairs
- **Download Session**: Represents individual video download with source channel, processing status, and completion state

## Execution Status
*Updated by main() during processing*

- [x] User description parsed
- [x] Key concepts extracted
- [x] Ambiguities marked
- [x] User scenarios defined
- [x] Requirements generated
- [x] Entities identified
- [x] Review checklist passed
