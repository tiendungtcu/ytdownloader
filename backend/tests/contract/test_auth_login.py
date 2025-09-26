"""
Contract tests for POST /auth/login endpoint.

These tests validate the authentication endpoint contract and MUST fail
before implementation exists. Tests verify request/response schemas,
status codes, and error handling per the API contract specification.
"""

from httpx import AsyncClient
import pytest
from fastapi.testclient import TestClient
from fastapi import status


class TestAuthLoginContract:
    """Contract tests for POST /auth/login endpoint."""

    @pytest.mark.asyncio
    async def test_login_success_response_schema(self, client: TestClient) -> None:
        """Test successful login response matches contract schema."""
        # Arrange
        login_data = {
            "email": "user@example.com",
            "password": "user_password", 
            "device_id": "device_abc123"
        }
        
        # Act
        response = await client.post("/auth/login", json=login_data)
        
        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_json = response.json()
        
        # Verify response schema per contract
        assert "access_token" in response_json
        assert "user_id" in response_json
        assert "account_tier" in response_json
        assert "expiration_date" in response_json
        assert "device_conflict" in response_json
        
        # Verify data types
        assert isinstance(response_json["access_token"], str)
        assert isinstance(response_json["user_id"], str)
        assert isinstance(response_json["account_tier"], str)
        assert isinstance(response_json["expiration_date"], str)
        assert isinstance(response_json["device_conflict"], bool)
        
        # Verify account tier is valid
        assert response_json["account_tier"] in ["Basic", "Pro", "Premium"]

    @pytest.mark.asyncio
    async def test_login_device_conflict_response_schema(self, client: AsyncClient) -> None:
        """Test device conflict response matches contract schema."""
        # Arrange
        login_data = {
            "email": "conflicted_user@example.com",
            "password": "user_password",
            "device_id": "new_device_123"
        }
        
        # Act
        response = await client.post("/auth/login", json=login_data)
        
        # Assert
        assert response.status_code == status.HTTP_409_CONFLICT
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert "current_device_id" in response_json
        assert "device_conflict" in response_json
        
        # Verify specific values
        assert response_json["error"] == "device_conflict"
        assert response_json["device_conflict"] is True
        assert isinstance(response_json["current_device_id"], str)

    @pytest.mark.asyncio
    async def test_login_invalid_credentials_response_schema(self, client: AsyncClient) -> None:
        """Test invalid credentials response matches contract schema."""
        # Arrange
        login_data = {
            "email": "invalid@example.com",
            "password": "wrong_password",
            "device_id": "device_123"
        }
        
        # Act
        response = await client.post("/auth/login", json=login_data)
        
        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert response_json["error"] == "invalid_credentials"

    @pytest.mark.asyncio
    async def test_login_account_expired_response_schema(self, client: AsyncClient) -> None:
        """Test account expired response matches contract schema."""
        # Arrange
        login_data = {
            "email": "expired_user@example.com",
            "password": "user_password",
            "device_id": "device_123"
        }
        
        # Act
        response = await client.post("/auth/login", json=login_data)
        
        # Assert
        assert response.status_code == status.HTTP_403_FORBIDDEN
        response_json = response.json()
        
        # Verify response schema per contract
        assert "error" in response_json
        assert "message" in response_json
        assert "expiration_date" in response_json
        assert response_json["error"] == "account_expired"

    @pytest.mark.asyncio
    async def test_login_request_validation(self, client: AsyncClient) -> None:
        """Test login request validation per contract."""
        # Test missing required fields
        invalid_requests = [
            {},  # Empty request
            {"email": "user@example.com"},  # Missing password and device_id
            {"password": "password"},  # Missing email and device_id
            {"device_id": "device123"},  # Missing email and password
            {"email": "user@example.com", "password": "password"},  # Missing device_id
        ]
        
        for invalid_request in invalid_requests:
            # Act
            response = await client.post("/auth/login", json=invalid_request)
            
            # Assert
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_login_email_format_validation(self, client: AsyncClient) -> None:
        """Test email format validation in login request."""
        # Arrange
        invalid_emails = [
            "not-an-email",
            "missing-at-sign.com",
            "@missing-local-part.com",
            "missing-domain@.com",
            ""
        ]
        
        for invalid_email in invalid_emails:
            login_data = {
                "email": invalid_email,
                "password": "password",
                "device_id": "device123"
            }
            
            # Act
            response = await client.post("/auth/login", json=login_data)
            
            # Assert
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# Pytest fixtures and configuration
@pytest.fixture
def client() -> TestClient:
    """
    Create test client for API testing.

    This fixture will fail until the FastAPI application is implemented.
    """
    # This import will fail until main.py is implemented
    from src.main import app
    
    return TestClient(app)