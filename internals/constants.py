"""Configuration module for My Smart Plants application.

This module loads and validates configuration from config.ini file
and provides constants used throughout the application.
"""

import logging
import sys
from configparser import ConfigParser
from pathlib import Path
from typing import Dict

# Configure logging
logger = logging.getLogger(__name__)

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Configuration file path
CONFIG_FILE = BASE_DIR / 'config.ini'


def validate_config(config: ConfigParser) -> None:
    """Validate that all required configuration sections and keys exist.

    Args:
        config: ConfigParser instance to validate

    Raises:
        ValueError: If required configuration is missing or invalid
    """
    required_sections = {
        'mail': ['from_email', 'to_email'],
        'sensor': ['wet', 'dry', 'moisture_alarm'],
        'interval': ['minutes']
    }

    for section, keys in required_sections.items():
        if not config.has_section(section):
            raise ValueError(f"Missing required config section: [{section}]")
        for key in keys:
            if not config.has_option(section, key):
                raise ValueError(f"Missing required config key: {key} in [{section}]")

    # Validate numeric values
    try:
        wet = int(config['sensor']['wet'])
        dry = int(config['sensor']['dry'])
        moisture_alarm = int(config['sensor']['moisture_alarm'])
        interval_minutes = int(config['interval']['minutes'])

        if wet < 0 or dry < 0:
            raise ValueError("Sensor wet/dry values must be positive")
        if not 0 <= moisture_alarm <= 100:
            raise ValueError("moisture_alarm must be between 0 and 100")
        if interval_minutes < 1:
            raise ValueError("interval minutes must be at least 1")

    except ValueError as e:
        raise ValueError(f"Invalid numeric configuration: {e}")


# Load configuration
config = ConfigParser()
if not CONFIG_FILE.exists():
    logger.error(f"Configuration file not found: {CONFIG_FILE}")
    sys.exit(1)

config.read(CONFIG_FILE)

# Validate configuration
try:
    validate_config(config)
except ValueError as e:
    logger.error(f"Configuration validation failed: {e}")
    sys.exit(1)

# Read email settings from config file
from_email: str = config['mail']['from_email']
to_email: str = config['mail']['to_email']

# Read sensor settings from config file
wet: int = int(config['sensor']['wet'])
dry: int = int(config['sensor']['dry'])
moisture_alarm: int = int(config['sensor']['moisture_alarm'])
interval_minutes: int = int(config['interval']['minutes'])

# Email template paths
template_email: Path = BASE_DIR / 'templates' / 'email.html'
output_email: Path = BASE_DIR / 'email_output.html'

# Line numbers to insert date and plants report in email template
DATE_LINE_NUMBER: int = 153
PLANT_LINE_NUMBER: int = 176

# Moisture levels to indicate plants status (percentage thresholds)
MOISTURE_LEVELS: Dict[str, int] = {
    'high': 60,      # Excellent condition (green)
    'mid': 40,       # Good condition (yellow)
    'low': 20,       # Low moisture (red)
    'danger': 10     # Critical (wow)
}

# Plants database CSV file
PLANTS_CSV: Path = BASE_DIR / 'plants.csv'

# Serial communication constants
SERIAL_BAUDRATE: int = 9600
SERIAL_TIMEOUT: int = 2
MAX_SENSOR_READ_ATTEMPTS: int = 10

# Date format strings
DATE_FORMAT_REPORT: str = '%Y-%m-%d, %H:%M'
DATE_FORMAT_EMAIL: str = '%A %B %d %Y, %H:%M'
