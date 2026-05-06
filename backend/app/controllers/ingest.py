from urllib.parse import urlparse

from app.schemas.item import IngestRequest


ALLOWED_HOSTS = {"www.instagram.com", "instagram.com"}


class IngestValidationError(ValueError):
    pass


def validate_and_normalise(request: IngestRequest) -> str:
    """
    Validates the URL is an Instagram URL and normalises it.
    Returns the cleaned URL string.
    Raises IngestValidationError on bad input.
    """
    raw = request.url.strip()
    if not raw:
        raise IngestValidationError("URL must not be empty.")

    parsed = urlparse(raw)
    if parsed.scheme not in ("http", "https"):
        raise IngestValidationError("URL must start with http:// or https://")

    host = parsed.netloc.lower().lstrip("www.")
    if f"www.{host}" not in ALLOWED_HOSTS and host not in {h.lstrip("www.") for h in ALLOWED_HOSTS}:
        raise IngestValidationError(f"Only Instagram URLs are supported. Got: {parsed.netloc}")

    # Strip query params and fragments for a clean canonical URL
    clean = f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")
    return clean
