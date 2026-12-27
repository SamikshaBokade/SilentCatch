import logging

import requests

logger = logging.getLogger(__name__)


def fetch_user(user_id):
    try:
        requests.get(f"https://example.com/users/{user_id}", timeout=5)
    except requests.RequestException:
        pass


def print_status():
    print("status ready")


def log_secret(token):
    logger.error("token=%s", token)


def repeat_message():
    logger.info("request failed")
    logger.warning("request failed")
