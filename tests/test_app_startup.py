"""Catch missing imports and startup failures before deployment."""

from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


class AppStartupTests(unittest.TestCase):
    def test_upload_screen_starts_without_error(self) -> None:
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
        app.run(timeout=15)
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.get("file_uploader")), 1)


if __name__ == "__main__":
    unittest.main()
