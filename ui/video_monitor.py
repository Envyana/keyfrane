"""
Video Monitor - Panel untuk preview/monitor video
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSlider, QFrame, QSizePolicy, QComboBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QObject
from PyQt5.QtGui import QPixmap, QPainter, QFont, QColor, QPen
import os

class VideoMonitor(QWidget):
    """Monitor untuk preview video dengan kontrol zoom dan audio"""
    
    # Signals
    position_changed = pyqtSignal(float)  # Current position in seconds
    duration_changed = pyqtSignal(float)  # Total duration in seconds
    
    def __init__(self):
        super().__init__()
        self.current_media = None
        self.current_position = 0.0
        self.duration = 0.0
        self.is_playing = False
        self.zoom_level = 100  # Percentage
        self.volume = 100  # Percentage
        self.is_muted = False
        
        self.setup_ui()
        self.setup_timer()
        
    def setup_ui(self):
        """Setup UI monitor"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Header dengan kontrol
        header_layout = QHBoxLayout()
        
        # Zoom controls
        zoom_label = QLabel("Zoom:")
        header_layout.addWidget(zoom_label)
        
        self.zoom_combo = QComboBox()
        self.zoom_combo.addItems([
            "25%", "50%", "75%", "100%", "125%", "150%", "200%", "Fit"
        ])
        self.zoom_combo.setCurrentText("100%")
        self.zoom_combo.currentTextChanged.connect(self.on_zoom_changed)
        header_layout.addWidget(self.zoom_combo)
        
        header_layout.addStretch()
        
        # Audio controls
        self.mute_btn = QPushButton("🔊")
        self.mute_btn.setMaximumWidth(30)
        self.mute_btn.setToolTip("Mute/Unmute")
        self.mute_btn.clicked.connect(self.toggle_mute)
        header_layout.addWidget(self.mute_btn)
        
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(100)
        self.volume_slider.setMaximumWidth(100)
        self.volume_slider.valueChanged.connect(self.on_volume_changed)
        header_layout.addWidget(self.volume_slider)
        
        self.volume_label = QLabel("100%")
        self.volume_label.setMinimumWidth(35)
        header_layout.addWidget(self.volume_label)
        
        layout.addLayout(header_layout)
        
        # Video display area
        self.video_frame = QFrame()
        self.video_frame.setFrameShape(QFrame.Box)
        self.video_frame.setLineWidth(1)
        self.video_frame.setStyleSheet("""
            QFrame {
                background-color: #1a1a1a;
                border: 1px solid #555555;
            }
        """)
        self.video_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Video label untuk menampilkan frame
        video_layout = QVBoxLayout(self.video_frame)
        video_layout.setContentsMargins(0, 0, 0, 0)
        
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("background-color: #000000; color: #888888;")
        self.video_label.setText("No media loaded")
        self.video_label.setMinimumHeight(300)
        
        video_layout.addWidget(self.video_label)
        
        layout.addWidget(self.video_frame)
        
        # Status info
        status_layout = QHBoxLayout()
        
        self.info_label = QLabel("No media")
        self.info_label.setStyleSheet("color: #cccccc; font-size: 10px;")
        status_layout.addWidget(self.info_label)
        
        status_layout.addStretch()
        
        self.position_label = QLabel("00:00:00 / 00:00:00")
        self.position_label.setStyleSheet("color: #cccccc; font-size: 10px;")
        status_layout.addWidget(self.position_label)
        
        layout.addLayout(status_layout)
        
    def setup_timer(self):
        """Setup timer untuk update posisi"""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_position)
        
    def load_media(self, file_path):
        """Load media file"""
        if not os.path.exists(file_path):
            self.show_error(f"File not found: {file_path}")
            return False
            
        self.current_media = file_path
        filename = os.path.basename(file_path)
        
        # Update info
        self.info_label.setText(f"Loaded: {filename}")
        
        # TODO: Implement FFmpeg integration untuk load video
        # Untuk sekarang, tampilkan placeholder
        self.video_label.setText(f"Video Preview\n{filename}\n\n(FFmpeg integration needed)")
        
        # Simulate duration
        self.duration = 120.0  # 2 minutes placeholder
        self.current_position = 0.0
        
        self.update_position_display()
        self.duration_changed.emit(self.duration)
        
        return True
        
    def show_error(self, message):
        """Tampilkan pesan error"""
        self.video_label.setText(f"Error: {message}")
        self.info_label.setText("Error")
        
    def toggle_playback(self):
        """Toggle play/pause"""
        if not self.current_media:
            return
            
        self.is_playing = not self.is_playing
        
        if self.is_playing:
            self.update_timer.start(33)  # ~30 FPS update
            self.info_label.setText(f"Playing: {os.path.basename(self.current_media)}")
        else:
            self.update_timer.stop()
            self.info_label.setText(f"Paused: {os.path.basename(self.current_media)}")
            
    def stop(self):
        """Stop playback"""
        self.is_playing = False
        self.update_timer.stop()
        self.current_position = 0.0
        self.update_position_display()
        
        if self.current_media:
            self.info_label.setText(f"Stopped: {os.path.basename(self.current_media)}")
        
    def seek(self, position):
        """Seek ke posisi tertentu (dalam seconds)"""
        if self.duration > 0:
            self.current_position = max(0, min(position, self.duration))
            self.update_position_display()
            self.position_changed.emit(self.current_position)
            
    def update_position(self):
        """Update posisi saat playback"""
        if self.is_playing and self.duration > 0:
            self.current_position += 0.033  # ~30 FPS
            if self.current_position >= self.duration:
                self.current_position = self.duration
                self.stop()
            else:
                self.update_position_display()
                self.position_changed.emit(self.current_position)
                
    def update_position_display(self):
        """Update tampilan posisi"""
        current_time = self.format_time(self.current_position)
        total_time = self.format_time(self.duration)
        self.position_label.setText(f"{current_time} / {total_time}")
        
    def format_time(self, seconds):
        """Format waktu ke HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        
    def on_zoom_changed(self, zoom_text):
        """Handle perubahan zoom"""
        if zoom_text == "Fit":
            # TODO: Implement fit to window
            self.zoom_level = 100
        else:
            try:
                self.zoom_level = int(zoom_text.replace("%", ""))
            except ValueError:
                self.zoom_level = 100
                
        # TODO: Apply zoom to video display
        
    def toggle_mute(self):
        """Toggle mute"""
        self.is_muted = not self.is_muted
        
        if self.is_muted:
            self.mute_btn.setText("🔇")
            self.volume_slider.setEnabled(False)
        else:
            self.mute_btn.setText("🔊")
            self.volume_slider.setEnabled(True)
            
        # TODO: Apply mute to audio backend
        
    def on_volume_changed(self, value):
        """Handle perubahan volume"""
        self.volume = value
        self.volume_label.setText(f"{value}%")
        
        # TODO: Apply volume to audio backend
        
    def get_current_frame(self):
        """Dapatkan frame saat ini sebagai QPixmap"""
        # TODO: Implement dengan FFmpeg
        return None
        
    def export_frame(self, file_path):
        """Export frame saat ini"""
        frame = self.get_current_frame()
        if frame:
            return frame.save(file_path)
        return False
