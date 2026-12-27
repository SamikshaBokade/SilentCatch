try:
    response = requests.get("https://example.com", timeout=5)
    response.raise_for_status()
except requests.RequestException:
    logger.exception("Request failed")
