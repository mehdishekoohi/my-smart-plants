"""Unit tests for internals.sensors module."""

import json
import unittest
from unittest.mock import patch, MagicMock, mock_open

from internals.sensors import (
    get_acm,
    get_sensor_value,
    SerialPortNotFoundError,
    SensorDataError
)


class TestGetAcm(unittest.TestCase):
    """Test the get_acm function."""

    @patch('internals.sensors.glob.glob')
    def test_get_acm_success(self, mock_glob):
        """Test successful detection of Arduino device."""
        mock_glob.return_value = ['/dev/ttyACM0', '/dev/ttyACM1']

        result = get_acm()

        self.assertEqual(result, '/dev/ttyACM0')
        mock_glob.assert_called_once_with('/dev/ttyACM*')

    @patch('internals.sensors.glob.glob')
    def test_get_acm_not_found(self, mock_glob):
        """Test SerialPortNotFoundError when no device found."""
        mock_glob.return_value = []

        with self.assertRaises(SerialPortNotFoundError) as context:
            get_acm()

        self.assertIn('Serial port not found', str(context.exception))


class TestGetSensorValue(unittest.TestCase):
    """Test the get_sensor_value function."""

    def test_get_sensor_value_success(self):
        """Test successful retrieval of sensor value."""
        sensors_data = {'0': 245, '1': 320, '2': 410}

        result = get_sensor_value(sensors_data, 1)

        self.assertEqual(result, 320)

    def test_get_sensor_value_missing_key(self):
        """Test behavior when sensor index doesn't exist."""
        sensors_data = {'0': 245, '1': 320}

        result = get_sensor_value(sensors_data, 5)

        self.assertIsNone(result)

    def test_get_sensor_value_string_index(self):
        """Test sensor value retrieval works with integer index."""
        sensors_data = {'0': 100, '1': 200, '2': 300}

        result = get_sensor_value(sensors_data, 0)

        self.assertEqual(result, 100)


class TestGetSensorsData(unittest.TestCase):
    """Test the get_sensors_data function."""

    @patch('internals.sensors.sleep')
    @patch('internals.sensors.serial.Serial')
    @patch('internals.sensors.get_acm')
    def test_get_sensors_data_success(self, mock_get_acm, mock_serial, mock_sleep):
        """Test successful sensor data retrieval."""
        mock_get_acm.return_value = '/dev/ttyACM0'

        # Mock serial instance
        mock_ser_instance = MagicMock()
        mock_ser_instance.is_open = True
        mock_ser_instance.readline.return_value = b'{"0": 245, "1": 320, "2": 410}\r\n'
        mock_serial.return_value = mock_ser_instance

        from internals.sensors import get_sensors_data
        result = get_sensors_data()

        self.assertEqual(result, {'0': 245, '1': 320, '2': 410})
        mock_ser_instance.close.assert_called_once()

    @patch('internals.sensors.sleep')
    @patch('internals.sensors.serial.Serial')
    @patch('internals.sensors.get_acm')
    @patch('internals.sensors.MAX_SENSOR_READ_ATTEMPTS', 2)
    def test_get_sensors_data_empty_data(self, mock_get_acm, mock_serial, mock_sleep):
        """Test behavior when Arduino returns empty data."""
        mock_get_acm.return_value = '/dev/ttyACM0'

        # Mock serial instance returning empty data
        mock_ser_instance = MagicMock()
        mock_ser_instance.is_open = True
        mock_ser_instance.readline.return_value = b''
        mock_serial.return_value = mock_ser_instance

        from internals.sensors import get_sensors_data

        with self.assertRaises(SensorDataError):
            get_sensors_data()

    @patch('internals.sensors.sleep')
    @patch('internals.sensors.get_acm')
    @patch('internals.sensors.MAX_SENSOR_READ_ATTEMPTS', 2)
    def test_get_sensors_data_no_device(self, mock_get_acm, mock_sleep):
        """Test behavior when Arduino device not found."""
        mock_get_acm.side_effect = SerialPortNotFoundError('No device')

        from internals.sensors import get_sensors_data

        with self.assertRaises(SerialPortNotFoundError):
            get_sensors_data()


if __name__ == '__main__':
    unittest.main()
