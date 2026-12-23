from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from gpdftk import numbering
from gpdftk.pdf import PageGeometry


class NumberingTests(unittest.TestCase):
    def test_create_overlay_generates_one_page_per_source_page(self) -> None:
        geometries = [
            PageGeometry(612, 792),
            PageGeometry(595, 842),
            PageGeometry(612, 792),
        ]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "overlay.pdf"
            numbering.create_overlay(
                geometries,
                output,
                numbering.NumberingOptions(start=2, end=3),
            )
            data = output.read_bytes()
        self.assertTrue(data.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", data)), 3)

    def test_create_overlay_supports_custom_format_and_position(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "overlay.pdf"
            numbering.create_overlay(
                [PageGeometry(612, 792), PageGeometry(612, 792)],
                output,
                numbering.NumberingOptions(
                    format="{page}/{total}",
                    horizontal="right",
                    vertical="top",
                    font_size=12,
                    margin=15,
                    color="#112233",
                ),
            )
            data = output.read_bytes()
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", data)), 2)

    def test_create_overlay_validates_options_and_rotation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "overlay.pdf"
            cases = (
                ([PageGeometry(612, 792)], numbering.NumberingOptions(start=0)),
                ([PageGeometry(612, 792)], numbering.NumberingOptions(format="{unknown}")),
                ([PageGeometry(612, 792)], numbering.NumberingOptions(color="red")),
                ([PageGeometry(612, 792, 90)], numbering.NumberingOptions()),
            )
            for geometries, options in cases:
                with self.subTest(options=options), self.assertRaises(numbering.NumberingError):
                    numbering.create_overlay(geometries, output, options)


if __name__ == "__main__":
    unittest.main()
