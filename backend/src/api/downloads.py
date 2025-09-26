"""
Downloads API endpoints.

This module implements the download management endpoints
for video download sessions and status tracking.
"""

import logging
from typing import Annotated, List, Optional
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, status, Query
from pydantic import BaseModel, Field, HttpUrl

from .auth import get_current_user
from ..models.download_session import DownloadSession, SessionStatus


logger = logging.getLogger(__name__)

# Create router  
router = APIRouter(
    prefix="/downloads",
    tags=["Downloads"],
    dependencies=[Depends(get_current_user)],
    responses={
        401: {"description": "Authentication required"},
        403: {"description": "Download limit exceeded or access denied"}, 
        404: {"description": "Download session not found"},
        422: {"description": "Invalid video URL or parameters"},
        500: {"description": "Internal server error"}
    }
)


# Request/Response models
class CreateDownloadRequest(BaseModel):
    """Create download request model."""
    video_url: HttpUrl = Field(..., description="YouTube video URL to download")
    output_format: str = Field("mp4", description="Output format (mp4, mp3, etc.)")
    quality: str = Field("best", description="Video quality preference")
    output_path: Optional[str] = Field(None, description="Custom output directory")


class DownloadResponse(BaseModel):
    """Download response model."""
    session_id: str = Field(..., description="Unique download session ID")
    video_url: str = Field(..., description="YouTube video URL")
    title: Optional[str] = Field(None, description="Video title")
    duration: Optional[int] = Field(None, description="Video duration in seconds")
    status: str = Field(..., description="Download status")
    progress: float = Field(0.0, description="Download progress (0-100)")
    output_format: str = Field(..., description="Output format")
    quality: str = Field(..., description="Video quality")
    file_path: Optional[str] = Field(None, description="Output file path")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")
    completed_at: Optional[str] = Field(None, description="Completion timestamp")


class CreateDownloadResponse(BaseModel):
    """Create download response model."""
    success: bool = Field(True, description="Creation success status")
    download: DownloadResponse = Field(..., description="Created download session")
    message: str = Field("Download started successfully", description="Response message")


class ListDownloadsResponse(BaseModel):
    """List downloads response model."""
    downloads: List[DownloadResponse] = Field(..., description="List of download sessions")
    total: int = Field(..., description="Total number of downloads")


@router.post("", response_model=CreateDownloadResponse, status_code=201)
async def create_download(
    request: CreateDownloadRequest,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> CreateDownloadResponse:
    """
    Start a new video download session.
    
    This endpoint creates a new download session for the specified video URL
    and starts the download process in the background.
    
    Args:
        request: Download creation request with video URL and options
        current_user: Current authenticated user from JWT token
        
    Returns:
        CreateDownloadResponse: Created download session information
        
    Raises:
        HTTPException: If download creation fails
    """
    try:
        video_url = str(request.video_url)
        logger.info(f"Creating download for URL: {video_url}")
        
        # Create download session
        download = DownloadSession(
            session_id=f"dl_{hash(video_url + str(datetime.now())) % 1000000}",  # Simple hash for demo
            video_url=video_url,
            title="Sample Video Title",  # Would be fetched from YouTube API
            duration=300,  # 5 minutes
            status=SessionStatus.PENDING,
            progress=0.0,
            output_format=request.output_format,
            quality=request.quality,
            output_path=request.output_path,
            user_id=current_user["user_id"],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        logger.info(f"Download session created: {download.session_id}")
        
        # Convert to response format
        download_response = DownloadResponse(
            session_id=download.session_id,
            video_url=download.video_url,
            title=download.title,
            duration=download.duration,
            status=download.status.value,
            progress=download.progress,
            output_format=download.output_format,
            quality=download.quality,
            file_path=download.file_path,
            file_size=download.file_size,
            error_message=download.error_message,
            created_at=download.created_at.isoformat(),
            updated_at=download.updated_at.isoformat(),
            completed_at=download.completed_at.isoformat() if download.completed_at else None
        )
        
        return CreateDownloadResponse(
            success=True,
            download=download_response,
            message="Download started successfully"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid download request: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid download request: {e}"
        )
    except Exception as e:
        logger.error(f"Download creation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Download creation service error"
        )


@router.get("", response_model=ListDownloadsResponse, status_code=200)
async def list_downloads(
    current_user: Annotated[dict, Depends(get_current_user)],
    status_filter: Optional[str] = Query(None, description="Filter by download status"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Number of results to skip")
) -> ListDownloadsResponse:
    """
    List download sessions for the authenticated user.
    
    This endpoint returns all download sessions created by the user
    with optional filtering and pagination.
    
    Args:
        current_user: Current authenticated user from JWT token
        status_filter: Optional status filter
        limit: Maximum number of results
        offset: Number of results to skip
        
    Returns:
        ListDownloadsResponse: List of download sessions
    """
    try:
        logger.info(f"Listing downloads for user {current_user['user_id']}")
        
        # For now, return empty list
        # In full implementation, this would query the database with filters
        return ListDownloadsResponse(
            downloads=[],
            total=0
        )
        
    except Exception as e:
        logger.error(f"List downloads error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Download listing service error"
        )


@router.get("/{session_id}", response_model=DownloadResponse, status_code=200)
async def get_download(
    session_id: str,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> DownloadResponse:
    """
    Get specific download session details.
    
    Args:
        session_id: Download session ID to retrieve
        current_user: Current authenticated user from JWT token
        
    Returns:
        DownloadResponse: Download session information
        
    Raises:
        HTTPException: If download session not found
    """
    try:
        logger.info(f"Getting download {session_id} for user {current_user['user_id']}")
        
        # For now, return 404 as no downloads exist yet
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Download session not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get download error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Download retrieval service error"
        )


@router.delete("/{session_id}", status_code=204)
async def cancel_download(
    session_id: str,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> None:
    """
    Cancel a download session.
    
    Args:
        session_id: Download session ID to cancel
        current_user: Current authenticated user from JWT token
        
    Raises:
        HTTPException: If download session not found or cancellation fails
    """
    try:
        logger.info(f"Canceling download {session_id} for user {current_user['user_id']}")
        
        # For now, return 404 as no downloads exist yet
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Download session not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Cancel download error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Download cancellation service error"
        )


@router.post("/{session_id}/retry", response_model=DownloadResponse, status_code=200)
async def retry_download(
    session_id: str,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> DownloadResponse:
    """
    Retry a failed download session.
    
    Args:
        session_id: Download session ID to retry
        current_user: Current authenticated user from JWT token
        
    Returns:
        DownloadResponse: Updated download session information
        
    Raises:
        HTTPException: If download session not found or retry fails
    """
    try:
        logger.info(f"Retrying download {session_id} for user {current_user['user_id']}")
        
        # For now, return 404 as no downloads exist yet
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Download session not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Retry download error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Download retry service error"
        )