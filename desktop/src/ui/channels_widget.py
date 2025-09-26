"""
Channels Widget for YtDownloader Desktop Application

This module provides the interface for managing YouTube channels,
including adding new channels, viewing channel information, and monitoring status.
"""

import logging
from typing import Optional, List, Dict, Any

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLabel, QLineEdit, QTableWidget, QTableWidgetItem, QGroupBox,
    QMessageBox, QHeaderView, QAbstractItemView, QSplitter
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont

from services.api_client import APIClient, APIClientError


logger = logging.getLogger(__name__)


class ChannelsWidget(QWidget):
    """
    YouTube channels management widget.
    
    Features:
    - Add new channels by URL
    - View channel information in table
    - Delete channels
    - Monitor channel status
    - Refresh channel data
    """
    
    # Signals
    channel_added = Signal(dict)  # Channel data
    channel_deleted = Signal(str)  # Channel ID
    
    def __init__(self, api_client: APIClient, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.api_client = api_client
        self.channels_data: List[Dict[str, Any]] = []
        
        self.setup_ui()
        self.setup_connections()
        
        # Auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_channels)
        self.refresh_timer.start(30000)  # Refresh every 30 seconds
        
        logger.info("Channels widget initialized")
    
    def setup_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        
        # Create splitter for form and table
        splitter = QSplitter(Qt.Vertical)
        layout.addWidget(splitter)
        
        # Add channel form
        self.create_add_channel_form(splitter)
        
        # Channels table
        self.create_channels_table(splitter)
        
        # Set splitter proportions
        splitter.setStretchFactor(0, 0)  # Form doesn't stretch
        splitter.setStretchFactor(1, 1)  # Table stretches
        
    def create_add_channel_form(self, parent_splitter: QSplitter):
        """Create the add channel form."""
        form_group = QGroupBox("Add New Channel")
        form_layout = QVBoxLayout(form_group)
        
        # Input form
        inputs_layout = QFormLayout()
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://www.youtube.com/channel/... or https://www.youtube.com/@username")
        inputs_layout.addRow("Channel URL:", self.url_input)
        
        self.custom_name_input = QLineEdit()
        self.custom_name_input.setPlaceholderText("Optional: Custom display name")
        inputs_layout.addRow("Custom Name:", self.custom_name_input)
        
        form_layout.addLayout(inputs_layout)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        self.add_button = QPushButton("📺 Add Channel")
        self.add_button.setMinimumHeight(35)
        self.add_button.setStyleSheet("font-weight: bold;")
        buttons_layout.addWidget(self.add_button)
        
        self.refresh_button = QPushButton("🔄 Refresh")
        self.refresh_button.setMinimumHeight(35)
        buttons_layout.addWidget(self.refresh_button)
        
        form_layout.addLayout(buttons_layout)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(self.status_label)
        
        parent_splitter.addWidget(form_group)
        
    def create_channels_table(self, parent_splitter: QSplitter):
        """Create the channels display table."""
        table_group = QGroupBox("My Channels")
        table_layout = QVBoxLayout(table_group)
        
        # Channels count label
        self.channels_count_label = QLabel("Channels: 0")
        self.channels_count_label.setStyleSheet("font-weight: bold; color: #0078d4;")
        table_layout.addWidget(self.channels_count_label)
        
        # Table widget
        self.channels_table = QTableWidget()
        self.channels_table.setColumnCount(6)
        self.channels_table.setHorizontalHeaderLabels([
            "Name", "URL", "Subscribers", "Videos", "Status", "Actions"
        ])
        
        # Configure table
        header = self.channels_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.Stretch)  # Name column stretches
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        
        self.channels_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.channels_table.setAlternatingRowColors(True)
        self.channels_table.setSortingEnabled(True)
        
        table_layout.addWidget(self.channels_table)
        
        parent_splitter.addWidget(table_group)
        
    def setup_connections(self):
        """Setup signal connections."""
        self.add_button.clicked.connect(self.add_channel)
        self.refresh_button.clicked.connect(self.refresh_channels)
        self.url_input.returnPressed.connect(self.add_channel)
        
    def add_channel(self):
        """Add a new channel."""
        url = self.url_input.text().strip()
        custom_name = self.custom_name_input.text().strip() or None
        
        if not url:
            self.show_status("Please enter a channel URL", error=True)
            return
            
        if not (url.startswith("https://www.youtube.com/") or url.startswith("https://youtube.com/")):
            self.show_status("Please enter a valid YouTube channel URL", error=True)
            return
            
        # Disable form during request
        self.set_form_enabled(False)
        self.show_status("Adding channel...")
        
        try:
            channel_data = self.api_client.create_channel(url, custom_name)
            
            self.show_status("✅ Channel added successfully!")
            
            # Clear form
            self.url_input.clear()
            self.custom_name_input.clear()
            
            # Refresh table
            self.refresh_channels()
            
            # Emit signal
            self.channel_added.emit(channel_data)
            
            # Auto-hide status
            QTimer.singleShot(3000, lambda: self.show_status(""))
            
        except APIClientError as e:
            logger.error(f"Failed to add channel: {e}")
            self.show_status(f"❌ Failed to add channel: {e}", error=True)
            
            # Auto-hide status
            QTimer.singleShot(5000, lambda: self.show_status(""))
            
        finally:
            self.set_form_enabled(True)
            
    def refresh_channels(self):
        """Refresh channels data from API."""
        try:
            self.channels_data = self.api_client.get_channels()
            self.populate_channels_table()
            
            # Update count
            count = len(self.channels_data)
            self.channels_count_label.setText(f"Channels: {count}")
            
            if not hasattr(self, '_initial_load_done'):
                self.show_status(f"✅ Loaded {count} channels")
                QTimer.singleShot(2000, lambda: self.show_status(""))
                self._initial_load_done = True
                
        except APIClientError as e:
            logger.error(f"Failed to refresh channels: {e}")
            self.show_status(f"❌ Failed to load channels: {e}", error=True)
            QTimer.singleShot(5000, lambda: self.show_status(""))
            
    def populate_channels_table(self):
        """Populate the channels table with data."""
        self.channels_table.setRowCount(len(self.channels_data))
        
        for row, channel in enumerate(self.channels_data):
            # Channel name
            name = channel.get("custom_name") or channel.get("title", "Unknown Channel")
            name_item = QTableWidgetItem(name)
            name_item.setToolTip(f"Channel ID: {channel.get('channel_id', 'N/A')}")
            self.channels_table.setItem(row, 0, name_item)
            
            # URL (shortened)
            url = channel.get("url", "")
            url_item = QTableWidgetItem(url[:50] + "..." if len(url) > 50 else url)
            url_item.setToolTip(url)
            self.channels_table.setItem(row, 1, url_item)
            
            # Subscriber count
            subscribers = channel.get("subscriber_count", 0)
            subscribers_text = self.format_number(subscribers)
            self.channels_table.setItem(row, 2, QTableWidgetItem(subscribers_text))
            
            # Video count
            videos = channel.get("video_count", 0)
            videos_text = self.format_number(videos)
            self.channels_table.setItem(row, 3, QTableWidgetItem(videos_text))
            
            # Status
            status = channel.get("status", "unknown")
            status_item = QTableWidgetItem(self.get_status_display(status))
            if status == "active":
                status_item.setBackground(Qt.green)
            elif status == "error":
                status_item.setBackground(Qt.red)
            else:
                status_item.setBackground(Qt.yellow)
            self.channels_table.setItem(row, 4, status_item)
            
            # Actions (Delete button)
            delete_button = QPushButton("🗑️ Delete")
            delete_button.setMaximumWidth(80)
            delete_button.setStyleSheet("background-color: #dc3545;")
            delete_button.clicked.connect(lambda checked, ch=channel: self.delete_channel(ch))
            self.channels_table.setCellWidget(row, 5, delete_button)
            
    def delete_channel(self, channel: Dict[str, Any]):
        """Delete a channel after confirmation."""
        channel_name = channel.get("custom_name") or channel.get("title", "Unknown")
        channel_id = channel.get("channel_id")
        
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete the channel '{channel_name}'?\\n\\n"
            f"This will stop monitoring this channel permanently.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                success = self.api_client.delete_channel(channel_id)
                
                if success:
                    self.show_status(f"✅ Channel '{channel_name}' deleted")
                    self.refresh_channels()
                    self.channel_deleted.emit(channel_id)
                else:
                    self.show_status(f"❌ Failed to delete channel", error=True)
                    
                # Auto-hide status
                QTimer.singleShot(3000, lambda: self.show_status(""))
                
            except APIClientError as e:
                logger.error(f"Failed to delete channel: {e}")
                self.show_status(f"❌ Delete failed: {e}", error=True)
                QTimer.singleShot(5000, lambda: self.show_status(""))
                
    def format_number(self, num: int) -> str:
        """Format numbers for display (e.g., 1.2K, 3.4M)."""
        if num >= 1_000_000:
            return f"{num / 1_000_000:.1f}M"
        elif num >= 1_000:
            return f"{num / 1_000:.1f}K"
        else:
            return str(num)
            
    def get_status_display(self, status: str) -> str:
        """Get display text for channel status."""
        status_map = {
            "active": "✅ Active",
            "inactive": "⏸️ Inactive", 
            "error": "❌ Error",
            "monitoring": "👁️ Monitoring",
            "unknown": "❓ Unknown"
        }
        return status_map.get(status, f"❓ {status.title()}")
        
    def set_form_enabled(self, enabled: bool):
        """Enable/disable form controls."""
        self.url_input.setEnabled(enabled)
        self.custom_name_input.setEnabled(enabled)
        self.add_button.setEnabled(enabled)
        
        if enabled:
            self.add_button.setText("📺 Add Channel")
        else:
            self.add_button.setText("⏳ Adding...")
            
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
        """Manual refresh trigger."""
        self.refresh_channels()
        
    def showEvent(self, event):
        """Handle widget show event."""
        super().showEvent(event)
        
        # Load channels when first shown
        if not hasattr(self, '_initial_loaded'):
            self.refresh_channels()
            self._initial_loaded = True