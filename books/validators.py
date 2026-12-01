"""Custom validators and upload helpers for academic book listings."""

import os
import re
import uuid
from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

ALLOWED_COVER_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_COVER_PIL_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_COVER_SIZE_BYTES = 3 * 1024 * 1024  # 3 MB


def validate_non_empty_text(value):
    """Ensure text fields are not blank or whitespace-only."""
    if not value or not value.strip():
        raise ValidationError("This field cannot be empty or whitespace only.")


def normalize_isbn(raw_isbn):
    """Strip hyphens and spaces and uppercase any trailing X."""
    return re.sub(r"[-\s]", "", (raw_isbn or "").strip().upper())


def _is_valid_isbn10(code):
    if not re.fullmatch(r"\d{9}[\dX]", code):
        return False
    total = 0
    for idx, ch in enumerate(code, start=1):
        digit = 10 if ch == "X" else int(ch)
        total += idx * digit
    return total % 11 == 0


def _is_valid_isbn13(code):
    if not re.fullmatch(r"(978|979)\d{10}", code):
        return False
    total = 0
    for idx, ch in enumerate(code):
        weight = 1 if idx % 2 == 0 else 3
        total += int(ch) * weight
    return total % 10 == 0


def validate_isbn(value):
    """Validate ISBN-10 or ISBN-13 format and check digit."""
    cleaned = normalize_isbn(value)
    if not cleaned:
        raise ValidationError("ISBN is required.")

    if len(cleaned) == 10:
        if not _is_valid_isbn10(cleaned):
            raise ValidationError(
                "Invalid ISBN-10 format or check digit (e.g., 0-262-03384-4)."
            )
        return

    if len(cleaned) == 13:
        if not _is_valid_isbn13(cleaned):
            raise ValidationError(
                "Invalid ISBN-13 format or check digit (e.g., 978-0-262-03384-8)."
            )
        return

    raise ValidationError(
        "Enter a valid 10-digit or 13-digit ISBN (hyphens optional)."
    )


def validate_book_cover(uploaded_file):
    """Validate uploaded book cover image format, size, and integrity."""
    if not uploaded_file:
        return

    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in ALLOWED_COVER_EXTENSIONS:
        raise ValidationError(
            "Unsupported cover image format. Use JPG, JPEG, PNG, or WEBP."
        )

    if uploaded_file.size > MAX_COVER_SIZE_BYTES:
        max_mb = MAX_COVER_SIZE_BYTES // (1024 * 1024)
        raise ValidationError(
            f"Cover image size must not exceed {max_mb} MB."
        )

    try:
        current_pos = uploaded_file.tell() if hasattr(uploaded_file, "tell") else 0
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img_format = (img.format or "").upper()
            img.verify()
        uploaded_file.seek(current_pos)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValidationError("Uploaded file is not a valid image.") from exc

    if img_format not in ALLOWED_COVER_PIL_FORMATS:
        raise ValidationError(
            "Invalid image file content. Only JPEG, PNG, and WEBP are permitted."
        )


def book_cover_upload_path(instance, filename):
    """Generate a sanitized, collision-free path for uploaded book covers."""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_COVER_EXTENSIONS:
        ext = ".jpg"
    return os.path.join("book_covers", f"{uuid.uuid4().hex}{ext}")
