import pytest
from app.nlp.text_extractor import TextExtractor


class TestTextExtractor:
    def test_is_supported_pdf(self):
        assert TextExtractor.is_supported("resume.pdf") is True

    def test_is_supported_docx(self):
        assert TextExtractor.is_supported("resume.docx") is True

    def test_is_not_supported_txt(self):
        assert TextExtractor.is_supported("resume.txt") is False

    def test_is_not_supported_jpg(self):
        assert TextExtractor.is_supported("photo.jpg") is False

    def test_get_file_type_pdf(self):
        assert TextExtractor.get_file_type("resume.pdf") == "pdf"

    def test_get_file_type_docx(self):
        assert TextExtractor.get_file_type("resume.docx") == "docx"

    def test_get_file_type_unsupported(self):
        assert TextExtractor.get_file_type("resume.txt") is None

    def test_get_file_type_case_insensitive(self):
        assert TextExtractor.get_file_type("resume.PDF") == "pdf"
        assert TextExtractor.get_file_type("resume.DOCX") == "docx"

    def test_clean_text(self):
        dirty = "Hello\x00World\n\n\n\nTest  Multiple   Spaces"
        cleaned = TextExtractor._clean_text(dirty)
        assert "\x00" not in cleaned
        assert "\n\n\n" not in cleaned

    def test_clean_text_preserves_content(self):
        text = "Line 1\nLine 2\n\nLine 3"
        cleaned = TextExtractor._clean_text(text)
        assert "Line 1" in cleaned
        assert "Line 2" in cleaned
        assert "Line 3" in cleaned

    def test_extract_unsupported_raises(self):
        with pytest.raises(ValueError, match="Unsupported"):
            TextExtractor.extract("file.txt")

    def test_extract_from_bytes_unsupported_raises(self):
        with pytest.raises(ValueError, match="Unsupported"):
            TextExtractor.extract_from_bytes(b"content", "txt")
