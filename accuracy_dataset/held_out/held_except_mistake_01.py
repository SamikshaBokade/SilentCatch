def load():
    try:
        risky()
    except RuntimeError:
        parser.error("Load failed")
