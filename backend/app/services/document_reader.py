import csv
import io
from pathlib import Path

from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader


MAX_EXTRACTED_CHARACTERS = 30000

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".xlsx",
    ".csv",
    ".txt",
    ".md",
}


class DocumentExtractionError(Exception):
    """Raised when an uploaded document cannot be extracted."""


def _limit_text(text: str) -> str:
    text = text.strip()

    if len(text) > MAX_EXTRACTED_CHARACTERS:
        text = (
            text[:MAX_EXTRACTED_CHARACTERS]
            + "\n\n[Document text truncated at 30,000 characters.]"
        )

    return text


def extract_document_text(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise DocumentExtractionError(
            "Unsupported file type. Upload PDF, DOCX, XLSX, CSV, TXT or MD."
        )

    if not content:
        raise DocumentExtractionError("The uploaded file is empty.")

    try:
        if extension == ".pdf":
            reader = PdfReader(io.BytesIO(content))

            if reader.is_encrypted:
                raise DocumentExtractionError(
                    "Password-protected PDFs are not supported."
                )

            pages = []

            for page_number, page in enumerate(reader.pages[:100], start=1):
                page_text = page.extract_text() or ""
                if page_text.strip():
                    pages.append(
                        f"Page {page_number}\n{page_text}"
                    )

            text = "\n\n".join(pages)

        elif extension == ".docx":
            document = Document(io.BytesIO(content))

            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            ]

            table_text = []

            for table in document.tables:
                for row in table.rows:
                    table_text.append(
                        " | ".join(cell.text.strip() for cell in row.cells)
                    )

            text = "\n".join(paragraphs + table_text)

        elif extension == ".xlsx":
            workbook = load_workbook(
                io.BytesIO(content),
                read_only=True,
                data_only=True,
            )

            sections = []

            try:
                for sheet in workbook.worksheets:
                    sections.append(f"Sheet: {sheet.title}")

                    for row in sheet.iter_rows(values_only=True):
                        values = [
                            str(value) if value is not None else ""
                            for value in row
                        ]

                        if any(value.strip() for value in values):
                            sections.append(" | ".join(values))
            finally:
                workbook.close()

            text = "\n".join(sections)

        elif extension == ".csv":
            try:
                decoded = content.decode("utf-8-sig")
            except UnicodeDecodeError:
                decoded = content.decode("cp1252")

            rows = csv.reader(io.StringIO(decoded))
            text = "\n".join(" | ".join(row) for row in rows)

        else:
            try:
                text = content.decode("utf-8-sig")
            except UnicodeDecodeError as exc:
                raise DocumentExtractionError(
                    "The text file must use UTF-8 encoding."
                ) from exc

    except DocumentExtractionError:
        raise
    except Exception as exc:
        raise DocumentExtractionError(
            "Unable to read this document. Check that it is valid and not corrupted."
        ) from exc

    if not text.strip():
        raise DocumentExtractionError(
            "No readable text was found in this document."
        )

    return _limit_text(text)
