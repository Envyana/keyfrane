"""
Transport Controls - Kontrol transport untuk playback
"""

from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QSlider, 
    QLabel, QFrame, QCheckBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon

class TransportControls(QWidget):
    """Kontrol transport dengan play/pause, stop, step frame, dll"""
    
    # Signals
    play_pause_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    step_forward_clicked = pyqtSignal()
    step_backward_clicked = pyqtSignal()
    goto_start_clicked = pyqtSignal()
    goto_end_clicked = pyqtSignal()
    seek_requested = pyqtSignal(float)  # Position in seconds
    loop_toggled = pyqtSignal(bool)
    
    def __init__(self):
        super().__init__()
        self.is_playing = False
        self.duration = 0.0
        self.current_position = 0.0
        self.is_loop_enabled = False
        self.is_seeking = False
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup UI kontrol transport"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Timeline scrubber
        timeline_layout = QHBoxLayout()
        
        self.position_label = QLabel("00:00:00")
        self.position_label.setMinimumWidth(60)
        self.position_label.setStyleSheet("color: #cccccc; font-family: monospace;")
        timeline_layout.addWidget(self.position_label)
        
        # Scrubber slider
        self.scrubber = QSlider(Qt.Horizontal)
        self.scrubber.setRange(0, 1000)  # 0-1000 untuk presisi
        self.scrubber.setValue(0)
        self.scrubber.sliderPressed.connect(self.on_scrubber_pressed)
        self.scrubber.sliderMoved.connect(self.on_scrubber_moved)
        self.scrubber.sliderReleased.connect(self.on_scrubber_released)
        timeline_layout.addWidget(self.scrubber)
        
        self.duration_label = QLabel("00:00:00")
        self.duration_label.setMinimumWidth(60)
        self.duration_label.setStyleSheet("color: #cccccc; font-family: monospace;")
        timeline_layout.addWidget(self.duration_label)
        
        layout.addLayout(timeline_layout)
        
        # Transport buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(2)
        
        # Goto start
        self.goto_start_btn = QPushButton("⏮")
        self.goto_start_btn.setMaximumWidth(40)
        self.goto_start_btn.setToolTip("Go to Start")
        self.goto_start_btn.clicked.connect(self.on_goto_start)
        buttons_layout.addWidget(self.goto_start_btn)
        
        # Step backward
        self.step_back_btn = QPushButton("⏪")
        self.step_back_btn.setMaximumWidth(40)
        self.step_back_btn.setToolTip("Step Backward")
        self.step_back_btn.clicked.connect(self.on_step_backward)
        buttons_layout.addWidget(self.step_back_btn)
        
        # Play/Pause
        self.play_pause_btn = QPushButton("▶")
        self.play_pause_btn.setMaximumWidth(50)
        self.play_pause_btn.setToolTip("Play/Pause")
        self.play_pause_btn.clicked.connect(self.on_play_pause)
        self.play_pause_btn.setStyleSheet("""
            QPushButton {
                font-size: 16px;
                font-weight: bold;
            }
        """)
        buttons_layout.addWidget(self.play_pause_btn)
        
        # Stop
        self.stop_btn = QPushButton("⏹")
        self.stop_btn.setMaximumWidth(40)
        self.stop_btn.setToolTip("Stop")
        self.stop_btn.clicked.connect(self.on_stop)
        buttons_layout.addWidget(self.stop_btn)
        
        # Step forward
        self.step_forward_btn = QPushButton("⏩")
        self.step_forward_btn.setMaximumWidth(40)
        self.step_forward_btn.setToolTip("Step Forward")
        self.step_forward_btn.clicked.connect(self.on_step_forward)
        buttons_layout.addWidget(self.step_forward_btn)
        
        # Goto end
        self.goto_end_btn = QPushButton("⏭")
        self.goto_end_btn.setMaximumWidth(40)
        self.goto_end_btn.setToolTip("Go to End")
        self.goto_end_btn.clicked.connect(self.on_goto_end)
        buttons_layout.addWidget(self.goto_end_btn)
        
        # Spacer
        buttons_layout.addStretch()
        
        # Loop toggle
        self.loop_checkbox = QCheckBox("Loop")
        self.loop_checkbox.setToolTip("Toggle Loop")
        self.loop_checkbox.toggled.connect(self.on_loop_toggled)
        buttons_layout.addWidget(self.loop_checkbox)
        
        layout.addLayout(buttons_layout)
        
        # Frame untuk visual separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("color: #555555;")
        layout.addWidget(separator)
        
    def on_play_pause(self):
        """Handle play/pause button"""
        self.is_playing = not self.is_playing
        self.update_play_button()
        self.play_pause_clicked.emit()
        
    def on_stop(self):
        """Handle stop button"""
        self.is_playing = False
        self.current_position = 0.0
        self.update_play_button()
        self.update_position_display()
        self.update_scrubber()
        self.stop_clicked.emit()
        
    def on_step_forward(self):
        """Handle step forward button"""
        self.step_forward_clicked.emit()
        
    def on_step_backward(self):
        """Handle step backward button"""
        self.step_backward_clicked.emit()
        
    def on_goto_start(self):
        """Handle goto start button"""
        self.current_position = 0.0
        self.update_position_display()
        self.update_scrubber()
        self.seek_requested.emit(0.0)
        self.goto_start_clicked.emit()
        
    def on_goto_end(self):
        """Handle goto end button"""
        if self.duration > 0:
            self.current_position = self.duration
            self.update_position_display()
            self.update_scrubber()
            self.seek_requested.emit(self.duration)
        self.goto_end_clicked.emit()
        
    def on_loop_toggled(self, checked):
        """Handle loop toggle"""
        self.is_loop_enabled = checked
        self.loop_toggled.emit(checked)
        
    def on_scrubber_pressed(self):
        """Handle scrubber press"""
        self.is_seeking = True
        
    def on_scrubber_moved(self, value):
        """Handle scrubber movement"""
        if self.duration > 0 and self.is_seeking:
            # Convert slider value to time position
            position = (value / 1000.0) * self.duration
            self.current_position = position
            self.update_position_display()
            
    def on_scrubber_released(self):
        """Handle scrubber release"""
        self.is_seeking = False
        if self.duration > 0:
            # Emit seek signal
            position = (self.scrubber.value() / 1000.0) * self.duration
            self.seek_requested.emit(position)
            
    def update_play_button(self):
        """Update play/pause button appearance"""
        if self.is_playing:
            self.play_pause_btn.setText("⏸")
            self.play_pause_btn.setToolTip("Pause")
        else:
            self.play_pause_btn.setText("▶")
            self.play_pause_btn.setToolTip("Play")
            
    def update_position(self, position, duration):
        """Update posisi dari eksternal (video monitor)"""
        if not self.is_seeking:  # Jangan update saat user sedang seek
            self.current_position = position
            self.duration = duration
            self.update_position_display()
            self.update_scrubber()
            
    def update_position_display(self):
        """Update tampilan posisi waktu"""
        current_time = self.format_time(self.current_position)
        total_time = self.format_time(self.duration)
        
        self.position_label.setText(current_time)
        self.duration_label.setText(total_time)
        
    def update_scrubber(self):
        """Update posisi scrubber"""
        if self.duration > 0 and not self.is_seeking:
            progress = (self.current_position / self.duration) * 1000
            self.scrubber.setValue(int(progress))
        elif self.duration == 0:
            self.scrubber.setValue(0)
            
    def format_time(self, seconds):
        """Format waktu ke HH:MM:SS"""
        if seconds < 0:
            seconds = 0
            
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        
    def set_enabled(self, enabled):
        """Enable/disable semua kontrol"""
        self.play_pause_btn.setEnabled(enabled)
        self.stop_btn.setEnabled(enabled)
        self.step_forward_btn.setEnabled(enabled)
        self.step_back_btn.setEnabled(enabled)
        self.goto_start_btn.setEnabled(enabled)
        self.goto_end_btn.setEnabled(enabled)
        self.scrubber.setEnabled(enabled)
        self.loop_checkbox.setEnabled(enabled)
        
    def reset(self):
        """Reset semua kontrol ke state awal"""
        self.is_playing = False
        self.current_position = 0.0
        self.duration = 0.0
        self.is_seeking = False
        
        self.update_play_button()
        self.update_position_display()
        self.update_scrubber()
        
        # Disable controls jika tidak ada media
        self.set_enabled(False)
