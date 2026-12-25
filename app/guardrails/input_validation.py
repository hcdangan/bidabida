"""Upload input validation."""

from __future__ import annotations

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "text/plain",
}


def validate_upload(
    filename: str,
    content_type: str,
    size_bytes: int,
    page_count: int | None = None,
    *,
    max_upload_mb: int = 10,
    max_pages: int = 50,
) -> None:
    """Raise ValueError when an upload is not allowed."""
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise ValueError(f"Unsupported content type: {content_type}")
    if size_bytes <= 0:
        raise ValueError("Upload is empty")
    if size_bytes > max_upload_mb * 1024 * 1024:
        raise ValueError(f"Upload exceeds {max_upload_mb} MB")
    if page_count is not None and page_count > max_pages:
        raise ValueError(f"Document exceeds {max_pages} pages")
    if not filename:
        raise ValueError("Filename is required")
