"""
Configuration management for backup scheduler.
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional


class ConfigManager:
    """Manages configuration for backup operations."""

    def __init__(self, config_path: str = None):
        """
        Initialize configuration manager.

        Args:
            config_path: Path to the configuration file (YAML)
        """
        if config_path:
            self.config_path = Path(config_path)
        else:
            # Default to config.yaml in current directory
            self.config_path = Path('config.yaml')

        self.config = self._load_config()

    def _load_config(self) -> Dict:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            return self._get_default_config()

        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
                return config if config else self._get_default_config()
        except (yaml.YAMLError, IOError) as e:
            print(f"Error loading config: {e}. Using default configuration.")
            return self._get_default_config()

    def _get_default_config(self) -> Dict:
        """Get default configuration."""
        return {
            'backup': {
                'source_path': '',
                'destination_path': './backups',
                'compression_format': 'zip',
                'backup_type': 'full'
            },
            'schedule': {
                'enabled': False,
                'frequency': 'daily',
                'time': '02:00'
            },
            'filters': {
                'include_patterns': [],
                'exclude_patterns': [
                    '*.tmp',
                    '*.cache',
                    '__pycache__',
                    '.git',
                    'node_modules'
                ]
            },
            'logging': {
                'enabled': True,
                'log_file': './logs/backup.log',
                'report_file': './logs/backup_report.txt'
            },
            'retention': {
                'keep_full_backups': 5,
                'keep_incremental_backups': 20
            }
        }

    def save_config(self, config_path: str = None):
        """Save current configuration to YAML file."""
        path = Path(config_path) if config_path else self.config_path

        # Create parent directory if it doesn't exist
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)

    def get(self, key_path: str, default=None):
        """
        Get configuration value using dot notation.

        Args:
            key_path: Path to the configuration value (e.g., 'backup.source_path')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = self.config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def set(self, key_path: str, value):
        """
        Set configuration value using dot notation.

        Args:
            key_path: Path to the configuration value (e.g., 'backup.source_path')
            value: Value to set
        """
        keys = key_path.split('.')
        config = self.config

        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        config[keys[-1]] = value

    def get_source_path(self) -> str:
        """Get source path for backup."""
        return self.get('backup.source_path', '')

    def get_destination_path(self) -> str:
        """Get destination path for backups."""
        return self.get('backup.destination_path', './backups')

    def get_compression_format(self) -> str:
        """Get compression format (zip or tar)."""
        return self.get('backup.compression_format', 'zip')

    def get_backup_type(self) -> str:
        """Get backup type (full or incremental)."""
        return self.get('backup.backup_type', 'full')

    def get_include_patterns(self) -> List[str]:
        """Get list of include patterns."""
        return self.get('filters.include_patterns', [])

    def get_exclude_patterns(self) -> List[str]:
        """Get list of exclude patterns."""
        return self.get('filters.exclude_patterns', [])

    def get_schedule_enabled(self) -> bool:
        """Check if scheduling is enabled."""
        return self.get('schedule.enabled', False)

    def get_schedule_frequency(self) -> str:
        """Get schedule frequency (hourly, daily, weekly)."""
        return self.get('schedule.frequency', 'daily')

    def get_schedule_time(self) -> str:
        """Get scheduled time (HH:MM format)."""
        return self.get('schedule.time', '02:00')

    def get_log_file(self) -> str:
        """Get log file path."""
        return self.get('logging.log_file', './logs/backup.log')

    def get_report_file(self) -> str:
        """Get report file path."""
        return self.get('logging.report_file', './logs/backup_report.txt')

    def is_logging_enabled(self) -> bool:
        """Check if logging is enabled."""
        return self.get('logging.enabled', True)

    def validate_config(self) -> tuple[bool, List[str]]:
        """
        Validate configuration.

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []

        # Check source path
        source_path = self.get_source_path()
        if not source_path:
            errors.append("Source path is required")
        elif not Path(source_path).exists():
            errors.append(f"Source path does not exist: {source_path}")

        # Check compression format
        compression = self.get_compression_format()
        if compression not in ['zip', 'tar']:
            errors.append(f"Invalid compression format: {compression}. Must be 'zip' or 'tar'")

        # Check backup type
        backup_type = self.get_backup_type()
        if backup_type not in ['full', 'incremental']:
            errors.append(f"Invalid backup type: {backup_type}. Must be 'full' or 'incremental'")

        # Check schedule frequency
        if self.get_schedule_enabled():
            frequency = self.get_schedule_frequency()
            if frequency not in ['hourly', 'daily', 'weekly', 'monthly']:
                errors.append(f"Invalid schedule frequency: {frequency}")

        return (len(errors) == 0, errors)
