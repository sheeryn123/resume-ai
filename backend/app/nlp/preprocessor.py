import re
import unicodedata
from typing import List


class ResumePreprocessor:
    """Preprocess and clean resume text for NLP pipeline."""

    BULLET_CHARS = {"•", "●", "○", "■", "□", "▪", "▫", "►", "▸", "‣", "⁃", "◦", "·", "★", "☆", "→", "➤", "➢"}

    def preprocess(self, text: str) -> str:
        text = self._normalize_unicode(text)
        text = self._remove_control_chars(text)
        text = self._normalize_bullets(text)
        text = self._normalize_whitespace(text)
        text = self._normalize_dashes(text)
        text = self._remove_page_markers(text)
        text = self._remove_excessive_separators(text)
        return text.strip()

    def _normalize_unicode(self, text: str) -> str:
        text = unicodedata.normalize("NFKD", text)
        cleaned = []
        for char in text:
            if unicodedata.category(char) == "Mn":
                continue
            cleaned.append(char)
        return "".join(cleaned)

    def _remove_control_chars(self, text: str) -> str:
        cleaned = []
        for char in text:
            if char in ("\n", "\r", "\t") or not unicodedata.category(char).startswith("C"):
                cleaned.append(char)
        return "".join(cleaned)

    def _normalize_bullets(self, text: str) -> str:
        for bullet in self.BULLET_CHARS:
            text = text.replace(bullet, "- ")
        return text

    def _normalize_whitespace(self, text: str) -> str:
        lines = text.split("\n")
        normalized = []
        for line in lines:
            line = re.sub(r"[ \t]+", " ", line)
            normalized.append(line.strip())

        result = "\n".join(normalized)
        result = re.sub(r"\n{3,}", "\n\n", result)
        return result

    def _normalize_dashes(self, text: str) -> str:
        text = text.replace("—", " - ")
        text = text.replace("–", " - ")
        return text

    def _remove_page_markers(self, text: str) -> str:
        text = re.sub(r"(?:Page|Pg\.?)\s*\d+\s*(?:of\s*\d+)?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"^\d+\s*$", "", text, flags=re.MULTILINE)
        return text

    def _remove_excessive_separators(self, text: str) -> str:
        text = re.sub(r"[-=_*]{4,}", "", text)
        text = re.sub(r"[#]{3,}", "", text)
        return text

    def tokenize_sections(self, text: str) -> List[str]:
        sections = re.split(r"\n{2,}", text)
        return [s.strip() for s in sections if s.strip()]

    def extract_lines(self, text: str) -> List[str]:
        return [line.strip() for line in text.split("\n") if line.strip()]

    def normalize_skill_text(self, text: str) -> str:
        text = text.strip()
        text = re.sub(r"\s*\([^)]*\)", "", text)
        text = re.sub(r"\s*-\s*(?:proficient|expert|advanced|intermediate|beginner|basic)$",
                       "", text, flags=re.IGNORECASE)
        return text.strip()

    def clean_for_embedding(self, text: str) -> str:
        text = self.preprocess(text)
        text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "", text)
        text = re.sub(r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", "", text)
        text = re.sub(r"https?://\S+", "", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()
