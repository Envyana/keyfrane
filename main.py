#!/usr/bin/env python3
"""
Keyframe Pro Clone - Media Player dengan PyQt dan FFmpeg
Aplikasi media player yang meniru UI Keyframe Pro
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtCore import Qt
from ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Keyframe Pro Clone")
    app.setApplicationVersion("1.0")
    
    # Set style
    app.setStyle('Fusion')
    
    # Apply dark theme
    dark_stylesheet = """
    QMainWindow {
        background-color: #2b2b2b;
        color: #ffffff;
    }
    QWidget {
        background-color: #2b2b2b;
        color: #ffffff;
    }
    QTreeWidget {
        background-color: #353535;
        border: 1px solid #555555;
    }
    QTabWidget::pane {
        border: 1px solid #555555;
        background-color: #353535;
    }
    QTabBar::tab {
        background-color: #404040;
        color: #ffffff;
        padding: 8px 16px;
        margin-right: 2px;
    }
    QTabBar::tab:selected {
        background-color: #555555;
    }
    QPushButton {
        background-color: #404040;
        border: 1px solid #555555;
        color: #ffffff;
        padding: 8px 16px;
        border-radius: 4px;
    }
    QPushButton:hover {
        background-color: #505050;
    }
    QPushButton:pressed {
        background-color: #606060;
    }
    QSlider::groove:horizontal {
        background-color: #404040;
        height: 6px;
        border-radius: 3px;
    }
    QSlider::handle:horizontal {
        background-color: #ffffff;
        width: 18px;
        height: 18px;
        border-radius: 9px;
        margin: -6px 0;
    }
    QLabel {
        color: #ffffff;
    }
    """
    
    app.setStyleSheet(dark_stylesheet)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
