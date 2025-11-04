"""Unit tests for internals.constants module."""

import unittest
from configparser import ConfigParser
from unittest.mock import patch

from internals.constants import validate_config


class TestValidateConfig(unittest.TestCase):
    """Test the validate_config function."""

    def test_validate_config_valid(self):
        """Test validation passes for valid config."""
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

        # Should not raise any exception
        validate_config(config)

    def test_validate_config_missing_section(self):
        """Test validation fails when section is missing."""
        config = ConfigParser()
        config.add_section('mail')
        config.set('mail', 'from_email', 'test@example.com')
        config.set('mail', 'to_email', 'user@example.com')

        with self.assertRaises(ValueError) as context:
            validate_config(config)

        self.assertIn('Missing required config section', str(context.exception))

    def test_validate_config_missing_key(self):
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

        with self.assertRaises(ValueError) as context:
            validate_config(config)

        self.assertIn('Missing required config key', str(context.exception))

    def test_validate_config_negative_sensor_values(self):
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

        with self.assertRaises(ValueError) as context:
            validate_config(config)

        self.assertIn('must be positive', str(context.exception))

    def test_validate_config_invalid_moisture_alarm(self):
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

        with self.assertRaises(ValueError) as context:
            validate_config(config)

        self.assertIn('must be between 0 and 100', str(context.exception))

    def test_validate_config_invalid_interval(self):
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

        with self.assertRaises(ValueError) as context:
            validate_config(config)

        self.assertIn('must be at least 1', str(context.exception))

    def test_validate_config_non_numeric_values(self):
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

        with self.assertRaises(ValueError) as context:
            validate_config(config)

        self.assertIn('Invalid numeric configuration', str(context.exception))


if __name__ == '__main__':
    unittest.main()
