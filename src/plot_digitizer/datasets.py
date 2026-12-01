"""Named datasets and their point collections."""

import colorsys
import csv
from dataclasses import dataclass, field
from io import StringIO

from plot_digitizer.core import Pixel


@dataclass
class DigitizedPoint:
    pixel: Pixel
    edited_value: tuple[float, float] | None = None


@dataclass
class Dataset:
    id: int
    name: str
    color: str
    points: list[DigitizedPoint] = field(default_factory=list)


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


def wide_csv(
    datasets: list[tuple[str, list[tuple[float, float]]]],
    x_label: str,
    y_label: str,
) -> str:
    """Export paired x/y columns for each dataset as specified in the handout."""
    buffer = StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow([cell for name, _ in datasets for cell in (name, "")])
    writer.writerow([cell for _ in datasets for cell in (x_label, y_label)])
    for index in range(max((len(points) for _, points in datasets), default=0)):
        row = []
        for _, points in datasets:
            row.extend(points[index] if index < len(points) else ("", ""))
        writer.writerow(row)
    return buffer.getvalue()
