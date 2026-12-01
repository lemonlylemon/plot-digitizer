"""Calibration from arbitrary graph points with known x and y values."""

from dataclasses import dataclass
import math

import numpy as np

from plot_digitizer.core import Pixel


KnownReference = tuple[Pixel, float, float]


@dataclass(frozen=True)
class KnownPointCalibration:
    x_coefficients: tuple[float, float, float]
    y_coefficients: tuple[float, float, float]
    x_scale: str
    y_scale: str
    mean_error: float

    def value_at(self, point: Pixel) -> tuple[float, float]:
        """Calculate graph coordinates from an image pixel."""
        pixel_vector = (point[0], point[1], 1)
        x_value = sum(a * b for a, b in zip(self.x_coefficients, pixel_vector))
        y_value = sum(a * b for a, b in zip(self.y_coefficients, pixel_vector))
        try:
            if self.x_scale == "Logarithmic":
                x_value = 10**x_value
            if self.y_scale == "Logarithmic":
                y_value = 10**y_value
        except OverflowError as error:
            raise ValueError("This point is too far outside the calibrated graph range.") from error
        if not math.isfinite(x_value) or not math.isfinite(y_value):
            raise ValueError("This point is too far outside the calibrated graph range.")
        return x_value, y_value

    def pixel_at(self, value: tuple[float, float]) -> Pixel:
        """Place an edited graph value onto the fitted image."""
        transformed = []
        for number, scale in zip(value, (self.x_scale, self.y_scale)):
            if not math.isfinite(number):
                raise ValueError("Edited coordinates must be finite numbers.")
            if scale == "Logarithmic":
                if number <= 0:
                    raise ValueError("Edited values on logarithmic axes must be greater than zero.")
                number = math.log10(number)
            transformed.append(number)
        matrix = np.array([
            self.x_coefficients[:2], self.y_coefficients[:2]
        ])
        offset = np.array([self.x_coefficients[2], self.y_coefficients[2]])
        try:
            pixel = np.linalg.solve(matrix, np.array(transformed) - offset)
        except np.linalg.LinAlgError as error:
            raise ValueError("Known points do not define an invertible calibration.") from error
        if not np.isfinite(pixel).all():
            raise ValueError("Edited coordinates are too far outside the calibrated range.")
        return round(float(pixel[0])), round(float(pixel[1]))


def fit_known_points(
    references: list[KnownReference],
    x_scale: str = "Linear",
    y_scale: str = "Linear",
) -> KnownPointCalibration:
    """Fit pixel-to-value planes using at least three non-collinear points."""
    if len(references) < 3:
        raise ValueError("Add at least three known points before digitizing.")
    if x_scale not in ("Linear", "Logarithmic") or y_scale not in ("Linear", "Logarithmic"):
        raise ValueError("Choose a linear or logarithmic scale for each axis.")

    pixels = np.array([[pixel[0], pixel[1]] for pixel, _, _ in references], dtype=float)
    values = np.array([[x, y] for _, x, y in references], dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Known x and y values must be finite numbers.")
    for index, scale in enumerate((x_scale, y_scale)):
        if scale == "Logarithmic":
            if np.any(values[:, index] <= 0):
                raise ValueError(f"Known {'x' if index == 0 else 'y'} values must be positive on a logarithmic axis.")
            values[:, index] = np.log10(values[:, index])

    centered = pixels - pixels.mean(axis=0)
    singular_values = np.linalg.svd(centered, compute_uv=False)
    if singular_values[0] < 3 or singular_values[1] / singular_values[0] < 0.02:
        raise ValueError("Known points are too close together or nearly in a straight line. Choose points spread across the graph.")
    if np.ptp(values[:, 0]) == 0 or np.ptp(values[:, 1]) == 0:
        raise ValueError("Known points must cover different x values and different y values.")

    design = np.column_stack((pixels, np.ones(len(references))))
    coefficients, _, _, _ = np.linalg.lstsq(design, values, rcond=None)
    if np.linalg.matrix_rank(coefficients[:2, :]) < 2:
        raise ValueError("Known values must define two independent axes. Choose points with different x/y combinations.")
    predicted = design @ coefficients
    mean_error = float(np.mean(np.linalg.norm(predicted - values, axis=1)))
    return KnownPointCalibration(
        tuple(float(value) for value in coefficients[:, 0]),
        tuple(float(value) for value in coefficients[:, 1]),
        x_scale,
        y_scale,
        mean_error,
    )
