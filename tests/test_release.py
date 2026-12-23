from __future__ import annotations

import unittest
from pathlib import Path

from gpdftk import __version__


class ReleaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(__file__).resolve().parent.parent

    def test_version_is_consistent_across_release_files(self) -> None:
        self.assertEqual(__version__, "0.5")
        changelog = (self.root / "debian" / "changelog").read_text(encoding="utf-8")
        self.assertRegex(changelog, r"\Agpdftk \(0\.5-0ubuntu3~(noble|jammy)\) \1;")
        man_page = (self.root / "debian" / "gpdftk.1").read_text(encoding="utf-8")
        self.assertIn('"gpdftk 0.5"', man_page)
        for series in ("noble", "jammy"):
            package = f"gpdftk_0.5-0ubuntu3~{series}_all.deb"
            with self.subTest(series=series):
                self.assertIn(package, (self.root / "README.md").read_text(encoding="utf-8"))
                self.assertIn(
                    package,
                    (self.root / "docs" / "manual-usuario.md").read_text(encoding="utf-8"),
                )

    def test_runtime_and_build_dependencies_are_declared(self) -> None:
        control = (self.root / "debian" / "control").read_text(encoding="utf-8")
        for dependency in (
            "python3-tk",
            "python3-reportlab",
            "fonts-dejavu-core",
            "pdftk-java | pdftk",
        ):
            with self.subTest(dependency=dependency):
                self.assertIn(dependency, control)


if __name__ == "__main__":
    unittest.main()
