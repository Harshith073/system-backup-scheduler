"""
Logging and reporting utilities for backup operations.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Dict


class BackupLogger:
    """Manages logging and reporting for backup operations."""

    def __init__(self, log_file: str = None, report_file: str = None, enabled: bool = True):
        """
        Initialize the backup logger.

        Args:
            log_file: Path to the log file
            report_file: Path to the backup report file
            enabled: Whether logging is enabled
        """
        self.enabled = enabled
        self.log_file = Path(log_file) if log_file else Path('./logs/backup.log')
        self.report_file = Path(report_file) if report_file else Path('./logs/backup_report.txt')

        if self.enabled:
            self._setup_logger()

    def _setup_logger(self):
        """Set up the logging configuration."""
        # Create log directory if it doesn't exist
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('BackupScheduler')

    def info(self, message: str):
        """Log an info message."""
        if self.enabled:
            self.logger.info(message)

    def warning(self, message: str):
        """Log a warning message."""
        if self.enabled:
            self.logger.warning(message)

    def error(self, message: str):
        """Log an error message."""
        if self.enabled:
            self.logger.error(message)

    def success(self, message: str):
        """Log a success message."""
        if self.enabled:
            self.logger.info(f"✓ {message}")

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"

    def log_backup_start(self, backup_type: str, source_path: str):
        """Log the start of a backup operation."""
        self.info("=" * 70)
        self.info(f"Starting {backup_type.upper()} backup")
        self.info(f"Source: {source_path}")
        self.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.info("=" * 70)

    def log_backup_complete(self, result: Dict):
        """
        Log backup completion with statistics.

        Args:
            result: Dictionary containing backup results
        """
        if not result.get('success'):
            self.error(f"Backup failed: {result.get('message', 'Unknown error')}")
            return

        backup_type = result.get('type', 'unknown')
        file_count = result.get('file_count', 0)

        if file_count == 0:
            self.info(result.get('message', 'No files backed up'))
            return

        backup_file = result.get('backup_file', 'N/A')
        backup_size = result.get('backup_size', 0)
        timestamp = result.get('timestamp', datetime.now().strftime("%Y%m%d_%H%M%S"))

        self.success(f"{backup_type.capitalize()} backup completed successfully!")
        self.info(f"Files backed up: {file_count}")
        self.info(f"Backup size: {self._format_size(backup_size)}")
        self.info(f"Backup file: {backup_file}")
        self.info("=" * 70)

        # Write to report file
        self._write_report(result)

    def _write_report(self, result: Dict):
        """
        Write backup report to file.

        Args:
            result: Dictionary containing backup results
        """
        if not self.enabled:
            return

        # Create report directory if it doesn't exist
        self.report_file.parent.mkdir(parents=True, exist_ok=True)

        # Prepare report content
        report_lines = []
        report_lines.append("=" * 70)
        report_lines.append(f"BACKUP REPORT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 70)
        report_lines.append(f"Backup Type: {result.get('type', 'N/A').upper()}")
        report_lines.append(f"Status: {'SUCCESS' if result.get('success') else 'FAILED'}")

        if result.get('success'):
            report_lines.append(f"Files Backed Up: {result.get('file_count', 0)}")
            backup_size = result.get('backup_size', 0)
            report_lines.append(f"Backup Size: {self._format_size(backup_size)}")
            report_lines.append(f"Backup File: {result.get('backup_file', 'N/A')}")
            report_lines.append(f"Timestamp: {result.get('timestamp', 'N/A')}")
        else:
            report_lines.append(f"Error: {result.get('message', 'Unknown error')}")

        report_lines.append("=" * 70)
        report_lines.append("")

        # Append to report file
        with open(self.report_file, 'a') as f:
            f.write('\n'.join(report_lines))

    def log_schedule_start(self):
        """Log the start of scheduled backup service."""
        self.info("*" * 70)
        self.info("Backup Scheduler Service Started")
        self.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.info("*" * 70)

    def log_schedule_info(self, frequency: str, time: str = None):
        """Log scheduling information."""
        self.info(f"Schedule: {frequency.capitalize()}")
        if time:
            self.info(f"Scheduled time: {time}")

    def log_next_backup(self, next_run: str):
        """Log the next scheduled backup time."""
        self.info(f"Next backup scheduled for: {next_run}")

    def get_log_file_path(self) -> str:
        """Get the path to the log file."""
        return str(self.log_file)

    def get_report_file_path(self) -> str:
        """Get the path to the report file."""
        return str(self.report_file)
