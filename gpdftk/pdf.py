from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence


class PdfTkError(RuntimeError):
    pass


@dataclass(frozen=True)
class PageGeometry:
    width: float
    height: float
    rotation: int = 0


ALLOWED_PERMISSIONS = frozenset(
    {
        "Printing",
        "DegradedPrinting",
        "ModifyContents",
        "Assembly",
        "CopyContents",
        "ModifyAnnotations",
        "FillIn",
        "AllFeatures",
    }
)

METADATA_FIELDS = (
    ("title", "Title"),
    ("author", "Author"),
    ("subject", "Subject"),
    ("keywords", "Keywords"),
)


def _required(value: str, message: str) -> str:
    value = str(value).strip()
    if not value:
        raise ValueError(message)
    return value


def _source_and_destination(source: str, destination: str) -> tuple[str, str]:
    source = _required(source, "Debe seleccionar el archivo PDF de origen.")
    destination = _required(destination, "Debe seleccionar el archivo PDF de destino.")
    return source, destination


def _page_number(value: str | int | None, label: str, default: int) -> int:
    if value is None or not str(value).strip():
        return default
    try:
        number = int(str(value).strip())
    except ValueError as error:
        raise ValueError(f"{label} debe ser un número de página válido.") from error
    if number < 1:
        raise ValueError(f"{label} debe ser mayor o igual que 1.")
    return number


def _bounded_page_range(
    start: str | int | None,
    end: str | int | None,
    page_count: int,
) -> tuple[int, int]:
    if page_count < 1:
        raise ValueError("El documento no contiene páginas.")
    first = _page_number(start, "Desde", 1)
    last = _page_number(end, "Hasta", page_count)
    if first > page_count or last > page_count:
        raise ValueError(f"El intervalo supera el número de páginas del documento ({page_count}).")
    if last < first:
        raise ValueError("La página final debe ser mayor o igual que la inicial.")
    return first, last


def default_destination(source: str, suffix: str) -> str:
    path = Path(source)
    return str(path.with_name(f"{path.stem}{suffix}"))


def metadata_info(metadata: Mapping[str, str]) -> str:
    lines = ["InfoBegin"]
    for field, key in METADATA_FIELDS:
        value = str(metadata.get(field, "")).strip()
        if "\n" in value or "\r" in value:
            raise ValueError("Los metadatos no pueden contener saltos de línea.")
        lines.extend((f"InfoKey: {key}", f"InfoValue: {value}"))
    return "\n".join(lines) + "\n"


def metadata_command(source: str, destination: str, info_file: str) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    info_file = _required(info_file, "Debe preparar el archivo de metadatos.")
    return [source, "update_info", info_file, "output", destination]


def parse_page_geometries(data: str) -> list[PageGeometry]:
    dimensions: list[tuple[float, float]] = []
    rotations: list[int] = []
    for line in data.splitlines():
        if line.startswith("PageMediaDimensions:"):
            parts = line.split(":", 1)[1].split()
            if len(parts) != 2:
                raise PdfTkError("PDFtk devolvió unas dimensiones de página no válidas.")
            try:
                dimensions.append((float(parts[0]), float(parts[1])))
            except ValueError as error:
                raise PdfTkError("PDFtk devolvió unas dimensiones de página no válidas.") from error
        elif line.startswith(("PageMediaRotation:", "PageMediaRotations:")):
            try:
                rotations.append(int(line.split(":", 1)[1].strip()))
            except ValueError as error:
                raise PdfTkError("PDFtk devolvió una rotación de página no válida.") from error
    if not dimensions:
        raise PdfTkError("No se pudo obtener la geometría de las páginas del documento.")
    if rotations and len(rotations) != len(dimensions):
        raise PdfTkError("PDFtk devolvió una geometría de páginas incompleta.")
    return [
        PageGeometry(
            width,
            height,
            rotations[index] if rotations else 0,
        )
        for index, (width, height) in enumerate(dimensions)
    ]


def numbering_command(source: str, overlay: str, destination: str) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    overlay = _required(overlay, "Debe preparar el PDF de numeración.")
    return [source, "multistamp", overlay, "output", destination]


def compress_command(source: str, destination: str) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    return [source, "output", destination, "compress"]


def decompress_command(source: str, destination: str) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    return [source, "output", destination, "uncompress"]


def repair_command(source: str, destination: str) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    return [source, "output", destination]


def merge_command(sources: Sequence[str], destination: str) -> list[str]:
    files = [str(source).strip() for source in sources if str(source).strip()]
    if not files:
        raise ValueError("Debe seleccionar los archivos PDF que desea unir.")
    destination = _required(destination, "Debe seleccionar el archivo PDF de destino.")
    return [*files, "cat", "output", destination]


def shuffle_command(sources: Sequence[str], destination: str) -> list[str]:
    files = [str(source).strip() for source in sources if str(source).strip()]
    if len(files) != 2:
        raise ValueError("Debe seleccionar exactamente dos archivos PDF para intercalar.")
    destination = _required(destination, "Debe seleccionar el archivo PDF de destino.")
    return [
        f"A={files[0]}",
        f"B={files[1]}",
        "shuffle",
        "A",
        "B",
        "output",
        destination,
    ]


def split_command(source: str, directory: str) -> list[str]:
    source = _required(source, "Debe seleccionar el archivo PDF que desea separar.")
    directory = _required(directory, "Debe seleccionar el directorio de destino.")
    pattern = str(Path(directory) / "pagina_%02d.pdf")
    return [source, "burst", "output", pattern]


def extract_command(
    source: str,
    destination: str,
    start: str | int | None = 1,
    end: str | int | None = None,
    parity: str = "all",
    reverse: bool = False,
) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    first = _page_number(start, "Desde", 1)
    end_text = str(end).strip() if end is not None else ""
    if end_text:
        last = _page_number(end_text, "Hasta", 1)
        if last < first:
            raise ValueError("La página final debe ser mayor o igual que la inicial.")
        last_text = str(last)
    else:
        last_text = "end"
    suffixes = {"all": "", "even": "even", "odd": "odd"}
    if parity not in suffixes:
        raise ValueError("La selección de páginas no es válida.")
    if reverse:
        interval = f"{last_text}-{first}{suffixes[parity]}"
    else:
        interval = f"{first}-{last_text}{suffixes[parity]}"
    return [source, "cat", interval, "output", destination]


def rotate_command(
    source: str,
    destination: str,
    start: str | int | None,
    end: str | int | None,
    orientation: str,
    page_count: int,
) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    first, last = _bounded_page_range(start, end, page_count)
    rotations = {"N": "north", "E": "east", "S": "south", "W": "west"}
    if orientation not in rotations:
        raise ValueError("La orientación seleccionada no es válida.")
    ranges = []
    if first > 1:
        ranges.append(f"1-{first - 1}")
    ranges.append(f"{first}-{last}{rotations[orientation]}")
    if last < page_count:
        ranges.append(f"{last + 1}-end")
    return [source, "cat", *ranges, "output", destination]


def delete_command(
    source: str,
    destination: str,
    start: str | int | None,
    end: str | int | None,
    page_count: int,
) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    first, last = _bounded_page_range(start, end, page_count)
    if first == 1 and last == page_count:
        raise ValueError("No se pueden eliminar todas las páginas del documento.")
    ranges = []
    if first > 1:
        ranges.append(f"1-{first - 1}")
    if last < page_count:
        ranges.append(f"{last + 1}-end")
    return [source, "cat", *ranges, "output", destination]


def encrypt_command(
    source: str,
    destination: str,
    bits: str | int = 40,
    user_password: str = "",
    owner_password: str = "",
) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    encryption = {40: "encrypt_40bit", 128: "encrypt_128bit"}.get(int(bits))
    if encryption is None:
        raise ValueError("El tipo de encriptación no es válido.")
    command = [source, "output", destination, encryption]
    if user_password:
        command.extend(["user_pw", user_password])
    if owner_password:
        command.extend(["owner_pw", owner_password])
    return command


def decrypt_command(source: str, destination: str, owner_password: str = "") -> list[str]:
    source, destination = _source_and_destination(source, destination)
    command = [source]
    if owner_password:
        command.extend(["input_pw", owner_password])
    command.extend(["output", destination])
    return command


def permissions_command(
    source: str,
    destination: str,
    permissions: Sequence[str],
) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    unknown = set(permissions) - ALLOWED_PERMISSIONS
    if unknown:
        raise ValueError(f"Permisos no válidos: {', '.join(sorted(unknown))}.")
    return [source, "output", destination, "encrypt_128bit", "allow", *permissions]


def watermark_command(source: str, watermark: str, destination: str) -> list[str]:
    source, destination = _source_and_destination(source, destination)
    watermark = _required(watermark, "Debe seleccionar el PDF que contiene la marca de agua.")
    return [source, "background", watermark, "output", destination]


@dataclass(frozen=True)
class PdfTk:
    executable: str = "pdftk"

    def run(
        self,
        arguments: Sequence[str],
        cwd: str | Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        command = [self.executable, *(str(argument) for argument in arguments)]
        try:
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
        except FileNotFoundError as error:
            raise PdfTkError(
                f"No se encuentra el programa '{self.executable}'. Instale PDFtk y compruebe que está en el PATH."
            ) from error
        except OSError as error:
            raise PdfTkError(f"No se pudo ejecutar PDFtk: {error}") from error
        if result.returncode != 0:
            detail = result.stderr.strip() or result.stdout.strip() or "Error desconocido."
            raise PdfTkError(f"PDFtk terminó con el código {result.returncode}:\n{detail}")
        return result

    def page_count(self, source: str) -> int:
        source = _required(source, "Debe seleccionar el archivo PDF de origen.")
        result = self.run([source, "dump_data", "output", "-"])
        for line in result.stdout.splitlines():
            if line.startswith("NumberOfPages:"):
                try:
                    return int(line.split(":", 1)[1].strip())
                except ValueError as error:
                    raise PdfTkError("PDFtk devolvió un número de páginas no válido.") from error
        raise PdfTkError("No se pudo obtener el número de páginas del documento.")

    def page_geometries(self, source: str) -> list[PageGeometry]:
        source = _required(source, "Debe seleccionar el archivo PDF de origen.")
        result = self.run([source, "dump_data", "output", "-"])
        return parse_page_geometries(result.stdout)

    def read_metadata(self, source: str) -> dict[str, str]:
        source = _required(source, "Debe seleccionar el archivo PDF de origen.")
        result = self.run([source, "dump_data", "output", "-"])
        values = {field: "" for field, _ in METADATA_FIELDS}
        fields = {key: field for field, key in METADATA_FIELDS}
        current_field: str | None = None
        for line in result.stdout.splitlines():
            if line.startswith("InfoKey:"):
                key = line.split(":", 1)[1].strip()
                current_field = fields.get(key)
            elif line.startswith("InfoValue:") and current_field is not None:
                values[current_field] = line.split(":", 1)[1].lstrip()
                current_field = None
        return values
