try:
    httpx.post("https://example.com", timeout=5)
except httpx.HTTPError:
    logger.exception("Request failed")
