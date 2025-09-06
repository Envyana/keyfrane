"""
Properties Panel - Panel untuk menampilkan properties media dan timeline
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QFrame, QGridLayout, QLineEdit, QSpinBox, QDoubleSpinBox,
    QCheckBox, QComboBox, QPushButton
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap
import os

class PropertiesPanel(QWidget):
    """Panel untuk menampilkan dan edit properties"""
    
    # Signals
    property_changed = pyqtSignal(str, object)  # property name, value
    
    def __init__(self):
        super().__init__()
        self.current_item = None
        self.current_item_type = None
        self.setup_ui()
        
    def setup_ui(self):
        """Setup UI panel"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Header
        self.header_label = QLabel("Properties")
        self.header_label.setFont(QFont("Arial", 10, QFont.Bold))
        layout.addWidget(self.header_label)
        
        # Scroll area untuk properties
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        
        # Widget content untuk scroll area
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(5, 5, 5, 5)
        self.content_layout.setSpacing(10)
        
        scroll_area.setWidget(self.content_widget)
        layout.addWidget(scroll_area)
        
        # Default content
        self.show_empty_properties()
        
    def clear_properties(self):
        """Hapus semua properties"""
        # Hapus semua widget dari layout
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
    def show_empty_properties(self):
        """Tampilkan state kosong"""
        self.clear_properties()
        
        empty_label = QLabel("No item selected")
        empty_label.setAlignment(Qt.AlignCenter)
        empty_label.setStyleSheet("color: #888888; font-style: italic;")
        self.content_layout.addWidget(empty_label)
        
        self.content_layout.addStretch()
        
    def show_media_properties(self, file_path):
        """Tampilkan properties media file"""
        self.clear_properties()
        self.current_item = file_path
        self.current_item_type = "media"
        
        if not os.path.exists(file_path):
            error_label = QLabel(f"File not found: {file_path}")
            error_label.setStyleSheet("color: #ff6666;")
            self.content_layout.addWidget(error_label)
            return
            
        # File info section
        self.add_section_header("File Information")
        
        filename = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        file_size_mb = file_size / (1024 * 1024)
        
        self.add_property_row("Name", filename, readonly=True)
        self.add_property_row("Path", file_path, readonly=True)
        self.add_property_row("Size", f"{file_size_mb:.2f} MB", readonly=True)
        
        # Media info section (akan diupdate oleh FFmpeg)
        self.add_section_header("Media Information")
        
        # Placeholder untuk info yang akan didapat dari FFmpeg
        self.add_property_row("Duration", "Loading...", readonly=True)
        self.add_property_row("Resolution", "Loading...", readonly=True)
        self.add_property_row("Frame Rate", "Loading...", readonly=True)
        self.add_property_row("Codec", "Loading...", readonly=True)
        self.add_property_row("Bitrate", "Loading...", readonly=True)
        
        # Transform section
        self.add_section_header("Transform")
        
        self.add_property_row("Position X", 0.0, editable=True, widget_type="double")
        self.add_property_row("Position Y", 0.0, editable=True, widget_type="double")
        self.add_property_row("Scale X", 100.0, editable=True, widget_type="double", suffix="%")
        self.add_property_row("Scale Y", 100.0, editable=True, widget_type="double", suffix="%")
        self.add_property_row("Rotation", 0.0, editable=True, widget_type="double", suffix="°")
        
        # Video section
        self.add_section_header("Video")
        
        self.add_property_row("Opacity", 100.0, editable=True, widget_type="double", 
                             min_val=0.0, max_val=100.0, suffix="%")
        self.add_property_row("Blend Mode", "Normal", editable=True, widget_type="combo",
                             options=["Normal", "Multiply", "Screen", "Overlay", "Soft Light", "Hard Light"])
        
        # Audio section
        self.add_section_header("Audio")
        
        self.add_property_row("Volume", 100.0, editable=True, widget_type="double",
                             min_val=0.0, max_val=200.0, suffix="%")
        self.add_property_row("Mute", False, editable=True, widget_type="checkbox")
        
        self.content_layout.addStretch()
        
    def show_timeline_properties(self, timeline_name):
        """Tampilkan properties timeline"""
        self.clear_properties()
        self.current_item = timeline_name
        self.current_item_type = "timeline"
        
        # Timeline info section
        self.add_section_header("Timeline Information")
        
        self.add_property_row("Name", timeline_name, readonly=True)
        self.add_property_row("Duration", "00:00:00:00", readonly=True)
        self.add_property_row("Tracks", "0", readonly=True)
        
        # Timeline settings section
        self.add_section_header("Timeline Settings")
        
        self.add_property_row("Frame Rate", 30.0, editable=True, widget_type="double", suffix="fps")
        self.add_property_row("Resolution Width", 1920, editable=True, widget_type="int")
        self.add_property_row("Resolution Height", 1080, editable=True, widget_type="int")
        self.add_property_row("Sample Rate", 48000, editable=True, widget_type="int", suffix="Hz")
        
        self.content_layout.addStretch()
        
    def add_section_header(self, title):
        """Tambah header section"""
        header = QLabel(title)
        header.setFont(QFont("Arial", 9, QFont.Bold))
        header.setStyleSheet("color: #cccccc; padding: 5px 0px;")
        self.content_layout.addWidget(header)
        
        # Separator line
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #555555;")
        self.content_layout.addWidget(line)
        
    def add_property_row(self, label, value, readonly=False, editable=False, 
                        widget_type="text", min_val=None, max_val=None, 
                        suffix="", options=None):
        """Tambah baris property"""
        row_widget = QWidget()
        row_layout = QGridLayout(row_widget)
        row_layout.setContentsMargins(0, 2, 0, 2)
        row_layout.setSpacing(5)
        
        # Label
        label_widget = QLabel(label + ":")
        label_widget.setMinimumWidth(80)
        label_widget.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row_layout.addWidget(label_widget, 0, 0)
        
        # Value widget
        if readonly or not editable:
            value_widget = QLabel(str(value))
            value_widget.setStyleSheet("padding: 2px; background-color: #404040; border: 1px solid #555555;")
        else:
            if widget_type == "int":
                value_widget = QSpinBox()
                if min_val is not None:
                    value_widget.setMinimum(min_val)
                if max_val is not None:
                    value_widget.setMaximum(max_val)
                else:
                    value_widget.setMaximum(999999)
                value_widget.setValue(int(value))
                if suffix:
                    value_widget.setSuffix(f" {suffix}")
                    
            elif widget_type == "double":
                value_widget = QDoubleSpinBox()
                if min_val is not None:
                    value_widget.setMinimum(min_val)
                if max_val is not None:
                    value_widget.setMaximum(max_val)
                else:
                    value_widget.setMaximum(999999.0)
                value_widget.setValue(float(value))
                value_widget.setDecimals(2)
                if suffix:
                    value_widget.setSuffix(f" {suffix}")
                    
            elif widget_type == "checkbox":
                value_widget = QCheckBox()
                value_widget.setChecked(bool(value))
                
            elif widget_type == "combo":
                value_widget = QComboBox()
                if options:
                    value_widget.addItems(options)
                    if str(value) in options:
                        value_widget.setCurrentText(str(value))
                        
            else:  # text
                value_widget = QLineEdit()
                value_widget.setText(str(value))
                
        row_layout.addWidget(value_widget, 0, 1)
        
        self.content_layout.addWidget(row_widget)
        
        return value_widget
        
    def update_media_info(self, info_dict):
        """Update media info dari FFmpeg"""
        # TODO: Implement update dari FFmpeg probe
        pass
