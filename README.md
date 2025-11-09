# System Backup Scheduler

A Python-based automation utility that enables users to schedule and perform regular system or folder backups locally. It supports incremental and full backups, allowing users to include or exclude specific file types and apply compression using ZIP or TAR formats.

## Features

- **Full and Incremental Backups**: Choose between complete backups or only backing up changed files
- **Multiple Compression Formats**: Support for ZIP and TAR.GZ compression
- **File Filtering**: Include or exclude specific file types and patterns
- **Automated Scheduling**: Set up hourly, daily, weekly, or monthly automated backups
- **Timestamped Backups**: Each backup is automatically timestamped for easy identification
- **Comprehensive Logging**: Detailed logs and backup reports for tracking history
- **Offline Operation**: Runs completely offline with no external dependencies
- **Easy Configuration**: Simple YAML-based configuration file
- **CLI Interface**: Intuitive command-line interface for all operations

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. Clone or download this repository:
```bash
git clone <repository-url>
cd system-backup-scheduler
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. Make the main script executable (Linux/Mac):
```bash
chmod +x backup.py
```

## Quick Start

### 1. Create Configuration File

Create your configuration file from the example:

```bash
python backup.py init-config
```

This creates a `config.yaml` file. Edit it to set your source path and preferences:

```bash
# Edit config.yaml and set your source_path
nano config.yaml  # or use your preferred editor
```

### 2. Run Your First Backup

```bash
python backup.py backup
```

### 3. Configure Settings via CLI

```bash
# Set source directory
python backup.py config --source /path/to/important/files

# Set backup destination
python backup.py config --destination /path/to/backup/location

# Choose backup type
python backup.py config --type incremental

# Choose compression format
python backup.py config --compression zip
```

### 4. Start Scheduled Backups

```bash
# Enable scheduling
python backup.py config --enable-schedule --frequency daily --time "02:00"

# Start the scheduler service
python backup.py schedule
```

## Usage

### Command Reference

```bash
# Show help
python backup.py --help

# Run immediate backup
python backup.py backup

# Start scheduled backup service
python backup.py schedule

# Configure settings
python backup.py config [OPTIONS]

# Show current configuration
python backup.py show-config

# Initialize new config file
python backup.py init-config

# Show version
python backup.py version
```

### Configuration Options

The `config` command supports the following options:

- `--source, -s`: Source directory to backup
- `--destination, -d`: Destination directory for backups
- `--type, -t`: Backup type (full or incremental)
- `--compression`: Compression format (zip or tar)
- `--frequency`: Schedule frequency (hourly, daily, weekly, monthly)
- `--time`: Scheduled time in HH:MM format (24-hour)
- `--enable-schedule`: Enable scheduled backups
- `--disable-schedule`: Disable scheduled backups

### Example Commands

```bash
# Configure for daily backups at 3 AM
python backup.py config --source ~/Documents --destination ~/Backups --frequency daily --time "03:00" --enable-schedule

# Run a one-time full backup
python backup.py config --type full
python backup.py backup

# Switch to incremental backups
python backup.py config --type incremental

# Change compression to TAR
python backup.py config --compression tar

# Check current settings
python backup.py show-config
```

## Configuration File

The `config.yaml` file controls all backup settings. Here's a detailed breakdown:

### Backup Settings

```yaml
backup:
  source_path: /path/to/your/files  # Required: directory to backup
  destination_path: ./backups       # Where backups are saved
  compression_format: zip           # zip or tar
  backup_type: full                 # full or incremental
```

### Schedule Settings

```yaml
schedule:
  enabled: false         # Enable/disable scheduling
  frequency: daily       # hourly, daily, weekly, monthly
  time: "02:00"         # Time in HH:MM format (24-hour)
```

### File Filters

```yaml
filters:
  # Only include these patterns (empty = include all)
  include_patterns:
    - "*.pdf"
    - "*.docx"

  # Exclude these patterns
  exclude_patterns:
    - "*.tmp"
    - "*.cache"
    - "__pycache__"
    - ".git"
    - "node_modules"
```

### Logging Settings

```yaml
logging:
  enabled: true
  log_file: ./logs/backup.log
  report_file: ./logs/backup_report.txt
```

## Backup Types

### Full Backup

Backs up all files that match the filter criteria, regardless of whether they've changed.

- **Use case**: First backup, periodic complete snapshots
- **Pros**: Complete copy of all data
- **Cons**: Larger backup size, takes more time

### Incremental Backup

Only backs up files that have changed since the last backup.

- **Use case**: Regular automated backups
- **Pros**: Faster, smaller backup size
- **Cons**: Requires previous backup metadata

**Recommendation**: Run a full backup initially, then use incremental backups for routine operations.

## File Filtering

### Include Patterns

Specify which files to include. If empty, all files are included.

```yaml
include_patterns:
  - "*.txt"      # All text files
  - "*.pdf"      # All PDF files
  - "*.py"       # All Python files
  - "**/*.docx"  # All Word documents in any subdirectory
```

### Exclude Patterns

Specify which files to exclude. These take priority over include patterns.

```yaml
exclude_patterns:
  - "*.tmp"          # Temporary files
  - "*.log"          # Log files
  - "__pycache__"    # Python cache directories
  - ".git"           # Git repositories
  - "node_modules"   # Node.js dependencies
  - "*.cache"        # Cache files
```

### Pattern Syntax

- `*.ext` - All files with extension .ext in current directory
- `**/*.ext` - All files with extension .ext in any subdirectory
- `dirname` - All files in directory named dirname
- `**/dirname/**` - All files in any dirname directory

## Scheduling

### Frequency Options

1. **Hourly**: Runs every hour at specified minute
   ```bash
   python backup.py config --frequency hourly --time "00:30"
   ```

2. **Daily**: Runs once per day at specified time
   ```bash
   python backup.py config --frequency daily --time "02:00"
   ```

3. **Weekly**: Runs once per week on specified day
   ```yaml
   schedule:
     frequency: weekly
     time: "02:00"
     day: monday
   ```

4. **Monthly**: Runs once per month on specified day
   ```yaml
   schedule:
     frequency: monthly
     time: "02:00"
     day: 1  # First day of month
   ```

### Running as a Service

To run the scheduler continuously in the background:

**Linux/Mac (using nohup):**
```bash
nohup python backup.py schedule > scheduler.out 2>&1 &
```

**Linux (using systemd):**

Create a systemd service file at `/etc/systemd/system/backup-scheduler.service`:

```ini
[Unit]
Description=System Backup Scheduler
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/system-backup-scheduler
ExecStart=/usr/bin/python3 /path/to/system-backup-scheduler/backup.py schedule
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl enable backup-scheduler
sudo systemctl start backup-scheduler
sudo systemctl status backup-scheduler
```

**Windows (using Task Scheduler):**

1. Open Task Scheduler
2. Create a new task
3. Set trigger to "At system startup"
4. Set action to run: `python C:\path\to\backup.py schedule`

## Logs and Reports

### Log File

The log file (`./logs/backup.log` by default) contains detailed information about all backup operations:

- Backup start/end times
- Files processed
- Errors and warnings
- Schedule information

### Report File

The report file (`./logs/backup_report.txt` by default) contains a summary of each backup:

- Backup type (full/incremental)
- Status (success/failure)
- Number of files backed up
- Backup size
- Timestamp and location

View recent reports:
```bash
tail -n 50 ./logs/backup_report.txt
```

## Troubleshooting

### Common Issues

**"Source path does not exist"**
- Check that the source_path in config.yaml is correct
- Use absolute paths for reliability
- Ensure you have read permissions

**"Permission denied"**
- Ensure you have read access to source directory
- Ensure you have write access to destination directory
- Run with appropriate permissions

**"No files found to backup"**
- Check your include/exclude patterns
- Verify that source directory contains files
- Check that files aren't all excluded by filters

**Scheduler not running**
- Ensure `schedule.enabled: true` in config.yaml
- Check that the time format is correct (HH:MM)
- Verify Python process is still running

### Debug Mode

For verbose output, check the log files:

```bash
# View recent log entries
tail -f ./logs/backup.log

# Search for errors
grep -i error ./logs/backup.log
```

## Best Practices

1. **Start with a full backup**: Run your first backup as a full backup to establish a baseline

2. **Use incremental for routine backups**: Switch to incremental backups for daily/frequent operations

3. **Regular full backups**: Schedule a full backup weekly or monthly alongside incremental backups

4. **Test your backups**: Periodically extract and verify backup files

5. **Monitor disk space**: Ensure destination has adequate space for backups

6. **Keep multiple backup locations**: Consider copying backups to external drives or cloud storage

7. **Review logs regularly**: Check backup reports to ensure operations are successful

8. **Adjust filters**: Fine-tune include/exclude patterns to avoid backing up unnecessary files

## Use Cases

### Personal Documents Backup
```yaml
backup:
  source_path: ~/Documents
  backup_type: incremental
filters:
  include_patterns:
    - "*.pdf"
    - "*.docx"
    - "*.xlsx"
    - "*.txt"
schedule:
  enabled: true
  frequency: daily
  time: "23:00"
```

### Development Projects Backup
```yaml
backup:
  source_path: ~/Projects
  backup_type: incremental
filters:
  exclude_patterns:
    - "node_modules"
    - "__pycache__"
    - ".git"
    - "*.pyc"
    - "build"
    - "dist"
schedule:
  enabled: true
  frequency: daily
  time: "02:00"
```

### Photo Archive Backup
```yaml
backup:
  source_path: ~/Pictures
  compression_format: tar
  backup_type: full
filters:
  include_patterns:
    - "*.jpg"
    - "*.jpeg"
    - "*.png"
    - "*.raw"
schedule:
  enabled: true
  frequency: weekly
  time: "03:00"
```

## Technical Details

### Backup Process

1. **File Discovery**: Scans source directory for files matching filter criteria
2. **Change Detection**: For incremental backups, compares file hashes against previous backup
3. **Compression**: Creates ZIP or TAR.GZ archive with timestamped filename
4. **Metadata Storage**: Saves file hashes and backup state for future incremental backups
5. **Logging**: Records operation details and generates report

### File Hash Calculation

Files are identified as changed using SHA-256 hash comparison. This ensures:
- Accurate change detection
- Handles file renames correctly
- Works across different filesystems

### Backup Filename Format

- Full backup: `full_backup_YYYYMMDD_HHMMSS.zip`
- Incremental backup: `incremental_backup_YYYYMMDD_HHMMSS.zip`

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is provided as-is for personal and commercial use.

## Support

For issues, questions, or suggestions:
- Check the logs in `./logs/backup.log`
- Review the configuration in `config.yaml`
- Ensure all requirements are installed
- Verify file permissions

## Version History

- **v1.0.0**: Initial release
  - Full and incremental backups
  - ZIP and TAR compression
  - File filtering
  - Automated scheduling
  - Comprehensive logging
