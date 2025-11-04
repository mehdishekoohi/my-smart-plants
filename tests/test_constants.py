"""Unit tests for internals.constants module using pure pytest style."""

import pytest
from configparser import ConfigParser

from internals.constants import validate_config


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def valid_config():
    """Fixture that returns a valid configuration."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', '250')
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', '50')

    config.add_section('interval')
    config.set('interval', 'minutes', '60')

    return config


# ============================================================================
# validate_config tests
# ============================================================================

def test_validate_config_valid(valid_config):
    """Test validation passes for valid config."""
    # Should not raise any exception
    validate_config(valid_config)


def test_validate_config_missing_section():
    """Test validation fails when section is missing."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')
    # Missing 'sensor' and 'interval' sections

    with pytest.raises(ValueError) as exc_info:
        validate_config(config)

    assert 'Missing required config section' in str(exc_info.value)


def test_validate_config_missing_key():
    """Test validation fails when key is missing."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    # Missing 'to_email'

    config.add_section('sensor')
    config.set('sensor', 'wet', '250')
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', '50')

    config.add_section('interval')
    config.set('interval', 'minutes', '60')

    with pytest.raises(ValueError) as exc_info:
        validate_config(config)

    assert 'Missing required config key' in str(exc_info.value)


def test_validate_config_negative_sensor_values():
    """Test validation fails for negative sensor values."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', '-10')
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', '50')

    config.add_section('interval')
    config.set('interval', 'minutes', '60')

    with pytest.raises(ValueError) as exc_info:
        validate_config(config)

    assert 'must be positive' in str(exc_info.value)


def test_validate_config_invalid_moisture_alarm():
    """Test validation fails for moisture_alarm outside 0-100 range."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', '250')
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', '150')  # Invalid: > 100

    config.add_section('interval')
    config.set('interval', 'minutes', '60')

    with pytest.raises(ValueError) as exc_info:
        validate_config(config)

    assert 'must be between 0 and 100' in str(exc_info.value)


def test_validate_config_invalid_interval():
    """Test validation fails for interval less than 1."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', '250')
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', '50')

    config.add_section('interval')
    config.set('interval', 'minutes', '0')  # Invalid: < 1

    with pytest.raises(ValueError) as exc_info:
        validate_config(config)

    assert 'must be at least 1' in str(exc_info.value)


def test_validate_config_non_numeric_values():
    """Test validation fails for non-numeric values."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', 'abc')  # Invalid: not a number
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', '50')

    config.add_section('interval')
    config.set('interval', 'minutes', '60')

    with pytest.raises(ValueError) as exc_info:
        validate_config(config)

    assert 'Invalid numeric configuration' in str(exc_info.value)


@pytest.mark.parametrize("moisture_alarm,should_pass", [
    ('0', True),       # Edge: minimum valid
    ('50', True),      # Valid: middle
    ('100', True),     # Edge: maximum valid
    ('-1', False),     # Invalid: below minimum
    ('101', False),    # Invalid: above maximum
    ('150', False),    # Invalid: way above maximum
])
def test_validate_config_moisture_alarm_parametrized(moisture_alarm, should_pass):
    """Test validate_config with various moisture_alarm values."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', '250')
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', moisture_alarm)

    config.add_section('interval')
    config.set('interval', 'minutes', '60')

    if should_pass:
        validate_config(config)  # Should not raise
    else:
        with pytest.raises(ValueError):
            validate_config(config)


@pytest.mark.parametrize("interval_minutes,should_pass", [
    ('1', True),       # Edge: minimum valid
    ('60', True),      # Valid: common value
    ('1440', True),    # Valid: 24 hours
    ('0', False),      # Invalid: zero
    ('-1', False),     # Invalid: negative
])
def test_validate_config_interval_parametrized(interval_minutes, should_pass):
    """Test validate_config with various interval values."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', '250')
    config.set('sensor', 'dry', '566')
    config.set('sensor', 'moisture_alarm', '50')

    config.add_section('interval')
    config.set('interval', 'minutes', interval_minutes)

    if should_pass:
        validate_config(config)  # Should not raise
    else:
        with pytest.raises(ValueError):
            validate_config(config)


def test_validate_config_both_sensors_negative():
    """Test validation fails when both wet and dry are negative."""
    config = ConfigParser()
    config.add_section('mail')
    config.set('mail', 'from_email', 'test@example.com')
    config.set('mail', 'to_email', 'user@example.com')

    config.add_section('sensor')
    config.set('sensor', 'wet', '-250')
    config.set('sensor', 'dry', '-566')
    config.set('sensor', 'moisture_alarm', '50')

    config.add_section('interval')
    config.set('interval', 'minutes', '60')

    with pytest.raises(ValueError) as exc_info:
        validate_config(config)

    assert 'must be positive' in str(exc_info.value)
