"""Generate known-value images for manual calibration checks."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).parent / "reference_plots"
OUTPUT.mkdir(exist_ok=True)
FONT = ImageFont.load_default()


def make_plot(filename, title, origin, x_vector, y_vector, x_labels, y_labels, expected):
    image = Image.new("RGB", (640, 520), "white")
    draw = ImageDraw.Draw(image)

    def pixel(u, v):
        return (round(origin[0] + u * x_vector[0] + v * y_vector[0]),
                round(origin[1] + u * x_vector[1] + v * y_vector[1]))

    for fraction in (0.25, 0.5, 0.75, 1.0):
        draw.line((pixel(fraction, 0), pixel(fraction, 1)), fill="#d6dce5", width=1)
        draw.line((pixel(0, fraction), pixel(1, fraction)), fill="#d6dce5", width=1)
    draw.line((pixel(0, 0), pixel(1, 0)), fill="#202a38", width=3)
    draw.line((pixel(0, 0), pixel(0, 1)), fill="#202a38", width=3)

    draw.text((24, 20), title, fill="#202a38", font=FONT)
    for u, label in x_labels:
        x, y = pixel(u, 0)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill="#202a38")
        draw.text((x - 5, y + 10), label, fill="#202a38", font=FONT)
    for v, label in y_labels:
        x, y = pixel(0, v)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill="#202a38")
        draw.text((x - 34, y - 6), label, fill="#202a38", font=FONT)

    for u, v, label in expected:
        x, y = pixel(u, v)
        draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill="#d7263d", outline="white", width=2)
        draw.text((x + 11, y - 8), label, fill="#a01329", font=FONT)

    draw.text((24, 492), "Calibration clicks: axis intersection, far x tick, far y tick", fill="#202a38", font=FONT)
    image.save(OUTPUT / filename)


make_plot(
    "rotated_linear.png", "Rotated linear axes: X 0 to 10, Y 0 to 10",
    (115, 405), (405, 45), (30, -320),
    [(0, "0"), (0.5, "5"), (1, "10")],
    [(0.5, "5"), (1, "10")],
    [(0.5, 0.5, "A = (5, 5)"), (0.75, 0.25, "B = (7.5, 2.5)")],
)

make_plot(
    "semilog_x.png", "Semi-log axes: X 1 to 100, Y 0 to 10",
    (105, 420), (430, 0), (0, -330),
    [(0, "1"), (0.5, "10"), (1, "100")],
    [(0.5, "5"), (1, "10")],
    [(0.5, 0.5, "A = (10, 5)"), (0.75, 0.25, "B = (31.62, 2.5)")],
)

make_plot(
    "loglog.png", "Log-log axes: X 1 to 100, Y 1 to 100",
    (105, 420), (430, 0), (0, -330),
    [(0, "1"), (0.5, "10"), (1, "100")],
    [(0.5, "10"), (1, "100")],
    [(0.5, 0.5, "A = (10, 10)"), (0.75, 0.25, "B = (31.62, 3.16)")],
)
