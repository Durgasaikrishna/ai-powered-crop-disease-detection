"""Image upload validation and safe decoding utilities."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Tuple

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/webp",
    "image/bmp",
    "application/octet-stream",  # Some mobile browsers omit exact MIME type
}
MIN_DIMENSION_PX = 32


class ImageValidationError(ValueError):
    """Raised when an uploaded image fails format, size, or integrity checks."""

    def __init__(self, code: str, message: str, message_te: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.message_te = message_te


async def validate_and_load_image(
    upload: UploadFile, max_bytes: int
) -> Tuple[Image.Image, bytes, str]:
    """Validate uploaded file metadata, size, and Pillow decodability.

    Returns:
        (opened_rgb_image, raw_bytes, normalized_extension)
    """
    filename = upload.filename or "leaf.jpg"
    ext = Path(filename).suffix.lower()
    content_type = (upload.content_type or "").lower()

    if ext and ext not in ALLOWED_EXTENSIONS:
        raise ImageValidationError(
            code="INVALID_IMAGE_FORMAT",
            message=(
                f"Unsupported file format '{ext}'. Please upload a JPG, PNG, WEBP, or BMP leaf image."
            ),
            message_te=(
                f"ఈ ఫైల్ ఫార్మాట్ '{ext}' అనుమతించబడదు. దయచేసి JPG, PNG, WEBP లేదా BMP ఆకు ఫోటోను అప్‌లోడ్ చేయండి."
            ),
        )

    if content_type and content_type not in ALLOWED_CONTENT_TYPES:
        raise ImageValidationError(
            code="INVALID_CONTENT_TYPE",
            message=(
                f"Invalid file type '{content_type}'. Please upload a valid crop leaf image."
            ),
            message_te="ఇది సరైన చిత్రం ఫైల్ కాదు. దయచేసి సరైన ఆకు ఫోటోను అప్‌లోడ్ చేయండి.",
        )

    raw_bytes = await upload.read()
    if not raw_bytes:
        raise ImageValidationError(
            code="EMPTY_FILE",
            message="The uploaded file is empty. Please select a valid leaf photo.",
            message_te="అప్‌లోడ్ చేసిన ఫైల్ ఖాళీగా ఉంది. దయచేసి సరైన ఆకు ఫోటోను ఎంచుకోండి.",
        )

    if len(raw_bytes) > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise ImageValidationError(
            code="IMAGE_TOO_LARGE",
            message=f"Image exceeds the {max_mb} MB size limit. Please choose a smaller photo.",
            message_te=f"ఫోటో పరిమాణం {max_mb} MB కంటే ఎక్కువగా ఉంది. దయచేసి చిన్న ఫోటోను అప్‌లోడ్ చేయండి.",
        )

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(io.BytesIO(raw_bytes)) as verified_img:
            width, height = verified_img.size
            if width < MIN_DIMENSION_PX or height < MIN_DIMENSION_PX:
                raise ImageValidationError(
                    code="IMAGE_TOO_SMALL",
                    message=(
                        "The image resolution is too small for leaf analysis. "
                        "Please capture a clearer close-up photo."
                    ),
                    message_te=(
                        "ఫోటో చాలా చిన్నదిగా ఉంది. దయచేసి స్పష్టమైన దగ్గరి ఆకు ఫోటో తీయండి."
                    ),
                )
            rgb_image = verified_img.convert("RGB")
            rgb_image.load()
    except ImageValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError(
            code="CORRUPTED_IMAGE",
            message="Unable to read this image file. Please upload a valid, uncorrupted photo.",
            message_te="ఈ ఫోటోను చదవలేకపోతున్నాము. దయచేసి సరైన ఫోటోను అప్‌లోడ్ చేయండి.",
        ) from exc

    safe_ext = ext if ext in ALLOWED_EXTENSIONS else ".jpg"
    return rgb_image, raw_bytes, safe_ext
