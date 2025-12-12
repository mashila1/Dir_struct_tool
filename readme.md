# File Tree Generator

This is a tool can generate file tree.

## Features
- **Visual Tree Editor**: Add folders and files to build a directory structure.
- **Export to Text**: Generate a text representation of the tree, similar to the `tree /f` command.
- **Context Menu**: Right-click on items to add children or delete.
- **Load from Folder**: Load a folder and its children.

## How to Run

1.  **Install Dependencies** (if not already installed):
    ```bash
    pip install PyQt6
    ```

2.  **Run the Application**:
    ```bash
    python main.py
    ```
    *(Note: If `python` is not in your PATH, use the full path to your python executable)*

## Usage Guide

1.  **Open Folder**: Click "Open Folder" to import an existing directory structure.
2.  **Add Folder**: Select an item (or nothing for root) and click "Add Folder" or use the right-click menu.
3.  **Add File**: Select a folder and click "Add File".
4.  **Delete**: Select an item and click "Delete Item".
5.  **Export**: Click "Export to .txt", choose a location, and save.
