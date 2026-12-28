from io import BytesIO
from pathlib import Path
import zipfile


MAX_EXTRACTED_CHARACTERS = 500_000
MAX_PDF_PAGES = 250
MAX_OFFICE_ARCHIVE_BYTES = 100 * 1024 * 1024
MAX_OFFICE_ARCHIVE_ENTRIES = 2000


def _validate_office_archive(data: bytes, extension: str):
    required = {
        ".docx": "word/document.xml",
        ".xlsx": "xl/workbook.xml",
        ".pptx": "ppt/presentation.xml",
    }
    with zipfile.ZipFile(BytesIO(data)) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_OFFICE_ARCHIVE_ENTRIES:
            raise ValueError("Too many archive entries")
        if sum(entry.file_size for entry in entries) > MAX_OFFICE_ARCHIVE_BYTES:
            raise ValueError("Office archive expansion limit exceeded")
        names = {entry.filename for entry in entries}
        if "[Content_Types].xml" not in names or required[extension] not in names:
            raise ValueError("Invalid Office package")


def _limit(text: str) -> str:
    return text[:MAX_EXTRACTED_CHARACTERS]


def extract_text(filename: str, data: bytes) -> tuple[str | None, str, str | None]:
    extension = Path(filename).suffix.lower()
    try:
        if extension == ".pdf":
            import fitz
            with fitz.open(stream=data, filetype="pdf") as pdf:
                if pdf.page_count > MAX_PDF_PAGES:
                    return None, "failed", f"Le PDF dépasse la limite de {MAX_PDF_PAGES} pages."
                pages = []
                for number, page in enumerate(pdf, start=1):
                    text = page.get_text("text").strip()
                    if text:
                        pages.append(f"[Page PDF {number}]\n{text}")
                extracted = _limit("\n\n".join(pages))
            if len(extracted.strip()) < 40:
                return extracted, "needs_ocr", "Aucun texte exploitable détecté. Une reconnaissance OCR est nécessaire pour ce document."
            return extracted, "extracted", None

        if extension in (".docx", ".xlsx", ".pptx"):
            _validate_office_archive(data, extension)

        if extension == ".docx":
            from docx import Document
            document = Document(BytesIO(data))
            chunks = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
            for table_index, table in enumerate(document.tables, start=1):
                chunks.append(f"[Tableau {table_index}]")
                for row in table.rows:
                    chunks.append(" | ".join(cell.text.strip() for cell in row.cells))
            return _limit("\n".join(chunks)), "extracted", None

        if extension == ".xlsx":
            from openpyxl import load_workbook
            workbook = load_workbook(BytesIO(data), read_only=True, data_only=True)
            chunks = []
            for sheet in workbook.worksheets:
                chunks.append(f"[Feuille : {sheet.title}]")
                for row_number, row in enumerate(sheet.iter_rows(values_only=True), start=1):
                    if row_number > 5000:
                        chunks.append("[Limite de 5 000 lignes par feuille atteinte]")
                        break
                    values = ["" if value is None else str(value) for value in row]
                    if any(values):
                        chunks.append(" | ".join(values))
            workbook.close()
            return _limit("\n".join(chunks)), "extracted", None

        if extension == ".pptx":
            from pptx import Presentation
            presentation = Presentation(BytesIO(data))
            chunks = []
            for slide_number, slide in enumerate(presentation.slides, start=1):
                chunks.append(f"[Diapositive {slide_number}]")
                for shape in slide.shapes:
                    if getattr(shape, "has_text_frame", False) and shape.text.strip():
                        chunks.append(shape.text.strip())
                    if getattr(shape, "has_table", False):
                        for row in shape.table.rows:
                            chunks.append(" | ".join(cell.text.strip() for cell in row.cells))
            return _limit("\n".join(chunks)), "extracted", None

        if extension in (".txt", ".csv"):
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = data.decode("cp1252")
            if "\x00" in text:
                return None, "failed", "Le fichier texte contient des caractères binaires inattendus."
            return _limit(text), "extracted", None

        return None, "failed", "Format accepté pour archivage, mais extraction non prise en charge."
    except Exception as exc:
        return None, "failed", f"Extraction impossible : {type(exc).__name__}."
