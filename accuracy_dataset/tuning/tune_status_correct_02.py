try:
    response = requests.post("https://example.com", timeout=5)
    if response.status_code >= 400:
        handle_error()
except requests.RequestException:
    logger.exception("Request failed")
