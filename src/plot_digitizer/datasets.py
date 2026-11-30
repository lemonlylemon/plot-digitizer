"""Named datasets and their point collections."""

import colorsys
import csv
from dataclasses import dataclass, field
from io import StringIO

from plot_digitizer.core import Pixel


@dataclass
class Dataset:
    id: int
    name: str
    color: str
    points: list[Pixel] = field(default_factory=list)


def make_dataset(dataset_id: int, name: str) -> Dataset:
    """Give each dataset a stable, visually distinct color."""
    hue = (dataset_id * 0.618033988749895) % 1
    red, green, blue = colorsys.hsv_to_rgb(hue, 0.78, 0.78)
    color = f"#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"
    return Dataset(dataset_id, name, color)


def dataset_name_available(datasets: list[Dataset], name: str, *, except_id: int | None = None) -> bool:
    """Prevent blank or duplicate dataset names."""
    cleaned = name.strip().casefold()
    return bool(cleaned) and all(
        dataset.id == except_id or dataset.name.casefold() != cleaned
        for dataset in datasets
    )


def datasets_csv(rows: list[tuple[str, float, float]]) -> str:
    """Export all datasets in the interim long-form CSV format."""
    buffer = StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(("dataset", "x", "y"))
    writer.writerows(rows)
    return buffer.getvalue()
