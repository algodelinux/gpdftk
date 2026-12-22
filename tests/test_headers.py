from __future__ import annotations

import re
import tempfile
import unittest
from datetime import date
from pathlib import Path

from gpdftk import headers
from gpdftk.numbering import NumberingError
from gpdftk.pdf import PageGeometry


class HeaderFooterTests(unittest.TestCase):
    def test_create_overlay_supports_header_footer_and_placeholders(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "overlay.pdf"
            headers.create_header_footer_overlay(
                [PageGeometry(612, 792), PageGeometry(595, 842), PageGeometry(612, 792)],
                output,
                "/tmp/informe.pdf",
                headers.HeaderFooterOptions(
                    header="{filename} — {date}",
                    footer="Página {page} de {total}",
                    start=2,
                    end=3,
                    horizontal="right",
                ),
                today=date(2026, 12, 22),
            )
            data = output.read_bytes()
        self.assertTrue(data.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", data)), 3)

    def test_placeholders_include_date_filename_and_page_numbers(self) -> None:
        options = headers.HeaderFooterOptions(
            header="{filename} — {date}",
            footer="Página {page} de {total}",
            start=2,
            end=3,
        )
        _, _, _, _, texts = headers._texts(
            options,
            total=3,
            filename="informe.pdf",
            today=date(2026, 12, 22),
        )
        self.assertEqual(
            texts[2],
            ("informe.pdf — 22/12/2026", "Página 2 de 3"),
        )

    def test_create_overlay_validates_text_placeholders_and_rotation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "overlay.pdf"
            cases = (
                ([PageGeometry(612, 792)], headers.HeaderFooterOptions()),
                ([PageGeometry(612, 792)], headers.HeaderFooterOptions(header="{unknown}")),
                ([PageGeometry(612, 792, 90)], headers.HeaderFooterOptions(footer="Pie")),
            )
            for geometries, options in cases:
                with self.subTest(options=options), self.assertRaises(NumberingError):
                    headers.create_header_footer_overlay(
                        geometries,
                        output,
                        "origen.pdf",
                        options,
                    )


if __name__ == "__main__":
    unittest.main()
