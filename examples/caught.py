"""Labelled example: issues the current rules should catch."""

import logging

import requests

logger = logging.getLogger(__name__)


def get_password():
    return None


def caught_examples(url):
    try:
        requests.get(url)
    except requests.RequestException:
        pass

    try:
        response = requests.get(url, timeout=5)
        response.json()
    except requests.RequestException:
        logger.exception("Request failed")

    print("status ready")
    password = get_password()
    logger.error("password=%s", password)
    print(password)

    logger.info("request failed")
    logger.warning("request failed")
