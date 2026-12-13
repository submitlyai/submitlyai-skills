#!/usr/bin/env python3
"""Extract plain text from an RFP file and print it to stdout.

Usage: python3 extract_text.py <file>

Supported: .pdf, .docx, .md, .markdown, .txt

Exit codes:
  0  text printed
  1  bad usage or file not found
  2  no text found (for example a scanned, image-only PDF)
  3  a PDF tool is missing (message says what to install)
  4  file type not supported

Python 3 standard library only. For PDFs it uses `pdftotext` (poppler) if it is
installed, otherwise the `pypdf` package if it is installed.
"""

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

TEXT_TYPES = {".md", ".markdown", ".txt"}
MIN_CHARS = 50  # less than this counts as "no text"

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def fail(code: int, message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(code)


def read_text_file(path: Path) -> str:
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def read_docx(path: Path) -> str:
    """Read paragraphs and tables from word/document.xml without extra packages."""
    try:
        with zipfile.ZipFile(path) as zf:
            xml = zf.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError) as exc:
        fail(2, f"Could not read DOCX file: {exc}")
    root = ElementTree.fromstring(xml)
    body = root.find(f"{W_NS}body")
    if body is None:
        return ""

    def para_text(p) -> str:
        parts = []
        for node in p.iter():
            if node.tag == f"{W_NS}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{W_NS}tab":
                parts.append("\t")
            elif node.tag in (f"{W_NS}br", f"{W_NS}cr"):
                parts.append("\n")
        return "".join(parts)

    lines = []
    for block in body:
        if block.tag == f"{W_NS}p":
            lines.append(para_text(block))
        elif block.tag == f"{W_NS}tbl":
            for row in block.iter(f"{W_NS}tr"):
                cells = []
                for cell in row.iter(f"{W_NS}tc"):
                    cells.append(" ".join(para_text(p) for p in cell.iter(f"{W_NS}p")).strip())
                lines.append(" | ".join(cells))
            lines.append("")
    return "\n".join(lines)


def read_pdf(path: Path) -> str:
    if shutil.which("pdftotext"):
        result = subprocess.run(
            ["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            fail(2, f"pdftotext could not read the PDF: {result.stderr.strip()}")
        return result.stdout
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError:
        fail(
            3,
            "No PDF text tool found. Install one of:\n"
            "  - poppler (gives `pdftotext`): brew install poppler | apt install poppler-utils\n"
            "  - pypdf: python3 -m pip install pypdf",
        )
    reader = PdfReader(str(path))
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        pages.append(f"--- Page {number} ---\n{page.extract_text() or ''}")
    return "\n\n".join(pages)


def main() -> None:
    if len(sys.argv) != 2:
        fail(1, "Usage: python3 extract_text.py <file>")
    path = Path(sys.argv[1]).expanduser()
    if not path.is_file():
        fail(1, f"File not found: {path}")

    suffix = path.suffix.lower()
    if suffix in TEXT_TYPES:
        text = read_text_file(path)
    elif suffix == ".docx":
        text = read_docx(path)
    elif suffix == ".pdf":
        text = read_pdf(path)
    else:
        fail(4, f"Unsupported file type '{suffix}'. Supported: .pdf, .docx, .md, .markdown, .txt")

    if len(text.strip()) < MIN_CHARS:
        fail(
            2,
            "No text found in the file. If it is a scanned PDF, run OCR first "
            "(for example: ocrmypdf input.pdf output.pdf).",
        )
    sys.stdout.write(text)
    if not text.endswith("\n"):
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
