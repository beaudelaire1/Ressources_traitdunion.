"""
Email utilities for Ressources Trait d'Union.

This module provides email sending capabilities using Brevo (ex-Sendinblue) API.
"""
from .backends import (
    BrevoEmailService,
    brevo_service,
    send_simple_email,
    send_transactional_email,
)

__all__ = [
    'BrevoEmailService',
    'brevo_service',
    'send_simple_email',
    'send_transactional_email',
]
