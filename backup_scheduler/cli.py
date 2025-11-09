"""
Command-line interface for the backup scheduler.
"""

import click
import sys
from pathlib import Path
from colorama import init, Fore, Style

from backup_scheduler.core.backup_engine import BackupEngine
from backup_scheduler.core.scheduler import BackupScheduler
from backup_scheduler.utils.config_manager import ConfigManager
from backup_scheduler.utils.logger import BackupLogger

# Initialize colorama for cross-platform colored output
init(autoreset=True)


class BackupCLI:
    """Main CLI application for backup scheduler."""

    def __init__(self, config_path: str = None):
        """
        Initialize the CLI application.

        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path or 'config.yaml'
        self.config = ConfigManager(self.config_path)
        self.logger = None
        self.engine = None
        self.scheduler = None

    def _initialize_logger(self):
        """Initialize the logger from configuration."""
        if self.config.is_logging_enabled():
            log_file = self.config.get_log_file()
            report_file = self.config.get_report_file()
            self.logger = BackupLogger(log_file, report_file, enabled=True)
        else:
            self.logger = BackupLogger(enabled=False)

    def _initialize_engine(self):
        """Initialize the backup engine from configuration."""
        source_path = self.config.get_source_path()
        destination_path = self.config.get_destination_path()
        compression_format = self.config.get_compression_format()

        self.engine = BackupEngine(
            source_path=source_path,
            destination_path=destination_path,
            compression_format=compression_format
        )

    def _validate_configuration(self) -> bool:
        """Validate configuration and display errors if any."""
        is_valid, errors = self.config.validate_config()

        if not is_valid:
            print(f"{Fore.RED}Configuration errors found:")
            for error in errors:
                print(f"  - {error}")
            print(f"{Style.RESET_ALL}")
            return False

        return True

    def run_backup(self):
        """Run a backup operation based on configuration."""
        if not self._validate_configuration():
            return False

        self._initialize_logger()
        self._initialize_engine()

        backup_type = self.config.get_backup_type()
        include_patterns = self.config.get_include_patterns()
        exclude_patterns = self.config.get_exclude_patterns()

        # Log backup start
        source_path = self.config.get_source_path()
        self.logger.log_backup_start(backup_type, source_path)

        # Perform backup
        if backup_type == 'full':
            result = self.engine.perform_full_backup(include_patterns, exclude_patterns)
        else:
            result = self.engine.perform_incremental_backup(include_patterns, exclude_patterns)

        # Log results
        self.logger.log_backup_complete(result)

        return result.get('success', False)

    def start_scheduler(self):
        """Start the scheduled backup service."""
        if not self._validate_configuration():
            return False

        if not self.config.get_schedule_enabled():
            print(f"{Fore.YELLOW}Scheduling is not enabled in configuration.")
            print(f"Set 'schedule.enabled: true' in {self.config_path}")
            return False

        self._initialize_logger()

        # Create backup function for scheduler
        def backup_job():
            self.run_backup()

        # Initialize scheduler
        self.scheduler = BackupScheduler(backup_job, self.logger)

        # Configure schedule
        frequency = self.config.get_schedule_frequency()
        time_str = self.config.get_schedule_time()

        self.logger.log_schedule_start()
        self.logger.log_schedule_info(frequency, time_str)

        try:
            self.scheduler.schedule_custom(frequency, time_str)
            self.scheduler.start(blocking=True)
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Shutting down scheduler...")
            self.scheduler.stop()

        return True


@click.group()
@click.option('--config', '-c', default='config.yaml', help='Path to configuration file')
@click.pass_context
def cli(ctx, config):
    """System Backup Scheduler - Automated backup utility for local files and folders."""
    ctx.obj = BackupCLI(config)


@cli.command()
@click.pass_obj
def backup(cli_obj):
    """Run a backup operation immediately based on configuration."""
    print(f"{Fore.CYAN}{'=' * 70}")
    print(f"{Fore.CYAN}System Backup Scheduler")
    print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")

    success = cli_obj.run_backup()

    if success:
        print(f"\n{Fore.GREEN}✓ Backup completed successfully!{Style.RESET_ALL}")
        sys.exit(0)
    else:
        print(f"\n{Fore.RED}✗ Backup failed. Check logs for details.{Style.RESET_ALL}")
        sys.exit(1)


@cli.command()
@click.pass_obj
def schedule(cli_obj):
    """Start the backup scheduler service."""
    print(f"{Fore.CYAN}{'=' * 70}")
    print(f"{Fore.CYAN}System Backup Scheduler - Service Mode")
    print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")

    cli_obj.start_scheduler()


@cli.command()
@click.option('--source', '-s', help='Source directory to backup')
@click.option('--destination', '-d', help='Destination directory for backups')
@click.option('--type', '-t', type=click.Choice(['full', 'incremental']), help='Backup type')
@click.option('--compression', type=click.Choice(['zip', 'tar']), help='Compression format')
@click.option('--frequency', type=click.Choice(['hourly', 'daily', 'weekly', 'monthly']), help='Schedule frequency')
@click.option('--time', help='Scheduled time (HH:MM format)')
@click.option('--enable-schedule/--disable-schedule', default=None, help='Enable or disable scheduling')
@click.pass_obj
def config(cli_obj, source, destination, type, compression, frequency, time, enable_schedule):
    """Configure backup settings."""
    print(f"{Fore.CYAN}Updating configuration...{Style.RESET_ALL}\n")

    config_obj = cli_obj.config
    updated = False

    if source:
        config_obj.set('backup.source_path', source)
        print(f"  Source path: {source}")
        updated = True

    if destination:
        config_obj.set('backup.destination_path', destination)
        print(f"  Destination path: {destination}")
        updated = True

    if type:
        config_obj.set('backup.backup_type', type)
        print(f"  Backup type: {type}")
        updated = True

    if compression:
        config_obj.set('backup.compression_format', compression)
        print(f"  Compression format: {compression}")
        updated = True

    if frequency:
        config_obj.set('schedule.frequency', frequency)
        print(f"  Schedule frequency: {frequency}")
        updated = True

    if time:
        config_obj.set('schedule.time', time)
        print(f"  Scheduled time: {time}")
        updated = True

    if enable_schedule is not None:
        config_obj.set('schedule.enabled', enable_schedule)
        print(f"  Scheduling: {'enabled' if enable_schedule else 'disabled'}")
        updated = True

    if updated:
        config_obj.save_config()
        print(f"\n{Fore.GREEN}✓ Configuration saved to {cli_obj.config_path}{Style.RESET_ALL}")
    else:
        print(f"{Fore.YELLOW}No changes made. Use --help to see available options.{Style.RESET_ALL}")


@cli.command()
@click.pass_obj
def show_config(cli_obj):
    """Display current configuration."""
    config_obj = cli_obj.config

    print(f"{Fore.CYAN}{'=' * 70}")
    print(f"{Fore.CYAN}Current Configuration")
    print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")

    print(f"{Fore.GREEN}[Backup Settings]{Style.RESET_ALL}")
    print(f"  Source Path:       {config_obj.get_source_path() or '(not set)'}")
    print(f"  Destination Path:  {config_obj.get_destination_path()}")
    print(f"  Backup Type:       {config_obj.get_backup_type()}")
    print(f"  Compression:       {config_obj.get_compression_format()}")

    print(f"\n{Fore.GREEN}[Schedule Settings]{Style.RESET_ALL}")
    print(f"  Enabled:           {config_obj.get_schedule_enabled()}")
    print(f"  Frequency:         {config_obj.get_schedule_frequency()}")
    print(f"  Time:              {config_obj.get_schedule_time()}")

    print(f"\n{Fore.GREEN}[Filters]{Style.RESET_ALL}")
    include_patterns = config_obj.get_include_patterns()
    exclude_patterns = config_obj.get_exclude_patterns()

    if include_patterns:
        print(f"  Include Patterns:  {', '.join(include_patterns)}")
    else:
        print(f"  Include Patterns:  (all files)")

    if exclude_patterns:
        print(f"  Exclude Patterns:  {', '.join(exclude_patterns)}")
    else:
        print(f"  Exclude Patterns:  (none)")

    print(f"\n{Fore.GREEN}[Logging]{Style.RESET_ALL}")
    print(f"  Enabled:           {config_obj.is_logging_enabled()}")
    print(f"  Log File:          {config_obj.get_log_file()}")
    print(f"  Report File:       {config_obj.get_report_file()}")

    print()


@cli.command()
@click.pass_obj
def init_config(cli_obj):
    """Create a new configuration file with default settings."""
    config_path = Path(cli_obj.config_path)

    if config_path.exists():
        click.confirm(
            f"{Fore.YELLOW}Configuration file already exists. Overwrite?{Style.RESET_ALL}",
            abort=True
        )

    cli_obj.config.save_config()
    print(f"{Fore.GREEN}✓ Configuration file created: {config_path}{Style.RESET_ALL}")
    print(f"\nEdit {config_path} to customize your backup settings.")


@cli.command()
def version():
    """Display version information."""
    print(f"{Fore.CYAN}System Backup Scheduler v1.0.0{Style.RESET_ALL}")
    print("A Python-based automation utility for local backups")


def main():
    """Entry point for the CLI application."""
    cli(obj=None)


if __name__ == '__main__':
    main()
