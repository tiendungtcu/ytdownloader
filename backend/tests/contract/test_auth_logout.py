"""
Contract tests for POST /auth/logout endpoint.

These tests validate the logout endpoint contract and MUST fail
before implementation exists. Tests verify request/response schemas,
status codes, and authentication requirements per the API contract.
"""

import pytest
from httpx import AsyncClient
from fastapi import status


class TestAuthLogoutContract:
    """Contract tests for POST /auth/logout endpoint."""

    @pytest.mark.asyncio
    async def test_logout_success_response_schema(self, client: AsyncClient) -> None:
        """Test successful logout response matches contract schema."""
        # Arrange - requires valid auth token
        headers = {"Authorization": "Bearer valid_jwt_token"}
        logout_data = {"device_id": "device_abc123"}
        
        # Act
        response = await client.post("/auth/logout", json=logout_data, headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_json = response.json()
        
        # Verify response schema per contract
        assert "message" in response_json
        assert "logged_out" in response_json
        assert "device_id" in response_json
        
        # Verify data types and values
        assert isinstance(response_json["message"], str)
        assert response_json["logged_out"] is True
        assert response_json["device_id"] == "device_abc123"

    @pytest.mark.asyncio
    async def test_logout_unauthorized_response_schema(self, client: AsyncClient) -> None:
        """Test logout without authentication matches contract schema."""
        # Arrange - no auth header
        logout_data = {"device_id": "device_abc123"}
        
        # Act
        response = await client.post("/auth/logout", json=logout_data)
        
        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert response_json["error"] == "unauthorized"

    @pytest.mark.asyncio
    async def test_logout_invalid_token_response_schema(self, client: AsyncClient) -> None:
        """Test logout with invalid token matches contract schema."""
        # Arrange - invalid auth token
        headers = {"Authorization": "Bearer invalid_jwt_token"}
        logout_data = {"device_id": "device_abc123"}
        
        # Act
        response = await client.post("/auth/logout", json=logout_data, headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert response_json["error"] == "invalid_token"

    @pytest.mark.asyncio
    async def test_logout_device_mismatch_response_schema(self, client: AsyncClient) -> None:
        """Test logout with device mismatch matches contract schema."""
        # Arrange - valid token but different device_id
        headers = {"Authorization": "Bearer valid_jwt_token"}
        logout_data = {"device_id": "different_device_456"}
        
        # Act
        response = await client.post("/auth/logout", json=logout_data, headers=headers)
        
        # Assert
        assert response.status_code == status.HTTP_403_FORBIDDEN
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert response_json["error"] == "device_mismatch"

    @pytest.mark.asyncio
    async def test_logout_request_validation(self, client: AsyncClient) -> None:
        """Test logout request validation per contract."""
        # Arrange
        headers = {"Authorization": "Bearer valid_jwt_token"}
        
        # Test missing device_id
        response = await client.post("/auth/logout", json={}, headers=headers)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Test invalid device_id type
        response = await client.post("/auth/logout", json={"device_id": 123}, headers=headers)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_logout_missing_authorization_header(self, client: AsyncClient) -> None:
        """Test logout without Authorization header."""
        # Arrange
        logout_data = {"device_id": "device_123"}
        
        # Act
        response = await client.post("/auth/logout", json=logout_data)
        
        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# Pytest fixtures imported from conftest.py or defined elsewhere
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