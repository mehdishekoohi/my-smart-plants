"""Sensor data acquisition module for Arduino communication.

This module handles serial communication with Arduino devices
to read soil moisture sensor data.
"""

import glob
import json
import logging
from time import sleep
from typing import Dict, Optional

import serial

from internals.constants import (
    SERIAL_BAUDRATE,
    SERIAL_TIMEOUT,
    MAX_SENSOR_READ_ATTEMPTS
)

# Configure logging
logger = logging.getLogger(__name__)


class SerialPortNotFoundError(Exception):
    """Raised when Arduino serial port cannot be found."""
    pass


class SensorDataError(Exception):
    """Raised when sensor data cannot be read or parsed."""
    pass


def get_acm() -> str:
    """Find and return the Arduino serial port device path.

    Returns:
        str: Path to the Arduino serial device (e.g., '/dev/ttyACM0')

    Raises:
        SerialPortNotFoundError: If no Arduino device is found
    """
    acm_list = glob.glob("/dev/ttyACM*")
    if not acm_list:
        error_msg = 'Serial port not found. Check if the USB cable is correctly connected to Arduino'
        logger.error(error_msg)
        raise SerialPortNotFoundError(error_msg)

    device_path = acm_list[0]
    logger.info(f"Found Arduino device at: {device_path}")
    return device_path


def get_sensors_data() -> Dict[str, int]:
    """Read sensor data from Arduino via serial connection.

    Attempts to read and parse JSON sensor data from the Arduino.
    Retries up to MAX_SENSOR_READ_ATTEMPTS times if data is invalid.

    Returns:
        Dict[str, int]: Dictionary mapping sensor indices to raw sensor values
                       Example: {'0': 245, '1': 320, '2': 410}

    Raises:
        SerialPortNotFoundError: If Arduino device cannot be found
        SensorDataError: If sensor data cannot be read after all attempts
    """
    logger.info("Attempting to read sensor data from Arduino")
    sleep(1)

    for attempt in range(1, MAX_SENSOR_READ_ATTEMPTS + 1):
        ser = None
        try:
            port = get_acm()
            ser = serial.Serial(port, baudrate=SERIAL_BAUDRATE, timeout=SERIAL_TIMEOUT)
            sleep(1)  # Give Arduino time to respond

            # Read and clean data
            raw_data = ser.readline().decode('utf-8').strip().replace("'", '"')

            if not raw_data:
                logger.warning(f"Attempt {attempt}: No data received from Arduino")
                continue

            # Parse JSON data
            values = json.loads(raw_data)
            logger.info(f"Successfully read sensor data: {values}")
            return values

        except SerialPortNotFoundError:
            logger.error("Arduino device not found")
            raise

        except (ValueError, UnicodeDecodeError) as e:
            logger.warning(f"Attempt {attempt}: Could not decode data - {e}")

        except serial.serialutil.SerialException as e:
            logger.warning(f"Attempt {attempt}: Serial communication error - {e}")

        except FileNotFoundError as e:
            logger.warning(f"Attempt {attempt}: Device file not found - {e}")

        except json.JSONDecodeError as e:
            logger.warning(f"Attempt {attempt}: Invalid JSON data - {e}")

        except Exception as e:
            logger.error(f"Attempt {attempt}: Unexpected error - {e}")

        finally:
            if ser and ser.is_open:
                ser.close()

        # Brief pause before retry
        if attempt < MAX_SENSOR_READ_ATTEMPTS:
            sleep(1)

    # All attempts failed
    error_msg = f"Failed to read sensor data after {MAX_SENSOR_READ_ATTEMPTS} attempts"
    logger.error(error_msg)
    raise SensorDataError(error_msg)


def get_sensor_value(sensors_data: Dict[str, int], sensor_index: int) -> Optional[int]:
    """Extract a specific sensor's value from sensor data dictionary.

    Args:
        sensors_data: Dictionary of sensor data from get_sensors_data()
        sensor_index: Index of the sensor to retrieve (0-based)

    Returns:
        Optional[int]: Sensor value if found, None if sensor index doesn't exist

    Examples:
        >>> data = {'0': 245, '1': 320}
        >>> get_sensor_value(data, 0)
        245
        >>> get_sensor_value(data, 5)
        None
    """
    sensor_key = str(sensor_index)
    try:
        value = sensors_data[sensor_key]
        return value
    except KeyError:
        logger.warning(f"Sensor index {sensor_index} not found in sensor data")
        return None
