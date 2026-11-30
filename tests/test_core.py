"""Calibration checks using known pixel positions and graph values."""

import unittest

from plot_digitizer.core import pixel_to_value, validate_calibration


class CalibrationTests(unittest.TestCase):
    def setUp(self) -> None:
        # Both axis directions are tilted relative to the image edges.
        self.origin = (100, 100)
        self.x_reference = (180, 120)
        self.y_reference = (80, 20)
        self.point = (135, 90)  # Halfway along x; one quarter along y.

    def test_rotated_linear_axes(self) -> None:
        actual = pixel_to_value(
            self.point, self.origin, self.x_reference, self.y_reference,
            (0, 10), (0, 20),
        )
        self.assertAlmostEqual(actual[0], 5)
        self.assertAlmostEqual(actual[1], 5)

    def test_logarithmic_x_and_linear_y(self) -> None:
        actual = pixel_to_value(
            self.point, self.origin, self.x_reference, self.y_reference,
            (1, 100), (0, 20), "Logarithmic", "Linear",
        )
        self.assertAlmostEqual(actual[0], 10)
        self.assertAlmostEqual(actual[1], 5)

    def test_linear_x_and_logarithmic_y(self) -> None:
        actual = pixel_to_value(
            self.point, self.origin, self.x_reference, self.y_reference,
            (0, 10), (1, 10000), "Linear", "Logarithmic",
        )
        self.assertAlmostEqual(actual[0], 5)
        self.assertAlmostEqual(actual[1], 10)

    def test_logarithmic_x_and_y(self) -> None:
        actual = pixel_to_value(
            self.point, self.origin, self.x_reference, self.y_reference,
            (1, 100), (1, 10000), "Logarithmic", "Logarithmic",
        )
        self.assertAlmostEqual(actual[0], 10)
        self.assertAlmostEqual(actual[1], 10)

    def test_invalid_calibrations(self) -> None:
        cases = (
            ((100, 100), (80, 20), (0, 1), (0, 1), "Linear", "Linear"),
            ((180, 120), (260, 140), (0, 1), (0, 1), "Linear", "Linear"),
            (self.x_reference, self.y_reference, (0, 0), (0, 1), "Linear", "Linear"),
            (self.x_reference, self.y_reference, (0, 1), (0, 1), "Logarithmic", "Linear"),
            (self.x_reference, self.y_reference, (0, 1), (-1, 10), "Linear", "Logarithmic"),
        )
        for x_ref, y_ref, x_values, y_values, x_scale, y_scale in cases:
            with self.subTest(x_ref=x_ref, y_ref=y_ref, x_scale=x_scale, y_scale=y_scale):
                with self.assertRaises(ValueError):
                    validate_calibration(
                        self.origin, x_ref, y_ref, x_values, y_values, x_scale, y_scale
                    )


if __name__ == "__main__":
    unittest.main()
