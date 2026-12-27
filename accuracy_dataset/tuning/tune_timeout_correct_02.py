try:
    requests.post("https://example.com", timeout=5)
except requests.RequestException:
    logger.exception("Request failed")
