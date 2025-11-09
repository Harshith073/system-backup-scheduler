"""
Core backup engine that handles full and incremental backups.
"""

import os
import shutil
import hashlib
import json
import zipfile
import tarfile
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set, Optional


class BackupEngine:
    """Manages backup operations including full and incremental backups."""

    def __init__(self, source_path: str, destination_path: str,
                 compression_format: str = 'zip', metadata_dir: str = None):
        """
        Initialize the backup engine.

        Args:
            source_path: Path to the directory to backup
            destination_path: Path where backups will be stored
            compression_format: Compression format ('zip' or 'tar')
            metadata_dir: Directory to store metadata (default: destination_path/.metadata)
        """
        self.source_path = Path(source_path).resolve()
        self.destination_path = Path(destination_path).resolve()
        self.compression_format = compression_format.lower()

        # Create destination directory if it doesn't exist
        self.destination_path.mkdir(parents=True, exist_ok=True)

        # Set up metadata directory
        if metadata_dir:
            self.metadata_dir = Path(metadata_dir)
        else:
            self.metadata_dir = self.destination_path / '.metadata'
        self.metadata_dir.mkdir(parents=True, exist_ok=True)

        self.metadata_file = self.metadata_dir / 'backup_state.json'
        self.file_hashes: Dict[str, str] = {}

        # Load existing metadata
        self._load_metadata()

    def _load_metadata(self):
        """Load backup metadata from previous runs."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    data = json.load(f)
                    self.file_hashes = data.get('file_hashes', {})
            except (json.JSONDecodeError, IOError):
                self.file_hashes = {}

    def _save_metadata(self):
        """Save backup metadata for future incremental backups."""
        metadata = {
            'last_backup': datetime.now().isoformat(),
            'file_hashes': self.file_hashes
        }
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)

    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of a file."""
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, 'rb') as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except (IOError, OSError):
            return ""

    def _get_relative_path(self, file_path: Path) -> str:
        """Get relative path from source directory."""
        return str(file_path.relative_to(self.source_path))

    def _should_include_file(self, file_path: Path, include_patterns: List[str] = None,
                            exclude_patterns: List[str] = None) -> bool:
        """
        Determine if a file should be included in the backup.

        Args:
            file_path: Path to the file
            include_patterns: List of patterns to include (e.g., ['*.txt', '*.py'])
            exclude_patterns: List of patterns to exclude (e.g., ['*.tmp', '*.log'])

        Returns:
            True if file should be included, False otherwise
        """
        file_name = file_path.name
        relative_path = self._get_relative_path(file_path)

        # Check exclude patterns first
        if exclude_patterns:
            for pattern in exclude_patterns:
                if file_path.match(pattern) or Path(relative_path).match(pattern):
                    return False

        # Check include patterns
        if include_patterns:
            for pattern in include_patterns:
                if file_path.match(pattern) or Path(relative_path).match(pattern):
                    return True
            return False

        return True

    def _collect_files(self, include_patterns: List[str] = None,
                      exclude_patterns: List[str] = None) -> List[Path]:
        """
        Collect all files from source directory based on filters.

        Args:
            include_patterns: Patterns to include
            exclude_patterns: Patterns to exclude

        Returns:
            List of file paths to backup
        """
        files_to_backup = []

        for root, dirs, files in os.walk(self.source_path):
            # Skip metadata directory
            if self.metadata_dir in Path(root).parents or Path(root) == self.metadata_dir:
                continue

            for file in files:
                file_path = Path(root) / file
                if self._should_include_file(file_path, include_patterns, exclude_patterns):
                    files_to_backup.append(file_path)

        return files_to_backup

    def _identify_changed_files(self, files: List[Path]) -> List[Path]:
        """
        Identify files that have changed since the last backup.

        Args:
            files: List of all files to check

        Returns:
            List of changed or new files
        """
        changed_files = []

        for file_path in files:
            relative_path = self._get_relative_path(file_path)
            current_hash = self._calculate_file_hash(file_path)

            # File is new or changed if hash differs
            if relative_path not in self.file_hashes or \
               self.file_hashes[relative_path] != current_hash:
                changed_files.append(file_path)

        return changed_files

    def _create_zip_backup(self, files: List[Path], backup_path: Path) -> int:
        """Create a ZIP backup of the specified files."""
        file_count = 0
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in files:
                try:
                    arcname = self._get_relative_path(file_path)
                    zipf.write(file_path, arcname)
                    file_count += 1
                except (IOError, OSError) as e:
                    print(f"Warning: Could not backup {file_path}: {e}")
        return file_count

    def _create_tar_backup(self, files: List[Path], backup_path: Path) -> int:
        """Create a TAR.GZ backup of the specified files."""
        file_count = 0
        with tarfile.open(backup_path, 'w:gz') as tar:
            for file_path in files:
                try:
                    arcname = self._get_relative_path(file_path)
                    tar.add(file_path, arcname=arcname)
                    file_count += 1
                except (IOError, OSError) as e:
                    print(f"Warning: Could not backup {file_path}: {e}")
        return file_count

    def _update_file_hashes(self, files: List[Path]):
        """Update the hash registry for backed up files."""
        for file_path in files:
            relative_path = self._get_relative_path(file_path)
            file_hash = self._calculate_file_hash(file_path)
            self.file_hashes[relative_path] = file_hash

    def perform_full_backup(self, include_patterns: List[str] = None,
                           exclude_patterns: List[str] = None) -> Dict[str, any]:
        """
        Perform a full backup of all files.

        Args:
            include_patterns: File patterns to include
            exclude_patterns: File patterns to exclude

        Returns:
            Dictionary with backup statistics
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extension = 'zip' if self.compression_format == 'zip' else 'tar.gz'
        backup_filename = f"full_backup_{timestamp}.{extension}"
        backup_path = self.destination_path / backup_filename

        # Collect all files
        files = self._collect_files(include_patterns, exclude_patterns)

        if not files:
            return {
                'success': False,
                'message': 'No files found to backup',
                'file_count': 0
            }

        # Create backup
        if self.compression_format == 'zip':
            file_count = self._create_zip_backup(files, backup_path)
        else:
            file_count = self._create_tar_backup(files, backup_path)

        # Update metadata
        self._update_file_hashes(files)
        self._save_metadata()

        backup_size = backup_path.stat().st_size

        return {
            'success': True,
            'type': 'full',
            'backup_file': str(backup_path),
            'file_count': file_count,
            'backup_size': backup_size,
            'timestamp': timestamp
        }

    def perform_incremental_backup(self, include_patterns: List[str] = None,
                                   exclude_patterns: List[str] = None) -> Dict[str, any]:
        """
        Perform an incremental backup of only changed files.

        Args:
            include_patterns: File patterns to include
            exclude_patterns: File patterns to exclude

        Returns:
            Dictionary with backup statistics
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extension = 'zip' if self.compression_format == 'zip' else 'tar.gz'
        backup_filename = f"incremental_backup_{timestamp}.{extension}"
        backup_path = self.destination_path / backup_filename

        # Collect all files
        all_files = self._collect_files(include_patterns, exclude_patterns)

        if not all_files:
            return {
                'success': False,
                'message': 'No files found to backup',
                'file_count': 0
            }

        # Identify changed files
        changed_files = self._identify_changed_files(all_files)

        if not changed_files:
            return {
                'success': True,
                'type': 'incremental',
                'message': 'No changes detected since last backup',
                'file_count': 0,
                'timestamp': timestamp
            }

        # Create backup of changed files
        if self.compression_format == 'zip':
            file_count = self._create_zip_backup(changed_files, backup_path)
        else:
            file_count = self._create_tar_backup(changed_files, backup_path)

        # Update metadata
        self._update_file_hashes(changed_files)
        self._save_metadata()

        backup_size = backup_path.stat().st_size

        return {
            'success': True,
            'type': 'incremental',
            'backup_file': str(backup_path),
            'file_count': file_count,
            'backup_size': backup_size,
            'timestamp': timestamp
        }
