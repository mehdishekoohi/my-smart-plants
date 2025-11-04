"""Unit tests for internals.utils module."""

import unittest
from pathlib import Path
from tempfile import NamedTemporaryFile
from unittest.mock import patch, MagicMock

from internals.utils import (
    get_percentage,
    get_values_percentage,
    generate_random_values,
    plant_h3_text,
    date_text,
    get_current_status,
    get_dry_plants
)


class TestGetPercentage(unittest.TestCase):
    """Test the get_percentage function."""

    @patch('internals.utils.wet', 250)
    @patch('internals.utils.dry', 566)
    def test_get_percentage_mid_range(self):
        """Test percentage calculation for mid-range value."""
        result = get_percentage(400)
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 0)
        self.assertLessEqual(result, 100)

    @patch('internals.utils.wet', 250)
    @patch('internals.utils.dry', 566)
    def test_get_percentage_clamps_high(self):
        """Test percentage is clamped to 100 for very wet values."""
        result = get_percentage(100)
        self.assertEqual(result, 100)

    @patch('internals.utils.wet', 250)
    @patch('internals.utils.dry', 566)
    def test_get_percentage_clamps_low(self):
        """Test percentage is clamped to 0 for very dry values."""
        result = get_percentage(800)
        self.assertEqual(result, 0)


class TestGetValuesPercentage(unittest.TestCase):
    """Test the get_values_percentage function."""

    @patch('internals.utils.get_percentage')
    def test_get_values_percentage(self, mock_get_percentage):
        """Test conversion of multiple sensor values to percentages."""
        mock_get_percentage.side_effect = [75, 50, 25]
        values = {'0': 300, '1': 400, '2': 500}

        result = get_values_percentage(values)

        self.assertEqual(result, {'0': 75, '1': 50, '2': 25})
        self.assertEqual(mock_get_percentage.call_count, 3)


class TestGenerateRandomValues(unittest.TestCase):
    """Test the generate_random_values function."""

    def test_generate_random_values_count(self):
        """Test correct number of random values are generated."""
        result = generate_random_values(5)
        self.assertEqual(len(result), 5)

    def test_generate_random_values_range(self):
        """Test random values are in valid range (0-100)."""
        result = generate_random_values(10)
        for value in result.values():
            self.assertGreaterEqual(value, 0)
            self.assertLessEqual(value, 100)

    def test_generate_random_values_keys(self):
        """Test keys are string indices starting from 0."""
        result = generate_random_values(3)
        self.assertIn('0', result)
        self.assertIn('1', result)
        self.assertIn('2', result)


class TestPlantH3Text(unittest.TestCase):
    """Test the plant_h3_text function."""

    def test_plant_h3_text_format(self):
        """Test HTML is generated correctly."""
        result = plant_h3_text('Rose', 'Living Room', 75)
        self.assertIn('<h3', result)
        self.assertIn('Rose', result)
        self.assertIn('Living Room', result)
        self.assertIn('75%', result)

    def test_plant_h3_text_escaping(self):
        """Test special characters are handled."""
        result = plant_h3_text("Plant's Name", "Room & Garden", 50)
        self.assertIn("Plant's Name", result)
        self.assertIn("Room & Garden", result)


class TestDateText(unittest.TestCase):
    """Test the date_text function."""

    def test_date_text_format(self):
        """Test date HTML is generated correctly."""
        result = date_text('Monday January 01 2024, 10:30')
        self.assertIn('<div', result)
        self.assertIn('Monday January 01 2024, 10:30', result)


class TestGetCurrentStatus(unittest.TestCase):
    """Test the get_current_status function."""

    @patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
    @patch('internals.utils.get_sensor_value')
    def test_get_current_status_high(self, mock_get_sensor_value):
        """Test status for high moisture level."""
        mock_get_sensor_value.return_value = 75
        values = {'0': 75}

        result_value, result_image = get_current_status(values, '0')

        self.assertEqual(result_value, 75)
        self.assertEqual(result_image, 'green.png')

    @patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
    @patch('internals.utils.get_sensor_value')
    def test_get_current_status_mid(self, mock_get_sensor_value):
        """Test status for mid moisture level."""
        mock_get_sensor_value.return_value = 50
        values = {'0': 50}

        result_value, result_image = get_current_status(values, '0')

        self.assertEqual(result_value, 50)
        self.assertEqual(result_image, 'yellow.png')

    @patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
    @patch('internals.utils.get_sensor_value')
    def test_get_current_status_low(self, mock_get_sensor_value):
        """Test status for low moisture level."""
        mock_get_sensor_value.return_value = 30
        values = {'0': 30}

        result_value, result_image = get_current_status(values, '0')

        self.assertEqual(result_value, 30)
        self.assertEqual(result_image, 'red.png')

    @patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
    @patch('internals.utils.get_sensor_value')
    def test_get_current_status_danger(self, mock_get_sensor_value):
        """Test status for danger moisture level."""
        mock_get_sensor_value.return_value = 15
        values = {'0': 15}

        result_value, result_image = get_current_status(values, '0')

        self.assertEqual(result_value, 15)
        self.assertEqual(result_image, 'wow.png')

    @patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
    @patch('internals.utils.get_sensor_value')
    def test_get_current_status_dead(self, mock_get_sensor_value):
        """Test status for critical moisture level."""
        mock_get_sensor_value.return_value = 5
        values = {'0': 5}

        result_value, result_image = get_current_status(values, '0')

        self.assertEqual(result_value, 5)
        self.assertEqual(result_image, 'dead.png')

    @patch('internals.utils.get_sensor_value')
    def test_get_current_status_none_value(self, mock_get_sensor_value):
        """Test status when sensor value is None."""
        mock_get_sensor_value.return_value = None
        values = {'0': 50}

        result_value, result_image = get_current_status(values, '0')

        self.assertEqual(result_value, 0)
        self.assertEqual(result_image, 'dead.png')


class TestGetDryPlants(unittest.TestCase):
    """Test the get_dry_plants function."""

    @patch('internals.utils.get_plants_complete_stats')
    def test_get_dry_plants_filters_correctly(self, mock_get_stats):
        """Test dry plants are filtered correctly."""
        plants_list = [
            {'index': '0', 'name': 'Plant1', 'location': 'Room1'},
            {'index': '1', 'name': 'Plant2', 'location': 'Room2'},
            {'index': '2', 'name': 'Plant3', 'location': 'Room3'}
        ]
        mock_get_stats.return_value = [
            {'index': '0', 'name': 'Plant1', 'location': 'Room1', 'value': 30},
            {'index': '1', 'name': 'Plant2', 'location': 'Room2', 'value': 60},
            {'index': '2', 'name': 'Plant3', 'location': 'Room3', 'value': 20}
        ]
        values = {'0': 30, '1': 60, '2': 20}
        moisture_alarm = 40

        result = get_dry_plants(plants_list, values, moisture_alarm)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['name'], 'Plant1')
        self.assertEqual(result[1]['name'], 'Plant3')

    @patch('internals.utils.get_plants_complete_stats')
    def test_get_dry_plants_no_dry_plants(self, mock_get_stats):
        """Test when all plants have sufficient moisture."""
        plants_list = [
            {'index': '0', 'name': 'Plant1', 'location': 'Room1'}
        ]
        mock_get_stats.return_value = [
            {'index': '0', 'name': 'Plant1', 'location': 'Room1', 'value': 80}
        ]
        values = {'0': 80}
        moisture_alarm = 40

        result = get_dry_plants(plants_list, values, moisture_alarm)

        self.assertEqual(len(result), 0)


if __name__ == '__main__':
    unittest.main()
