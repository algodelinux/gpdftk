from __future__ import annotations

import gzip
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
SYSTEM_DOC_DIR = Path("/usr/share/doc/gpdftk")


def load_manual() -> str:
    candidates = (
        BASE_DIR / "docs" / "manual-usuario.md",
        SYSTEM_DOC_DIR / "manual-usuario.md",
        SYSTEM_DOC_DIR / "manual-usuario.md.gz",
    )
    for path in candidates:
        try:
            if path.suffix == ".gz":
                with gzip.open(path, "rt", encoding="utf-8") as manual_file:
                    return manual_file.read()
            return path.read_text(encoding="utf-8")
        except FileNotFoundError:
            continue
    raise FileNotFoundError("No se encuentra el manual de usuario.")


def clean_inline(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", text)
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)


def manual_blocks(content: str) -> list[tuple[str, str]]:
    blocks: list[tuple[str, str]] = []
    in_code = False
    for line in content.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            blocks.append(("code", f"{line}\n"))
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            level = min(len(heading.group(1)), 3)
            blocks.append((f"h{level}", f"{clean_inline(heading.group(2))}\n\n"))
            continue
        if not line.strip():
            blocks.append(("blank", "\n"))
            continue
        tag = "body"
        if line.startswith("- "):
            line = f"• {line[2:]}"
            tag = "bullet"
        elif re.match(r"^\d+\.\s", line):
            tag = "bullet"
        elif line.startswith("> "):
            line = line[2:]
            tag = "note"
        blocks.append((tag, f"{clean_inline(line)}\n"))
    return blocks
