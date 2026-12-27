"""Labelled example: a custom wrapper that the current rules miss."""

import logging

logger = logging.getLogger(__name__)


def get_secret():
    return None


def custom_log(message):
    logger.error(message)


def missed_example():
    secret = get_secret()
    custom_log(secret)
