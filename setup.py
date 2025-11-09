"""
Setup script for System Backup Scheduler.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="system-backup-scheduler",
    version="1.0.0",
    author="System Backup Scheduler",
    description="A Python-based automation utility for local system and folder backups",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/system-backup-scheduler",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: System :: Archiving :: Backup",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=[
        "schedule>=1.2.0",
        "pyyaml>=6.0",
        "click>=8.1.0",
        "colorama>=0.4.6",
    ],
    entry_points={
        "console_scripts": [
            "backup-scheduler=backup_scheduler.cli:main",
        ],
    },
)
