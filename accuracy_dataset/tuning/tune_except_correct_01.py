def load():
    try:
        risky()
    except Exception:
        logger.exception("Load failed")
