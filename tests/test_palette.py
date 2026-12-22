from __future__ import annotations

import unittest

from gpdftk import palette


def luminance(color: str) -> float:
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92
        if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first: str, second: str) -> float:
    first_luminance = luminance(first)
    second_luminance = luminance(second)
    lighter = max(first_luminance, second_luminance)
    darker = min(first_luminance, second_luminance)
    return (lighter + 0.05) / (darker + 0.05)


class PaletteTests(unittest.TestCase):
    def test_text_colors_have_accessible_contrast(self) -> None:
        pairs = (
            (palette.TEXT, palette.BACKGROUND),
            (palette.TEXT, palette.SURFACE),
            (palette.MUTED, palette.SURFACE),
            (palette.WHITE, palette.PRIMARY),
            (palette.WHITE, palette.PRIMARY_HOVER),
            (palette.PRIMARY, palette.PRIMARY_LIGHT),
            (palette.WHITE, palette.DANGER),
            (palette.WHITE, palette.DANGER_HOVER),
            (palette.DANGER, palette.DANGER_LIGHT),
            (palette.DANGER_HOVER, palette.DANGER_LIGHT_HOVER),
        )
        for foreground, background in pairs:
            with self.subTest(foreground=foreground, background=background):
                self.assertGreaterEqual(contrast(foreground, background), 4.5)

    def test_colors_use_hex_format(self) -> None:
        colors = (
            palette.BACKGROUND,
            palette.SURFACE,
            palette.PRIMARY,
            palette.PRIMARY_HOVER,
            palette.PRIMARY_LIGHT,
            palette.TEXT,
            palette.MUTED,
            palette.BORDER,
            palette.DANGER,
            palette.DANGER_HOVER,
            palette.DANGER_LIGHT,
            palette.DANGER_LIGHT_HOVER,
            palette.WHITE,
        )
        for color in colors:
            with self.subTest(color=color):
                self.assertRegex(color, r"^#[0-9A-F]{6}$")


if __name__ == "__main__":
    unittest.main()
