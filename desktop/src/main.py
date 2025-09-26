#!/usr/bin/env python3
"""
YtDownloader Desktop Application

Main entry point for the PySide6 desktop application that provides
a modern GUI interface for YouTube channel monitoring and video downloading.
"""

import sys
import logging
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QDir
from PySide6.QtGui import QIcon

import sys
import os

# Add the src directory to Python path for absolute imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MainWindow
from ui.login_window import LoginWindow
from ui.theme_manager import theme_manager


def setup_logging():
    """Configure application logging."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('ytdownloader.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )


def setup_application():
    """Configure the QApplication with theme and settings."""
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("YtDownloader")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("YtDownloader")
    app.setOrganizationDomain("ytdownloader.com")
    
    # Set application icon
    icon_path = Path(__file__).parent / "ui" / "assets" / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    
    # Initialize theme manager with improved font size and styling
    theme_manager.set_font_size(14)  # Larger default font for better readability
    theme_manager._apply_theme()  # Apply the initial theme
    
    # Theme manager handles all styling with improved fonts and theme switching
    
    return app


def main():
    """Main application entry point."""
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("Starting YtDownloader Desktop Application")
    
    try:
        # Create and configure application
        app = setup_application()
        
        # Create application controller
        controller = ApplicationController(app)
        controller.start()
        
        logger.info("YtDownloader application started successfully")
        
        # Start event loop
        sys.exit(app.exec())
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        sys.exit(1)


class ApplicationController:
    """Controls the application flow between login and main windows."""
    
    def __init__(self, app: QApplication):
        self.app = app
        self.login_window = None
        self.main_window = None
        self.logger = logging.getLogger(__name__)
        
    def start(self):
        """Start the application with the login window."""
        self.show_login_window()
        
    def show_login_window(self):
        """Show the login window."""
        # Close main window if it exists
        if self.main_window:
            self.main_window.close()
            self.main_window = None
            
        # Create and show login window
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.on_login_success)
        self.login_window.show()
        
        self.logger.info("Login window displayed")
        
    def on_login_success(self, user_data: dict):
        """Handle successful login and show main window."""
        if not self.login_window:
            return
            
        # Get the authenticated API client from login window
        api_client = self.login_window.api_client
        
        # Close login window
        self.login_window.close()
        self.login_window = None
        
        # Create and show main window with authenticated client
        self.main_window = MainWindow(api_client, user_data)
        
        # Connect logout signal to return to login
        self.main_window.destroyed.connect(self.on_main_window_closed)
        
        self.main_window.show()
        
        self.logger.info(f"Main window displayed for user: {user_data.get('user_id')}")
        
    def on_main_window_closed(self):
        """Handle main window being closed (logout)."""
        self.main_window = None
        
        # Show login window again
        self.show_login_window()
        
        self.logger.info("Main window closed, returning to login")


if __name__ == "__main__":
    main()