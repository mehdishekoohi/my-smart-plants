"""Utility functions for plant data processing and reporting.

This module provides utilities for CSV operations, moisture calculations,
email template generation, and network utilities.
"""

import csv
import logging
import random
import socket
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

from internals.constants import (
    MOISTURE_LEVELS,
    PLANT_LINE_NUMBER,
    DATE_LINE_NUMBER,
    DATE_FORMAT_EMAIL,
    wet,
    dry
)
from internals.sensors import get_sensor_value

# Configure logging
logger = logging.getLogger(__name__)

# Constants for moisture percentage calculation
CALIBRATION_DIVISOR = 1000


def get_plants_name_from_csv(csv_file: Path) -> List[Dict[str, str]]:
    """Load plant data from CSV file.

    Args:
        csv_file: Path to the plants CSV file

    Returns:
        List of dictionaries with plant info (index, name, location)
        Example: [{'index': '0', 'name': 'Rose', 'location': 'Living Room'}]

    Raises:
        FileNotFoundError: If CSV file doesn't exist
        ValueError: If CSV file is empty or malformed
    """
    if not csv_file.exists():
        logger.error(f"Plants CSV file not found: {csv_file}")
        raise FileNotFoundError(f"Plants CSV file not found: {csv_file}")

    plants = []
    try:
        with open(csv_file, 'r') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) >= 3:  # Validate row has required columns
                    plants.append({
                        'index': row[0].strip(),
                        'name': row[1].strip(),
                        'location': row[2].strip()
                    })

        # Remove header row
        if plants:
            plants.pop(0)
            logger.info(f"Loaded {len(plants)} plants from {csv_file}")
        else:
            raise ValueError("CSV file is empty")

        return plants

    except Exception as e:
        logger.error(f"Error reading plants CSV: {e}")
        raise


def add_new_plant(csv_file: Path, name: str, location: str) -> None:
    """Add a new plant to the CSV database.

    Args:
        csv_file: Path to the plants CSV file
        name: Name of the plant
        location: Location where the plant is kept

    Raises:
        ValueError: If name or location is empty
    """
    if not name or not location:
        raise ValueError("Plant name and location cannot be empty")

    plants_number = len(get_plants_name_from_csv(csv_file))
    next_index = plants_number

    with open(csv_file, 'a', newline='\n') as file:
        csv_writer = csv.writer(file)
        csv_writer.writerow([next_index, name, location])

    logger.info(f"Added new plant: {name} at {location} (index: {next_index})")


def generate_random_values(sensors_number: int) -> Dict[str, int]:
    """Generate random sensor values for testing purposes.

    Args:
        sensors_number: Number of sensors to generate values for

    Returns:
        Dictionary mapping sensor indices to random percentage values (0-100)
        Example: {'0': 45, '1': 78, '2': 23}
    """
    values = {}
    for i in range(sensors_number):
        values[str(i)] = random.randint(0, 100)

    logger.debug(f"Generated random test values for {sensors_number} sensors")
    return values


def get_percentage(value: int) -> int:
    """Convert raw sensor value to moisture percentage.

    Uses calibration values (wet/dry) to map sensor readings to 0-100% scale.
    Higher percentage means more moisture.

    Args:
        value: Raw sensor reading from Arduino

    Returns:
        int: Moisture percentage (0-100)
    """
    dryness = int(round((value - wet) * ((dry - wet) / CALIBRATION_DIVISOR), 0))
    wet_percentage = 100 - dryness

    # Clamp to valid range
    if wet_percentage >= 100:
        return 100
    elif wet_percentage <= 0:
        return 0
    else:
        return wet_percentage


def get_values_percentage(values: Dict[str, int]) -> Dict[str, int]:
    """Convert all raw sensor values to moisture percentages.

    Args:
        values: Dictionary of raw sensor readings

    Returns:
        Dictionary mapping sensor indices to moisture percentages
    """
    percentages = {}
    for key, value in values.items():
        percentages[key] = get_percentage(value)

    logger.debug(f"Converted {len(values)} sensor values to percentages")
    return percentages


def get_current_status(values: Dict[str, int], sensor_index: str) -> Tuple[int, str]:
    """Determine plant status and corresponding status image.

    Args:
        values: Dictionary of moisture percentage values
        sensor_index: Index of the sensor to check

    Returns:
        Tuple of (moisture_percentage, image_filename)
        Images: green.png (high), yellow.png (mid), red.png (low),
                wow.png (danger), dead.png (critical)
    """
    current_value = get_sensor_value(values, sensor_index=sensor_index)

    if current_value is None:
        logger.warning(f"No value found for sensor {sensor_index}, defaulting to dead status")
        return 0, 'dead.png'

    # Determine status based on moisture levels
    if current_value >= MOISTURE_LEVELS['high']:
        image_filename = 'green.png'
    elif MOISTURE_LEVELS['mid'] + 1 <= current_value < MOISTURE_LEVELS['high']:
        image_filename = 'yellow.png'
    elif MOISTURE_LEVELS['low'] + 1 < current_value <= MOISTURE_LEVELS['mid']:
        image_filename = 'red.png'
    elif MOISTURE_LEVELS['danger'] < current_value <= MOISTURE_LEVELS['low']:
        image_filename = 'wow.png'
    else:
        image_filename = 'dead.png'

    return current_value, image_filename


def get_plants_complete_stats(values: Dict[str, int], plants_list: List[Dict]) -> List[Dict]:
    """Enrich plant data with current moisture values and status images.

    Args:
        values: Dictionary of moisture percentages
        plants_list: List of plant dictionaries from CSV

    Returns:
        List of plant dictionaries with added 'value' and 'image' keys
    """
    for index in values.keys():
        for plant in plants_list:
            if plant['index'] == index:
                current_value, image_filename = get_current_status(values=values, sensor_index=index)
                plant['value'] = current_value
                plant['image'] = image_filename

    logger.debug(f"Enriched {len(plants_list)} plants with status data")
    return plants_list


def plant_h3_text(plant_name: str, location: str, percentage: int) -> str:
    """Generate HTML heading for a plant in email report.

    Args:
        plant_name: Name of the plant
        location: Location of the plant
        percentage: Moisture percentage

    Returns:
        HTML string for plant heading
    """
    return (f'<h3 style="text-align: inherit; font-family: inherit">'
            f'<span style="color: #f4f4f4">{plant_name} ({location}): {percentage}%</span></h3>\n')


def date_text(date: str) -> str:
    """Generate HTML div for date in email report.

    Args:
        date: Formatted date string

    Returns:
        HTML string for date display
    """
    return f'<div style="font-family: inherit; text-align: center">{date}</div>'


def insert_text_into_mail_body(mail_template: Path, output_file: Path,
                               plants_complete_list: List[Dict]) -> None:
    """Generate email HTML by inserting plant data into template.

    Args:
        mail_template: Path to the email HTML template
        output_file: Path where generated email should be saved
        plants_complete_list: List of plant dictionaries with value/location data

    Raises:
        FileNotFoundError: If template file doesn't exist
    """
    if not mail_template.exists():
        logger.error(f"Email template not found: {mail_template}")
        raise FileNotFoundError(f"Email template not found: {mail_template}")

    # Generate date text
    date = datetime.now().strftime(DATE_FORMAT_EMAIL)
    dtext = date_text(date)

    # Generate plants text
    complete_text = ''
    for plant in plants_complete_list:
        complete_text += plant_h3_text(
            plant_name=plant['name'],
            location=plant['location'],
            percentage=plant['value']
        )

    # Read template and insert content
    with open(mail_template, "r") as f:
        contents = f.readlines()

    contents.insert(DATE_LINE_NUMBER, dtext)
    contents.insert(PLANT_LINE_NUMBER, complete_text)

    # Write output file
    with open(output_file, "w") as f:
        f.write("".join(contents))

    logger.info(f"Generated email report for {len(plants_complete_list)} plants at {output_file}")


def get_dry_plants(plants_list: List[Dict], values: Dict[str, int],
                   moisture_alarm: int) -> List[Dict]:
    """Filter plants that are below the moisture alarm threshold.

    Args:
        plants_list: List of plant dictionaries
        values: Dictionary of moisture percentages
        moisture_alarm: Threshold percentage for dry alarm

    Returns:
        List of plant dictionaries for plants needing water
    """
    plants = get_plants_complete_stats(values, plants_list)
    dry_plants = []

    for key, value in values.items():
        if value < moisture_alarm:
            for plant in plants:
                if plant['index'] == key:
                    dry_plants.append(plant)

    logger.info(f"Found {len(dry_plants)} dry plants (threshold: {moisture_alarm}%)")
    return dry_plants


def get_ip() -> str:
    """Get the local IP address of this machine.

    Returns:
        str: Local IP address (e.g., '192.168.1.100')

    Raises:
        OSError: If unable to determine IP address
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Connect to a dummy address to get local IP
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
        s.close()
        logger.info(f"Detected local IP: {ip}")
        return ip
    except Exception as e:
        logger.error(f"Failed to get IP address: {e}")
        raise OSError(f"Unable to determine IP address: {e}")
