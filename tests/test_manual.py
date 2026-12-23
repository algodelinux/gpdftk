from __future__ import annotations

import gzip
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gpdftk import manual


class ManualTests(unittest.TestCase):
    def test_load_manual_from_source_tree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "docs" / "manual-usuario.md").write_text("Manual fuente", encoding="utf-8")
            with mock.patch.object(manual, "BASE_DIR", root):
                self.assertEqual(manual.load_manual(), "Manual fuente")

    def test_load_manual_from_compressed_system_document(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            system = root / "system"
            system.mkdir()
            with gzip.open(system / "manual-usuario.md.gz", "wt", encoding="utf-8") as manual_file:
                manual_file.write("Manual instalado")
            with mock.patch.object(manual, "BASE_DIR", source), mock.patch.object(manual, "SYSTEM_DOC_DIR", system):
                self.assertEqual(manual.load_manual(), "Manual instalado")

    def test_missing_manual_has_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with mock.patch.object(manual, "BASE_DIR", root / "source"), mock.patch.object(manual, "SYSTEM_DOC_DIR", root / "system"):
                with self.assertRaisesRegex(FileNotFoundError, "No se encuentra el manual"):
                    manual.load_manual()

    def test_clean_inline_preserves_readable_text_and_external_urls(self) -> None:
        text = "**Negrita** y `código` con [PDFtk](https://example.com) y [sección](#seccion)"
        self.assertEqual(
            manual.clean_inline(text),
            "Negrita y código con PDFtk (https://example.com) y sección",
        )

    def test_manual_blocks_format_headings_lists_notes_and_code(self) -> None:
        content = "# Título\n\n- Uno\n> Nota\n```bash\necho hola\n```\n"
        blocks = manual.manual_blocks(content)
        self.assertIn(("h1", "Título\n\n"), blocks)
        self.assertIn(("bullet", "• Uno\n"), blocks)
        self.assertIn(("note", "Nota\n"), blocks)
        self.assertIn(("code", "echo hola\n"), blocks)
        self.assertFalse(any("```" in text for _, text in blocks))

    def test_blank_lines_use_compact_tag(self) -> None:
        self.assertEqual(
            manual.manual_blocks("First\n\nSecond\n"),
            [("body", "First\n"), ("blank", "\n"), ("body", "Second\n")],
        )


if __name__ == "__main__":
    unittest.main()
