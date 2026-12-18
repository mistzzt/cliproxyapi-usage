EMPTY_KEY = "<empty>"
_MAX_VISIBLE_SEGMENT = 10


def model_key(model: str) -> str:
    """Display and pricing key for a model id; an empty id becomes ``EMPTY_KEY``."""
    return model or EMPTY_KEY


def redact_key(key: str) -> str:
    """Keep short labels visible and limit long segments that may contain secrets."""
    parts = key.split("-")
    if len(parts) >= 3:
        first, last = parts[0], parts[-1]
        if len(first) > _MAX_VISIBLE_SEGMENT:
            first = first[:4]
        if len(last) > _MAX_VISIBLE_SEGMENT:
            last = last[-4:]
        return f"{first}-*******-{last}"
    # Remove the mask so redacting a short key twice gives the same result.
    base = key.removeprefix("*******")
    return f"*******{base[-4:]}"


def redact_source(source: str) -> str:
    """Redact a credential source for safe display.

    OAuth sources are email-like values and pass through unchanged. All
    non-email values are treated as opaque keys/secrets and redacted as a
    single string. An empty source becomes ``EMPTY_KEY`` so it stays addressable.
    """
    if not source or source == EMPTY_KEY:
        return EMPTY_KEY
    if "@" in source:
        return source
    return redact_key(source)
