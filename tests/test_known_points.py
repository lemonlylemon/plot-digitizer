"""Checks for calibration from arbitrary known graph points."""

import unittest

from plot_digitizer.known_points import fit_known_points


class KnownPointTests(unittest.TestCase):
    def test_three_rotated_known_points(self) -> None:
        fit = fit_known_points([
            ((100, 100), 0, 0),
            ((180, 120), 10, 0),
            ((80, 20), 0, 20),
        ])
        x, y = fit.value_at((135, 90))
        self.assertAlmostEqual(x, 5)
        self.assertAlmostEqual(y, 5)

    def test_known_points_do_not_need_the_axis_origin(self) -> None:
        fit = fit_known_points([
            ((140, 80), 2, 3),
            ((180, 100), 7, 3),
            ((130, 40), 2, 8),
        ])
        x, y = fit.value_at((155, 70))
        self.assertAlmostEqual(x, 4.5)
        self.assertAlmostEqual(y, 5.5)

    def test_extra_known_points_fit_small_click_errors(self) -> None:
        fit = fit_known_points([
            ((0, 100), 0, 0),
            ((100, 100), 10, 0),
            ((0, 0), 0, 10),
            ((101, 1), 10, 10),
        ])
        x, y = fit.value_at((50, 50))
        self.assertAlmostEqual(x, 5, delta=0.1)
        self.assertAlmostEqual(y, 5, delta=0.1)
        self.assertGreater(fit.mean_error, 0)

    def test_logarithmic_axes(self) -> None:
        fit = fit_known_points([
            ((0, 100), 1, 1),
            ((100, 100), 100, 1),
            ((0, 0), 1, 100),
        ], "Logarithmic", "Logarithmic")
        x, y = fit.value_at((50, 50))
        self.assertAlmostEqual(x, 10)
        self.assertAlmostEqual(y, 10)

    def test_rejects_insufficient_or_collinear_references(self) -> None:
        with self.assertRaises(ValueError):
            fit_known_points([((0, 0), 0, 0)])
        with self.assertRaises(ValueError):
            fit_known_points([
                ((0, 0), 0, 0), ((50, 50), 5, 5), ((100, 100), 10, 10),
            ])

    def test_rejects_nonpositive_log_values(self) -> None:
        with self.assertRaises(ValueError):
            fit_known_points([
                ((0, 100), 0, 1), ((100, 100), 100, 1), ((0, 0), 1, 100),
            ], "Logarithmic", "Logarithmic")


if __name__ == "__main__":
    unittest.main()
