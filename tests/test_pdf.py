from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from unittest import mock

from gpdftk import pdf


class CommandTests(unittest.TestCase):
    def test_default_destination_preserves_directory_and_spaces(self) -> None:
        self.assertEqual(
            pdf.default_destination("/tmp/documento final.pdf", "_union.pdf"),
            "/tmp/documento final_union.pdf",
        )

    def test_compress_and_decompress(self) -> None:
        self.assertEqual(
            pdf.compress_command("origen.pdf", "destino.pdf"),
            ["origen.pdf", "output", "destino.pdf", "compress"],
        )
        self.assertEqual(
            pdf.decompress_command("origen.pdf", "destino.pdf"),
            ["origen.pdf", "output", "destino.pdf", "uncompress"],
        )

    def test_repair(self) -> None:
        self.assertEqual(
            pdf.repair_command("origen.pdf", "destino.pdf"),
            ["origen.pdf", "output", "destino.pdf"],
        )

    def test_merge_preserves_each_path_as_one_argument(self) -> None:
        self.assertEqual(
            pdf.merge_command(["/tmp/uno.pdf", "/tmp/dos con espacios.pdf"], "salida.pdf"),
            [
                "/tmp/uno.pdf",
                "/tmp/dos con espacios.pdf",
                "cat",
                "output",
                "salida.pdf",
            ],
        )

    def test_merge_requires_sources_and_destination(self) -> None:
        with self.assertRaises(ValueError):
            pdf.merge_command([], "salida.pdf")
        with self.assertRaises(ValueError):
            pdf.merge_command(["uno.pdf"], " ")

    def test_shuffle_interleaves_exactly_two_inputs(self) -> None:
        self.assertEqual(
            pdf.shuffle_command(
                ["/tmp/impares.pdf", "/tmp/pares con espacios.pdf"],
                "completo.pdf",
            ),
            [
                "A=/tmp/impares.pdf",
                "B=/tmp/pares con espacios.pdf",
                "shuffle",
                "A",
                "B",
                "output",
                "completo.pdf",
            ],
        )

    def test_shuffle_requires_two_sources_and_destination(self) -> None:
        for sources in ([], ["uno.pdf"], ["uno.pdf", "dos.pdf", "tres.pdf"]):
            with self.subTest(sources=sources), self.assertRaises(ValueError):
                pdf.shuffle_command(sources, "salida.pdf")
        with self.assertRaises(ValueError):
            pdf.shuffle_command(["uno.pdf", "dos.pdf"], " ")

    def test_split_uses_numbered_pages_in_selected_directory(self) -> None:
        self.assertEqual(
            pdf.split_command("origen.pdf", "/tmp/paginas"),
            [
                "origen.pdf",
                "burst",
                "output",
                str(Path("/tmp/paginas") / "pagina_%02d.pdf"),
            ],
        )

    def test_extract_defaults_to_last_page(self) -> None:
        self.assertEqual(
            pdf.extract_command("origen.pdf", "salida.pdf", 2, ""),
            ["origen.pdf", "cat", "2-end", "output", "salida.pdf"],
        )

    def test_extract_supports_parity_and_reverse_order(self) -> None:
        self.assertEqual(
            pdf.extract_command("origen.pdf", "salida.pdf", 2, 8, "even"),
            ["origen.pdf", "cat", "2-8even", "output", "salida.pdf"],
        )
        self.assertEqual(
            pdf.extract_command("origen.pdf", "salida.pdf", 2, 8, "odd", True),
            ["origen.pdf", "cat", "8-2odd", "output", "salida.pdf"],
        )

    def test_extract_rejects_invalid_ranges_and_parity(self) -> None:
        with self.assertRaises(ValueError):
            pdf.extract_command("origen.pdf", "salida.pdf", 0, 2)
        with self.assertRaises(ValueError):
            pdf.extract_command("origen.pdf", "salida.pdf", 5, 2)
        with self.assertRaises(ValueError):
            pdf.extract_command("origen.pdf", "salida.pdf", 1, 2, "invalid")

    def test_rotate_only_changes_selected_interval(self) -> None:
        self.assertEqual(
            pdf.rotate_command("origen.pdf", "salida.pdf", 3, 5, "E", 10),
            [
                "origen.pdf",
                "cat",
                "1-2",
                "3-5east",
                "6-end",
                "output",
                "salida.pdf",
            ],
        )

    def test_rotate_omits_empty_ranges_at_document_boundaries(self) -> None:
        self.assertEqual(
            pdf.rotate_command("origen.pdf", "salida.pdf", 1, "", "S", 10),
            ["origen.pdf", "cat", "1-10south", "output", "salida.pdf"],
        )

    def test_rotate_validates_page_count_and_orientation(self) -> None:
        with self.assertRaises(ValueError):
            pdf.rotate_command("origen.pdf", "salida.pdf", 1, 11, "N", 10)
        with self.assertRaises(ValueError):
            pdf.rotate_command("origen.pdf", "salida.pdf", 1, 2, "X", 10)

    def test_delete_keeps_pages_before_and_after_interval(self) -> None:
        self.assertEqual(
            pdf.delete_command("origen.pdf", "salida.pdf", 3, 5, 10),
            ["origen.pdf", "cat", "1-2", "6-end", "output", "salida.pdf"],
        )
        self.assertEqual(
            pdf.delete_command("origen.pdf", "salida.pdf", 1, 2, 10),
            ["origen.pdf", "cat", "3-end", "output", "salida.pdf"],
        )
        self.assertEqual(
            pdf.delete_command("origen.pdf", "salida.pdf", 9, 10, 10),
            ["origen.pdf", "cat", "1-8", "output", "salida.pdf"],
        )

    def test_delete_rejects_removing_the_whole_document(self) -> None:
        with self.assertRaises(ValueError):
            pdf.delete_command("origen.pdf", "salida.pdf", 1, "", 10)

    def test_encrypt_supports_key_sizes_and_passwords(self) -> None:
        self.assertEqual(
            pdf.encrypt_command("origen.pdf", "salida.pdf", 128, "usuario", "propietario"),
            [
                "origen.pdf",
                "output",
                "salida.pdf",
                "encrypt_128bit",
                "user_pw",
                "usuario",
                "owner_pw",
                "propietario",
            ],
        )
        self.assertEqual(
            pdf.encrypt_command("origen.pdf", "salida.pdf", 40),
            ["origen.pdf", "output", "salida.pdf", "encrypt_40bit"],
        )

    def test_decrypt_only_adds_input_password_when_supplied(self) -> None:
        self.assertEqual(
            pdf.decrypt_command("origen.pdf", "salida.pdf"),
            ["origen.pdf", "output", "salida.pdf"],
        )
        self.assertEqual(
            pdf.decrypt_command("origen.pdf", "salida.pdf", "secreto"),
            ["origen.pdf", "input_pw", "secreto", "output", "salida.pdf"],
        )

    def test_permissions_keep_selected_order(self) -> None:
        self.assertEqual(
            pdf.permissions_command(
                "origen.pdf",
                "salida.pdf",
                ["Printing", "CopyContents"],
            ),
            [
                "origen.pdf",
                "output",
                "salida.pdf",
                "encrypt_128bit",
                "allow",
                "Printing",
                "CopyContents",
            ],
        )

    def test_permissions_reject_unknown_features(self) -> None:
        with self.assertRaises(ValueError):
            pdf.permissions_command("origen.pdf", "salida.pdf", ["Unknown"])

    def test_watermark_uses_pdf_background(self) -> None:
        self.assertEqual(
            pdf.watermark_command("origen.pdf", "marca.pdf", "salida.pdf"),
            ["origen.pdf", "background", "marca.pdf", "output", "salida.pdf"],
        )

    def test_metadata_command_and_info(self) -> None:
        info = pdf.metadata_info(
            {
                "title": "  Informe anual  ",
                "author": "Ana",
                "subject": "",
                "keywords": "informe, 2026",
            }
        )
        self.assertEqual(
            info,
            "InfoBegin\n"
            "InfoKey: Title\n"
            "InfoValue: Informe anual\n"
            "InfoKey: Author\n"
            "InfoValue: Ana\n"
            "InfoKey: Subject\n"
            "InfoValue: \n"
            "InfoKey: Keywords\n"
            "InfoValue: informe, 2026\n",
        )
        self.assertEqual(
            pdf.metadata_command("origen.pdf", "salida.pdf", "/tmp/info.txt"),
            ["origen.pdf", "update_info", "/tmp/info.txt", "output", "salida.pdf"],
        )

    def test_metadata_info_rejects_multiline_values(self) -> None:
        with self.assertRaisesRegex(ValueError, "saltos de línea"):
            pdf.metadata_info({"title": "Primera\nSegunda"})

    def test_numbering_command_uses_multistamp(self) -> None:
        self.assertEqual(
            pdf.numbering_command("origen.pdf", "/tmp/numeracion.pdf", "salida.pdf"),
            ["origen.pdf", "multistamp", "/tmp/numeracion.pdf", "output", "salida.pdf"],
        )

    def test_source_and_destination_are_required(self) -> None:
        with self.assertRaises(ValueError):
            pdf.repair_command("", "salida.pdf")
        with self.assertRaises(ValueError):
            pdf.repair_command("origen.pdf", "")


class PdfTkTests(unittest.TestCase):
    @mock.patch("gpdftk.pdf.subprocess.run")
    def test_run_uses_argument_list_without_a_shell(self, run: mock.Mock) -> None:
        run.return_value = subprocess.CompletedProcess([], 0, "", "")
        result = pdf.PdfTk().run(["archivo con espacios.pdf", "output", "salida.pdf"])
        self.assertEqual(result.returncode, 0)
        run.assert_called_once_with(
            ["pdftk", "archivo con espacios.pdf", "output", "salida.pdf"],
            cwd=None,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )

    @mock.patch("gpdftk.pdf.subprocess.run")
    def test_run_reports_pdftk_errors(self, run: mock.Mock) -> None:
        run.return_value = subprocess.CompletedProcess([], 1, "", "PDF no válido")
        with self.assertRaisesRegex(pdf.PdfTkError, "PDF no válido"):
            pdf.PdfTk().run(["origen.pdf"])

    @mock.patch("gpdftk.pdf.subprocess.run", side_effect=FileNotFoundError)
    def test_run_reports_missing_executable(self, run: mock.Mock) -> None:
        with self.assertRaisesRegex(pdf.PdfTkError, "No se encuentra"):
            pdf.PdfTk().run(["origen.pdf"])

    def test_page_count_reads_pdftk_data(self) -> None:
        completed = subprocess.CompletedProcess(
            [],
            0,
            "InfoKey: Creator\nNumberOfPages: 12\nPageMediaDimensions: 612 792",
            "",
        )
        with mock.patch.object(pdf.PdfTk, "run", return_value=completed) as run:
            self.assertEqual(pdf.PdfTk().page_count("origen.pdf"), 12)
        run.assert_called_once_with(["origen.pdf", "dump_data", "output", "-"])

    def test_page_count_rejects_missing_data(self) -> None:
        completed = subprocess.CompletedProcess([], 0, "InfoKey: Creator", "")
        with mock.patch.object(pdf.PdfTk, "run", return_value=completed):
            with self.assertRaisesRegex(pdf.PdfTkError, "número de páginas"):
                pdf.PdfTk().page_count("origen.pdf")


    def test_page_geometries_reads_dimensions_and_rotations(self) -> None:
        completed = subprocess.CompletedProcess(
            [],
            0,
            "PageMediaBegin\n"
            "PageMediaDimensions: 612 792\n"
            "PageMediaRotation: 0\n"
            "PageMediaBegin\n"
            "PageMediaDimensions: 595 842\n"
            "PageMediaRotation: 90\n",
            "",
        )
        with mock.patch.object(pdf.PdfTk, "run", return_value=completed) as run:
            geometries = pdf.PdfTk().page_geometries("origen.pdf")
        self.assertEqual(
            geometries,
            [
                pdf.PageGeometry(612, 792, 0),
                pdf.PageGeometry(595, 842, 90),
            ],
        )
        run.assert_called_once_with(["origen.pdf", "dump_data", "output", "-"])

    def test_parse_page_geometries_rejects_missing_or_incomplete_data(self) -> None:
        with self.assertRaisesRegex(pdf.PdfTkError, "No se pudo obtener"):
            pdf.parse_page_geometries("NumberOfPages: 2\n")
        with self.assertRaisesRegex(pdf.PdfTkError, "incompleta"):
            pdf.parse_page_geometries(
                "PageMediaDimensions: 612 792\n"
                "PageMediaDimensions: 595 842\n"
                "PageMediaRotation: 0\n"
            )

    def test_read_metadata_extracts_supported_fields(self) -> None:
        completed = subprocess.CompletedProcess(
            [],
            0,
            "InfoBegin\n"
            "InfoKey: Title\n"
            "InfoValue: Informe\n"
            "InfoKey: Author\n"
            "InfoValue: Ana\n"
            "InfoKey: Creator\n"
            "InfoValue: Ignore este campo\n"
            "InfoKey: Keywords\n"
            "InfoValue: pdf, informe\n"
            "NumberOfPages: 2\n",
            "",
        )
        with mock.patch.object(pdf.PdfTk, "run", return_value=completed) as run:
            values = pdf.PdfTk().read_metadata("origen.pdf")
        self.assertEqual(
            values,
            {
                "title": "Informe",
                "author": "Ana",
                "subject": "",
                "keywords": "pdf, informe",
            },
        )
        run.assert_called_once_with(["origen.pdf", "dump_data", "output", "-"])

    def test_read_metadata_returns_empty_fields_when_info_is_missing(self) -> None:
        completed = subprocess.CompletedProcess([], 0, "NumberOfPages: 2\n", "")
        with mock.patch.object(pdf.PdfTk, "run", return_value=completed):
            self.assertEqual(
                pdf.PdfTk().read_metadata("origen.pdf"),
                {"title": "", "author": "", "subject": "", "keywords": ""},
            )


class ResourceTests(unittest.TestCase):
    def test_original_resources_are_available(self) -> None:
        root = Path(__file__).resolve().parent.parent
        resources = [
            "gpdftk.png",
            "docs/manual-usuario.md",
            "docs/capturas/interfaz.png",
            "docs/capturas/manual.png",
            "docs/capturas/uso-intercalar.gif",
            "imagenes/acercade.png",
            "imagenes/ark_extract.png",
            "imagenes/ark.png",
            "imagenes/edit_add.png",
            "imagenes/editcut.png",
            "imagenes/editpaste.png",
            "imagenes/eraser.png",
            "imagenes/Exit.png",
            "imagenes/file_locked.png",
            "imagenes/folder_green_open.png",
            "imagenes/headers.png",
            "imagenes/kwikdisk.png",
            "imagenes/mail.png",
            "imagenes/manual.png",
            "imagenes/metadata.png",
            "imagenes/numbering.png",
            "imagenes/shuffle.png",
            "imagenes/unlock.png",
            "imagenes/view_orientation.png",
            "imagenes/view_right.png",
        ]
        for resource in resources:
            with self.subTest(resource=resource):
                path = root / resource
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 0)

    def test_icon_dimensions_and_editable_sources(self) -> None:
        root = Path(__file__).resolve().parent.parent
        expected = {
            "gpdftk.png": 48,
            "icons/128x128/gpdftk.png": 128,
            "icons/256x256/gpdftk.png": 256,
        }
        sources = list((root / "icons" / "operations").glob("*.svg"))
        self.assertEqual(len(sources), 20)
        self.assertTrue((root / "icons" / "gpdftk.svg").is_file())
        for source in sources:
            expected[f"imagenes/{source.stem}.png"] = 32
        for resource, size in expected.items():
            with self.subTest(resource=resource):
                data = (root / resource).read_bytes()
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                dimensions = (
                    int.from_bytes(data[16:20], "big"),
                    int.from_bytes(data[20:24], "big"),
                )
                self.assertEqual(dimensions, (size, size))


if __name__ == "__main__":
    unittest.main()
