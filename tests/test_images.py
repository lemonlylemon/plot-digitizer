"""Checks for the image types required by the project handout."""

from io import BytesIO
import unittest

from PIL import Image

from plot_digitizer.images import decode_plot_image


def encoded(image: Image.Image, image_format: str, **options: object) -> bytes:
    buffer = BytesIO()
    image.save(buffer, format=image_format, **options)
    return buffer.getvalue()


class ImageUploadTests(unittest.TestCase):
    def test_color_and_grayscale_formats(self) -> None:
        for image_format in ("PNG", "JPEG", "GIF", "TIFF"):
            for mode in ("RGB", "L"):
                with self.subTest(image_format=image_format, mode=mode):
                    color = (80, 120, 160) if mode == "RGB" else 120
                    image = Image.new(mode, (8, 6), color)
                    result = decode_plot_image(encoded(image, image_format))
                    self.assertEqual(result.mode, "RGB")
                    self.assertEqual(result.size, (8, 6))

    def test_first_frame_of_animated_gif(self) -> None:
        first = Image.new("RGB", (5, 5), "red")
        second = Image.new("RGB", (5, 5), "blue")
        result = decode_plot_image(encoded(first, "GIF", save_all=True, append_images=[second]))
        self.assertEqual(result.getpixel((0, 0)), (255, 0, 0))

    def test_first_page_of_multipage_tiff(self) -> None:
        first = Image.new("RGB", (5, 5), "red")
        second = Image.new("RGB", (5, 5), "blue")
        result = decode_plot_image(encoded(first, "TIFF", save_all=True, append_images=[second]))
        self.assertEqual(result.getpixel((0, 0)), (255, 0, 0))

    def test_transparency_uses_white_background(self) -> None:
        image = Image.new("RGBA", (2, 1), (0, 0, 0, 0))
        image.putpixel((1, 0), (0, 0, 255, 255))
        result = decode_plot_image(encoded(image, "PNG"))
        self.assertEqual(result.getpixel((0, 0)), (255, 255, 255))
        self.assertEqual(result.getpixel((1, 0)), (0, 0, 255))

    def test_invalid_upload(self) -> None:
        with self.assertRaises(ValueError):
            decode_plot_image(b"not an image")


if __name__ == "__main__":
    unittest.main()
