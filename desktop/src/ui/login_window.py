"""
Login Window for YtDownloader Desktop Application

This module implements a standalone login window that appears before the main application.
Users must authenticate successfully before accessing the main functionality.
"""

import logging
from typing import Optional

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QProgressBar, QMessageBox, 
    QGroupBox, QFrame, QApplication, QSizePolicy
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QSize
from PySide6.QtGui import QPixmap, QFont, QPalette, QIcon

from services.api_client import APIClient
from ui.theme_manager import theme_manager

logger = logging.getLogger(__name__)


class LoginThread(QThread):
    """Background thread for authentication to prevent UI blocking."""
    
    login_success = Signal(dict)  # User data
    login_failed = Signal(str)    # Error message
    
    def __init__(self, api_client: APIClient, email: str, password: str, device_id: str):
        super().__init__()
        self.api_client = api_client
        self.email = email
        self.password = password
        self.device_id = device_id
        
    def run(self):
        """Perform authentication in background thread."""
        try:
            result = self.api_client.login(self.email, self.password, self.device_id)
            if result:
                logger.info(f"Login successful for user: {self.email}")
                self.login_success.emit(result)
            else:
                logger.warning(f"Login failed for user: {self.email}")
                self.login_failed.emit("Invalid credentials")
        except Exception as e:
            logger.error(f"Login error: {e}")
            self.login_failed.emit(str(e))


class LoginWindow(QMainWindow):
    """
    Standalone login window for YtDownloader application.
    
    Features:
    - Clean, focused login interface
    - Background authentication
    - Demo user quick login
    - Theme support
    - Error handling and feedback
    """
    
    # Signals
    login_successful = Signal(dict)  # Emitted when login succeeds
    
    def __init__(self):
        super().__init__()
        
        # Initialize API client
        self.api_client = APIClient()
        self.login_thread = None
        
        self.setup_ui()
        self.setup_connections()
        
        # Apply current theme
        theme_manager._apply_theme()
        
        logger.info("Login window initialized")
        
    def setup_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("YtDownloader - Login")
        self.setFixedSize(500, 750)  # Increased size to prevent overlapping
        
        # Center window on screen
        self.center_window()
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setSpacing(15)  # Reduced spacing to fit more content
        main_layout.setContentsMargins(30, 30, 30, 30)  # Reduced margins
        
        # Header section
        self.create_header_section(main_layout)
        
        # Login form
        self.create_login_form(main_layout)
        
        # Demo login section
        self.create_demo_section(main_layout)
        
        # Footer
        self.create_footer_section(main_layout)
        
        # Add small stretch at bottom to center content if there's extra space
        main_layout.addStretch(1)
        
    def create_header_section(self, parent_layout: QVBoxLayout):
        """Create the header with app branding."""
        header_layout = QVBoxLayout()
        header_layout.setAlignment(Qt.AlignCenter)
        header_layout.setSpacing(5)  # Tight spacing in header
        
        # App icon/logo placeholder
        logo_label = QLabel("🎬")
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setFixedHeight(60)  # Fixed height
        logo_label.setStyleSheet("font-size: 40px;")  # Slightly smaller icon
        header_layout.addWidget(logo_label)
        
        # App title
        title_label = QLabel("YtDownloader")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFixedHeight(35)  # Fixed height
        title_font = QFont()
        title_font.setPointSize(20)  # Slightly smaller title
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        
        # Subtitle
        subtitle_label = QLabel("YouTube Channel Monitor & Video Downloader")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFixedHeight(25)  # Fixed height
        subtitle_label.setStyleSheet("color: #888888;")
        header_layout.addWidget(subtitle_label)
        
        parent_layout.addLayout(header_layout)
        
    def create_login_form(self, parent_layout: QVBoxLayout):
        """Create the login form."""
        form_group = QGroupBox("Sign In to Your Account")
        form_layout = QVBoxLayout(form_group)
        form_layout.setSpacing(12)  # Consistent spacing
        form_layout.setContentsMargins(15, 15, 15, 15)  # Add internal padding
        
        # Email field
        email_layout = QVBoxLayout()
        email_layout.setSpacing(5)  # Tight spacing between label and input
        email_label = QLabel("Email Address:")
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email address")
        self.email_input.setFixedHeight(35)  # Fixed height to prevent expansion
        email_layout.addWidget(email_label)
        email_layout.addWidget(self.email_input)
        form_layout.addLayout(email_layout)
        
        # Password field
        password_layout = QVBoxLayout()
        password_layout.setSpacing(5)  # Tight spacing between label and input
        password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(35)  # Fixed height to prevent expansion
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)
        
        # Device ID field (optional)
        device_layout = QVBoxLayout()
        device_layout.setSpacing(5)  # Tight spacing between label and input
        device_label = QLabel("Device ID (Optional):")
        self.device_input = QLineEdit()
        self.device_input.setPlaceholderText("Leave empty for auto-generation")
        self.device_input.setFixedHeight(35)  # Fixed height to prevent expansion
        device_layout.addWidget(device_label)
        device_layout.addWidget(self.device_input)
        form_layout.addLayout(device_layout)
        
        # Add some space before button
        form_layout.addSpacing(10)
        
        # Login button
        self.login_button = QPushButton("🔑 Sign In")
        self.login_button.setFixedHeight(40)  # Fixed height to prevent expansion
        self.login_button.setStyleSheet("font-weight: bold; font-size: 14pt;")
        form_layout.addWidget(self.login_button)
        
        # Progress bar (hidden initially)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(20)  # Fixed height to prevent expansion
        form_layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setWordWrap(True)
        self.status_label.setFixedHeight(30)  # Fixed height for consistent layout
        form_layout.addWidget(self.status_label)
        
        parent_layout.addWidget(form_group)
        
    def create_demo_section(self, parent_layout: QVBoxLayout):
        """Create demo login section."""
        demo_group = QGroupBox("Quick Demo Access")
        demo_layout = QVBoxLayout(demo_group)
        demo_layout.setSpacing(10)
        demo_layout.setContentsMargins(15, 15, 15, 15)  # Add internal padding
        
        demo_info = QLabel("Try the application with pre-configured demo accounts:")
        demo_info.setWordWrap(True)
        demo_info.setFixedHeight(20)  # Fixed height to prevent expansion
        demo_layout.addWidget(demo_info)
        
        # Demo buttons layout
        demo_buttons_layout = QGridLayout()
        demo_buttons_layout.setSpacing(8)  # Consistent button spacing
        
        # Demo users
        demo_users = [
            ("👤 Demo User 1", "user1@test.com", "testpass123"),
            ("👤 Demo User 2", "user2@test.com", "testpass123"),
            ("👑 Admin Demo", "admin@test.com", "adminpass123"),
        ]
        
        for i, (label, email, password) in enumerate(demo_users):
            demo_btn = QPushButton(label)
            demo_btn.setFixedHeight(32)  # Fixed height to prevent expansion
            demo_btn.clicked.connect(lambda checked, e=email, p=password: self.quick_demo_login(e, p))
            demo_buttons_layout.addWidget(demo_btn, i // 2, i % 2)
            
        demo_layout.addLayout(demo_buttons_layout)
        parent_layout.addWidget(demo_group)
        
    def create_footer_section(self, parent_layout: QVBoxLayout):
        """Create footer with additional options."""
        footer_layout = QVBoxLayout()
        footer_layout.setAlignment(Qt.AlignCenter)
        footer_layout.setSpacing(8)  # Consistent spacing
        
        # Theme toggle button
        theme_layout = QHBoxLayout()
        theme_layout.setAlignment(Qt.AlignCenter)
        
        self.theme_button = QPushButton("🎨 Toggle Theme")
        self.theme_button.setFixedHeight(30)  # Fixed height
        self.theme_button.clicked.connect(theme_manager.toggle_theme)
        theme_layout.addWidget(self.theme_button)
        
        footer_layout.addLayout(theme_layout)
        
        # Version info
        version_label = QLabel("Version 1.0.0 • © 2025 YtDownloader")
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setFixedHeight(20)  # Fixed height
        version_label.setStyleSheet("color: #666666; font-size: 9pt;")
        footer_layout.addWidget(version_label)
        
        parent_layout.addLayout(footer_layout)
        
    def center_window(self):
        """Center the window on the screen."""
        screen = QApplication.primaryScreen()
        screen_geometry = screen.geometry()
        window_geometry = self.frameGeometry()
        window_geometry.moveCenter(screen_geometry.center())
        self.move(window_geometry.topLeft())
        
    def setup_connections(self):
        """Setup signal connections."""
        self.login_button.clicked.connect(self.perform_login)
        self.email_input.returnPressed.connect(self.perform_login)
        self.password_input.returnPressed.connect(self.perform_login)
        self.device_input.returnPressed.connect(self.perform_login)
        
        # Theme manager connection
        theme_manager.theme_changed.connect(self.on_theme_changed)
        
    def perform_login(self):
        """Perform login with current form data."""
        email = self.email_input.text().strip()
        password = self.password_input.text()
        device_id = self.device_input.text().strip() or "desktop_app"
        
        if not email or not password:
            self.show_status("Please enter both email and password", True)
            return
            
        self.start_login(email, password, device_id)
        
    def quick_demo_login(self, email: str, password: str):
        """Perform quick login with demo credentials."""
        self.email_input.setText(email)
        self.password_input.setText(password)
        self.device_input.setText("demo_device")
        self.start_login(email, password, "demo_device")
        
    def start_login(self, email: str, password: str, device_id: str):
        """Start the login process."""
        # Update UI state
        self.set_login_state(True)
        self.show_status("Authenticating...", False)
        
        # Start authentication thread
        self.login_thread = LoginThread(self.api_client, email, password, device_id)
        self.login_thread.login_success.connect(self.on_login_success)
        self.login_thread.login_failed.connect(self.on_login_failed)
        self.login_thread.start()
        
    def on_login_success(self, user_data: dict):
        """Handle successful login."""
        self.set_login_state(False)
        self.show_status(f"Welcome, {user_data.get('user_id', 'User')}!", False)
        
        logger.info(f"Login successful: {user_data}")
        
        # Brief delay to show success message, then emit signal
        QTimer.singleShot(1000, lambda: self.login_successful.emit(user_data))
        
    def on_login_failed(self, error_message: str):
        """Handle login failure."""
        self.set_login_state(False)
        self.show_status(f"Login failed: {error_message}", True)
        
        # Clear password field
        self.password_input.clear()
        self.password_input.setFocus()
        
    def set_login_state(self, logging_in: bool):
        """Update UI state during login process."""
        self.login_button.setEnabled(not logging_in)
        self.email_input.setEnabled(not logging_in)
        self.password_input.setEnabled(not logging_in)
        self.device_input.setEnabled(not logging_in)
        self.progress_bar.setVisible(logging_in)
        
        # Update button text
        if logging_in:
            self.login_button.setText("🔄 Signing In...")
        else:
            self.login_button.setText("🔑 Sign In")
            
    def show_status(self, message: str, is_error: bool = False):
        """Show status message."""
        self.status_label.setText(message)
        if is_error:
            self.status_label.setStyleSheet("color: #ff4444; font-weight: bold;")
        else:
            self.status_label.setStyleSheet("color: #00aa00; font-weight: bold;")
            
    def on_theme_changed(self, theme_name: str):
        """Handle theme changes."""
        logger.info(f"Login window theme changed to: {theme_name}")
        
    def closeEvent(self, event):
        """Handle window close event."""
        if self.login_thread and self.login_thread.isRunning():
            self.login_thread.terminate()
            self.login_thread.wait()
        event.accept()