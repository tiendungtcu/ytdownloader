"""
Contract tests for GET /auth/status endpoint.

These tests validate the authentication status endpoint contract and MUST fail
before implementation exists. Tests verify response schemas, status codes,
and authentication requirements per the API contract.
"""

import pytest
from httpx import AsyncClient
from fastapi import status


class TestAuthStatusContract:
    """Contract tests for GET /auth/status endpoint."""

    @pytest.mark.asyncio
    async def test_status_success_response_schema(self, client: AsyncClient) -> None:
        """Test successful status check response matches contract schema."""
        # Arrange - valid auth token
        headers = {"Authorization": "Bearer valid_jwt_token"}
        
        # Act
        response = await client.get("/auth/status", headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_json = response.json()
        
        # Verify response schema per contract
        assert "user_id" in response_json
        assert "account_tier" in response_json
        assert "expiration_date" in response_json
        assert "is_expired" in response_json
        assert "days_remaining" in response_json
        assert "active_device_id" in response_json
        
        # Verify data types
        assert isinstance(response_json["user_id"], str)
        assert isinstance(response_json["account_tier"], str)
        assert isinstance(response_json["expiration_date"], str)
        assert isinstance(response_json["is_expired"], bool)
        assert isinstance(response_json["days_remaining"], int)
        assert isinstance(response_json["active_device_id"], str)
        
        # Verify account tier is valid
        assert response_json["account_tier"] in ["Basic", "Pro", "Premium"]

    @pytest.mark.asyncio
    async def test_status_unauthorized_response_schema(self, client: AsyncClient) -> None:
        """Test status check without authentication matches contract schema."""
        # Act - no auth header
        response = await client.get("/auth/status")
        
        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert response_json["error"] == "unauthorized"

    @pytest.mark.asyncio
    async def test_status_invalid_token_response_schema(self, client: AsyncClient) -> None:
        """Test status check with invalid token matches contract schema."""
        # Arrange - invalid auth token
        headers = {"Authorization": "Bearer invalid_jwt_token"}
        
        # Act
        response = await client.get("/auth/status", headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert response_json["error"] == "invalid_token"

    @pytest.mark.asyncio
    async def test_status_expired_account_response_schema(self, client: AsyncClient) -> None:
        """Test status check for expired account matches contract schema."""
        # Arrange - token for expired account
        headers = {"Authorization": "Bearer expired_account_jwt_token"}
        
        # Act
        response = await client.get("/auth/status", headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_json = response.json()
        
        # Verify expired account status
        assert response_json["is_expired"] is True
        assert response_json["days_remaining"] <= 0

    @pytest.mark.asyncio
    async def test_status_malformed_authorization_header(self, client: AsyncClient) -> None:
        """Test status check with malformed Authorization header."""
        malformed_headers = [
            {"Authorization": "invalid_format"},  # Missing Bearer prefix
            {"Authorization": "Bearer"},  # Missing token
            {"Authorization": "Token jwt_token"},  # Wrong prefix
            {"Authorization": ""},  # Empty value
        ]
        
        for headers in malformed_headers:
            # Act
            response = await client.get("/auth/status", headers=headers)
            
            # Assert
            assert response.status_code == status.HTTP_401_UNAUTHORIZED


# Pytest fixtures
@pytest.fixture
async def client() -> AsyncClient:
    """
    Create test client for API testing.
    
    This fixture will fail until the FastAPI application is implemented.
    """
    # This import will fail until main.py is implemented
    from src.main import app
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac