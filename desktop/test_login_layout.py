#!/usr/bin/env python3
"""
Test script to validate login window layout.
This script creates a login window and displays it for visual inspection.
"""

import sys
import logging
from PySide6.QtWidgets import QApplication

# Add src directory to path
sys.path.append('src')

from ui.login_window import LoginWindow

def main():
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create application
    app = QApplication(sys.argv)
    
    # Create login window
    login_window = LoginWindow()
    
    # Show window
    login_window.show()
    
    # Print layout information
    print("=== Login Window Layout Test ===")
    print(f"Window size: {login_window.size().width()}x{login_window.size().height()}")
    print("Window visible - check for overlapping components")
    print("- Email input should be clearly visible")
    print("- Password input should be below email")
    print("- Sign In button should be below password")
    print("- Demo buttons should be visible and not overlapping")
    print("- Theme toggle button should be at the bottom")
    print("Press Ctrl+T to toggle theme and verify layout in both themes")
    print("===================================")
    
    # Run application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()