import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTreeWidget, QTreeWidgetItem, 
                             QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QInputDialog, 
                             QMessageBox, QFileDialog, QMenu)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QAction

class ClickableTreeWidget(QTreeWidget):
    def mousePressEvent(self, event):
        item = self.itemAt(event.pos())
        if item is None:
            self.clearSelection()
        super().mousePressEvent(event)

class FileTreeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("File Tree Generator")
        self.resize(600, 800)

        # Central Widget and Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Tree Widget
        self.tree = ClickableTreeWidget()
        self.tree.setHeaderLabel("File Structure")
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.open_context_menu)
        layout.addWidget(self.tree)

        # Buttons Layout
        btn_layout = QHBoxLayout()
        layout.addLayout(btn_layout)

        # Buttons
        self.btn_add_folder = QPushButton("Add Folder")
        self.btn_add_folder.clicked.connect(self.add_folder)
        btn_layout.addWidget(self.btn_add_folder)

        self.btn_add_file = QPushButton("Add File")
        self.btn_add_file.clicked.connect(self.add_file)
        btn_layout.addWidget(self.btn_add_file)

        self.btn_delete = QPushButton("Delete Item")
        self.btn_delete.clicked.connect(self.delete_item)
        btn_layout.addWidget(self.btn_delete)

        self.btn_open = QPushButton("Open Folder")
        self.btn_open.clicked.connect(self.open_folder)
        btn_layout.addWidget(self.btn_open)

        self.btn_export = QPushButton("Export to .txt")
        self.btn_export.clicked.connect(self.export_tree)
        btn_layout.addWidget(self.btn_export)

        # Initial Root Item (Optional, or user can start adding)
        # root = QTreeWidgetItem(self.tree)
        # root.setText(0, "Root")
        # root.setIcon(0, self.style().standardIcon(QStyle.StandardPixmap.SP_DirIcon))

    def get_selected_item(self):
        selected = self.tree.selectedItems()
        if selected:
            return selected[0]
        return None

    def open_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder_path:
            self.tree.clear()
            root_name = os.path.basename(folder_path)
            root_item = QTreeWidgetItem(self.tree)
            root_item.setText(0, root_name)
            root_item.setData(0, Qt.ItemDataRole.UserRole, "folder")
            self._add_items_recursive(root_item, folder_path)
            root_item.setExpanded(True)

    def _add_items_recursive(self, parent_item, path):
        try:
            # Sort directories first, then files
            entries = sorted(os.scandir(path), key=lambda e: (not e.is_dir(), e.name.lower()))
            for entry in entries:
                item = QTreeWidgetItem(parent_item)
                item.setText(0, entry.name)
                if entry.is_dir():
                    item.setData(0, Qt.ItemDataRole.UserRole, "folder")
                    self._add_items_recursive(item, entry.path)
                else:
                    item.setData(0, Qt.ItemDataRole.UserRole, "file")
        except (PermissionError, FileNotFoundError, OSError):
            pass # Skip folders we can't access or don't exist

    def add_folder(self):
        parent = self.get_selected_item()
        name, ok = QInputDialog.getText(self, "Add Folder", "Folder Name:")
        if ok and name:
            item = QTreeWidgetItem()
            item.setText(0, name)
            # Set folder icon (using standard system icon for simplicity)
            # In a real app, you might want custom icons or QStyle.StandardPixmap
            # For now, let's just mark it with data to distinguish if needed, 
            # though the tree structure is visual.
            item.setData(0, Qt.ItemDataRole.UserRole, "folder")
            # We can try to use a system icon if available, or just text for now.
            # item.setIcon(0, self.style().standardIcon(QStyle.StandardPixmap.SP_DirIcon))
            
            if parent:
                parent.addChild(item)
                parent.setExpanded(True)
            else:
                self.tree.addTopLevelItem(item)

    def add_file(self):
        parent = self.get_selected_item()
        name, ok = QInputDialog.getText(self, "Add File", "File Name:")
        if ok and name:
            item = QTreeWidgetItem()
            item.setText(0, name)
            item.setData(0, Qt.ItemDataRole.UserRole, "file")
            # item.setIcon(0, self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon))
            
            if parent:
                parent.addChild(item)
                parent.setExpanded(True)
            else:
                self.tree.addTopLevelItem(item)

    def delete_item(self):
        root = self.tree.invisibleRootItem()
        for item in self.tree.selectedItems():
            (item.parent() or root).removeChild(item)

    def open_context_menu(self, position):
        menu = QMenu()
        add_folder_action = QAction("Add Folder", self)
        add_folder_action.triggered.connect(self.add_folder)
        menu.addAction(add_folder_action)

        add_file_action = QAction("Add File", self)
        add_file_action.triggered.connect(self.add_file)
        menu.addAction(add_file_action)

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(self.delete_item)
        menu.addAction(delete_action)

        menu.exec(self.tree.viewport().mapToGlobal(position))

    def export_tree(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Tree", "", "Text Files (*.txt)")
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    # Iterate top level items
                    count = self.tree.topLevelItemCount()
                    for i in range(count):
                        item = self.tree.topLevelItem(i)
                        self._write_item(f, item, "", i == count - 1)
                QMessageBox.information(self, "Success", "Tree exported successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export: {e}")

    def _write_item(self, f, item, prefix, is_last):
        # Determine connector
        connector = "└── " if is_last else "├── "
        
        # Write current item
        f.write(f"{prefix}{connector}{item.text(0)}\n")
        
        # Prepare prefix for children
        child_prefix = prefix + ("    " if is_last else "│   ")
        
        # Process children
        child_count = item.childCount()
        for i in range(child_count):
            child = item.child(i)
            self._write_item(f, child, child_prefix, i == child_count - 1)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FileTreeApp()
    window.show()
    sys.exit(app.exec())
