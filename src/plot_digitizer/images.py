"""Decode uploaded plots into a consistent image for clicking and drawing."""

from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError


SUPPORTED_FORMATS = {"PNG", "JPEG", "GIF", "TIFF"}


def decode_plot_image(data: bytes) -> Image.Image:
    """Open the first frame, apply orientation, and flatten it onto white RGB."""
    try:
        with Image.open(BytesIO(data)) as source:
            if source.format not in SUPPORTED_FORMATS:
                raise ValueError("Upload a PNG, JPEG, GIF, or TIFF image.")
            source.seek(0)
            image = ImageOps.exif_transpose(source).convert("RGBA")
    except (UnidentifiedImageError, OSError) as error:
        raise ValueError("This file could not be opened as a supported image.") from error

    background = Image.new("RGB", image.size, "white")
    background.paste(image, mask=image.getchannel("A"))
    return background
