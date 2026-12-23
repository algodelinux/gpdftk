from __future__ import annotations

import unittest

from gpdftk.ui import hide_hidden_files


class FakeTk:
    def __init__(self, windowing_system: str) -> None:
        self.windowing_system = windowing_system
        self.calls: list[tuple[str, ...]] = []

    def call(self, *args: str) -> str:
        self.calls.append(args)
        if args == ("tk", "windowingsystem"):
            return self.windowing_system
        if args == ("set", "tk_library"):
            return "/usr/share/tcltk/tk8.6"
        return ""


class FakeWindow:
    def __init__(self, windowing_system: str) -> None:
        self.tk = FakeTk(windowing_system)


class FileDialogTests(unittest.TestCase):
    def test_x11_hides_files_and_directories_and_disables_toggle(self) -> None:
        window = FakeWindow("x11")
        hide_hidden_files(window)
        self.assertIn(
            ("source", "/usr/share/tcltk/tk8.6/tkfbox.tcl"),
            window.tk.calls,
        )
        self.assertIn(("set", "::tk::dialog::file::showHiddenVar", "0"), window.tk.calls)
        self.assertIn(("set", "::tk::dialog::file::showHiddenBtn", "0"), window.tk.calls)

    def test_native_dialogs_are_not_modified(self) -> None:
        window = FakeWindow("win32")
        hide_hidden_files(window)
        self.assertEqual(window.tk.calls, [("tk", "windowingsystem")])


if __name__ == "__main__":
    unittest.main()
