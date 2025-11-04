"""Unit tests for internals.utils module using pure pytest style."""

import pytest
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


# ============================================================================
# get_percentage tests
# ============================================================================

@patch('internals.utils.wet', 250)
@patch('internals.utils.dry', 566)
def test_get_percentage_mid_range():
    """Test percentage calculation for mid-range value."""
    result = get_percentage(400)
    assert isinstance(result, int)
    assert 0 <= result <= 100


@patch('internals.utils.wet', 250)
@patch('internals.utils.dry', 566)
def test_get_percentage_clamps_high():
    """Test percentage is clamped to 100 for very wet values."""
    result = get_percentage(100)
    assert result == 100


@patch('internals.utils.wet', 250)
@patch('internals.utils.dry', 566)
def test_get_percentage_clamps_low():
    """Test percentage is clamped to 0 for very dry values."""
    result = get_percentage(800)
    assert result == 0


# ============================================================================
# get_values_percentage tests
# ============================================================================

@patch('internals.utils.get_percentage')
def test_get_values_percentage(mock_get_percentage):
    """Test conversion of multiple sensor values to percentages."""
    mock_get_percentage.side_effect = [75, 50, 25]
    values = {'0': 300, '1': 400, '2': 500}

    result = get_values_percentage(values)

    assert result == {'0': 75, '1': 50, '2': 25}
    assert mock_get_percentage.call_count == 3


# ============================================================================
# generate_random_values tests
# ============================================================================

def test_generate_random_values_count():
    """Test correct number of random values are generated."""
    result = generate_random_values(5)
    assert len(result) == 5


def test_generate_random_values_range():
    """Test random values are in valid range (0-100)."""
    result = generate_random_values(10)
    for value in result.values():
        assert 0 <= value <= 100


def test_generate_random_values_keys():
    """Test keys are string indices starting from 0."""
    result = generate_random_values(3)
    assert '0' in result
    assert '1' in result
    assert '2' in result


@pytest.mark.parametrize("num_sensors", [0, 1, 5, 10])
def test_generate_random_values_parametrized(num_sensors):
    """Test generate_random_values with different sensor counts."""
    result = generate_random_values(num_sensors)
    assert len(result) == num_sensors


# ============================================================================
# plant_h3_text tests
# ============================================================================

def test_plant_h3_text_format():
    """Test HTML is generated correctly."""
    result = plant_h3_text('Rose', 'Living Room', 75)
    assert '<h3' in result
    assert 'Rose' in result
    assert 'Living Room' in result
    assert '75%' in result


def test_plant_h3_text_escaping():
    """Test special characters are handled."""
    result = plant_h3_text("Plant's Name", "Room & Garden", 50)
    assert "Plant's Name" in result
    assert "Room & Garden" in result


@pytest.mark.parametrize("name,location,percentage,expected_in_html", [
    ('Aloe', 'Bathroom', 90, ['Aloe', 'Bathroom', '90%']),
    ('Cactus', 'Office', 0, ['Cactus', 'Office', '0%']),
    ('Fern', 'Kitchen', 100, ['Fern', 'Kitchen', '100%']),
])
def test_plant_h3_text_parametrized(name, location, percentage, expected_in_html):
    """Test plant_h3_text with various inputs."""
    result = plant_h3_text(name, location, percentage)
    for expected in expected_in_html:
        assert expected in result


# ============================================================================
# date_text tests
# ============================================================================

def test_date_text_format():
    """Test date HTML is generated correctly."""
    result = date_text('Monday January 01 2024, 10:30')
    assert '<div' in result
    assert 'Monday January 01 2024, 10:30' in result


# ============================================================================
# get_current_status tests
# ============================================================================

@pytest.fixture
def mock_moisture_levels():
    """Fixture for mocking MOISTURE_LEVELS."""
    return {'high': 60, 'mid': 40, 'low': 20, 'danger': 10}


@patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
@patch('internals.utils.get_sensor_value')
def test_get_current_status_high(mock_get_sensor_value):
    """Test status for high moisture level."""
    mock_get_sensor_value.return_value = 75
    values = {'0': 75}

    result_value, result_image = get_current_status(values, '0')

    assert result_value == 75
    assert result_image == 'green.png'


@patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
@patch('internals.utils.get_sensor_value')
def test_get_current_status_mid(mock_get_sensor_value):
    """Test status for mid moisture level."""
    mock_get_sensor_value.return_value = 50
    values = {'0': 50}

    result_value, result_image = get_current_status(values, '0')

    assert result_value == 50
    assert result_image == 'yellow.png'


@patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
@patch('internals.utils.get_sensor_value')
def test_get_current_status_low(mock_get_sensor_value):
    """Test status for low moisture level."""
    mock_get_sensor_value.return_value = 30
    values = {'0': 30}

    result_value, result_image = get_current_status(values, '0')

    assert result_value == 30
    assert result_image == 'red.png'


@patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
@patch('internals.utils.get_sensor_value')
def test_get_current_status_danger(mock_get_sensor_value):
    """Test status for danger moisture level."""
    mock_get_sensor_value.return_value = 15
    values = {'0': 15}

    result_value, result_image = get_current_status(values, '0')

    assert result_value == 15
    assert result_image == 'wow.png'


@patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
@patch('internals.utils.get_sensor_value')
def test_get_current_status_dead(mock_get_sensor_value):
    """Test status for critical moisture level."""
    mock_get_sensor_value.return_value = 5
    values = {'0': 5}

    result_value, result_image = get_current_status(values, '0')

    assert result_value == 5
    assert result_image == 'dead.png'


@patch('internals.utils.get_sensor_value')
def test_get_current_status_none_value(mock_get_sensor_value):
    """Test status when sensor value is None."""
    mock_get_sensor_value.return_value = None
    values = {'0': 50}

    result_value, result_image = get_current_status(values, '0')

    assert result_value == 0
    assert result_image == 'dead.png'


@pytest.mark.parametrize("moisture_value,expected_image", [
    (75, 'green.png'),    # High
    (50, 'yellow.png'),   # Mid
    (30, 'red.png'),      # Low
    (15, 'wow.png'),      # Danger
    (5, 'dead.png'),      # Dead
    (100, 'green.png'),   # Edge: very high
    (0, 'dead.png'),      # Edge: zero
])
@patch('internals.utils.MOISTURE_LEVELS', {'high': 60, 'mid': 40, 'low': 20, 'danger': 10})
@patch('internals.utils.get_sensor_value')
def test_get_current_status_parametrized(mock_get_sensor_value, moisture_value, expected_image):
    """Test get_current_status with various moisture values."""
    mock_get_sensor_value.return_value = moisture_value
    values = {'0': moisture_value}

    result_value, result_image = get_current_status(values, '0')

    assert result_value == moisture_value
    assert result_image == expected_image


# ============================================================================
# get_dry_plants tests
# ============================================================================

@patch('internals.utils.get_plants_complete_stats')
def test_get_dry_plants_filters_correctly(mock_get_stats):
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

    assert len(result) == 2
    assert result[0]['name'] == 'Plant1'
    assert result[1]['name'] == 'Plant3'


@patch('internals.utils.get_plants_complete_stats')
def test_get_dry_plants_no_dry_plants(mock_get_stats):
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

    assert len(result) == 0


@patch('internals.utils.get_plants_complete_stats')
def test_get_dry_plants_all_dry(mock_get_stats):
    """Test when all plants are dry."""
    plants_list = [
        {'index': '0', 'name': 'Plant1', 'location': 'Room1'},
        {'index': '1', 'name': 'Plant2', 'location': 'Room2'}
    ]
    mock_get_stats.return_value = [
        {'index': '0', 'name': 'Plant1', 'location': 'Room1', 'value': 10},
        {'index': '1', 'name': 'Plant2', 'location': 'Room2', 'value': 15}
    ]
    values = {'0': 10, '1': 15}
    moisture_alarm = 40

    result = get_dry_plants(plants_list, values, moisture_alarm)

    assert len(result) == 2
