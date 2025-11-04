"""Plant monitoring reporter service.

This service periodically checks plant moisture levels and sends email
alerts when plants need watering.
"""

import logging
import os
import sys
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler

from internals.constants import (
    PLANTS_CSV,
    moisture_alarm,
    template_email,
    output_email,
    from_email,
    to_email,
    interval_minutes,
    DATE_FORMAT_REPORT
)
from internals.mailing import send_email
from internals.sensors import get_sensors_data, SensorDataError
from internals.utils import (
    get_dry_plants,
    get_plants_name_from_csv,
    get_values_percentage,
    insert_text_into_mail_body
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load plant data
try:
    my_plants = get_plants_name_from_csv(PLANTS_CSV)
    logger.info(f"Loaded {len(my_plants)} plants from database")
except Exception as e:
    logger.error(f"Failed to load plants data: {e}")
    sys.exit(1)


def plants_report() -> None:
    """Check plant moisture levels and send email alerts for dry plants.

    This function:
    1. Reads sensor data from Arduino
    2. Converts raw values to percentages
    3. Identifies plants below moisture alarm threshold
    4. Generates and sends email report if dry plants found
    5. Cleans up temporary email file after sending

    Raises:
        SensorDataError: If sensor data cannot be read
    """
    date = datetime.now().strftime(DATE_FORMAT_REPORT)
    logger.info(f'{date}: Starting plant moisture check')

    try:
        # Read sensor data
        sensor_data = get_sensors_data()
        values = get_values_percentage(sensor_data)

        # For testing with random values, uncomment below:
        # values = generate_random_values(sensors_number=5)

        # Find dry plants
        dry_plants = get_dry_plants(my_plants, values, moisture_alarm)

        if dry_plants:
            logger.warning(f'Found {len(dry_plants)} dry plants:')
            for plant in dry_plants:
                logger.warning(
                    f"  - {plant['name']} ({plant['location']}): {plant['value']}%"
                )

            # Generate email report
            insert_text_into_mail_body(
                mail_template=template_email,
                output_file=output_email,
                plants_complete_list=dry_plants
            )

            # Send email
            response_code = send_email(
                email_file=output_email,
                from_email=from_email,
                to_email=to_email
            )

            # Clean up temporary file if email sent successfully
            if response_code == 202:
                try:
                    os.remove(output_email)
                    logger.info(f"Cleaned up temporary email file: {output_email}")
                except OSError as e:
                    logger.warning(f"Failed to remove temporary file: {e}")
            else:
                logger.error("Email sending failed")
        else:
            logger.info('No dry plants found. All plants are healthy!')

    except SensorDataError as e:
        logger.error(f"Failed to read sensor data: {e}")
        raise

    except Exception as e:
        logger.error(f"Unexpected error in plants_report: {e}")
        raise

    finally:
        logger.info('-' * 50)


def main() -> None:
    """Main entry point for the reporter service."""
    logger.info("=" * 50)
    logger.info("Plant Reporter Service Starting")
    logger.info(f"Check interval: {interval_minutes} minutes")
    logger.info(f"Moisture alarm threshold: {moisture_alarm}%")
    logger.info("=" * 50)

    try:
        # Run initial report
        logger.info("Running initial plant check...")
        plants_report()

        # Set up scheduler for recurring checks
        logger.info(f"Scheduling recurring checks every {interval_minutes} minutes")
        scheduler = BlockingScheduler()
        scheduler.add_job(plants_report, 'interval', minutes=interval_minutes)

        logger.info("Reporter service is now running. Press Ctrl+C to stop.")
        scheduler.start()

    except KeyboardInterrupt:
        logger.info("Reporter service stopped by user")
        sys.exit(0)

    except Exception as e:
        logger.error(f"Reporter service failed: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
