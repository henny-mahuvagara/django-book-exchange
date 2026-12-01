"""Validators and safe upload utilities for user avatars."""

import os
import uuid
from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

ALLOWED_AVATAR_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_AVATAR_PIL_FORMATS = {"JPEG", "PNG"}
MAX_AVATAR_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB


def validate_avatar_image(uploaded_file):
    """Validate uploaded avatar format, integrity, and size."""
    if not uploaded_file:
        return

    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in ALLOWED_AVATAR_EXTENSIONS:
        raise ValidationError(
            "Unsupported image format. Please upload a JPG, JPEG, or PNG file."
        )

    if uploaded_file.size > MAX_AVATAR_SIZE_BYTES:
        max_mb = MAX_AVATAR_SIZE_BYTES // (1024 * 1024)
        raise ValidationError(
            f"Avatar file size must not exceed {max_mb} MB."
        )

    # Verify image content via Pillow to block spoofed file extensions
    try:
        current_pos = uploaded_file.tell() if hasattr(uploaded_file, "tell") else 0
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img_format = (img.format or "").upper()
            img.verify()
        uploaded_file.seek(current_pos)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValidationError(
            "The uploaded file is not a valid or readable image."
        ) from exc

    if img_format not in ALLOWED_AVATAR_PIL_FORMATS:
        raise ValidationError(
            "Invalid image content. Only authentic JPEG and PNG images are allowed."
        )


def avatar_upload_path(instance, filename):
    """Generate a collision-free, sanitized upload path for user avatars."""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_AVATAR_EXTENSIONS:
        ext = ".png"
    safe_name = f"{uuid.uuid4().hex}{ext}"
    user_part = instance.user_id or "pending"
    return os.path.join("avatars", f"user_{user_part}", safe_name)
