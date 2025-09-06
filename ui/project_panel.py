"""
Project Panel - Panel untuk mengelola SOURCES dan TIMELINES
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
    QPushButton, QLabel, QMenu, QAction, QInputDialog, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QFont
import os

class ProjectPanel(QWidget):
    """Panel project dengan pohon SOURCES & TIMELINES"""
    
    # Signals
    media_selected = pyqtSignal(str)  # Media file selected
    timeline_selected = pyqtSignal(str)  # Timeline selected
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.setup_connections()
        self.create_default_structure()
        
    def setup_ui(self):
        """Setup UI panel"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("Project View")
        title_label.setFont(QFont("Arial", 10, QFont.Bold))
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Tombol refresh
        refresh_btn = QPushButton("↻")
        refresh_btn.setMaximumWidth(30)
        refresh_btn.setToolTip("Refresh")
        refresh_btn.clicked.connect(self.refresh_project)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Tree Widget
        self.tree_widget = QTreeWidget()
        self.tree_widget.setHeaderHidden(True)
        self.tree_widget.setDragDropMode(QTreeWidget.InternalMove)
        self.tree_widget.setDefaultDropAction(Qt.MoveAction)
        
        layout.addWidget(self.tree_widget)
        
        # Context menu
        self.tree_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree_widget.customContextMenuRequested.connect(self.show_context_menu)
        
    def setup_connections(self):
        """Setup signal connections"""
        self.tree_widget.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.tree_widget.itemSelectionChanged.connect(self.on_selection_changed)
        
    def create_default_structure(self):
        """Buat struktur default project"""
        # Root items
        self.sources_root = QTreeWidgetItem(self.tree_widget, ["SOURCES"])
        self.sources_root.setExpanded(True)
        
        self.timelines_root = QTreeWidgetItem(self.tree_widget, ["TIMELINES"])
        self.timelines_root.setExpanded(True)
        
        # Default timeline
        default_timeline = QTreeWidgetItem(self.timelines_root, ["Default Timeline"])
        default_timeline.setData(0, Qt.UserRole, {"type": "timeline", "name": "Default Timeline"})
        
        # Font styling
        font = QFont()
        font.setBold(True)
        self.sources_root.setFont(0, font)
        self.timelines_root.setFont(0, font)
        
    def add_media_file(self, file_path):
        """Tambah file media ke sources"""
        if not os.path.exists(file_path):
            return False
            
        filename = os.path.basename(file_path)
        file_item = QTreeWidgetItem(self.sources_root, [filename])
        file_item.setData(0, Qt.UserRole, {
            "type": "media",
            "path": file_path,
            "name": filename
        })
        
        # Set tooltip dengan path lengkap
        file_item.setToolTip(0, file_path)
        
        self.sources_root.setExpanded(True)
        return True
        
    def add_timeline(self, name="New Timeline"):
        """Tambah timeline baru"""
        timeline_item = QTreeWidgetItem(self.timelines_root, [name])
        timeline_item.setData(0, Qt.UserRole, {"type": "timeline", "name": name})
        
        self.timelines_root.setExpanded(True)
        return timeline_item
        
    def show_context_menu(self, position):
        """Tampilkan context menu"""
        item = self.tree_widget.itemAt(position)
        if not item:
            return
            
        menu = QMenu(self)
        
        item_data = item.data(0, Qt.UserRole)
        
        if item == self.sources_root:
            # Context menu untuk SOURCES
            import_action = QAction("Import Media...", self)
            import_action.triggered.connect(self.import_media_dialog)
            menu.addAction(import_action)
            
        elif item == self.timelines_root:
            # Context menu untuk TIMELINES
            new_timeline_action = QAction("New Timeline", self)
            new_timeline_action.triggered.connect(self.new_timeline_dialog)
            menu.addAction(new_timeline_action)
            
        elif item_data and item_data.get("type") == "media":
            # Context menu untuk media file
            remove_action = QAction("Remove", self)
            remove_action.triggered.connect(lambda: self.remove_item(item))
            menu.addAction(remove_action)
            
            menu.addSeparator()
            
            properties_action = QAction("Properties", self)
            properties_action.triggered.connect(lambda: self.show_properties(item))
            menu.addAction(properties_action)
            
        elif item_data and item_data.get("type") == "timeline":
            # Context menu untuk timeline
            rename_action = QAction("Rename", self)
            rename_action.triggered.connect(lambda: self.rename_timeline(item))
            menu.addAction(rename_action)
            
            if item.text(0) != "Default Timeline":  # Jangan hapus default timeline
                remove_action = QAction("Remove", self)
                remove_action.triggered.connect(lambda: self.remove_item(item))
                menu.addAction(remove_action)
                
        if menu.actions():
            menu.exec_(self.tree_widget.mapToGlobal(position))
            
    def import_media_dialog(self):
        """Dialog import media"""
        # This will be handled by main window
        self.parent().parent().parent().import_media()
        
    def new_timeline_dialog(self):
        """Dialog timeline baru"""
        name, ok = QInputDialog.getText(self, "New Timeline", "Timeline name:")
        if ok and name.strip():
            self.add_timeline(name.strip())
            
    def rename_timeline(self, item):
        """Rename timeline"""
        current_name = item.text(0)
        name, ok = QInputDialog.getText(self, "Rename Timeline", "Timeline name:", text=current_name)
        if ok and name.strip() and name.strip() != current_name:
            item.setText(0, name.strip())
            item_data = item.data(0, Qt.UserRole)
            item_data["name"] = name.strip()
            item.setData(0, Qt.UserRole, item_data)
            
    def remove_item(self, item):
        """Hapus item"""
        reply = QMessageBox.question(self, "Remove Item", 
                                   f"Are you sure you want to remove '{item.text(0)}'?",
                                   QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            parent = item.parent()
            if parent:
                parent.removeChild(item)
            else:
                self.tree_widget.invisibleRootItem().removeChild(item)
                
    def show_properties(self, item):
        """Tampilkan properties item"""
        item_data = item.data(0, Qt.UserRole)
        if item_data:
            # Emit signal untuk update properties panel
            if item_data.get("type") == "media":
                self.media_selected.emit(item_data.get("path", ""))
                
    def on_item_double_clicked(self, item, column):
        """Handle double click"""
        item_data = item.data(0, Qt.UserRole)
        if item_data:
            if item_data.get("type") == "media":
                # Load media ke monitor
                self.media_selected.emit(item_data.get("path", ""))
            elif item_data.get("type") == "timeline":
                # Load timeline
                self.timeline_selected.emit(item_data.get("name", ""))
                
    def on_selection_changed(self):
        """Handle selection change"""
        selected_items = self.tree_widget.selectedItems()
        if selected_items:
            item = selected_items[0]
            item_data = item.data(0, Qt.UserRole)
            if item_data and item_data.get("type") == "media":
                self.media_selected.emit(item_data.get("path", ""))
                
    def refresh_project(self):
        """Refresh project view"""
        # TODO: Implement refresh logic
        pass
        
    def get_media_files(self):
        """Dapatkan list semua media files"""
        media_files = []
        for i in range(self.sources_root.childCount()):
            item = self.sources_root.child(i)
            item_data = item.data(0, Qt.UserRole)
            if item_data and item_data.get("type") == "media":
                media_files.append(item_data)
        return media_files
        
    def get_timelines(self):
        """Dapatkan list semua timelines"""
        timelines = []
        for i in range(self.timelines_root.childCount()):
            item = self.timelines_root.child(i)
            item_data = item.data(0, Qt.UserRole)
            if item_data and item_data.get("type") == "timeline":
                timelines.append(item_data)
        return timelines
