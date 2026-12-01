"""Editing values must relocate marks without changing point order or other rows."""

import unittest

from plot_digitizer.core import pixel_to_value, value_to_pixel
from plot_digitizer.datasets import DigitizedPoint
from plot_digitizer.editing import edited_points
from plot_digitizer.known_points import fit_known_points


class EditingTests(unittest.TestCase):
    def test_rotated_log_axis_inverse_round_trip(self) -> None:
        args = ((20, 180), (180, 160), (40, 20), (1.0, 100.0), (0.0, 20.0), "Logarithmic", "Linear")
        self.assertEqual(value_to_pixel(pixel_to_value((95, 75), *args), *args), (95, 75))

    def test_known_point_inverse_round_trip(self) -> None:
        fit = fit_known_points([
            ((20, 180), 1.0, 0.0),
            ((180, 180), 100.0, 0.0),
            ((20, 20), 1.0, 20.0),
        ], "Logarithmic", "Linear")
        self.assertEqual(fit.pixel_at(fit.value_at((95, 75))), (95, 75))

    def test_edit_preserves_exact_value_and_other_points(self) -> None:
        points = [DigitizedPoint((10, 10)), DigitizedPoint((20, 20))]
        result = edited_points(points, [(10, 10), (20, 20)], [(10, 10), (25.25, 30.5)],
                               lambda value: (round(value[0]), round(value[1])), (100, 100))
        self.assertIs(result[0], points[0])
        self.assertEqual(result[1], DigitizedPoint((25, 30), (25.25, 30.5)))

    def test_off_image_edit_rejects_whole_change(self) -> None:
        points = [DigitizedPoint((10, 10)), DigitizedPoint((20, 20))]
        with self.assertRaisesRegex(ValueError, "outside the image"):
            edited_points(points, [(10, 10), (20, 20)], [(15, 15), (100, 20)],
                          lambda value: (round(value[0]), round(value[1])), (100, 100))
        self.assertEqual(points, [DigitizedPoint((10, 10)), DigitizedPoint((20, 20))])


if __name__ == "__main__":
    unittest.main()
