def save():
    try:
        risky()
    except ValueError:
        parser.error("Save failed")
