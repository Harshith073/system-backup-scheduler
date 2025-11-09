"""
Backup scheduler for automated backup operations.
"""

import schedule
import time
from datetime import datetime
from typing import Callable, Optional
from pathlib import Path


class BackupScheduler:
    """Manages scheduled backup operations."""

    def __init__(self, backup_function: Callable, logger=None):
        """
        Initialize the backup scheduler.

        Args:
            backup_function: Function to call for performing backups
            logger: Logger instance for logging operations
        """
        self.backup_function = backup_function
        self.logger = logger
        self.running = False
        self.job = None

    def _log(self, message: str):
        """Log a message if logger is available."""
        if self.logger:
            self.logger.info(message)
        else:
            print(message)

    def schedule_hourly(self, minute: int = 0):
        """
        Schedule backup to run every hour at specified minute.

        Args:
            minute: Minute of the hour to run (0-59)
        """
        schedule.clear()
        self.job = schedule.every().hour.at(f":{minute:02d}").do(self._run_backup)
        self._log(f"Scheduled hourly backups at minute {minute}")

    def schedule_daily(self, time_str: str = "02:00"):
        """
        Schedule backup to run daily at specified time.

        Args:
            time_str: Time to run in HH:MM format (24-hour)
        """
        schedule.clear()
        self.job = schedule.every().day.at(time_str).do(self._run_backup)
        self._log(f"Scheduled daily backups at {time_str}")

    def schedule_weekly(self, day: str = "monday", time_str: str = "02:00"):
        """
        Schedule backup to run weekly on specified day and time.

        Args:
            day: Day of week (monday, tuesday, etc.)
            time_str: Time to run in HH:MM format (24-hour)
        """
        schedule.clear()

        day_lower = day.lower()
        day_map = {
            'monday': schedule.every().monday,
            'tuesday': schedule.every().tuesday,
            'wednesday': schedule.every().wednesday,
            'thursday': schedule.every().thursday,
            'friday': schedule.every().friday,
            'saturday': schedule.every().saturday,
            'sunday': schedule.every().sunday
        }

        if day_lower not in day_map:
            raise ValueError(f"Invalid day: {day}. Must be a day of the week.")

        self.job = day_map[day_lower].at(time_str).do(self._run_backup)
        self._log(f"Scheduled weekly backups on {day.capitalize()} at {time_str}")

    def schedule_monthly(self, day: int = 1, time_str: str = "02:00"):
        """
        Schedule backup to run monthly on specified day.

        Args:
            day: Day of month (1-31)
            time_str: Time to run in HH:MM format (24-hour)

        Note: This uses a daily check to run on the specified day of month
        """
        schedule.clear()

        def monthly_job():
            if datetime.now().day == day:
                self._run_backup()

        self.job = schedule.every().day.at(time_str).do(monthly_job)
        self._log(f"Scheduled monthly backups on day {day} at {time_str}")

    def schedule_custom(self, frequency: str, time_str: str = "02:00", **kwargs):
        """
        Schedule backup with custom frequency.

        Args:
            frequency: Frequency type (hourly, daily, weekly, monthly)
            time_str: Time to run in HH:MM format
            **kwargs: Additional arguments (e.g., day for weekly/monthly)
        """
        frequency = frequency.lower()

        if frequency == 'hourly':
            minute = int(time_str.split(':')[1]) if ':' in time_str else 0
            self.schedule_hourly(minute)
        elif frequency == 'daily':
            self.schedule_daily(time_str)
        elif frequency == 'weekly':
            day = kwargs.get('day', 'monday')
            self.schedule_weekly(day, time_str)
        elif frequency == 'monthly':
            day = kwargs.get('day', 1)
            self.schedule_monthly(day, time_str)
        else:
            raise ValueError(f"Invalid frequency: {frequency}")

    def _run_backup(self):
        """Execute the backup function."""
        self._log(f"Running scheduled backup at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        try:
            self.backup_function()
        except Exception as e:
            self._log(f"Error during scheduled backup: {e}")

    def get_next_run(self) -> Optional[str]:
        """
        Get the next scheduled run time.

        Returns:
            String representation of next run time or None
        """
        if self.job:
            next_run = self.job.next_run
            if next_run:
                return next_run.strftime('%Y-%m-%d %H:%M:%S')
        return None

    def start(self, blocking: bool = True):
        """
        Start the scheduler.

        Args:
            blocking: If True, run in blocking mode. If False, run one iteration.
        """
        self.running = True
        self._log("Backup scheduler started")

        next_run = self.get_next_run()
        if next_run:
            self._log(f"Next backup scheduled for: {next_run}")

        if blocking:
            try:
                while self.running:
                    schedule.run_pending()
                    time.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                self._log("Scheduler stopped by user")
                self.stop()
        else:
            schedule.run_pending()

    def stop(self):
        """Stop the scheduler."""
        self.running = False
        schedule.clear()
        self._log("Backup scheduler stopped")

    def run_once(self):
        """Run the backup function once immediately."""
        self._log("Running backup immediately")
        self._run_backup()

    def is_running(self) -> bool:
        """Check if scheduler is running."""
        return self.running

    def get_schedule_info(self) -> dict:
        """
        Get information about the current schedule.

        Returns:
            Dictionary with schedule information
        """
        if not self.job:
            return {'scheduled': False}

        return {
            'scheduled': True,
            'next_run': self.get_next_run(),
            'job_count': len(schedule.get_jobs())
        }
