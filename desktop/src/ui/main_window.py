"""
Main Window for YtDownloader Desktop Application

This module implements the main application window with tabs for different
functionalities including authentication, channel management, and downloads.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QStatusBar, QMenuBar, QMenu, QMessageBox, QSplitter
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QAction, QPixmap

from ui.channels_widget import ChannelsWidget  
from ui.downloads_widget import DownloadsWidget
from ui.theme_manager import theme_manager
from ui.settings_widget import SettingsWidget
from services.api_client import APIClient


logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """
    Main application window with tabbed interface.
    
    Features:
    - Authentication management
    - Channel monitoring
    - Download management
    - Settings configuration
    - Status updates
    """
    
    # Signals
    authentication_changed = Signal(bool)  # Emitted when auth status changes
    
    def __init__(self, api_client: APIClient, user_data: dict, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.api_client = api_client
        self.user_data = user_data
        self.authenticated = True  # Main window only shows when authenticated
        self.logout_action = None  # Initialize to None
        self.status_bar = None  # Initialize to None
        self.connection_label = None  # Initialize to None
        
        self.setup_ui()
        self.setup_menu_bar()
        self.setup_status_bar()
        self.setup_connections()
        
        # Set window title with user info
        user_id = user_data.get('user_id', 'User')
        account_tier = user_data.get('account_tier', 'Standard')
        self.setWindowTitle(f"YtDownloader - {user_id} ({account_tier})")
        
        # Start periodic status updates
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(5000)  # Update every 5 seconds
        
        logger.info("Main window initialized")
    
    def setup_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("YtDownloader - YouTube Channel Monitor & Downloader")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Create header with logo and title
        self.create_header(main_layout)
        
        # Create main content area with splitter
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Create sidebar for quick actions (future enhancement)
        # self.create_sidebar(splitter)
        
        # Create main tab widget
        self.create_tabs(splitter)
        
    def create_header(self, parent_layout: QVBoxLayout):
        """Create the application header."""
        header_layout = QHBoxLayout()
        
        # App title and logo
        title_label = QLabel("🎬 YtDownloader")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18pt;
                font-weight: bold;
                color: #0078d4;
                padding: 10px;
            }
        """)
        header_layout.addWidget(title_label)
        
        # Status indicator
        self.auth_status_label = QLabel("🔐 Not Authenticated")
        self.auth_status_label.setStyleSheet("""
            QLabel {
                font-size: 10pt;
                color: #ff6b6b;
                padding: 10px;
            }
        """)
        header_layout.addStretch()
        header_layout.addWidget(self.auth_status_label)
        
        parent_layout.addLayout(header_layout)
        
    def create_tabs(self, parent_splitter: QSplitter):
        """Create the main tab widget with all functional tabs."""
        self.tab_widget = QTabWidget()
        
        # Channels tab (no auth tab needed since we're already authenticated)
        self.channels_widget = ChannelsWidget(self.api_client)
        self.tab_widget.addTab(self.channels_widget, "📺 Channels")
        
        # Downloads tab  
        self.downloads_widget = DownloadsWidget(self.api_client)
        self.tab_widget.addTab(self.downloads_widget, "⬇️ Downloads")
        
        # Settings tab
        self.settings_widget = SettingsWidget()
        self.tab_widget.addTab(self.settings_widget, "⚙️ Settings")
        
        # All tabs are enabled since we're authenticated
        self.set_authentication_state(True)
        
        parent_splitter.addWidget(self.tab_widget)
        
    def setup_menu_bar(self):
        """Create the application menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        logout_action = QAction("&Logout", self)
        logout_action.setShortcut("Ctrl+L")
        logout_action.triggered.connect(self.logout)
        logout_action.setEnabled(False)
        file_menu.addAction(logout_action)
        self.logout_action = logout_action
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        refresh_action = QAction("&Refresh", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.refresh_data)
        view_menu.addAction(refresh_action)
        
        view_menu.addSeparator()
        
        # Theme submenu
        theme_menu = view_menu.addMenu("&Theme")
        
        dark_theme_action = QAction("&Dark Theme", self)
        dark_theme_action.setCheckable(True)
        dark_theme_action.setChecked(theme_manager.current_theme == "dark")
        dark_theme_action.triggered.connect(lambda: theme_manager.set_theme("dark"))
        theme_menu.addAction(dark_theme_action)
        
        light_theme_action = QAction("&Light Theme", self)
        light_theme_action.setCheckable(True) 
        light_theme_action.setChecked(theme_manager.current_theme == "light")
        light_theme_action.triggered.connect(lambda: theme_manager.set_theme("light"))
        theme_menu.addAction(light_theme_action)
        
        # Theme toggle shortcut
        toggle_theme_action = QAction("Toggle Theme", self)
        toggle_theme_action.setShortcut("Ctrl+T")
        toggle_theme_action.triggered.connect(theme_manager.toggle_theme)
        view_menu.addAction(toggle_theme_action)
        
        view_menu.addSeparator()
        
        # Font size controls
        font_menu = view_menu.addMenu("&Font Size")
        
        increase_font_action = QAction("&Increase Font", self)
        increase_font_action.setShortcut("Ctrl+Plus")
        increase_font_action.triggered.connect(theme_manager.increase_font_size)
        font_menu.addAction(increase_font_action)
        
        decrease_font_action = QAction("&Decrease Font", self)
        decrease_font_action.setShortcut("Ctrl+Minus")
        decrease_font_action.triggered.connect(theme_manager.decrease_font_size)
        font_menu.addAction(decrease_font_action)
        
        font_menu.addSeparator()
        
        # Preset font sizes
        for size in [10, 12, 14, 16, 18, 20]:
            font_size_action = QAction(f"{size}pt", self)
            font_size_action.setCheckable(True)
            font_size_action.setChecked(theme_manager.font_size == size)
            font_size_action.triggered.connect(lambda checked, s=size: theme_manager.set_font_size(s))
            font_menu.addAction(font_size_action)
        
        # Store references for theme updates
        self.dark_theme_action = dark_theme_action
        self.light_theme_action = light_theme_action
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def setup_status_bar(self):
        """Create the application status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        self.status_bar.showMessage("Ready - Please log in to begin")
        
        # Add permanent widgets to status bar
        self.connection_label = QLabel("🔴 Disconnected")
        self.status_bar.addPermanentWidget(self.connection_label)
        
    def setup_connections(self):
        """Setup signal connections between components."""
        # Connect tab change signal
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        
        # Connect theme manager signals
        theme_manager.theme_changed.connect(self.on_theme_changed)
        theme_manager.font_size_changed.connect(self.on_font_size_changed)
        
    def set_authentication_state(self, authenticated: bool):
        """Update UI based on authentication state."""
        self.authenticated = authenticated
        
        # Update menu actions (if menu has been created)
        if hasattr(self, 'logout_action') and self.logout_action is not None:
            self.logout_action.setEnabled(authenticated)
        
        # Update status (always authenticated in main window)
        if authenticated:
            user_id = self.user_data.get('user_id', 'User')
            account_tier = self.user_data.get('account_tier', 'Standard')
            
            self.auth_status_label.setText(f"✅ {user_id} ({account_tier})")
            self.auth_status_label.setStyleSheet("""
                QLabel {
                    font-size: 10pt;
                    color: #51cf66;
                    padding: 10px;
                }
            """)
            if self.status_bar:
                self.status_bar.showMessage("Connected - Ready for operations")
            if self.connection_label:
                self.connection_label.setText("� Connected")
            
        # Emit signal
        self.authentication_changed.emit(authenticated)
        
    def on_tab_changed(self, index: int):
        """Handle tab change events."""
        tab_names = ["Channels", "Downloads", "Settings"]  # No login tab anymore
        if 0 <= index < len(tab_names) and self.status_bar:
            self.status_bar.showMessage(f"Viewing {tab_names[index]} tab")
            
    def logout(self):
        """Logout the current user and return to login window."""
        if self.authenticated:
            # Logout from API
            self.api_client.logout()
            
            # Emit signal that we're logging out (main.py will handle showing login window)
            logger.info("User logging out, closing main window")
            self.close()
            
    def refresh_data(self):
        """Refresh data in the current tab."""
        current_widget = self.tab_widget.currentWidget()
        if hasattr(current_widget, 'refresh'):
            current_widget.refresh()
            
    def update_status(self):
        """Periodic status update."""
        if self.authenticated:
            # Check API connection
            if self.connection_label:
                if self.api_client.is_connected():
                    self.connection_label.setText("🟢 Connected")
                else:
                    self.connection_label.setText("🟡 Reconnecting...")
                
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About YtDownloader",
            """
            <h2>YtDownloader v1.0.0</h2>
            <p>YouTube Channel Monitor & Video Downloader</p>
            
            <p><b>Features:</b></p>
            <ul>
            <li>Monitor YouTube channels for new videos</li>
            <li>Automatic video downloading</li>
            <li>Advanced video processing with FFmpeg</li>
            <li>Real-time progress tracking</li>
            </ul>
            
            <p><b>Developed with:</b></p>
            <p>Python • PySide6 • FastAPI • Firebase • yt-dlp • FFmpeg</p>
            
            <p>© 2025 YtDownloader. All rights reserved.</p>
            """
        )
        
    def closeEvent(self, event):
        """Handle application close event."""
        if self.authenticated:
            reply = QMessageBox.question(
                self,
                "Confirm Exit",
                "You are currently logged in. Do you want to exit?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.logout()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
            
    def on_theme_changed(self, theme_name: str):
        """Handle theme changes."""
        # Update theme menu checkboxes
        if hasattr(self, 'dark_theme_action') and hasattr(self, 'light_theme_action'):
            self.dark_theme_action.setChecked(theme_name == "dark")
            self.light_theme_action.setChecked(theme_name == "light")
            
        # Update status bar message
        if self.status_bar:
            self.status_bar.showMessage(f"Theme changed to {theme_name} mode", 2000)
            
    def on_font_size_changed(self, font_size: int):
        """Handle font size changes."""
        # Update status bar message
        if self.status_bar:
            self.status_bar.showMessage(f"Font size set to {font_size}pt", 2000)
            
        # You could also update font size menu checkboxes here if needed
        logger.info(f"Font size changed to {font_size}pt")