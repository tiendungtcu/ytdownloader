"""
API Client Service for YtDownloader Desktop Application

This module provides a client interface for communicating with the
YtDownloader backend API, handling authentication, and managing requests.
"""

import logging
import requests
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from urllib.parse import urljoin


logger = logging.getLogger(__name__)


@dataclass
class AuthToken:
    """Authentication token data."""
    access_token: str
    user_id: str
    account_tier: str
    expiration_date: str
    device_conflict: bool


class APIClientError(Exception):
    """Base exception for API client errors."""
    pass


class AuthenticationError(APIClientError):
    """Authentication related errors."""
    pass


class APIClient:
    """
    Client for YtDownloader Backend API.
    
    Handles authentication, token management, and all API communications
    with the FastAPI backend service.
    """
    
    def __init__(self, base_url: str = "http://localhost:8001"):
        """
        Initialize API client.
        
        Args:
            base_url: Base URL of the backend API
        """
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.auth_token: Optional[AuthToken] = None
        self.device_id = "desktop_app_v1.0"
        
        # Set default headers
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "YtDownloader-Desktop/1.0.0"
        })
        
        logger.info(f"API Client initialized with base URL: {self.base_url}")
    
    def _make_request(
        self, 
        method: str, 
        endpoint: str, 
        authenticated: bool = False,
        **kwargs
    ) -> requests.Response:
        """
        Make HTTP request to API endpoint.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            authenticated: Whether request requires authentication
            **kwargs: Additional arguments for requests
            
        Returns:
            requests.Response: API response
            
        Raises:
            APIClientError: For API communication errors
            AuthenticationError: For authentication errors
        """
        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        
        # Add authentication header if required
        if authenticated and self.auth_token:
            kwargs.setdefault("headers", {})
            kwargs["headers"]["Authorization"] = f"Bearer {self.auth_token.access_token}"
        elif authenticated:
            raise AuthenticationError("Authentication required but no token available")
            
        try:
            logger.debug(f"Making {method} request to {url}")
            response = self.session.request(method, url, **kwargs)
            
            # Handle authentication errors
            if response.status_code == 401:
                if authenticated:
                    self.auth_token = None  # Clear invalid token
                    raise AuthenticationError("Authentication token invalid or expired")
                else:
                    raise AuthenticationError("Invalid credentials")
                    
            # Handle other client errors
            if 400 <= response.status_code < 500:
                error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                error_message = error_data.get("detail", f"Client error: {response.status_code}")
                raise APIClientError(f"API Error: {error_message}")
                
            # Handle server errors
            if response.status_code >= 500:
                raise APIClientError(f"Server error: {response.status_code}")
                
            return response
            
        except requests.RequestException as e:
            logger.error(f"Network error: {e}")
            raise APIClientError(f"Network error: {e}")
    
    def is_connected(self) -> bool:
        """
        Check if API is reachable.
        
        Returns:
            bool: True if API is reachable
        """
        try:
            response = self._make_request("GET", "/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    def login(self, email: str, password: str) -> AuthToken:
        """
        Authenticate user with email and password.
        
        Args:
            email: User email address
            password: User password
            
        Returns:
            AuthToken: Authentication token data
            
        Raises:
            AuthenticationError: If login fails
        """
        try:
            login_data = {
                "email": email,
                "password": password,
                "device_id": self.device_id
            }
            
            response = self._make_request("POST", "/auth/login", json=login_data)
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = AuthToken(
                    access_token=data["access_token"],
                    user_id=data["user_id"],
                    account_tier=data["account_tier"],
                    expiration_date=data["expiration_date"],
                    device_conflict=data["device_conflict"]
                )
                
                logger.info(f"Successfully authenticated user: {self.auth_token.user_id}")
                return self.auth_token
            else:
                raise AuthenticationError("Login failed with unexpected status code")
                
        except APIClientError:
            raise
        except Exception as e:
            logger.error(f"Login error: {e}")
            raise AuthenticationError(f"Login failed: {e}")
    
    def logout(self) -> bool:
        """
        Logout current user.
        
        Returns:
            bool: True if logout successful
        """
        if not self.auth_token:
            return True
            
        try:
            logout_data = {"device_id": self.device_id}
            response = self._make_request("POST", "/auth/logout", authenticated=True, json=logout_data)
            
            success = response.status_code == 200
            if success:
                logger.info("Successfully logged out")
            
            # Clear token regardless of response
            self.auth_token = None
            return success
            
        except Exception as e:
            logger.error(f"Logout error: {e}")
            # Clear token even if logout request failed
            self.auth_token = None
            return False
    
    def get_auth_status(self) -> Optional[Dict[str, Any]]:
        """
        Get current authentication status.
        
        Returns:
            Optional[Dict]: Auth status data or None if not authenticated
        """
        if not self.auth_token:
            return None
            
        try:
            response = self._make_request("GET", "/auth/status", authenticated=True)
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            logger.error(f"Auth status check failed: {e}")
            return None
    
    def get_channels(self) -> List[Dict[str, Any]]:
        """
        Get list of user's channels.
        
        Returns:
            List[Dict]: List of channel data
        """
        try:
            response = self._make_request("GET", "/channels", authenticated=True)
            
            if response.status_code == 200:
                return response.json()
            else:
                return []
                
        except Exception as e:
            logger.error(f"Failed to get channels: {e}")
            return []
    
    def create_channel(self, url: str, custom_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new channel.
        
        Args:
            url: YouTube channel URL
            custom_name: Optional custom name for the channel
            
        Returns:
            Dict: Created channel data
            
        Raises:
            APIClientError: If channel creation fails
        """
        channel_data = {"url": url}
        if custom_name:
            channel_data["custom_name"] = custom_name
            
        response = self._make_request("POST", "/channels", authenticated=True, json=channel_data)
        
        if response.status_code == 201:
            return response.json()
        else:
            raise APIClientError("Failed to create channel")
    
    def delete_channel(self, channel_id: str) -> bool:
        """
        Delete a channel.
        
        Args:
            channel_id: ID of channel to delete
            
        Returns:
            bool: True if deletion successful
        """
        try:
            response = self._make_request("DELETE", f"/channels/{channel_id}", authenticated=True)
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Failed to delete channel {channel_id}: {e}")
            return False
    
    def get_downloads(self) -> List[Dict[str, Any]]:
        """
        Get list of download sessions.
        
        Returns:
            List[Dict]: List of download session data
        """
        try:
            response = self._make_request("GET", "/downloads", authenticated=True)
            
            if response.status_code == 200:
                return response.json()
            else:
                return []
                
        except Exception as e:
            logger.error(f"Failed to get downloads: {e}")
            return []
    
    def create_download(
        self, 
        video_url: str, 
        output_format: str = "mp4",
        quality: str = "best"
    ) -> Dict[str, Any]:
        """
        Create a new download session.
        
        Args:
            video_url: YouTube video URL
            output_format: Output format (mp4, mp3, etc.)
            quality: Video quality preference
            
        Returns:
            Dict: Created download session data
            
        Raises:
            APIClientError: If download creation fails
        """
        download_data = {
            "video_url": video_url,
            "output_format": output_format,
            "quality": quality
        }
        
        response = self._make_request("POST", "/downloads", authenticated=True, json=download_data)
        
        if response.status_code == 201:
            return response.json()
        else:
            raise APIClientError("Failed to create download session")
    
    def get_download_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get download session status.
        
        Args:
            session_id: Download session ID
            
        Returns:
            Optional[Dict]: Download status data or None if not found
        """
        try:
            response = self._make_request("GET", f"/downloads/{session_id}", authenticated=True)
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            logger.error(f"Failed to get download status for {session_id}: {e}")
            return None
    
    @property
    def is_authenticated(self) -> bool:
        """Check if client is authenticated."""
        return self.auth_token is not None
    
    @property
    def current_user(self) -> Optional[Dict[str, Any]]:
        """Get current user info."""
        if self.auth_token:
            return {
                "user_id": self.auth_token.user_id,
                "account_tier": self.auth_token.account_tier,
                "expiration_date": self.auth_token.expiration_date
            }
        return None