"""
Main Window - Jendela utama aplikasi Keyframe Pro Clone
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter, 
    QTreeWidget, QTreeWidgetItem, QTabWidget, QLabel, QPushButton,
    QSlider, QFrame, QMenuBar, QMenu, QAction, QFileDialog,
    QMessageBox, QProgressBar, QStatusBar
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QIcon, QPixmap, QFont
import os

from .project_panel import ProjectPanel
from .properties_panel import PropertiesPanel
from .video_monitor import VideoMonitor
from .transport_controls import TransportControls
from backend.ffmpeg_backend import MediaManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Keyframe Pro Clone")
        self.setGeometry(100, 100, 1400, 900)
        
        # Initialize media manager
        self.media_manager = MediaManager()
        self.setup_media_connections()
        
        # Inisialisasi UI
        self.setup_menubar()
        self.setup_ui()
        self.setup_statusbar()
        
        # Timer untuk update UI
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(100)  # Update setiap 100ms
        
    def setup_menubar(self):
        """Setup menu bar"""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu('File')
        
        new_action = QAction('New Project', self)
        new_action.setShortcut('Ctrl+N')
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        open_action = QAction('Open Project', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.open_project)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        import_action = QAction('Import Media', self)
        import_action.setShortcut('Ctrl+I')
        import_action.triggered.connect(self.import_media)
        file_menu.addAction(import_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit Menu
        edit_menu = menubar.addMenu('Edit')
        
        # View Menu
        view_menu = menubar.addMenu('View')
        
        # Help Menu
        help_menu = menubar.addMenu('Help')
        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def setup_ui(self):
        """Setup UI utama"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout utama
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)
        
        # Splitter utama (horizontal)
        main_splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(main_splitter)
        
        # Panel kiri
        left_panel = self.create_left_panel()
        main_splitter.addWidget(left_panel)
        
        # Panel kanan (monitor + transport)
        right_panel = self.create_right_panel()
        main_splitter.addWidget(right_panel)
        
        # Set proporsi splitter
        main_splitter.setSizes([400, 1000])
        
    def create_left_panel(self):
        """Buat panel kiri dengan Project View dan Properties"""
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(5)
        
        # Splitter vertikal untuk panel kiri
        left_splitter = QSplitter(Qt.Vertical)
        left_layout.addWidget(left_splitter)
        
        # Project Panel (atas)
        self.project_panel = ProjectPanel()
        left_splitter.addWidget(self.project_panel)
        
        # Tab Widget (bawah) untuk Sources dan Properties
        tab_widget = QTabWidget()
        
        # Tab Sources
        self.sources_panel = PropertiesPanel()  # Temporary, akan diganti
        tab_widget.addTab(self.sources_panel, "Sources")
        
        # Tab Properties
        self.properties_panel = PropertiesPanel()
        tab_widget.addTab(self.properties_panel, "Properties")
        
        left_splitter.addWidget(tab_widget)
        
        # Set proporsi splitter vertikal
        left_splitter.setSizes([500, 300])
        
        return left_widget
        
    def create_right_panel(self):
        """Buat panel kanan dengan monitor dan transport controls"""
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(5)
        
        # Video Monitor
        self.video_monitor = VideoMonitor()
        right_layout.addWidget(self.video_monitor)
        
        # Transport Controls
        self.transport_controls = TransportControls()
        right_layout.addWidget(self.transport_controls)
        
        # Connect signals
        self.transport_controls.play_pause_clicked.connect(self.video_monitor.toggle_playback)
        self.transport_controls.stop_clicked.connect(self.video_monitor.stop)
        self.transport_controls.seek_requested.connect(self.video_monitor.seek)
        
        # Connect project panel signals
        self.project_panel.media_selected.connect(self.on_media_selected)
        self.project_panel.timeline_selected.connect(self.on_timeline_selected)
        
        return right_widget
        
    def setup_statusbar(self):
        """Setup status bar"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        # Progress bar untuk operasi loading
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.statusbar.addPermanentWidget(self.progress_bar)
        
        self.statusbar.showMessage("Ready")
        
    def setup_media_connections(self):
        """Setup connections untuk media manager"""
        self.media_manager.media_info_ready.connect(self.on_media_info_ready)
        self.media_manager.frame_extracted.connect(self.on_frame_extracted)
        self.media_manager.error_occurred.connect(self.on_media_error)
        
    def update_ui(self):
        """Update UI secara berkala"""
        # Update transport controls dengan informasi dari video monitor
        if hasattr(self.video_monitor, 'current_position'):
            self.transport_controls.update_position(
                self.video_monitor.current_position,
                self.video_monitor.duration
            )
            
    def new_project(self):
        """Buat project baru"""
        self.statusbar.showMessage("Creating new project...")
        # TODO: Implement project creation
        self.statusbar.showMessage("New project created", 2000)
        
    def open_project(self):
        """Buka project"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Project", "", "Project Files (*.kfp);;All Files (*)"
        )
        if file_path:
            self.statusbar.showMessage(f"Opening project: {file_path}")
            # TODO: Implement project loading
            
    def import_media(self):
        """Import media files"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, "Import Media", "", 
            "Video Files (*.mp4 *.avi *.mov *.mkv);;Audio Files (*.mp3 *.wav *.aac);;All Files (*)"
        )
        if file_paths:
            self.statusbar.showMessage(f"Importing {len(file_paths)} files...")
            for file_path in file_paths:
                self.project_panel.add_media_file(file_path)
                # Probe media info
                self.media_manager.probe_media(file_path)
            self.statusbar.showMessage(f"Imported {len(file_paths)} files", 2000)
            
    def show_about(self):
        """Tampilkan dialog about"""
        QMessageBox.about(self, "About Keyframe Pro Clone", 
                         "Keyframe Pro Clone v1.0\n\n"
                         "Media player dengan PyQt dan FFmpeg\n"
                         "Meniru UI Keyframe Pro")
                         
    def on_media_selected(self, file_path):
        """Handle media selection dari project panel"""
        if file_path:
            # Load media ke video monitor
            success = self.video_monitor.load_media(file_path)
            if success:
                # Update properties panel
                self.properties_panel.show_media_properties(file_path)
                # Enable transport controls
                self.transport_controls.set_enabled(True)
            else:
                self.statusbar.showMessage(f"Failed to load: {file_path}", 3000)
                
    def on_timeline_selected(self, timeline_name):
        """Handle timeline selection"""
        self.properties_panel.show_timeline_properties(timeline_name)
        self.statusbar.showMessage(f"Timeline selected: {timeline_name}", 2000)
        
    def on_media_info_ready(self, file_path, info):
        """Handle media info dari FFmpeg probe"""
        # Update properties panel dengan info dari FFmpeg
        self.properties_panel.update_media_info(info)
        
        # Update video monitor dengan duration
        if info.get('duration', 0) > 0:
            self.video_monitor.duration = info['duration']
            self.video_monitor.duration_changed.emit(info['duration'])
            
        self.statusbar.showMessage(f"Media info loaded for: {os.path.basename(file_path)}", 2000)
        
    def on_frame_extracted(self, file_path, frame):
        """Handle frame extraction"""
        # TODO: Display frame in video monitor
        pass
        
    def on_media_error(self, error_message):
        """Handle media errors"""
        QMessageBox.warning(self, "Media Error", error_message)
        self.statusbar.showMessage(f"Error: {error_message}", 5000)
