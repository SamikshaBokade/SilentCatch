try:
    requests.delete("https://example.com", timeout=5)
except requests.RequestException:
    logger.exception("Delete failed")
