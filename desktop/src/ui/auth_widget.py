"""
Authentication Widget for YtDownloader Desktop Application

This module provides the login/logout interface for user authentication
with the backend API service.
"""

import logging
from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
    QLabel, QLineEdit, QPushButton, QGroupBox, QTextEdit,
    QProgressBar, QMessageBox, QCheckBox
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QPixmap, QFont

from services.api_client import APIClient, AuthenticationError


logger = logging.getLogger(__name__)


class AuthenticationThread(QThread):
    """Background thread for authentication to prevent UI blocking."""
    
    # Signals
    authentication_successful = Signal(dict)  # User info
    authentication_failed = Signal(str)  # Error message
    
    def __init__(self, api_client: APIClient, email: str, password: str):
        super().__init__()
        self.api_client = api_client
        self.email = email
        self.password = password
    
    def run(self):
        """Execute authentication in background thread."""
        try:
            token = self.api_client.login(self.email, self.password)
            user_info = {
                "user_id": token.user_id,
                "account_tier": token.account_tier,
                "expiration_date": token.expiration_date,
                "device_conflict": token.device_conflict
            }
            self.authentication_successful.emit(user_info)
            
        except AuthenticationError as e:
            self.authentication_failed.emit(str(e))
        except Exception as e:
            self.authentication_failed.emit(f"Unexpected error: {e}")


class AuthWidget(QWidget):
    """
    Authentication widget with login form and user information display.
    
    Features:
    - Email/password login form
    - Remember credentials option
    - Background authentication
    - User info display when logged in
    - Demo user information
    """
    
    # Signals
    authentication_successful = Signal(dict)  # User info
    authentication_failed = Signal(str)  # Error message
    
    def __init__(self, api_client: APIClient, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.api_client = api_client
        self.auth_thread: Optional[AuthenticationThread] = None
        
        self.setup_ui()
        self.setup_connections()
        
        logger.info("Authentication widget initialized")
    
    def setup_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        # Welcome section
        self.create_welcome_section(layout)
        
        # Login form
        self.create_login_form(layout)
        
        # Demo users info
        self.create_demo_info(layout)
        
        # User info section (hidden initially)
        self.create_user_info_section(layout)
        
    def create_welcome_section(self, parent_layout: QVBoxLayout):
        """Create welcome header section."""
        welcome_group = QGroupBox("Welcome to YtDownloader")
        welcome_layout = QVBoxLayout(welcome_group)
        
        # App logo/title
        title_label = QLabel("🎬 YtDownloader")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #0078d4; margin: 10px;")
        
        # Subtitle
        subtitle_label = QLabel("YouTube Channel Monitor & Video Downloader")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setStyleSheet("color: #888888; font-size: 12pt; margin-bottom: 20px;")
        
        welcome_layout.addWidget(title_label)
        welcome_layout.addWidget(subtitle_label)
        
        parent_layout.addWidget(welcome_group)
        
    def create_login_form(self, parent_layout: QVBoxLayout):
        """Create the login form."""
        self.login_group = QGroupBox("Authentication")
        form_layout = QVBoxLayout(self.login_group)
        
        # Form inputs
        form_inputs = QFormLayout()
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email address")
        self.email_input.setText("user1@test.com")  # Default for demo
        form_inputs.addRow("Email:", self.email_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setText("testpass123")  # Default for demo
        form_inputs.addRow("Password:", self.password_input)
        
        # Remember credentials checkbox
        self.remember_checkbox = QCheckBox("Remember credentials")
        self.remember_checkbox.setChecked(True)
        
        form_layout.addLayout(form_inputs)
        form_layout.addWidget(self.remember_checkbox)
        
        # Login button and progress
        button_layout = QHBoxLayout()
        
        self.login_button = QPushButton("🔐 Login")
        self.login_button.setMinimumHeight(40)
        self.login_button.setStyleSheet("""
            QPushButton {
                font-size: 12pt;
                font-weight: bold;
            }
        """)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        button_layout.addWidget(self.login_button)
        button_layout.addWidget(self.progress_bar)
        
        form_layout.addLayout(button_layout)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(self.status_label)
        
        parent_layout.addWidget(self.login_group)
        
    def create_demo_info(self, parent_layout: QVBoxLayout):
        """Create demo users information section."""
        demo_group = QGroupBox("Demo Users Available")
        demo_layout = QVBoxLayout(demo_group)
        
        demo_text = QTextEdit()
        demo_text.setReadOnly(True)
        demo_text.setMaximumHeight(120)
        demo_text.setHtml("""
        <p><b>Test with these demo accounts:</b></p>
        <ul>
        <li><b>user1@test.com</b> / testpass123 (Basic Account)</li>
        <li><b>user2@test.com</b> / testpass456 (Pro Account)</li>  
        <li><b>user3@test.com</b> / testpass789 (Premium Account)</li>
        </ul>
        <p><i>Click any email to auto-fill the form.</i></p>
        """)
        
        demo_layout.addWidget(demo_text)
        parent_layout.addWidget(demo_group)
        
    def create_user_info_section(self, parent_layout: QVBoxLayout):
        """Create user information display section."""
        self.user_info_group = QGroupBox("User Information")
        user_layout = QVBoxLayout(self.user_info_group)
        
        self.user_details_label = QLabel("")
        user_layout.addWidget(self.user_details_label)
        
        # Logout button
        logout_layout = QHBoxLayout()
        logout_layout.addStretch()
        
        self.logout_button = QPushButton("🚪 Logout")
        self.logout_button.setMinimumHeight(35)
        logout_layout.addWidget(self.logout_button)
        
        user_layout.addLayout(logout_layout)
        
        # Initially hidden
        self.user_info_group.setVisible(False)
        parent_layout.addWidget(self.user_info_group)
        
    def setup_connections(self):
        """Setup signal connections."""
        self.login_button.clicked.connect(self.perform_login)
        self.logout_button.clicked.connect(self.logout)
        
        # Allow Enter key to trigger login
        self.email_input.returnPressed.connect(self.perform_login)
        self.password_input.returnPressed.connect(self.perform_login)
        
    def perform_login(self):
        """Initiate login process."""
        email = self.email_input.text().strip()
        password = self.password_input.text()
        
        # Validate inputs
        if not email or not password:
            self.show_status("Please enter both email and password", error=True)
            return
            
        # Start authentication
        self.set_loading_state(True)
        self.show_status("Authenticating...")
        
        # Create and start authentication thread
        self.auth_thread = AuthenticationThread(self.api_client, email, password)
        self.auth_thread.authentication_successful.connect(self.on_authentication_success)
        self.auth_thread.authentication_failed.connect(self.on_authentication_failed)
        self.auth_thread.finished.connect(lambda: self.set_loading_state(False))
        self.auth_thread.start()
        
    def on_authentication_success(self, user_info: dict):
        """Handle successful authentication."""
        logger.info(f"Authentication successful for user: {user_info['user_id']}")
        
        # Update UI
        self.show_status("✅ Login successful!", error=False)
        self.show_user_info(user_info)
        
        # Emit success signal
        self.authentication_successful.emit(user_info)
        
        # Auto-hide status after delay
        QTimer.singleShot(3000, lambda: self.show_status(""))
        
    def on_authentication_failed(self, error_message: str):
        """Handle authentication failure."""
        logger.warning(f"Authentication failed: {error_message}")
        
        self.show_status(f"❌ Login failed: {error_message}", error=True)
        
        # Emit failure signal
        self.authentication_failed.emit(error_message)
        
        # Auto-hide status after delay
        QTimer.singleShot(5000, lambda: self.show_status(""))
        
    def logout(self):
        """Logout current user."""
        try:
            success = self.api_client.logout()
            if success:
                self.show_status("✅ Logged out successfully")
            else:
                self.show_status("⚠️ Logout may have failed")
                
        except Exception as e:
            logger.error(f"Logout error: {e}")
            self.show_status(f"❌ Logout error: {e}", error=True)
        
        # Update UI regardless of logout API result
        self.hide_user_info()
        self.show_status("")
        
        # Auto-hide status after delay
        QTimer.singleShot(3000, lambda: self.show_status(""))
        
    def show_user_info(self, user_info: dict):
        """Display user information and hide login form."""
        self.login_group.setVisible(False)
        
        # Update user details
        details_html = f"""
        <h3>✅ Successfully Authenticated</h3>
        <p><b>User ID:</b> {user_info['user_id']}</p>
        <p><b>Account Tier:</b> {user_info['account_tier']}</p>
        <p><b>Session Expires:</b> {user_info['expiration_date']}</p>
        """
        
        if user_info.get('device_conflict'):
            details_html += "<p><b>⚠️ Device Conflict:</b> Another device was logged out</p>"
            
        self.user_details_label.setText(details_html)
        self.user_info_group.setVisible(True)
        
    def hide_user_info(self):
        """Hide user information and show login form."""
        self.user_info_group.setVisible(False)
        self.login_group.setVisible(True)
        
        # Clear password if not remembered
        if not self.remember_checkbox.isChecked():
            self.email_input.clear()
            self.password_input.clear()
        else:
            self.password_input.clear()  # Always clear password
            
    def set_loading_state(self, loading: bool):
        """Update UI for loading state."""
        self.login_button.setEnabled(not loading)
        self.email_input.setEnabled(not loading)
        self.password_input.setEnabled(not loading)
        self.progress_bar.setVisible(loading)
        
        if loading:
            self.login_button.setText("🔄 Logging in...")
        else:
            self.login_button.setText("🔐 Login")
            
    def show_status(self, message: str, error: bool = False):
        """Display status message."""
        self.status_label.setText(message)
        
        if error:
            self.status_label.setStyleSheet("color: #ff6b6b; font-weight: bold;")
        elif "✅" in message:
            self.status_label.setStyleSheet("color: #51cf66; font-weight: bold;")
        else:
            self.status_label.setStyleSheet("color: #ffffff;")
            
    def refresh(self):
        """Refresh authentication status."""
        if self.api_client.is_authenticated:
            status = self.api_client.get_auth_status()
            if status:
                self.show_user_info(status)
            else:
                # Token may be expired
                self.hide_user_info()
        else:
            self.hide_user_info()