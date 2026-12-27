from requests import delete

try:
    delete("https://example.com")
except requests.RequestException:
    logger.exception("Delete failed")
