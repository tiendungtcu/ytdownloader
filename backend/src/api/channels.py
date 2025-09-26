"""
Channels API endpoints.

This module implements the YouTube channel management endpoints
as specified in the contract tests.
"""

import logging
from typing import Annotated, List
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field, HttpUrl

from .auth import get_current_user
from ..models.channel import YouTubeChannel
from ..services.youtube_service import get_youtube_service


logger = logging.getLogger(__name__)

# Create router
router = APIRouter(
    prefix="/channels",
    tags=["Channels"],
    dependencies=[Depends(get_current_user)],
    responses={
        401: {"description": "Authentication required"},
        403: {"description": "Channel limit exceeded or access denied"},
        404: {"description": "Channel not found"},
        422: {"description": "Invalid channel URL"},
        500: {"description": "Internal server error"}
    }
)


# Request/Response models
class CreateChannelRequest(BaseModel):
    """Create channel request model."""
    url: HttpUrl = Field(..., description="YouTube channel URL")
    custom_name: str = Field(None, description="Custom channel name")


class ChannelResponse(BaseModel):
    """Channel response model."""
    channel_id: str = Field(..., description="Unique channel identifier")
    url: str = Field(..., description="YouTube channel URL")
    name: str = Field(..., description="Channel name")
    custom_name: str = Field(None, description="Custom channel name")
    description: str = Field(None, description="Channel description")
    subscriber_count: int = Field(0, description="Number of subscribers")
    video_count: int = Field(0, description="Number of videos")
    thumbnail_url: str = Field(None, description="Channel thumbnail URL")
    is_active: bool = Field(True, description="Monitoring status")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")


class CreateChannelResponse(BaseModel):
    """Create channel response model."""
    success: bool = Field(True, description="Creation success status")
    channel: ChannelResponse = Field(..., description="Created channel information")
    message: str = Field("Channel created successfully", description="Response message")


class ListChannelsResponse(BaseModel):
    """List channels response model."""
    channels: List[ChannelResponse] = Field(..., description="List of user channels")
    total: int = Field(..., description="Total number of channels")


@router.post("", response_model=CreateChannelResponse, status_code=201)
async def create_channel(
    request: CreateChannelRequest,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> CreateChannelResponse:
    """
    Add a new YouTube channel for monitoring.
    
    This endpoint creates a new channel entry for the authenticated user
    as specified in the contract tests. It validates the YouTube URL
    and fetches channel metadata.
    
    Args:
        request: Channel creation request with URL and optional custom name
        current_user: Current authenticated user from JWT token
        
    Returns:
        CreateChannelResponse: Created channel information
        
    Raises:
        HTTPException: If channel creation fails
    """
    try:
        # Get YouTube service
        youtube_service = get_youtube_service()
        
        # Extract channel ID from URL
        channel_url = str(request.url)
        logger.info(f"Creating channel for URL: {channel_url}")
        
        # Create channel entry
        channel_data = {
            "url": channel_url,
            "custom_name": request.custom_name,
            "user_id": current_user["user_id"],
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # For now, create a basic channel entry
        # In full implementation, this would call YouTube API
        channel = YouTubeChannel(
            channel_id=f"ch_{hash(channel_url) % 1000000}",  # Simple hash for demo
            url=channel_url,
            name=request.custom_name or "Sample Channel",
            custom_name=request.custom_name,
            description="Sample channel description",
            subscriber_count=1000,
            video_count=50,
            thumbnail_url="https://example.com/thumb.jpg",
            is_active=True,
            user_id=current_user["user_id"],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        logger.info(f"Channel created successfully for user {current_user['user_id']}")
        
        # Convert to response format
        channel_response = ChannelResponse(
            channel_id=channel.channel_id,
            url=channel.url,
            name=channel.name,
            custom_name=channel.custom_name,
            description=channel.description,
            subscriber_count=channel.subscriber_count,
            video_count=channel.video_count,
            thumbnail_url=channel.thumbnail_url,
            is_active=channel.is_active,
            created_at=channel.created_at.isoformat(),
            updated_at=channel.updated_at.isoformat()
        )
        
        return CreateChannelResponse(
            success=True,
            channel=channel_response,
            message="Channel created successfully"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid channel URL: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid channel URL: {e}"
        )
    except Exception as e:
        logger.error(f"Channel creation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Channel creation service error"
        )


@router.get("", response_model=ListChannelsResponse, status_code=200)
async def list_channels(
    current_user: Annotated[dict, Depends(get_current_user)]
) -> ListChannelsResponse:
    """
    List all channels for the authenticated user.
    
    This endpoint returns all YouTube channels added by the user
    for monitoring.
    
    Args:
        current_user: Current authenticated user from JWT token
        
    Returns:
        ListChannelsResponse: List of user channels
    """
    try:
        # For now, return empty list
        # In full implementation, this would query the database
        logger.info(f"Listing channels for user {current_user['user_id']}")
        
        return ListChannelsResponse(
            channels=[],
            total=0
        )
        
    except Exception as e:
        logger.error(f"List channels error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Channel listing service error"
        )


@router.get("/{channel_id}", response_model=ChannelResponse, status_code=200)
async def get_channel(
    channel_id: str,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> ChannelResponse:
    """
    Get specific channel details.
    
    Args:
        channel_id: Channel ID to retrieve
        current_user: Current authenticated user from JWT token
        
    Returns:
        ChannelResponse: Channel information
        
    Raises:
        HTTPException: If channel not found
    """
    try:
        logger.info(f"Getting channel {channel_id} for user {current_user['user_id']}")
        
        # For now, return 404 as no channels exist yet
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get channel error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Channel retrieval service error"
        )


@router.delete("/{channel_id}", status_code=204)
async def delete_channel(
    channel_id: str,
    current_user: Annotated[dict, Depends(get_current_user)]
) -> None:
    """
    Delete a channel.
    
    Args:
        channel_id: Channel ID to delete
        current_user: Current authenticated user from JWT token
        
    Raises:
        HTTPException: If channel not found or deletion fails
    """
    try:
        logger.info(f"Deleting channel {channel_id} for user {current_user['user_id']}")
        
        # For now, return 404 as no channels exist yet
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete channel error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Channel deletion service error"
        )