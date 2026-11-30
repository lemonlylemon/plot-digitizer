"""Dataset isolation, names, colors, and interim CSV output."""

import csv
from io import StringIO
import unittest

from plot_digitizer.core import points_csv
from plot_digitizer.datasets import dataset_name_available, datasets_csv, make_dataset


class DatasetTests(unittest.TestCase):
    def test_points_belong_to_their_own_dataset(self) -> None:
        first = make_dataset(1, "Photovoltaic")
        second = make_dataset(2, "Thermal")
        first.points.append((10, 20))
        second.points.append((30, 40))
        first.points.pop()
        self.assertEqual(first.points, [])
        self.assertEqual(second.points, [(30, 40)])

    def test_colors_are_stable_and_distinct(self) -> None:
        colors = [make_dataset(index, f"Dataset {index}").color for index in range(1, 21)]
        self.assertEqual(len(set(colors)), len(colors))
        self.assertEqual(make_dataset(2, "Renamed").color, colors[1])

    def test_names_must_be_nonempty_and_unique(self) -> None:
        datasets = [make_dataset(1, "Thermal")]
        self.assertFalse(dataset_name_available(datasets, " "))
        self.assertFalse(dataset_name_available(datasets, " thermal "))
        self.assertTrue(dataset_name_available(datasets, "Thermal", except_id=1))
        self.assertTrue(dataset_name_available(datasets, "Photovoltaic"))

    def test_csv_includes_and_escapes_dataset_names(self) -> None:
        output = datasets_csv([('Solar, blue', 2.5, 4.0), ("Thermal", 3.0, 5.0)])
        self.assertEqual(list(csv.reader(StringIO(output))), [
            ["dataset", "x", "y"],
            ["Solar, blue", "2.5", "4.0"],
            ["Thermal", "3.0", "5.0"],
        ])

    def test_selected_dataset_csv_contains_only_its_points(self) -> None:
        output = points_csv([(2.5, 4.0)])
        self.assertEqual(list(csv.reader(StringIO(output))), [
            ["x", "y"],
            ["2.5", "4.0"],
        ])


if __name__ == "__main__":
    unittest.main()
