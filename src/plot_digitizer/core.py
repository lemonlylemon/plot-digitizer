"""Small, UI-independent helpers for the first working digitizer."""

import csv
from io import StringIO


Pixel = tuple[int, int]


def pixel_to_value(
    point: Pixel,
    origin: Pixel,
    x_reference: Pixel,
    y_reference: Pixel,
    x_values: tuple[float, float],
    y_values: tuple[float, float],
) -> tuple[float, float]:
    """Convert a click using the horizontal and vertical reference distances."""
    x_distance = x_reference[0] - origin[0]
    y_distance = y_reference[1] - origin[1]
    if x_distance == 0 or y_distance == 0:
        raise ValueError("Choose x and y references away from the origin.")

    x = x_values[0] + (point[0] - origin[0]) * (x_values[1] - x_values[0]) / x_distance
    y = y_values[0] + (point[1] - origin[1]) * (y_values[1] - y_values[0]) / y_distance
    return x, y


def points_csv(points: list[tuple[float, float]]) -> str:
    """Export the first-stage, single-dataset table."""
    buffer = StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(("x", "y"))
    writer.writerows(points)
    return buffer.getvalue()
