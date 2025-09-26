"""
Contract tests for POST /channels endpoint.

These tests validate the channel creation endpoint contract and MUST fail
before implementation exists. Tests verify request/response schemas,
status codes, and channel limit enforcement per the API contract.
"""

import pytest
from httpx import AsyncClient
from fastapi import status


class TestChannelsCreateContract:
    """Contract tests for POST /channels endpoint."""

    @pytest.mark.asyncio
    async def test_create_channel_success_response_schema(self, client: AsyncClient) -> None:
        """Test successful channel creation response matches contract schema."""
        # Arrange
        headers = {"Authorization": "Bearer valid_jwt_token"}
        channel_data = {
            "channel_name": "TechChannel",
            "detection_method": "youtube_api_v3",
            "check_interval_minutes": 60,
            "download_folder": "/home/user/Downloads",
            "video_format": "mp4",
            "processing_enabled": True,
            "video_editing_options": {
                "repeat_short_videos": True,
                "slowdown_medium_videos": True,
                "clip_long_videos": True
            }
        }
        
        # Act
        response = await client.post("/channels", json=channel_data, headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_201_CREATED
        response_json = response.json()
        
        # Verify response schema per contract
        assert "channel_id" in response_json
        assert "channel_name" in response_json
        assert "user_id" in response_json
        assert "created_at" in response_json
        
        # Verify data types
        assert isinstance(response_json["channel_id"], str)
        assert isinstance(response_json["channel_name"], str)
        assert response_json["channel_name"] == channel_data["channel_name"]

    @pytest.mark.asyncio
    async def test_create_channel_limit_exceeded_response_schema(self, client: AsyncClient) -> None:
        """Test channel limit exceeded response matches contract schema."""
        # Arrange - user at channel limit
        headers = {"Authorization": "Bearer basic_user_at_limit_jwt_token"}
        channel_data = {
            "channel_name": "ExtraChannel",
            "detection_method": "youtube_api_v3",
            "check_interval_minutes": 60,
            "download_folder": "/home/user/Downloads",
            "video_format": "mp4"
        }
        
        # Act
        response = await client.post("/channels", json=channel_data, headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_403_FORBIDDEN
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert "account_tier" in response_json
        assert "channel_limit" in response_json
        assert "current_channels" in response_json
        assert response_json["error"] == "channel_limit_exceeded"

    @pytest.mark.asyncio
    async def test_create_channel_validation_errors(self, client: AsyncClient) -> None:
        """Test channel creation request validation per contract."""
        # Arrange
        headers = {"Authorization": "Bearer valid_jwt_token"}
        
        # Test various validation scenarios
        invalid_requests = [
            {},  # Missing required fields
            {"channel_name": ""},  # Empty channel name
            {"channel_name": "Test", "check_interval_minutes": 0},  # Invalid interval
            {"channel_name": "Test", "check_interval_minutes": 1441},  # Interval too large
            {"channel_name": "Test", "video_format": "invalid"},  # Invalid format
        ]
        
        for invalid_request in invalid_requests:
            response = await client.post("/channels", json=invalid_request, headers=headers)
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.fixture
async def client() -> AsyncClient:
    """Create test client for API testing."""
    from src.main import app
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac