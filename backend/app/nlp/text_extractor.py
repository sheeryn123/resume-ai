import io
import re
from pathlib import Path
from typing import Optional

import pdfplumber
from docx import Document


class TextExtractor:
    """Extract text content from PDF and DOCX files."""

    SUPPORTED_TYPES = {".pdf", ".docx"}

    @classmethod
    def extract(cls, file_path: str) -> str:
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext == ".pdf":
            return cls._extract_pdf(file_path)
        elif ext == ".docx":
            return cls._extract_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

    @classmethod
    def extract_from_bytes(cls, content: bytes, file_type: str) -> str:
        file_type = file_type.lower().lstrip(".")
        if file_type == "pdf":
            return cls._extract_pdf_bytes(content)
        elif file_type == "docx":
            return cls._extract_docx_bytes(content)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    @classmethod
    def _extract_pdf(cls, file_path: str) -> str:
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        row_text = " | ".join(cell or "" for cell in row)
                        if row_text.strip():
                            text_parts.append(row_text)

        raw = "\n".join(text_parts)
        return cls._clean_text(raw)

    @classmethod
    def _extract_pdf_bytes(cls, content: bytes) -> str:
        text_parts = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        raw = "\n".join(text_parts)
        return cls._clean_text(raw)

    @classmethod
    def _extract_docx(cls, file_path: str) -> str:
        doc = Document(file_path)
        text_parts = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    text_parts.append(row_text)

        raw = "\n".join(text_parts)
        return cls._clean_text(raw)

    @classmethod
    def _extract_docx_bytes(cls, content: bytes) -> str:
        doc = Document(io.BytesIO(content))
        text_parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    text_parts.append(row_text)
        raw = "\n".join(text_parts)
        return cls._clean_text(raw)

    @classmethod
    def _clean_text(cls, text: str) -> str:
        text = re.sub(r"\x00", "", text)
        text = re.sub(r"[^\S\n]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        lines = []
        for line in text.split("\n"):
            stripped = line.strip()
            if stripped:
                lines.append(stripped)
            else:
                lines.append("")
        return "\n".join(lines).strip()

    @classmethod
    def get_file_type(cls, filename: str) -> Optional[str]:
        ext = Path(filename).suffix.lower()
        if ext in cls.SUPPORTED_TYPES:
            return ext.lstrip(".")
        return None

    @classmethod
    def is_supported(cls, filename: str) -> bool:
        return Path(filename).suffix.lower() in cls.SUPPORTED_TYPES
