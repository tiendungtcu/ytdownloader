"""
Test configuration and fixtures for YtDownloader backend tests.

This module provides common test fixtures and configuration for pytest,
including FastAPI test client setup and async support.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture(scope="session")
def anyio_backend():
    """Configure anyio backend for async tests."""
    return "asyncio"


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    """
    Create async HTTP client for testing FastAPI endpoints.
    
    Returns:
        AsyncClient: Configured HTTP client for API testing
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def sync_client() -> TestClient:
    """
    Create synchronous HTTP client for testing FastAPI endpoints.
    
    Returns:
        TestClient: Configured synchronous HTTP client
    """
    return TestClient(app)