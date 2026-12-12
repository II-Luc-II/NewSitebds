import logging
from smtplib import SMTPException

from django.core.mail import EmailMessage
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def notify_submission(subject, name, email, body):
    """Send only the saved submission, never a global latest record."""
    sender = 'BDS <contact@bds38.com>'
    admin = EmailMessage(subject, f'{name} <{email}>\n\n{body}', sender,
                         ['contact@bds38.com'], reply_to=[email])
    receipt = EmailMessage('Contact BDS', render_to_string('email-client.html'),
                           sender, [email])
    receipt.content_subtype = 'html'
    for message in (admin, receipt):
        try:
            message.send()
        except (SMTPException, OSError):
            logger.exception('Échec de notification après enregistrement du formulaire')
