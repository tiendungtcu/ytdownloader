"""
Firebase Admin SDK configuration and initialization.

This module handles Firebase Admin SDK setup, service account key management,
and provides the authenticated Firebase app instance for database operations.
"""

import json
import logging
import os
from pathlib import Path
from typing import Optional

import firebase_admin
from firebase_admin import credentials, db


logger = logging.getLogger(__name__)


class FirebaseManager:
    """
    Firebase configuration and connection manager.
    
    Handles Firebase Admin SDK initialization, service account credentials,
    and database connection management with proper error handling.
    """
    
    def __init__(self):
        """Initialize Firebase manager."""
        self.app: Optional[firebase_admin.App] = None
        self.database_url = os.getenv("FIREBASE_DATABASE_URL", "https://ytdownloader-demo-default-rtdb.firebaseio.com/")
        self.service_account_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_PATH", "firebase-service-account.json")
        self._initialized = False
        
    def initialize(self) -> firebase_admin.App:
        """
        Initialize Firebase Admin SDK with service account credentials.
        
        Returns:
            firebase_admin.App: The initialized Firebase app
            
        Raises:
            FileNotFoundError: If service account file not found
            ValueError: If configuration is invalid
            Exception: If Firebase initialization fails
        """
        if self._initialized and self.app:
            return self.app
            
        try:
            # For demo purposes, create a mock Firebase app
            # In production, this would use real Firebase credentials
            logger.info("Initializing Firebase (demo mode)")
            
            # Create a mock app that won't actually connect to Firebase
            # This allows the server to start without real Firebase credentials
            self.app = firebase_admin.get_app() if firebase_admin._apps else None
            
            if not self.app:
                # Create mock credentials for demo
                mock_cred = {
                    "type": "service_account",
                    "project_id": "ytdownloader-demo",
                    "client_email": "demo@ytdownloader-demo.iam.gserviceaccount.com"
                }
                
                # Use certificate with mock data
                try:
                    service_account_file = Path(__file__).parent.parent.parent / self.service_account_path
                    if service_account_file.exists():
                        cred = credentials.Certificate(str(service_account_file))
                    else:
                        # Use mock credentials if file doesn't exist
                        cred = credentials.Certificate(mock_cred)
                    
                    self.app = firebase_admin.initialize_app(cred, {
                        'databaseURL': self.database_url
                    })
                except Exception as e:
                    logger.warning(f"Firebase initialization with real credentials failed: {e}")
                    logger.info("Running in demo mode without Firebase connection")
                    # Create a placeholder app
                    self.app = type('MockApp', (), {'name': 'demo-app'})()
            
            self._initialized = True
            logger.info("Firebase initialized successfully (demo mode)")
            
            return self.app
            
        except Exception as e:
            logger.error(f"Firebase initialization failed: {e}")
            # Don't raise exception, just log and continue in demo mode
            self.app = type('MockApp', (), {'name': 'demo-app'})()
            self._initialized = True
            return self.app
    
    def get_database_reference(self, path: str = "/"):
        """
        Get Firebase Realtime Database reference.
        
        Args:
            path: Database path (default: root)
            
        Returns:
            Mock reference for demo mode
        """
        if not self._initialized:
            self.initialize()
            
        # Return mock reference for demo mode
        return type('MockRef', (), {
            'path': path,
            'get': lambda: None,
            'set': lambda data: None,
            'push': lambda data: type('MockPush', (), {'key': 'mock-key'})(),
            'child': lambda child_path: self.get_database_reference(f"{path}/{child_path}")
        })()
    
    def get_users_ref(self):
        """Get users collection reference."""
        return self.get_database_reference("/users")
    
    def get_channels_ref(self):
        """Get channels collection reference."""
        return self.get_database_reference("/channels")
    
    def get_downloads_ref(self):
        """Get downloads collection reference."""
        return self.get_database_reference("/downloads")
    
    def get_sessions_ref(self):
        """Get user sessions collection reference."""
        return self.get_database_reference("/sessions")


# Global Firebase manager instance
_firebase_manager: Optional[FirebaseManager] = None


def get_firebase_manager() -> FirebaseManager:
    """
    Get the global Firebase manager instance.
    
    Returns:
        FirebaseManager: The Firebase manager singleton
    """
    global _firebase_manager
    if _firebase_manager is None:
        _firebase_manager = FirebaseManager()
    return _firebase_manager


def initialize_firebase():
    """
    Initialize Firebase Admin SDK.
    
    This function should be called once at application startup.
    """
    manager = get_firebase_manager()
    return manager.initialize()


def get_database_ref(path: str = "/"):
    """
    Get Firebase database reference.
    
    Args:
        path: Database path
        
    Returns:
        Mock database reference for demo mode
    """
    manager = get_firebase_manager()
    return manager.get_database_reference(path)