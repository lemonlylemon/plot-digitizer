"""Keep edited graph values and image marks in sync."""

import math
from collections.abc import Callable, Sequence

from plot_digitizer.core import Pixel
from plot_digitizer.datasets import DigitizedPoint


def edited_points(
    points: Sequence[DigitizedPoint],
    original_values: Sequence[tuple[float, float]],
    table_values: Sequence[tuple[float, float]],
    to_pixel: Callable[[tuple[float, float]], Pixel],
    image_size: tuple[int, int],
) -> list[DigitizedPoint]:
    """Validate an entire table edit before changing any stored points."""
    if len(points) != len(original_values) or len(points) != len(table_values):
        raise ValueError("Point rows cannot be added or removed in the table.")
    updated = []
    for point, original, entry in zip(points, original_values, table_values):
        try:
            value = (float(entry[0]), float(entry[1]))
        except (TypeError, ValueError) as error:
            raise ValueError("Enter a number for each x and y value.") from error
        if not all(math.isfinite(number) for number in value):
            raise ValueError("Edited coordinates must be finite numbers.")
        if value == original:
            updated.append(point)
            continue
        pixel = to_pixel(value)
        if not (0 <= pixel[0] < image_size[0] and 0 <= pixel[1] < image_size[1]):
            raise ValueError("Edited point falls outside the image. Choose values within the graph.")
        updated.append(DigitizedPoint(pixel, value))
    return updated
