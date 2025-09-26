#!/usr/bin/env python3
"""
Test script for the new login flow of YtDownloader Desktop Application

This script demonstrates the separate login window functionality and 
the transition to the main application window upon successful authentication.
"""

import sys
import os
import time

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import QTimer
from ui.theme_manager import theme_manager

def test_login_flow():
    """Test the login flow with automated demo login."""
    
    print("🎬 YtDownloader Login Flow Test")
    print("=" * 50)
    
    # Create application
    app = QApplication(sys.argv)
    
    # Set up theme manager
    theme_manager.set_font_size(14)
    theme_manager._apply_theme()
    
    # Import after QApplication is created
    from ui.login_window import LoginWindow
    
    # Create login window
    login_window = LoginWindow()
    
    def on_login_success(user_data):
        print(f"✅ Login successful for: {user_data.get('user_id')}")
        print(f"   Account tier: {user_data.get('account_tier')}")
        print("   Main window would now open...")
        
        # Show success message
        QMessageBox.information(
            login_window,
            "Test Complete",
            f"Login flow test completed!\n\n"
            f"User: {user_data.get('user_id')}\n"
            f"Account: {user_data.get('account_tier')}\n\n"
            f"In the real application, the main window would now open."
        )
        
        # Close after a moment
        QTimer.singleShot(2000, app.quit)
    
    def auto_demo_login():
        """Automatically trigger demo login after 3 seconds."""
        print("🤖 Auto-triggering demo login in 3 seconds...")
        login_window.quick_demo_login("user1@test.com", "testpass123")
    
    # Connect signals
    login_window.login_successful.connect(on_login_success)
    
    # Set up auto-demo login timer
    QTimer.singleShot(3000, auto_demo_login)
    
    # Show login window
    login_window.show()
    
    print("📱 Login window displayed")
    print("⏱️  Waiting for auto-demo login...")
    
    # Start event loop
    return app.exec()

if __name__ == "__main__":
    try:
        test_login_flow()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)