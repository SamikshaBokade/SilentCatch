def save():
    try:
        risky()
    except ValueError:
        if should_retry():
            logger.exception("Save failed")
        else:
            pass
