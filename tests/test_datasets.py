"""Dataset isolation, names, colors, and handout CSV output."""

import csv
from io import StringIO
import unittest

from plot_digitizer.datasets import DigitizedPoint, dataset_name_available, make_dataset, wide_csv


class DatasetTests(unittest.TestCase):
    def test_points_belong_to_their_own_dataset(self) -> None:
        first = make_dataset(1, "Photovoltaic")
        second = make_dataset(2, "Thermal")
        first.points.append(DigitizedPoint((10, 20)))
        second.points.append(DigitizedPoint((30, 40)))
        first.points.pop()
        self.assertEqual(first.points, [])
        self.assertEqual(second.points, [DigitizedPoint((30, 40))])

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

    def test_wide_csv_has_names_labels_and_blank_cells(self) -> None:
        output = wide_csv([
            ("Solar, blue", [(2.5, 4.0), (3.0, 6.0)]),
            ("Thermal", [(8.0, 9.0)]),
        ], "Time, hours", "Power")
        self.assertEqual(list(csv.reader(StringIO(output))), [
            ["Solar, blue", "", "Thermal", ""],
            ["Time, hours", "Power", "Time, hours", "Power"],
            ["2.5", "4.0", "8.0", "9.0"],
            ["3.0", "6.0", "", ""],
        ])

    def test_selected_dataset_csv_uses_same_two_header_rows(self) -> None:
        output = wide_csv([("Photovoltaic", [(2.5, 4.0)])], "Month", "Efficiency, %")
        self.assertEqual(list(csv.reader(StringIO(output))), [
            ["Photovoltaic", ""],
            ["Month", "Efficiency, %"],
            ["2.5", "4.0"],
        ])

    def test_empty_dataset_keeps_its_header_pair(self) -> None:
        output = wide_csv([("Full", [(1.0, 2.0)]), ("Empty", [])], "x", "y")
        self.assertEqual(list(csv.reader(StringIO(output))), [
            ["Full", "", "Empty", ""],
            ["x", "y", "x", "y"],
            ["1.0", "2.0", "", ""],
        ])


if __name__ == "__main__":
    unittest.main()
