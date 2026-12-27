from requests import get

try:
    get("https://example.com")
except requests.RequestException:
    logger.exception("Request failed")
