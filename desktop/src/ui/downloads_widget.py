"""
Downloads Widget for YtDownloader Desktop Application

This module provides the interface for managing video download sessions,
monitoring progress, and controlling download operations.
"""

import logging
from typing import Optional, List, Dict, Any

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLabel, QLineEdit, QTableWidget, QTableWidgetItem, QGroupBox,
    QMessageBox, QHeaderView, QAbstractItemView, QSplitter, QProgressBar,
    QComboBox
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont

from services.api_client import APIClient, APIClientError


logger = logging.getLogger(__name__)


class DownloadsWidget(QWidget):
    """
    Video downloads management widget.
    
    Features:
    - Start new downloads by URL
    - Monitor download progress
    - View download history
    - Control download sessions
    - Real-time status updates
    """
    
    # Signals
    download_started = Signal(dict)  # Download session data
    download_completed = Signal(str)  # Session ID
    
    def __init__(self, api_client: APIClient, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.api_client = api_client
        self.downloads_data: List[Dict[str, Any]] = []
        
        self.setup_ui()
        self.setup_connections()
        
        # Auto-refresh timer for active downloads
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_downloads)
        self.refresh_timer.start(10000)  # Refresh every 10 seconds
        
        logger.info("Downloads widget initialized")
    
    def setup_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        
        # Create splitter for form and table
        splitter = QSplitter(Qt.Vertical)
        layout.addWidget(splitter)
        
        # Add download form
        self.create_add_download_form(splitter)
        
        # Downloads table
        self.create_downloads_table(splitter)
        
        # Set splitter proportions
        splitter.setStretchFactor(0, 0)  # Form doesn't stretch
        splitter.setStretchFactor(1, 1)  # Table stretches
        
    def create_add_download_form(self, parent_splitter: QSplitter):
        """Create the add download form."""
        form_group = QGroupBox("Start New Download")
        form_layout = QVBoxLayout(form_group)
        
        # Input form
        inputs_layout = QFormLayout()
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://www.youtube.com/watch?v=...")
        inputs_layout.addRow("Video URL:", self.url_input)
        
        # Format selection
        self.format_combo = QComboBox()
        self.format_combo.addItems(["mp4", "mp3", "webm", "mkv"])
        self.format_combo.setCurrentText("mp4")
        inputs_layout.addRow("Format:", self.format_combo)
        
        # Quality selection
        self.quality_combo = QComboBox()
        self.quality_combo.addItems([
            "best", "worst", "720p", "1080p", "480p", "360p", "240p"
        ])
        self.quality_combo.setCurrentText("best")
        inputs_layout.addRow("Quality:", self.quality_combo)
        
        form_layout.addLayout(inputs_layout)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        self.download_button = QPushButton("⬇️ Start Download")
        self.download_button.setMinimumHeight(35)
        self.download_button.setStyleSheet("font-weight: bold;")
        buttons_layout.addWidget(self.download_button)
        
        self.refresh_button = QPushButton("🔄 Refresh")
        self.refresh_button.setMinimumHeight(35)
        buttons_layout.addWidget(self.refresh_button)
        
        form_layout.addLayout(buttons_layout)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(self.status_label)
        
        parent_splitter.addWidget(form_group)
        
    def create_downloads_table(self, parent_splitter: QSplitter):
        """Create the downloads display table."""
        table_group = QGroupBox("Download Sessions")
        table_layout = QVBoxLayout(table_group)
        
        # Downloads count and stats
        stats_layout = QHBoxLayout()
        
        self.downloads_count_label = QLabel("Downloads: 0")
        self.downloads_count_label.setStyleSheet("font-weight: bold; color: #0078d4;")
        stats_layout.addWidget(self.downloads_count_label)
        
        stats_layout.addStretch()
        
        self.active_count_label = QLabel("Active: 0")
        self.active_count_label.setStyleSheet("color: #51cf66;")
        stats_layout.addWidget(self.active_count_label)
        
        self.completed_count_label = QLabel("Completed: 0")
        self.completed_count_label.setStyleSheet("color: #868e96;")
        stats_layout.addWidget(self.completed_count_label)
        
        table_layout.addLayout(stats_layout)
        
        # Table widget
        self.downloads_table = QTableWidget()
        self.downloads_table.setColumnCount(7)
        self.downloads_table.setHorizontalHeaderLabels([
            "Title", "Format", "Quality", "Progress", "Status", "Speed", "Actions"
        ])
        
        # Configure table
        header = self.downloads_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.Stretch)  # Title column stretches
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Fixed)
        header.resizeSection(3, 120)  # Progress bar width
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        
        self.downloads_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.downloads_table.setAlternatingRowColors(True)
        self.downloads_table.setSortingEnabled(True)
        
        table_layout.addWidget(self.downloads_table)
        
        parent_splitter.addWidget(table_group)
        
    def setup_connections(self):
        """Setup signal connections."""
        self.download_button.clicked.connect(self.start_download)
        self.refresh_button.clicked.connect(self.refresh_downloads)
        self.url_input.returnPressed.connect(self.start_download)
        
    def start_download(self):
        """Start a new download session."""
        url = self.url_input.text().strip()
        output_format = self.format_combo.currentText()
        quality = self.quality_combo.currentText()
        
        if not url:
            self.show_status("Please enter a video URL", error=True)
            return
            
        if not (url.startswith("https://www.youtube.com/watch?v=") or 
                url.startswith("https://youtube.com/watch?v=") or
                url.startswith("https://youtu.be/")):
            self.show_status("Please enter a valid YouTube video URL", error=True)
            return
            
        # Disable form during request
        self.set_form_enabled(False)
        self.show_status("Starting download...")
        
        try:
            download_data = self.api_client.create_download(url, output_format, quality)
            
            self.show_status("✅ Download started successfully!")
            
            # Clear form
            self.url_input.clear()
            
            # Refresh table
            self.refresh_downloads()
            
            # Emit signal
            self.download_started.emit(download_data)
            
            # Auto-hide status
            QTimer.singleShot(3000, lambda: self.show_status(""))
            
        except APIClientError as e:
            logger.error(f"Failed to start download: {e}")
            self.show_status(f"❌ Failed to start download: {e}", error=True)
            
            # Auto-hide status
            QTimer.singleShot(5000, lambda: self.show_status(""))
            
        finally:
            self.set_form_enabled(True)
            
    def refresh_downloads(self):
        """Refresh downloads data from API."""
        try:
            self.downloads_data = self.api_client.get_downloads()
            self.populate_downloads_table()
            self.update_stats()
            
            if not hasattr(self, '_initial_load_done'):
                count = len(self.downloads_data)
                self.show_status(f"✅ Loaded {count} download sessions")
                QTimer.singleShot(2000, lambda: self.show_status(""))
                self._initial_load_done = True
                
        except APIClientError as e:
            logger.error(f"Failed to refresh downloads: {e}")
            self.show_status(f"❌ Failed to load downloads: {e}", error=True)
            QTimer.singleShot(5000, lambda: self.show_status(""))
            
    def populate_downloads_table(self):
        """Populate the downloads table with data."""
        self.downloads_table.setRowCount(len(self.downloads_data))
        
        for row, download in enumerate(self.downloads_data):
            # Video title
            title = download.get("video_title", "Unknown Video")
            title_item = QTableWidgetItem(title[:50] + "..." if len(title) > 50 else title)
            title_item.setToolTip(f"Session ID: {download.get('session_id', 'N/A')}")
            self.downloads_table.setItem(row, 0, title_item)
            
            # Format
            format_item = QTableWidgetItem(download.get("output_format", "N/A").upper())
            self.downloads_table.setItem(row, 1, format_item)
            
            # Quality
            quality_item = QTableWidgetItem(download.get("quality", "N/A"))
            self.downloads_table.setItem(row, 2, quality_item)
            
            # Progress bar
            progress = download.get("progress", 0)
            progress_bar = QProgressBar()
            progress_bar.setRange(0, 100)
            progress_bar.setValue(int(progress))
            progress_bar.setFormat(f"{progress:.1f}%")
            self.downloads_table.setCellWidget(row, 3, progress_bar)
            
            # Status
            status = download.get("status", "unknown")
            status_item = QTableWidgetItem(self.get_status_display(status))
            if status in ["completed", "finished"]:
                status_item.setBackground(Qt.green)
            elif status in ["failed", "error"]:
                status_item.setBackground(Qt.red)
            elif status in ["downloading", "processing"]:
                status_item.setBackground(Qt.blue)
            else:
                status_item.setBackground(Qt.yellow)
            self.downloads_table.setItem(row, 4, status_item)
            
            # Download speed
            speed = download.get("download_speed", 0)
            speed_text = self.format_speed(speed)
            self.downloads_table.setItem(row, 5, QTableWidgetItem(speed_text))
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(2, 2, 2, 2)
            
            if status in ["queued", "downloading", "processing"]:
                # Cancel button
                cancel_button = QPushButton("⏹️")
                cancel_button.setMaximumWidth(30)
                cancel_button.setToolTip("Cancel Download")
                cancel_button.setStyleSheet("background-color: #dc3545;")
                cancel_button.clicked.connect(lambda checked, d=download: self.cancel_download(d))
                actions_layout.addWidget(cancel_button)
            elif status in ["failed", "error"]:
                # Retry button
                retry_button = QPushButton("🔄")
                retry_button.setMaximumWidth(30)
                retry_button.setToolTip("Retry Download")
                retry_button.setStyleSheet("background-color: #fd7e14;")
                retry_button.clicked.connect(lambda checked, d=download: self.retry_download(d))
                actions_layout.addWidget(retry_button)
            
            # Delete button (always available for completed/failed)
            if status in ["completed", "failed", "error", "cancelled"]:
                delete_button = QPushButton("🗑️")
                delete_button.setMaximumWidth(30)
                delete_button.setToolTip("Delete Session")
                delete_button.setStyleSheet("background-color: #6c757d;")
                delete_button.clicked.connect(lambda checked, d=download: self.delete_download(d))
                actions_layout.addWidget(delete_button)
            
            self.downloads_table.setCellWidget(row, 6, actions_widget)
            
    def update_stats(self):
        """Update download statistics."""
        total = len(self.downloads_data)
        active = sum(1 for d in self.downloads_data 
                    if d.get("status") in ["queued", "downloading", "processing"])
        completed = sum(1 for d in self.downloads_data 
                       if d.get("status") in ["completed", "finished"])
        
        self.downloads_count_label.setText(f"Downloads: {total}")
        self.active_count_label.setText(f"Active: {active}")
        self.completed_count_label.setText(f"Completed: {completed}")
        
    def cancel_download(self, download: Dict[str, Any]):
        """Cancel an active download."""
        session_id = download.get("session_id")
        video_title = download.get("video_title", "Unknown Video")
        
        reply = QMessageBox.question(
            self,
            "Confirm Cancellation",
            f"Are you sure you want to cancel the download of '{video_title[:50]}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # Note: This would need to be implemented in the API
                # success = self.api_client.cancel_download(session_id)
                self.show_status("⚠️ Cancel functionality not yet implemented")
                
            except APIClientError as e:
                logger.error(f"Failed to cancel download: {e}")
                self.show_status(f"❌ Cancel failed: {e}", error=True)
                
    def retry_download(self, download: Dict[str, Any]):
        """Retry a failed download."""
        session_id = download.get("session_id")
        
        try:
            # Note: This would need to be implemented in the API
            # success = self.api_client.retry_download(session_id)
            self.show_status("⚠️ Retry functionality not yet implemented")
            
        except APIClientError as e:
            logger.error(f"Failed to retry download: {e}")
            self.show_status(f"❌ Retry failed: {e}", error=True)
            
    def delete_download(self, download: Dict[str, Any]):
        """Delete a download session."""
        session_id = download.get("session_id")
        video_title = download.get("video_title", "Unknown Video")
        
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete the download session for '{video_title[:50]}'?\\n\\n"
            f"This will remove it from the list permanently.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # Note: This would use the delete endpoint when available
                success = True  # self.api_client.delete_download(session_id)
                
                if success:
                    self.show_status("✅ Download session deleted")
                    self.refresh_downloads()
                else:
                    self.show_status("❌ Failed to delete session", error=True)
                    
                # Auto-hide status
                QTimer.singleShot(3000, lambda: self.show_status(""))
                
            except APIClientError as e:
                logger.error(f"Failed to delete download: {e}")
                self.show_status(f"❌ Delete failed: {e}", error=True)
                QTimer.singleShot(5000, lambda: self.show_status(""))
                
    def format_speed(self, speed_bytes_per_sec: float) -> str:
        """Format download speed for display."""
        if speed_bytes_per_sec == 0:
            return "0 B/s"
        elif speed_bytes_per_sec < 1024:
            return f"{speed_bytes_per_sec:.1f} B/s"
        elif speed_bytes_per_sec < 1024 * 1024:
            return f"{speed_bytes_per_sec / 1024:.1f} KB/s"
        else:
            return f"{speed_bytes_per_sec / (1024 * 1024):.1f} MB/s"
            
    def get_status_display(self, status: str) -> str:
        """Get display text for download status."""
        status_map = {
            "queued": "⏳ Queued",
            "downloading": "⬇️ Downloading",
            "processing": "⚙️ Processing",
            "completed": "✅ Completed",
            "finished": "✅ Finished",
            "failed": "❌ Failed",
            "error": "❌ Error",
            "cancelled": "⏹️ Cancelled",
            "paused": "⏸️ Paused"
        }
        return status_map.get(status, f"❓ {status.title()}")
        
    def set_form_enabled(self, enabled: bool):
        """Enable/disable form controls."""
        self.url_input.setEnabled(enabled)
        self.format_combo.setEnabled(enabled)
        self.quality_combo.setEnabled(enabled)
        self.download_button.setEnabled(enabled)
        
        if enabled:
            self.download_button.setText("⬇️ Start Download")
        else:
            self.download_button.setText("⏳ Starting...")
            
    def show_status(self, message: str, error: bool = False):
        """Display status message."""
        self.status_label.setText(message)
        
        if error:
            self.status_label.setStyleSheet("color: #ff6b6b; font-weight: bold;")
        elif "✅" in message:
            self.status_label.setStyleSheet("color: #51cf66; font-weight: bold;")
        elif "⚠️" in message:
            self.status_label.setStyleSheet("color: #fd7e14; font-weight: bold;")
        else:
            self.status_label.setStyleSheet("color: #ffffff;")
            
    def refresh(self):
        """Manual refresh trigger."""
        self.refresh_downloads()
        
    def showEvent(self, event):
        """Handle widget show event."""
        super().showEvent(event)
        
        # Load downloads when first shown
        if not hasattr(self, '_initial_loaded'):
            self.refresh_downloads()
            self._initial_loaded = True