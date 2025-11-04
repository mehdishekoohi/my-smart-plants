"""Unit tests for internals.sensors module using pure pytest style."""

import pytest
from unittest.mock import patch, MagicMock

from internals.sensors import (
    get_acm,
    get_sensor_value,
    get_sensors_data,
    SerialPortNotFoundError,
    SensorDataError
)


# ============================================================================
# get_acm tests
# ============================================================================

@patch('internals.sensors.glob.glob')
def test_get_acm_success(mock_glob):
    """Test successful detection of Arduino device."""
    mock_glob.return_value = ['/dev/ttyACM0', '/dev/ttyACM1']

    result = get_acm()

    assert result == '/dev/ttyACM0'
    mock_glob.assert_called_once_with('/dev/ttyACM*')


@patch('internals.sensors.glob.glob')
def test_get_acm_not_found(mock_glob):
    """Test SerialPortNotFoundError when no device found."""
    mock_glob.return_value = []

    with pytest.raises(SerialPortNotFoundError) as exc_info:
        get_acm()

    assert 'Serial port not found' in str(exc_info.value)


@patch('internals.sensors.glob.glob')
def test_get_acm_multiple_devices(mock_glob):
    """Test that first device is returned when multiple exist."""
    mock_glob.return_value = ['/dev/ttyACM0', '/dev/ttyACM1', '/dev/ttyACM2']

    result = get_acm()

    assert result == '/dev/ttyACM0'


# ============================================================================
# get_sensor_value tests
# ============================================================================

def test_get_sensor_value_success():
    """Test successful retrieval of sensor value."""
    sensors_data = {'0': 245, '1': 320, '2': 410}

    result = get_sensor_value(sensors_data, 1)

    assert result == 320


def test_get_sensor_value_missing_key():
    """Test behavior when sensor index doesn't exist."""
    sensors_data = {'0': 245, '1': 320}

    result = get_sensor_value(sensors_data, 5)

    assert result is None


def test_get_sensor_value_string_index():
    """Test sensor value retrieval works with integer index."""
    sensors_data = {'0': 100, '1': 200, '2': 300}

    result = get_sensor_value(sensors_data, 0)

    assert result == 100


@pytest.mark.parametrize("sensor_index,expected", [
    (0, 100),
    (1, 200),
    (2, 300),
])
def test_get_sensor_value_parametrized(sensor_index, expected):
    """Test get_sensor_value with various indices."""
    sensors_data = {'0': 100, '1': 200, '2': 300}

    result = get_sensor_value(sensors_data, sensor_index)

    assert result == expected


def test_get_sensor_value_empty_dict():
    """Test with empty sensor data dictionary."""
    sensors_data = {}

    result = get_sensor_value(sensors_data, 0)

    assert result is None


# ============================================================================
# get_sensors_data tests
# ============================================================================

@patch('internals.sensors.sleep')
@patch('internals.sensors.serial.Serial')
@patch('internals.sensors.get_acm')
def test_get_sensors_data_success(mock_get_acm, mock_serial, mock_sleep):
    """Test successful sensor data retrieval."""
    mock_get_acm.return_value = '/dev/ttyACM0'

    # Mock serial instance
    mock_ser_instance = MagicMock()
    mock_ser_instance.is_open = True
    mock_ser_instance.readline.return_value = b'{"0": 245, "1": 320, "2": 410}\r\n'
    mock_serial.return_value = mock_ser_instance

    result = get_sensors_data()

    assert result == {'0': 245, '1': 320, '2': 410}
    mock_ser_instance.close.assert_called_once()


@patch('internals.sensors.sleep')
@patch('internals.sensors.serial.Serial')
@patch('internals.sensors.get_acm')
@patch('internals.sensors.MAX_SENSOR_READ_ATTEMPTS', 2)
def test_get_sensors_data_empty_data(mock_get_acm, mock_serial, mock_sleep):
    """Test behavior when Arduino returns empty data."""
    mock_get_acm.return_value = '/dev/ttyACM0'

    # Mock serial instance returning empty data
    mock_ser_instance = MagicMock()
    mock_ser_instance.is_open = True
    mock_ser_instance.readline.return_value = b''
    mock_serial.return_value = mock_ser_instance

    with pytest.raises(SensorDataError) as exc_info:
        get_sensors_data()

    assert 'Failed to read sensor data after 2 attempts' in str(exc_info.value)


@patch('internals.sensors.sleep')
@patch('internals.sensors.get_acm')
@patch('internals.sensors.MAX_SENSOR_READ_ATTEMPTS', 2)
def test_get_sensors_data_no_device(mock_get_acm, mock_sleep):
    """Test behavior when Arduino device not found."""
    mock_get_acm.side_effect = SerialPortNotFoundError('No device')

    with pytest.raises(SerialPortNotFoundError):
        get_sensors_data()


@patch('internals.sensors.sleep')
@patch('internals.sensors.serial.Serial')
@patch('internals.sensors.get_acm')
@patch('internals.sensors.MAX_SENSOR_READ_ATTEMPTS', 2)
def test_get_sensors_data_invalid_json(mock_get_acm, mock_serial, mock_sleep):
    """Test behavior when Arduino returns invalid JSON."""
    mock_get_acm.return_value = '/dev/ttyACM0'

    # Mock serial instance returning invalid JSON
    mock_ser_instance = MagicMock()
    mock_ser_instance.is_open = True
    mock_ser_instance.readline.return_value = b'invalid json data'
    mock_serial.return_value = mock_ser_instance

    with pytest.raises(SensorDataError):
        get_sensors_data()


@patch('internals.sensors.sleep')
@patch('internals.sensors.serial.Serial')
@patch('internals.sensors.get_acm')
def test_get_sensors_data_serial_exception(mock_get_acm, mock_serial, mock_sleep):
    """Test recovery from serial communication errors."""
    mock_get_acm.return_value = '/dev/ttyACM0'

    # First call raises exception, second call succeeds
    mock_ser_instance_fail = MagicMock()
    mock_ser_instance_fail.is_open = True
    mock_ser_instance_fail.readline.side_effect = Exception("Serial error")

    mock_ser_instance_success = MagicMock()
    mock_ser_instance_success.is_open = True
    mock_ser_instance_success.readline.return_value = b'{"0": 245}\r\n'

    mock_serial.side_effect = [mock_ser_instance_fail, mock_ser_instance_success]

    result = get_sensors_data()

    assert result == {'0': 245}


# ============================================================================
# Exception classes tests
# ============================================================================

def test_serial_port_not_found_error():
    """Test SerialPortNotFoundError exception."""
    error_msg = "Test error message"

    with pytest.raises(SerialPortNotFoundError) as exc_info:
        raise SerialPortNotFoundError(error_msg)

    assert str(exc_info.value) == error_msg


def test_sensor_data_error():
    """Test SensorDataError exception."""
    error_msg = "Sensor data error"

    with pytest.raises(SensorDataError) as exc_info:
        raise SensorDataError(error_msg)

    assert str(exc_info.value) == error_msg
