"""Email sending module using SendGrid API.

This module handles sending plant status report emails via SendGrid.
"""

import logging
import os
import sys
from pathlib import Path
from typing import Optional

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

# Configure logging
logger = logging.getLogger(__name__)

# Email subject
EMAIL_SUBJECT = 'My Smart Plants Report'

# Load API key from environment
api_key = os.getenv('SENDGRID_API_KEY')

if not api_key:
    error_msg = (
        'SENDGRID_API_KEY environment variable is not set. '
        'Please export it: export SENDGRID_API_KEY="<YOUR-SENDGRID-API-KEY>"'
    )
    logger.error(error_msg)
    print(error_msg)
    sys.exit(1)


def send_email(email_file: Path, from_email: str, to_email: str) -> Optional[int]:
    """Send an email with plant status report using SendGrid.

    Args:
        email_file: Path to the HTML email file to send
        from_email: Sender email address
        to_email: Recipient email address

    Returns:
        Optional[int]: HTTP status code from SendGrid (202 = success), None if failed

    Raises:
        FileNotFoundError: If email file doesn't exist
    """
    if not email_file.exists():
        logger.error(f"Email file not found: {email_file}")
        raise FileNotFoundError(f"Email file not found: {email_file}")

    logger.info(f"Sending email from {from_email} to {to_email}")

    try:
        # Read email HTML content
        with open(email_file, 'r') as file:
            html_content = file.read()

        # Create email message
        message = Mail(
            from_email=from_email,
            to_emails=to_email,
            subject=EMAIL_SUBJECT,
            html_content=html_content
        )

        # Send email via SendGrid
        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        logger.info(f'Email sent successfully! Status code: {response.status_code}')
        return response.status_code

    except FileNotFoundError:
        raise

    except Exception as e:
        # Handle various SendGrid exceptions
        error_message = str(e)
        if hasattr(e, 'body'):
            error_message = e.body

        logger.error(f"Failed to send email: {error_message}")
        return None
