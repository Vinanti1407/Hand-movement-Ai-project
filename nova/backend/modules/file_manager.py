"""File Management Module - Handles file/folder operations."""

import os
import shutil
from pathlib import Path
from typing import Optional


class FileManager:
    """Manages file system operations."""

    # File type categories for auto-organization
    FILE_CATEGORIES = {
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
        "Documents": [".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".xlsx", ".pptx"],
        "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"],
        "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
        "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
        "Code": [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".rs"],
        "Executables": [".exe", ".msi", ".deb", ".rpm", ".dmg", ".AppImage"],
    }

    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = base_dir or str(Path.home())

    def create_folder(self, folder_name: str, location: Optional[str] = None) -> dict:
        """Create a new folder.

        Args:
            folder_name: Name of the folder to create
            location: Parent directory (defaults to Desktop)
        """
        if location is None:
            location = str(Path.home() / "Desktop")

        folder_path = Path(location) / folder_name
        try:
            folder_path.mkdir(parents=True, exist_ok=True)
            return {
                "success": True,
                "message": f"Created folder: {folder_name}",
                "path": str(folder_path),
            }
        except OSError as e:
            return {"success": False, "message": f"Error creating folder: {e}"}

    def delete_file(self, file_name: str, location: Optional[str] = None) -> dict:
        """Delete a file.

        Args:
            file_name: Name of the file to delete
            location: Directory to search in
        """
        if location:
            file_path = Path(location) / file_name
            if file_path.exists():
                try:
                    if file_path.is_dir():
                        shutil.rmtree(file_path)
                    else:
                        file_path.unlink()
                    return {"success": True, "message": f"Deleted: {file_name}"}
                except OSError as e:
                    return {"success": False, "message": f"Error deleting: {e}"}

        # Search in common locations
        results = self.search_file(file_name)
        if results["found"]:
            target = Path(results["files"][0])
            try:
                if target.is_dir():
                    shutil.rmtree(target)
                else:
                    target.unlink()
                return {"success": True, "message": f"Deleted: {target}"}
            except OSError as e:
                return {"success": False, "message": f"Error deleting: {e}"}

        return {"success": False, "message": f"File not found: {file_name}"}

    def search_file(self, query: str, location: Optional[str] = None) -> dict:
        """Search for files matching a query.

        Args:
            query: Search term
            location: Directory to search in (defaults to home)
        """
        search_dir = Path(location) if location else Path.home()
        found_files = []

        try:
            for item in search_dir.rglob(f"*{query}*"):
                found_files.append(str(item))
                if len(found_files) >= 20:
                    break
        except PermissionError:
            pass

        return {
            "found": len(found_files) > 0,
            "count": len(found_files),
            "files": found_files,
            "message": f"Found {len(found_files)} files matching '{query}'",
        }

    def organize_downloads(self, downloads_dir: Optional[str] = None) -> dict:
        """Organize files in the downloads folder by type.

        Args:
            downloads_dir: Path to downloads folder
        """
        if downloads_dir is None:
            downloads_dir = str(Path.home() / "Downloads")

        downloads_path = Path(downloads_dir)
        if not downloads_path.exists():
            return {"success": False, "message": "Downloads folder not found"}

        organized = {"total": 0, "categories": {}}

        for file_path in downloads_path.iterdir():
            if file_path.is_file():
                ext = file_path.suffix.lower()
                category = self._get_category(ext)

                # Create category folder
                category_dir = downloads_path / category
                category_dir.mkdir(exist_ok=True)

                # Move file
                dest = category_dir / file_path.name
                if not dest.exists():
                    try:
                        shutil.move(str(file_path), str(dest))
                        organized["total"] += 1
                        organized["categories"][category] = (
                            organized["categories"].get(category, 0) + 1
                        )
                    except (shutil.Error, OSError):
                        continue

        return {
            "success": True,
            "message": f"Organized {organized['total']} files into categories",
            "details": organized,
        }

    def _get_category(self, extension: str) -> str:
        """Get file category based on extension."""
        for category, extensions in self.FILE_CATEGORIES.items():
            if extension in extensions:
                return category
        return "Other"

    def get_directory_info(self, path: Optional[str] = None) -> dict:
        """Get information about a directory."""
        dir_path = Path(path) if path else Path.home()
        if not dir_path.exists():
            return {"success": False, "message": "Directory not found"}

        files = list(dir_path.iterdir())
        return {
            "success": True,
            "path": str(dir_path),
            "total_items": len(files),
            "files": len([f for f in files if f.is_file()]),
            "folders": len([f for f in files if f.is_dir()]),
            "items": [
                {"name": f.name, "type": "folder" if f.is_dir() else "file", "size": f.stat().st_size if f.is_file() else 0}
                for f in sorted(files)[:50]
            ],
        }
