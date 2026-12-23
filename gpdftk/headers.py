from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Sequence

from .numbering import FONT_NAME, FONT_PATH, NumberingError
from .pdf import PageGeometry


@dataclass(frozen=True)
class HeaderFooterOptions:
    header: str = ""
    footer: str = ""
    start: int = 1
    end: int | None = None
    horizontal: str = "center"
    font_size: int = 10
    margin: int = 20
    color: str = "#4F46E5"


def _texts(
    options: HeaderFooterOptions,
    total: int,
    filename: str,
    today: date | None,
) -> tuple[int, int, int, int, dict[int, tuple[str, str]]]:
    if not options.header.strip() and not options.footer.strip():
        raise NumberingError("Debe escribir una cabecera o un pie de página.")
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
    if not 6 <= font_size <= 72:
        raise NumberingError("El tamaño de fuente debe estar entre 6 y 72 puntos.")
    if margin < 0:
        raise NumberingError("El margen no puede ser negativo.")
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", options.color):
        raise NumberingError("El color debe tener el formato #RRGGBB.")
    date_text = (today or date.today()).strftime("%d/%m/%Y")
    texts: dict[int, tuple[str, str]] = {}
    for page in range(start, end + 1):
        values = {
            "page": page,
            "total": total,
            "date": date_text,
            "filename": filename,
        }
        try:
            header = options.header.format_map(values)
            footer = options.footer.format_map(values)
        except (KeyError, IndexError, ValueError) as error:
            raise NumberingError(
                "El formato no es válido. Use {page}, {total}, {date} y {filename}."
            ) from error
        texts[page] = (header, footer)
    return start, end, font_size, margin, texts


def create_header_footer_overlay(
    geometries: Sequence[PageGeometry],
    destination: str | Path,
    source: str | Path,
    options: HeaderFooterOptions,
    font_path: str | Path = FONT_PATH,
    today: date | None = None,
) -> Path:
    total = len(geometries)
    start, end, font_size, margin, texts = _texts(
        options,
        total,
        Path(source).name,
        today,
    )
    for page in range(start, end + 1):
        if geometries[page - 1].rotation % 360 != 0:
            raise NumberingError(
                "Las cabeceras y pies en páginas rotadas todavía no están soportados. "
                "Gire antes el documento con Orientación de páginas."
            )
    try:
        from reportlab.lib import colors
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas
    except ImportError as error:
        raise NumberingError(
            "Las cabeceras y pies requieren ReportLab. Instale python3-reportlab."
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
            header, footer = texts[page]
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
            if header.strip():
                draw(x, geometry.height - margin - font_size, header)
            if footer.strip():
                draw(x, margin, footer)
        document.showPage()
    document.save()
    return output
