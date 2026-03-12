"""
Simplified theme for the GBA4 application
Focus on map functionality with improved colors
"""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette, QColor, QFont
from PyQt6.QtWidgets import QApplication


class AquaticTheme:
    """Simplified aquatic-themed styling"""
    
    def __init__(self):
        self.colors = {
            'primary': QColor(0, 102, 153),      # Deep ocean blue
            'secondary': QColor(0, 153, 204),    # Bright ocean blue
            'accent': QColor(0, 204, 255),       # Light cyan
            'background': QColor(70, 130, 180), # Steel blue background
            'surface': QColor(255, 255, 255),   # Pure white
            'text': QColor(0, 0, 0),            # Black text for visibility
            'text_secondary': QColor(70, 70, 70), # Dark gray
            'success': QColor(34, 139, 34),      # Forest green
            'warning': QColor(255, 165, 0),      # Orange
            'error': QColor(220, 20, 60),        # Crimson
            'border': QColor(100, 149, 237),     # Cornflower blue
            'hover': QColor(135, 206, 235),     # Sky blue
        }
        
        self.fonts = {
            'title': QFont("Arial", 16, QFont.Weight.Bold),
            'heading': QFont("Arial", 14, QFont.Weight.Bold),
            'subheading': QFont("Arial", 12, QFont.Weight.Bold),
            'body': QFont("Arial", 10),
            'small': QFont("Arial", 9),
        }
    
    def apply_theme(self, app: QApplication):
        """Apply the simplified theme to the application"""
        palette = QPalette()
        
        # Set color roles
        palette.setColor(QPalette.ColorRole.Window, self.colors['background'])
        palette.setColor(QPalette.ColorRole.WindowText, self.colors['text'])
        palette.setColor(QPalette.ColorRole.Base, self.colors['surface'])
        palette.setColor(QPalette.ColorRole.AlternateBase, self.colors['background'])
        palette.setColor(QPalette.ColorRole.ToolTipBase, self.colors['surface'])
        palette.setColor(QPalette.ColorRole.ToolTipText, self.colors['text'])
        palette.setColor(QPalette.ColorRole.Text, self.colors['text'])
        palette.setColor(QPalette.ColorRole.Button, self.colors['primary'])
        palette.setColor(QPalette.ColorRole.ButtonText, self.colors['surface'])
        palette.setColor(QPalette.ColorRole.BrightText, self.colors['accent'])
        palette.setColor(QPalette.ColorRole.Link, self.colors['secondary'])
        palette.setColor(QPalette.ColorRole.Highlight, self.colors['accent'])
        palette.setColor(QPalette.ColorRole.HighlightedText, self.colors['text'])
        
        app.setPalette(palette)
        
        # Set application stylesheet
        stylesheet = self.get_stylesheet()
        app.setStyleSheet(stylesheet)
    
    def get_stylesheet(self) -> str:
        """Get the complete stylesheet for the simplified theme"""
        return f"""
        QMainWindow {{
            background-color: {self.colors['background'].name()};
            color: {self.colors['text'].name()};
        }}
        
        QWidget {{
            background-color: {self.colors['background'].name()};
            color: {self.colors['text'].name()};
            font-family: Arial;
            font-size: 10pt;
        }}
        
        QPushButton {{
            background-color: {self.colors['primary'].name()};
            color: white;
            border: 2px solid {self.colors['border'].name()};
            border-radius: 8px;
            padding: 8px 16px;
            font-weight: bold;
            min-height: 20px;
        }}
        
        QPushButton:hover {{
            background-color: {self.colors['hover'].name()};
            border-color: {self.colors['secondary'].name()};
        }}
        
        QPushButton:pressed {{
            background-color: {self.colors['secondary'].name()};
        }}
        
        QPushButton:disabled {{
            background-color: {self.colors['border'].name()};
            color: {self.colors['text_secondary'].name()};
        }}
        
        QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
            background-color: {self.colors['surface'].name()};
            border: 2px solid {self.colors['border'].name()};
            border-radius: 4px;
            padding: 6px;
            color: {self.colors['text'].name()};
            font-size: 11pt;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
            border-color: {self.colors['accent'].name()};
        }}
        
        QGroupBox {{
            font-weight: bold;
            font-size: 12pt;
            color: {self.colors['primary'].name()};
            border: 2px solid {self.colors['border'].name()};
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            background-color: {self.colors['background'].name()};
        }}
        
        QTabWidget::pane {{
            border: 1px solid {self.colors['border'].name()};
            background-color: {self.colors['surface'].name()};
        }}
        
        QTabBar::tab {{
            background-color: {self.colors['surface'].name()};
            border: 1px solid {self.colors['border'].name()};
            padding: 8px 16px;
            margin-right: 2px;
            color: black;
            font-weight: bold;
        }}
        
        QTabBar::tab:selected {{
            background-color: {self.colors['primary'].name()};
            color: white;
        }}
        
        QTabBar::tab:hover {{
            background-color: {self.colors['hover'].name()};
            color: black;
        }}
        
        QListWidget {{
            background-color: {self.colors['surface'].name()};
            border: 1px solid {self.colors['border'].name()};
            border-radius: 4px;
            selection-background-color: {self.colors['accent'].name()};
        }}
        
        QListWidget::item {{
            padding: 6px;
            border-bottom: 1px solid #E0E0E0;
        }}
        
        QListWidget::item:selected {{
            background-color: {self.colors['accent'].name()};
        }}
        
        QLabel {{
            color: {self.colors['text'].name()};
        }}
        
        QLabel[class="title"] {{
            font-size: 18pt;
            font-weight: bold;
            color: {self.colors['primary'].name()};
        }}
        
        QLabel[class="heading"] {{
            font-size: 14pt;
            font-weight: bold;
            color: {self.colors['primary'].name()};
        }}
        
        QLabel[class="subheading"] {{
            font-size: 12pt;
            font-weight: bold;
            color: {self.colors['secondary'].name()};
        }}
        """