try:
    response = requests.get("https://example.com", timeout=5)
except requests.RequestException:
    logger.exception("Request failed")
