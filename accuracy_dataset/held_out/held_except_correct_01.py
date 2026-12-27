def load():
    try:
        risky()
    except RuntimeError:
        logger.exception("Load failed")
