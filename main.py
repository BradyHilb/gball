#!/usr/bin/env python3
"""
GBA Underwater Acoustic Propagation Tool
Tabbed interface for Lloyd's Mirror acoustic propagation modeling with map visualization
"""

import sys
from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow
from src.utils.theme import AquaticTheme


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Apply the aquatic theme
    theme = AquaticTheme()
    theme.apply_theme(app)
    
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()