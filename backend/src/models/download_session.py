"""
Download Session model with state management.

This module defines the Download Session entity for tracking individual
video download and processing operations with state transitions and progress tracking.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List
from uuid import uuid4
from pydantic import BaseModel, Field, validator


class SessionStatus(str, Enum):
    """Download session status states."""
    PENDING = "pending"
    DOWNLOADING = "downloading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ProcessingOperation(str, Enum):
    """Video processing operations applied."""
    REPEAT = "repeat"
    SLOWDOWN = "slowdown"
    CLIP = "clip"
    OVERLAY = "overlay"
    ROTATE = "rotate"
    TRANSLATE = "translate"


class DownloadSession(BaseModel):
    """
    Download Session entity for tracking video operations.
    
    Tracks individual video download and processing operations with
    state management, progress tracking, and audit trail capabilities.
    """
    
    # Identity
    session_id: str = Field(default_factory=lambda: str(uuid4()), description="Unique session identifier")
    user_id: str = Field(..., min_length=1, description="Owner user reference")
    channel_id: str = Field(..., min_length=1, description="Source channel reference")
    
    # Video information
    video_id: str = Field(..., min_length=1, description="YouTube video ID")
    video_title: str = Field(..., min_length=1, description="Video title")
    video_url: str = Field(..., min_length=1, description="YouTube video URL")
    original_duration: float = Field(..., gt=0, description="Original video duration in seconds")
    
    # Processing status
    status: SessionStatus = Field(default=SessionStatus.PENDING, description="Current session status")
    download_progress: float = Field(default=0.0, ge=0.0, le=1.0, description="Download progress (0.0 to 1.0)")
    processing_progress: float = Field(default=0.0, ge=0.0, le=1.0, description="Processing progress (0.0 to 1.0)")
    
    # Results
    output_file_path: Optional[str] = Field(default=None, description="Path to processed video file")
    final_duration: Optional[float] = Field(default=None, gt=0, description="Final video duration after processing")
    processing_applied: List[ProcessingOperation] = Field(default_factory=list, description="List of applied processing operations")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now, description="Session creation time")
    started_at: Optional[datetime] = Field(default=None, description="Processing start time")
    completed_at: Optional[datetime] = Field(default=None, description="Completion time")
    
    # Configuration snapshot for audit trail
    processing_config: Dict[str, Any] = Field(default_factory=dict, description="Processing configuration snapshot")
    
    class Config:
        """Pydantic configuration for the DownloadSession model."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
    
    def is_in_progress(self) -> bool:
        """Check if the session is currently in progress."""
        return self.status in [SessionStatus.PENDING, SessionStatus.DOWNLOADING, SessionStatus.PROCESSING]
    
    def is_complete(self) -> bool:
        """Check if the session has completed (successfully or with failure)."""
        return self.status in [SessionStatus.COMPLETED, SessionStatus.FAILED, SessionStatus.CANCELLED]
    
    def get_total_progress(self) -> float:
        """Calculate combined download and processing progress."""
        # Weight download as 70% and processing as 30% of total progress
        return (self.download_progress * 0.7) + (self.processing_progress * 0.3)
    
    def start_processing(self) -> None:
        """Mark the session as started."""
        if self.status == SessionStatus.PENDING:
            self.status = SessionStatus.DOWNLOADING
            self.started_at = datetime.now()
    
    def update_download_progress(self, progress: float) -> None:
        """Update download progress."""
        self.download_progress = max(0.0, min(1.0, progress))
        if self.download_progress >= 1.0 and self.status == SessionStatus.DOWNLOADING:
            self.status = SessionStatus.PROCESSING
    
    def update_processing_progress(self, progress: float) -> None:
        """Update processing progress."""
        self.processing_progress = max(0.0, min(1.0, progress))
    
    def add_processing_operation(self, operation: ProcessingOperation) -> None:
        """Add a processing operation to the applied list."""
        if operation not in self.processing_applied:
            self.processing_applied.append(operation)
    
    def complete_successfully(self, output_path: str, final_duration: float) -> None:
        """Mark session as completed successfully."""
        self.status = SessionStatus.COMPLETED
        self.output_file_path = output_path
        self.final_duration = final_duration
        self.completed_at = datetime.now()
        self.download_progress = 1.0
        self.processing_progress = 1.0
    
    def fail_with_error(self, error_message: str) -> None:
        """Mark session as failed with error message."""
        self.status = SessionStatus.FAILED
        self.error_message = error_message
        self.completed_at = datetime.now()
    
    def cancel_session(self) -> None:
        """Cancel the session."""
        if self.is_in_progress():
            self.status = SessionStatus.CANCELLED
            self.completed_at = datetime.now()
    
    def get_duration_in_seconds(self) -> int:
        """Get the total session duration in seconds."""
        if not self.started_at:
            return 0
        
        end_time = self.completed_at or datetime.now()
        return int((end_time - self.started_at).total_seconds())
    
    def to_firebase_dict(self) -> Dict[str, Any]:
        """Convert session to Firebase-compatible dictionary."""
        data = self.dict()
        
        # Convert datetime objects to ISO strings for Firebase
        data['created_at'] = self.created_at.isoformat()
        if self.started_at:
            data['started_at'] = self.started_at.isoformat()
        if self.completed_at:
            data['completed_at'] = self.completed_at.isoformat()
        
        return data
    
    @classmethod
    def from_firebase_dict(cls, data: Dict[str, Any]) -> 'DownloadSession':
        """Create DownloadSession instance from Firebase dictionary."""
        # Convert ISO strings back to datetime objects
        if isinstance(data.get('created_at'), str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if data.get('started_at') and isinstance(data['started_at'], str):
            data['started_at'] = datetime.fromisoformat(data['started_at'])
        if data.get('completed_at') and isinstance(data['completed_at'], str):
            data['completed_at'] = datetime.fromisoformat(data['completed_at'])
        
        return cls(**data)


class DownloadSessionCreate(BaseModel):
    """Request model for creating a new download session."""
    
    channel_id: str = Field(..., min_length=1, description="Source channel ID")
    video_id: str = Field(..., min_length=1, description="YouTube video ID")
    video_title: str = Field(..., min_length=1, description="Video title")
    video_url: str = Field(..., min_length=1, description="YouTube video URL")
    original_duration: float = Field(..., gt=0, description="Original duration in seconds")
    processing_config: Dict[str, Any] = Field(default_factory=dict, description="Processing configuration")


class DownloadSessionResponse(BaseModel):
    """Response model for download session data."""
    
    session_id: str
    channel_id: str
    video_id: str
    video_title: str
    status: str
    download_progress: float
    processing_progress: float
    total_progress: float
    processing_applied: List[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }