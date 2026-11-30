"""Small, UI-independent helpers for the first working digitizer."""

import csv
from io import StringIO
import math


Pixel = tuple[int, int]


def validate_calibration(
    origin: Pixel,
    x_reference: Pixel,
    y_reference: Pixel,
    x_values: tuple[float, float],
    y_values: tuple[float, float],
    x_scale: str = "Linear",
    y_scale: str = "Linear",
) -> None:
    """Reject axis points and values that cannot define a stable transform."""
    x_vector = (x_reference[0] - origin[0], x_reference[1] - origin[1])
    y_vector = (y_reference[0] - origin[0], y_reference[1] - origin[1])
    x_length = math.hypot(*x_vector)
    y_length = math.hypot(*y_vector)
    if x_length < 3 or y_length < 3:
        raise ValueError("Place each axis reference at least 3 pixels from the origin.")

    determinant = x_vector[0] * y_vector[1] - x_vector[1] * y_vector[0]
    if abs(determinant) / (x_length * y_length) < 0.02:
        raise ValueError("The two axis references are nearly on the same line. Reset and choose one point on each axis.")

    for name, values, scale in (("X", x_values, x_scale), ("Y", y_values, y_scale)):
        if scale not in ("Linear", "Logarithmic"):
            raise ValueError(f"Unsupported {name} axis scale: {scale}.")
        if not all(math.isfinite(value) for value in values):
            raise ValueError(f"{name} axis values must be finite numbers.")
        if values[0] == values[1]:
            raise ValueError(f"{name} axis reference value must differ from its origin value.")
        if scale == "Logarithmic" and any(value <= 0 for value in values):
            raise ValueError(f"{name} axis values must be greater than zero for a logarithmic scale.")


def _axis_value(fraction: float, values: tuple[float, float], scale: str) -> float:
    if scale == "Logarithmic":
        exponent = math.log10(values[0]) + fraction * (math.log10(values[1]) - math.log10(values[0]))
        try:
            return 10**exponent
        except OverflowError as error:
            raise ValueError("A point falls too far beyond the logarithmic axis references.") from error
    return values[0] + fraction * (values[1] - values[0])


def pixel_to_value(
    point: Pixel,
    origin: Pixel,
    x_reference: Pixel,
    y_reference: Pixel,
    x_values: tuple[float, float],
    y_values: tuple[float, float],
    x_scale: str = "Linear",
    y_scale: str = "Linear",
) -> tuple[float, float]:
    """Convert a pixel through the two potentially rotated axis directions."""
    validate_calibration(origin, x_reference, y_reference, x_values, y_values, x_scale, y_scale)
    xx, xy = x_reference[0] - origin[0], x_reference[1] - origin[1]
    yx, yy = y_reference[0] - origin[0], y_reference[1] - origin[1]
    dx, dy = point[0] - origin[0], point[1] - origin[1]
    determinant = xx * yy - xy * yx
    x_fraction = (dx * yy - dy * yx) / determinant
    y_fraction = (xx * dy - xy * dx) / determinant
    return _axis_value(x_fraction, x_values, x_scale), _axis_value(y_fraction, y_values, y_scale)


def points_csv(points: list[tuple[float, float]]) -> str:
    """Export the first-stage, single-dataset table."""
    buffer = StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(("x", "y"))
    writer.writerows(points)
    return buffer.getvalue()
