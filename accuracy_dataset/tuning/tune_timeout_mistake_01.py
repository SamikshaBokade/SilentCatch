try:
    requests.get("https://example.com")
except requests.RequestException:
    logger.exception("Request failed")
