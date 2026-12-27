"""Labelled example: a custom wrapper that the current rules flag wrongly."""

import logging

logger = logging.getLogger(__name__)


def risky():
    return None


def custom_log(message):
    logger.error(message)


def wrongly_flagged_example():
    try:
        risky()
    except Exception:
        custom_log("failed")
