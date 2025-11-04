"""Flask web application for plant moisture monitoring.

This application provides a web interface to view real-time plant
moisture levels and status.
"""

import logging
import sys

from flask import Flask, render_template, request

from internals.constants import PLANTS_CSV
from internals.sensors import get_sensors_data, SensorDataError
from internals.utils import (
    get_ip,
    get_plants_complete_stats,
    get_plants_name_from_csv,
    get_values_percentage
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Load plant data
try:
    my_plants = get_plants_name_from_csv(PLANTS_CSV)
    logger.info(f"Loaded {len(my_plants)} plants from database")
except Exception as e:
    logger.error(f"Failed to load plants data: {e}")
    sys.exit(1)

# Get host IP
try:
    host_ip = get_ip()
    logger.info(f"Web app will run on: http://{host_ip}:5000")
except Exception as e:
    logger.error(f"Failed to get IP address: {e}")
    host_ip = 'localhost'


@app.route("/")
def plants():
    """Display main page with all plants and their moisture status.

    Returns:
        Rendered HTML template with plant statistics
    """
    try:
        # Read sensor data
        sensor_data = get_sensors_data()
        values = get_values_percentage(sensor_data)

        # For testing with random values, uncomment below:
        # from internals.utils import generate_random_values
        # values = generate_random_values(sensors_number=5)

        # Get complete plant statistics
        plants_stats = get_plants_complete_stats(values=values, plants_list=my_plants)

        logger.info("Successfully loaded plant status data")
        return render_template('template.html', plants=plants_stats)

    except SensorDataError as e:
        logger.error(f"Failed to read sensor data: {e}")
        return render_template(
            'template.html',
            plants=[],
            error="Unable to read sensor data. Check Arduino connection."
        )

    except Exception as e:
        logger.error(f"Unexpected error in plants route: {e}")
        return render_template(
            'template.html',
            plants=[],
            error="An unexpected error occurred."
        )


@app.route("/configs")
def configs():
    """Configuration page (placeholder for future implementation).

    Returns:
        Simple welcome message
    """
    # TODO: Implement configuration interface
    # This could allow users to:
    # - Adjust moisture alarm thresholds
    # - Configure email settings
    # - Calibrate sensors
    # - Add/remove plants
    return "Configuration page - Coming soon!"


@app.route("/plant")
def plant():
    """Individual plant detail page (placeholder for future implementation).

    Query Parameters:
        index (int): Index of the plant to display

    Returns:
        Plant detail page or error message
    """
    # TODO: Implement individual plant detail view
    # This could show:
    # - Historical moisture data
    # - Watering schedule
    # - Plant care notes
    # - Moisture trends/charts
    sensor_index = request.args.get('index', default=0, type=int)
    return f"Plant detail page for sensor {sensor_index} - Coming soon!"


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors.

    Args:
        error: The error object

    Returns:
        404 error page
    """
    return "Page not found", 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors.

    Args:
        error: The error object

    Returns:
        500 error page
    """
    logger.error(f"Internal server error: {error}")
    return "Internal server error", 500


def main() -> None:
    """Main entry point for the Flask web application."""
    logger.info("=" * 50)
    logger.info("My Smart Plants Web Application")
    logger.info(f"Starting server on http://{host_ip}:5000")
    logger.info("=" * 50)

    try:
        app.run(host=host_ip, port=5000, debug=False)
    except KeyboardInterrupt:
        logger.info("Web application stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Web application failed: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
