"""
Theme Manager for YtDownloader Desktop Application

Provides theme switching capabilities between dark and light themes
with configurable font sizes for better accessibility.
"""

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QFont


class ThemeManager(QObject):
    """Manages application themes and font sizes."""
    
    theme_changed = Signal(str)  # Emitted when theme changes
    font_size_changed = Signal(int)  # Emitted when font size changes
    
    def __init__(self):
        super().__init__()
        self._current_theme = "dark"
        self._font_size = 12  # Increased default font size
        
    @property
    def current_theme(self) -> str:
        """Get the current theme name."""
        return self._current_theme
        
    @property
    def font_size(self) -> int:
        """Get the current font size."""
        return self._font_size
        
    def set_theme(self, theme_name: str):
        """Set the application theme."""
        if theme_name not in ["dark", "light"]:
            raise ValueError("Theme must be 'dark' or 'light'")
            
        self._current_theme = theme_name
        self._apply_theme()
        self.theme_changed.emit(theme_name)
        
    def set_font_size(self, size: int):
        """Set the application font size."""
        if size < 8 or size > 24:
            raise ValueError("Font size must be between 8 and 24")
            
        self._font_size = size
        self._apply_theme()  # Re-apply theme with new font size
        self.font_size_changed.emit(size)
        
    def toggle_theme(self):
        """Toggle between dark and light themes."""
        new_theme = "light" if self._current_theme == "dark" else "dark"
        self.set_theme(new_theme)
        
    def increase_font_size(self):
        """Increase font size by 1pt (up to maximum)."""
        if self._font_size < 24:
            self.set_font_size(self._font_size + 1)
            
    def decrease_font_size(self):
        """Decrease font size by 1pt (down to minimum)."""
        if self._font_size > 8:
            self.set_font_size(self._font_size - 1)
            
    def _apply_theme(self):
        """Apply the current theme to the application."""
        app = QApplication.instance()
        if not app:
            return
            
        # Set application font
        font = QFont("Segoe UI", self._font_size)
        app.setFont(font)
        
        if self._current_theme == "dark":
            app.setStyleSheet(self._get_dark_theme_stylesheet())
        else:
            app.setStyleSheet(self._get_light_theme_stylesheet())
            
    def _get_dark_theme_stylesheet(self) -> str:
        """Get the dark theme stylesheet."""
        return f"""
        QMainWindow {{
            background-color: #2b2b2b;
            color: #ffffff;
        }}
        
        QWidget {{
            background-color: #2b2b2b;
            color: #ffffff;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: {self._font_size}pt;
        }}
        
        QPushButton {{
            background-color: #0078d4;
            border: none;
            color: white;
            padding: 10px 18px;
            border-radius: 6px;
            font-weight: bold;
            font-size: {self._font_size}pt;
            min-height: 16px;
        }}
        
        QPushButton:hover {{
            background-color: #106ebe;
        }}
        
        QPushButton:pressed {{
            background-color: #005a9e;
        }}
        
        QPushButton:disabled {{
            background-color: #404040;
            color: #808080;
        }}
        
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background-color: #404040;
            border: 2px solid #606060;
            border-radius: 6px;
            padding: 8px;
            selection-background-color: #0078d4;
            font-size: {self._font_size}pt;
            min-height: 16px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: #0078d4;
        }}
        
        QLabel {{
            color: #ffffff;
            font-size: {self._font_size}pt;
        }}
        
        QGroupBox {{
            font-weight: bold;
            border: 2px solid #606060;
            border-radius: 8px;
            margin-top: 12px;
            padding-top: 8px;
            font-size: {self._font_size}pt;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 8px 0 8px;
        }}
        
        QTabWidget::pane {{
            border: 1px solid #606060;
            background-color: #2b2b2b;
        }}
        
        QTabBar::tab {{
            background-color: #404040;
            color: #ffffff;
            padding: 12px 16px;
            border: 1px solid #606060;
            border-bottom: none;
            font-size: {self._font_size}pt;
            min-width: 80px;
        }}
        
        QTabBar::tab:selected {{
            background-color: #0078d4;
        }}
        
        QProgressBar {{
            border: 2px solid #606060;
            border-radius: 6px;
            text-align: center;
            background-color: #404040;
            font-size: {self._font_size}pt;
            min-height: 20px;
        }}
        
        QProgressBar::chunk {{
            background-color: #0078d4;
            border-radius: 4px;
        }}
        
        QMenuBar {{
            background-color: #2b2b2b;
            color: #ffffff;
            border-bottom: 1px solid #606060;
            font-size: {self._font_size}pt;
            padding: 4px;
        }}
        
        QMenuBar::item {{
            padding: 8px 12px;
        }}
        
        QMenuBar::item:selected {{
            background-color: #0078d4;
        }}
        
        QMenu {{
            background-color: #404040;
            color: #ffffff;
            border: 1px solid #606060;
            font-size: {self._font_size}pt;
        }}
        
        QMenu::item {{
            padding: 8px 16px;
        }}
        
        QMenu::item:selected {{
            background-color: #0078d4;
        }}
        
        QStatusBar {{
            background-color: #404040;
            color: #ffffff;
            border-top: 1px solid #606060;
            font-size: {self._font_size}pt;
            min-height: 24px;
        }}
        
        QTableWidget {{
            gridline-color: #606060;
            background-color: #2b2b2b;
            alternate-background-color: #353535;
            selection-background-color: #0078d4;
            font-size: {self._font_size}pt;
        }}
        
        QHeaderView::section {{
            background-color: #404040;
            color: #ffffff;
            padding: 8px;
            border: 1px solid #606060;
            font-size: {self._font_size}pt;
            font-weight: bold;
        }}
        """
        
    def _get_light_theme_stylesheet(self) -> str:
        """Get the light theme stylesheet."""
        return f"""
        QMainWindow {{
            background-color: #ffffff;
            color: #000000;
        }}
        
        QWidget {{
            background-color: #ffffff;
            color: #000000;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: {self._font_size}pt;
        }}
        
        QPushButton {{
            background-color: #0078d4;
            border: none;
            color: white;
            padding: 10px 18px;
            border-radius: 6px;
            font-weight: bold;
            font-size: {self._font_size}pt;
            min-height: 16px;
        }}
        
        QPushButton:hover {{
            background-color: #106ebe;
        }}
        
        QPushButton:pressed {{
            background-color: #005a9e;
        }}
        
        QPushButton:disabled {{
            background-color: #cccccc;
            color: #666666;
        }}
        
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background-color: #ffffff;
            border: 2px solid #cccccc;
            border-radius: 6px;
            padding: 8px;
            selection-background-color: #0078d4;
            font-size: {self._font_size}pt;
            min-height: 16px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: #0078d4;
        }}
        
        QLabel {{
            color: #000000;
            font-size: {self._font_size}pt;
        }}
        
        QGroupBox {{
            font-weight: bold;
            border: 2px solid #cccccc;
            border-radius: 8px;
            margin-top: 12px;
            padding-top: 8px;
            font-size: {self._font_size}pt;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 8px 0 8px;
        }}
        
        QTabWidget::pane {{
            border: 1px solid #cccccc;
            background-color: #ffffff;
        }}
        
        QTabBar::tab {{
            background-color: #f0f0f0;
            color: #000000;
            padding: 12px 16px;
            border: 1px solid #cccccc;
            border-bottom: none;
            font-size: {self._font_size}pt;
            min-width: 80px;
        }}
        
        QTabBar::tab:selected {{
            background-color: #0078d4;
            color: #ffffff;
        }}
        
        QProgressBar {{
            border: 2px solid #cccccc;
            border-radius: 6px;
            text-align: center;
            background-color: #f0f0f0;
            font-size: {self._font_size}pt;
            min-height: 20px;
        }}
        
        QProgressBar::chunk {{
            background-color: #0078d4;
            border-radius: 4px;
        }}
        
        QMenuBar {{
            background-color: #f0f0f0;
            color: #000000;
            border-bottom: 1px solid #cccccc;
            font-size: {self._font_size}pt;
            padding: 4px;
        }}
        
        QMenuBar::item {{
            padding: 8px 12px;
        }}
        
        QMenuBar::item:selected {{
            background-color: #0078d4;
            color: #ffffff;
        }}
        
        QMenu {{
            background-color: #ffffff;
            color: #000000;
            border: 1px solid #cccccc;
            font-size: {self._font_size}pt;
        }}
        
        QMenu::item {{
            padding: 8px 16px;
        }}
        
        QMenu::item:selected {{
            background-color: #0078d4;
            color: #ffffff;
        }}
        
        QStatusBar {{
            background-color: #f0f0f0;
            color: #000000;
            border-top: 1px solid #cccccc;
            font-size: {self._font_size}pt;
            min-height: 24px;
        }}
        
        QTableWidget {{
            gridline-color: #cccccc;
            background-color: #ffffff;
            alternate-background-color: #f8f8f8;
            selection-background-color: #0078d4;
            font-size: {self._font_size}pt;
        }}
        
        QHeaderView::section {{
            background-color: #f0f0f0;
            color: #000000;
            padding: 8px;
            border: 1px solid #cccccc;
            font-size: {self._font_size}pt;
            font-weight: bold;
        }}
        """


# Global theme manager instance
theme_manager = ThemeManager()