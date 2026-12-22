from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from .pdf import PageGeometry


FONT_PATH = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
FONT_NAME = "GpdftkDejaVu"


class NumberingError(ValueError):
    pass


@dataclass(frozen=True)
class NumberingOptions:
    format: str = "Página {page} de {total}"
    start: int = 1
    end: int | None = None
    horizontal: str = "center"
    vertical: str = "bottom"
    font_size: int = 10
    margin: int = 20
    color: str = "#4F46E5"


def _validated(
    options: NumberingOptions,
    total: int,
) -> tuple[int, int, int, int, dict[int, str]]:
    try:
        start = int(options.start)
        end = total if options.end is None else int(options.end)
        font_size = int(options.font_size)
        margin = int(options.margin)
    except (TypeError, ValueError) as error:
        raise NumberingError("El intervalo, el tamaño y el margen deben ser números enteros.") from error
    if total < 1:
        raise NumberingError("El documento no contiene páginas.")
    if start < 1 or end < start or end > total:
        raise NumberingError(f"El intervalo debe estar entre 1 y {total}.")
    if options.horizontal not in {"left", "center", "right"}:
        raise NumberingError("La posición horizontal no es válida.")
    if options.vertical not in {"bottom", "top"}:
        raise NumberingError("La posición vertical no es válida.")
    if not 6 <= font_size <= 72:
        raise NumberingError("El tamaño de fuente debe estar entre 6 y 72 puntos.")
    if margin < 0:
        raise NumberingError("El margen no puede ser negativo.")
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", options.color):
        raise NumberingError("El color debe tener el formato #RRGGBB.")
    texts: dict[int, str] = {}
    for page in range(start, end + 1):
        try:
            text = str(options.format).format(page=page, total=total)
        except (KeyError, IndexError, ValueError) as error:
            raise NumberingError("El formato no es válido. Use {page} y {total}.") from error
        if not text.strip():
            raise NumberingError("El formato no puede generar texto vacío.")
        texts[page] = text
    return start, end, font_size, margin, texts


def create_overlay(
    geometries: Sequence[PageGeometry],
    destination: str | Path,
    options: NumberingOptions,
    font_path: str | Path = FONT_PATH,
) -> Path:
    total = len(geometries)
    start, end, font_size, margin, texts = _validated(options, total)
    for page in range(start, end + 1):
        if geometries[page - 1].rotation % 360 != 0:
            raise NumberingError(
                "La numeración de páginas rotadas todavía no está soportada. "
                "Gire antes el documento con Orientación de páginas."
            )
    try:
        from reportlab.lib import colors
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas
    except ImportError as error:
        raise NumberingError(
            "La numeración requiere ReportLab. Instale el paquete python3-reportlab."
        ) from error
    font_name = "Helvetica"
    if Path(font_path).is_file():
        pdfmetrics.registerFont(TTFont(FONT_NAME, str(font_path)))
        font_name = FONT_NAME
    output = Path(destination)
    document = canvas.Canvas(
        str(output),
        pagesize=(geometries[0].width, geometries[0].height),
        pageCompression=1,
    )
    for page, geometry in enumerate(geometries, start=1):
        document.setPageSize((geometry.width, geometry.height))
        if page in texts:
            document.setFont(font_name, font_size)
            document.setFillColor(colors.HexColor(options.color))
            if options.horizontal == "left":
                x = margin
                draw = document.drawString
            elif options.horizontal == "right":
                x = geometry.width - margin
                draw = document.drawRightString
            else:
                x = geometry.width / 2
                draw = document.drawCentredString
            y = margin if options.vertical == "bottom" else geometry.height - margin - font_size
            draw(x, y, texts[page])
        document.showPage()
    document.save()
    return output
