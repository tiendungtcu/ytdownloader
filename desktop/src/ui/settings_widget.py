"""
Settings Widget for YtDownloader Desktop Application

This module provides the interface for configuring application settings,
preferences, and account management.
"""

import logging
from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, 
    QLabel, QLineEdit, QPushButton, QGroupBox, QCheckBox,
    QSpinBox, QComboBox, QTextEdit, QFileDialog, QMessageBox,
    QSlider
)
from PySide6.QtCore import Qt, Signal
from ui.theme_manager import theme_manager


logger = logging.getLogger(__name__)


class SettingsWidget(QWidget):
    """
    Application settings and preferences widget.
    
    Features:
    - API configuration
    - Download preferences
    - UI settings
    - Account information
    - Application logs
    """
    
    # Signals
    settings_changed = Signal(dict)  # Settings data
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.setup_ui()
        self.setup_connections()
        self.load_settings()
        
        logger.info("Settings widget initialized")
    
    def setup_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        
        # API Settings
        self.create_api_settings(layout)
        
        # Download Settings
        self.create_download_settings(layout)
        
        # UI Settings
        self.create_ui_settings(layout)
        
        # About Section
        self.create_about_section(layout)
        
        # Spacer
        layout.addStretch()
        
    def create_api_settings(self, parent_layout: QVBoxLayout):
        """Create API configuration settings."""
        api_group = QGroupBox("API Configuration")
        api_layout = QFormLayout(api_group)
        
        # Backend URL
        self.backend_url_input = QLineEdit()
        self.backend_url_input.setText("http://localhost:8001")
        self.backend_url_input.setPlaceholderText("Backend API URL")
        api_layout.addRow("Backend URL:", self.backend_url_input)
        
        # Connection timeout
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 120)
        self.timeout_spin.setValue(30)
        self.timeout_spin.setSuffix(" seconds")
        api_layout.addRow("Request Timeout:", self.timeout_spin)
        
        # Auto-reconnect
        self.auto_reconnect_check = QCheckBox("Automatically reconnect on connection loss")
        self.auto_reconnect_check.setChecked(True)
        api_layout.addRow(self.auto_reconnect_check)
        
        # Test connection button
        test_layout = QHBoxLayout()
        test_layout.addStretch()
        
        self.test_connection_button = QPushButton("🔗 Test Connection")
        test_layout.addWidget(self.test_connection_button)
        
        api_layout.addRow(test_layout)
        
        parent_layout.addWidget(api_group)
        
    def create_download_settings(self, parent_layout: QVBoxLayout):
        """Create download preferences settings."""
        download_group = QGroupBox("Download Preferences")
        download_layout = QFormLayout(download_group)
        
        # Default output directory
        output_layout = QHBoxLayout()
        self.output_dir_input = QLineEdit()
        self.output_dir_input.setText("./downloads")
        self.output_dir_input.setPlaceholderText("Default download directory")
        
        self.browse_button = QPushButton("📁 Browse")
        
        output_layout.addWidget(self.output_dir_input)
        output_layout.addWidget(self.browse_button)
        download_layout.addRow("Output Directory:", output_layout)
        
        # Default format
        self.default_format_combo = QComboBox()
        self.default_format_combo.addItems(["mp4", "mp3", "webm", "mkv"])
        download_layout.addRow("Default Format:", self.default_format_combo)
        
        # Default quality
        self.default_quality_combo = QComboBox()
        self.default_quality_combo.addItems([
            "best", "720p", "1080p", "480p", "360p", "240p", "worst"
        ])
        download_layout.addRow("Default Quality:", self.default_quality_combo)
        
        # Concurrent downloads
        self.concurrent_spin = QSpinBox()
        self.concurrent_spin.setRange(1, 10)
        self.concurrent_spin.setValue(3)
        download_layout.addRow("Max Concurrent Downloads:", self.concurrent_spin)
        
        # Auto-start downloads
        self.auto_start_check = QCheckBox("Automatically start downloads when added")
        self.auto_start_check.setChecked(True)
        download_layout.addRow(self.auto_start_check)
        
        parent_layout.addWidget(download_group)
        
    def create_ui_settings(self, parent_layout: QVBoxLayout):
        """Create UI preferences settings."""
        ui_group = QGroupBox("User Interface & Appearance")
        ui_layout = QFormLayout(ui_group)
        
        # Theme selection
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        current_theme = theme_manager.current_theme
        self.theme_combo.setCurrentText(current_theme.title())
        self.theme_combo.currentTextChanged.connect(self.on_theme_changed)
        ui_layout.addRow("Theme:", self.theme_combo)
        
        # Font size control
        font_layout = QHBoxLayout()
        
        self.font_size_label = QLabel(f"{theme_manager.font_size}pt")
        self.font_size_label.setMinimumWidth(40)
        
        self.font_size_slider = QSlider(Qt.Horizontal)
        self.font_size_slider.setRange(8, 24)
        self.font_size_slider.setValue(theme_manager.font_size)
        self.font_size_slider.setTickPosition(QSlider.TicksBelow)
        self.font_size_slider.setTickInterval(2)
        self.font_size_slider.valueChanged.connect(self.on_font_size_changed)
        
        # Font size buttons
        font_decrease_btn = QPushButton("−")
        font_decrease_btn.setMaximumWidth(30)
        font_decrease_btn.clicked.connect(theme_manager.decrease_font_size)
        
        font_increase_btn = QPushButton("+")
        font_increase_btn.setMaximumWidth(30)
        font_increase_btn.clicked.connect(theme_manager.increase_font_size)
        
        font_layout.addWidget(QLabel("Font Size:"))
        font_layout.addWidget(font_decrease_btn)
        font_layout.addWidget(self.font_size_slider)
        font_layout.addWidget(font_increase_btn)
        font_layout.addWidget(self.font_size_label)
        
        ui_layout.addRow(font_layout)
        
        # Quick theme toggle button
        theme_toggle_layout = QHBoxLayout()
        self.theme_toggle_button = QPushButton("🎨 Toggle Theme (Ctrl+T)")
        self.theme_toggle_button.clicked.connect(theme_manager.toggle_theme)
        theme_toggle_layout.addWidget(self.theme_toggle_button)
        theme_toggle_layout.addStretch()
        
        ui_layout.addRow("Quick Actions:", theme_toggle_layout)
        
        # Auto-refresh interval
        self.refresh_spin = QSpinBox()
        self.refresh_spin.setRange(5, 300)
        self.refresh_spin.setValue(30)
        self.refresh_spin.setSuffix(" seconds")
        ui_layout.addRow("Auto-refresh Interval:", self.refresh_spin)
        
        # Show notifications
        self.notifications_check = QCheckBox("Show desktop notifications")
        self.notifications_check.setChecked(True)
        ui_layout.addRow(self.notifications_check)
        
        # Minimize to tray
        self.tray_check = QCheckBox("Minimize to system tray")
        self.tray_check.setChecked(False)
        ui_layout.addRow(self.tray_check)
        
        # Save settings button
        save_layout = QHBoxLayout()
        save_layout.addStretch()
        
        self.save_settings_button = QPushButton("💾 Save Settings")
        self.save_settings_button.setMinimumHeight(35)
        self.save_settings_button.setStyleSheet("font-weight: bold;")
        save_layout.addWidget(self.save_settings_button)
        
        ui_layout.addRow(save_layout)
        
        parent_layout.addWidget(ui_group)
        
    def create_about_section(self, parent_layout: QVBoxLayout):
        """Create about and logs section."""
        about_group = QGroupBox("About & Logs")
        about_layout = QVBoxLayout(about_group)
        
        # App info
        app_info = QLabel("""
        <h3>🎬 YtDownloader v1.0.0</h3>
        <p><b>YouTube Channel Monitor & Video Downloader</b></p>
        <p>Built with Python, PySide6, FastAPI, and Firebase</p>
        <p>© 2025 YtDownloader. All rights reserved.</p>
        """)
        app_info.setAlignment(Qt.AlignCenter)
        about_layout.addWidget(app_info)
        
        # Action buttons
        buttons_layout = QHBoxLayout()
        
        self.view_logs_button = QPushButton("📋 View Logs")
        self.clear_logs_button = QPushButton("🗑️ Clear Logs")
        self.export_settings_button = QPushButton("📤 Export Settings")
        self.import_settings_button = QPushButton("📥 Import Settings")
        
        buttons_layout.addWidget(self.view_logs_button)
        buttons_layout.addWidget(self.clear_logs_button)
        buttons_layout.addWidget(self.export_settings_button)
        buttons_layout.addWidget(self.import_settings_button)
        
        about_layout.addLayout(buttons_layout)
        
        parent_layout.addWidget(about_group)
        
    def setup_connections(self):
        """Setup signal connections."""
        self.test_connection_button.clicked.connect(self.test_connection)
        self.browse_button.clicked.connect(self.browse_output_directory)
        self.save_settings_button.clicked.connect(self.save_settings)
        
        self.view_logs_button.clicked.connect(self.view_logs)
        self.clear_logs_button.clicked.connect(self.clear_logs)
        self.export_settings_button.clicked.connect(self.export_settings)
        self.import_settings_button.clicked.connect(self.import_settings)
        
        # Connect theme manager signals
        theme_manager.theme_changed.connect(self.on_theme_manager_changed)
        theme_manager.font_size_changed.connect(self.on_font_size_manager_changed)
        
    def test_connection(self):
        """Test connection to backend API."""
        backend_url = self.backend_url_input.text().strip()
        
        if not backend_url:
            QMessageBox.warning(self, "Invalid URL", "Please enter a valid backend URL")
            return
            
        try:
            # This would test the connection
            # For now, just show a placeholder message
            QMessageBox.information(
                self,
                "Connection Test",
                f"Connection test to {backend_url}\\n\\n"
                f"⚠️ Test functionality not yet implemented\\n"
                f"Please ensure the backend server is running."
            )
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Connection Failed",
                f"Failed to connect to {backend_url}\\n\\nError: {e}"
            )
            
    def browse_output_directory(self):
        """Browse for output directory."""
        current_dir = self.output_dir_input.text()
        
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Download Directory",
            current_dir
        )
        
        if directory:
            self.output_dir_input.setText(directory)
            
    def save_settings(self):
        """Save current settings."""
        settings = {
            "backend_url": self.backend_url_input.text(),
            "timeout": self.timeout_spin.value(),
            "auto_reconnect": self.auto_reconnect_check.isChecked(),
            "output_directory": self.output_dir_input.text(),
            "default_format": self.default_format_combo.currentText(),
            "default_quality": self.default_quality_combo.currentText(),
            "max_concurrent": self.concurrent_spin.value(),
            "auto_start": self.auto_start_check.isChecked(),
            "theme": self.theme_combo.currentText(),
            "refresh_interval": self.refresh_spin.value(),
            "notifications": self.notifications_check.isChecked(),
            "minimize_to_tray": self.tray_check.isChecked()
        }
        
        # Emit settings changed signal
        self.settings_changed.emit(settings)
        
        QMessageBox.information(
            self,
            "Settings Saved",
            "Settings have been saved successfully!\\n\\n"
            "Some changes may require restarting the application."
        )
        
        logger.info("Settings saved")
        
    def load_settings(self):
        """Load settings from storage."""
        # This would load from a config file or registry
        # For now, using defaults
        logger.info("Loading default settings")
        
    def view_logs(self):
        """View application logs."""
        log_dialog = QMessageBox(self)
        log_dialog.setWindowTitle("Application Logs")
        log_dialog.setIcon(QMessageBox.Information)
        
        # This would read from the actual log file
        log_content = """
        2025-09-26 20:15:30 - INFO - YtDownloader application started
        2025-09-26 20:15:31 - INFO - API Client initialized
        2025-09-26 20:15:32 - INFO - Main window initialized
        2025-09-26 20:15:33 - INFO - Authentication widget initialized
        2025-09-26 20:15:34 - INFO - All components loaded successfully
        
        ⚠️ This is sample log data.
        Real logs would be loaded from ytdownloader.log
        """
        
        log_dialog.setDetailedText(log_content)
        log_dialog.exec()
        
    def clear_logs(self):
        """Clear application logs."""
        reply = QMessageBox.question(
            self,
            "Clear Logs",
            "Are you sure you want to clear all application logs?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # This would clear the actual log file
            QMessageBox.information(
                self,
                "Logs Cleared",
                "⚠️ Log clearing not yet implemented\\n\\n"
                "This would clear the ytdownloader.log file."
            )
            
    def export_settings(self):
        """Export settings to file."""
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Settings",
            "ytdownloader_settings.json",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            QMessageBox.information(
                self,
                "Export Settings",
                f"⚠️ Settings export not yet implemented\\n\\n"
                f"Settings would be exported to:\\n{filename}"
            )
            
    def import_settings(self):
        """Import settings from file."""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Import Settings",
            "",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            QMessageBox.information(
                self,
                "Import Settings",
                f"⚠️ Settings import not yet implemented\\n\\n"
                f"Settings would be imported from:\\n{filename}"
            )
            
    def refresh(self):
        """Refresh settings display."""
        self.load_settings()
        
    def on_theme_changed(self, theme_name: str):
        """Handle theme change from combo box."""
        theme_manager.set_theme(theme_name.lower())
        
    def on_font_size_changed(self, font_size: int):
        """Handle font size change from slider."""
        theme_manager.set_font_size(font_size)
        self.font_size_label.setText(f"{font_size}pt")
        
    def on_theme_manager_changed(self, theme_name: str):
        """Handle theme change from theme manager."""
        # Update combo box without triggering signal
        self.theme_combo.blockSignals(True)
        self.theme_combo.setCurrentText(theme_name.title())
        self.theme_combo.blockSignals(False)
        
    def on_font_size_manager_changed(self, font_size: int):
        """Handle font size change from theme manager."""
        # Update slider and label without triggering signal
        self.font_size_slider.blockSignals(True)
        self.font_size_slider.setValue(font_size)
        self.font_size_slider.blockSignals(False)
        self.font_size_label.setText(f"{font_size}pt")