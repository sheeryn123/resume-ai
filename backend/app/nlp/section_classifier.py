import re
from typing import Dict, List, Tuple


class SectionClassifier:
    """Classify resume text into logical sections."""

    SECTION_PATTERNS = {
        "summary": [
            r"(?:professional\s+)?summary",
            r"(?:career\s+)?objective",
            r"profile",
            r"about\s+me",
            r"personal\s+statement",
            r"executive\s+summary",
            r"overview",
        ],
        "experience": [
            r"(?:work|professional|employment)\s+(?:experience|history)",
            r"experience",
            r"work\s+history",
            r"career\s+history",
            r"professional\s+background",
            r"positions?\s+held",
        ],
        "education": [
            r"education(?:al)?\s*(?:background|qualifications?|history)?",
            r"academic\s+(?:background|qualifications?|history)",
            r"degrees?",
            r"qualifications?",
        ],
        "skills": [
            r"(?:technical\s+|core\s+|key\s+|professional\s+)?skills",
            r"competenc(?:ies|e)",
            r"technologies",
            r"tools?\s*(?:and|&)\s*technologies",
            r"technical\s+(?:proficiency|expertise|knowledge)",
            r"areas?\s+of\s+expertise",
        ],
        "certifications": [
            r"certifications?",
            r"licenses?\s*(?:and|&)\s*certifications?",
            r"professional\s+certifications?",
            r"accreditations?",
            r"credentials?",
        ],
        "projects": [
            r"(?:key\s+|notable\s+|personal\s+)?projects?",
            r"portfolio",
            r"selected\s+(?:works?|projects?)",
        ],
        "publications": [
            r"publications?",
            r"papers?",
            r"research",
            r"presentations?",
        ],
        "awards": [
            r"awards?\s*(?:and|&)?\s*(?:honors?|achievements?)?",
            r"honors?\s*(?:and|&)?\s*awards?",
            r"achievements?",
            r"recognition",
        ],
        "languages": [
            r"languages?",
            r"language\s+proficiency",
        ],
        "references": [
            r"references?",
            r"referees?",
        ],
        "interests": [
            r"(?:hobbies?\s*(?:and|&)\s*)?interests?",
            r"hobbies?",
            r"extracurricular",
            r"activities?",
        ],
        "volunteer": [
            r"volunteer(?:ing)?\s*(?:experience|work)?",
            r"community\s+(?:service|involvement)",
        ],
    }

    def __init__(self):
        self._compiled_patterns = {}
        for section, patterns in self.SECTION_PATTERNS.items():
            combined = "|".join(patterns)
            self._compiled_patterns[section] = re.compile(
                rf"^\s*(?:{combined})\s*:?\s*$",
                re.IGNORECASE | re.MULTILINE,
            )

    def classify(self, text: str) -> Dict[str, str]:
        lines = text.split("\n")
        sections: Dict[str, str] = {}
        current_section = "header"
        current_lines: List[str] = []
        section_order: List[Tuple[str, int]] = []

        for i, line in enumerate(lines):
            detected = self._detect_section(line)
            if detected:
                if current_lines:
                    content = "\n".join(current_lines).strip()
                    if content:
                        sections[current_section] = content
                        section_order.append((current_section, len(content)))
                current_section = detected
                current_lines = []
            else:
                current_lines.append(line)

        if current_lines:
            content = "\n".join(current_lines).strip()
            if content:
                sections[current_section] = content

        return sections

    def _detect_section(self, line: str) -> str:
        stripped = line.strip()
        if not stripped or len(stripped) > 80:
            return ""

        if re.match(r"^[\s\-=_*#]{3,}$", stripped):
            return ""

        clean = re.sub(r"[:\-_#*|]", "", stripped).strip()
        if not clean:
            return ""

        for section, pattern in self._compiled_patterns.items():
            if pattern.match(stripped) or pattern.match(clean):
                return section

        is_header_like = (
            stripped.isupper()
            or stripped.istitle()
            or re.match(r"^[A-Z\s&/]+$", stripped)
        )

        if is_header_like and len(clean.split()) <= 5:
            for section, patterns in self.SECTION_PATTERNS.items():
                for pat in patterns:
                    if re.search(pat, clean, re.IGNORECASE):
                        return section

        return ""

    def get_section_names(self, text: str) -> List[str]:
        sections = self.classify(text)
        return list(sections.keys())

    def get_section(self, text: str, section_name: str) -> str:
        sections = self.classify(text)
        return sections.get(section_name, "")

    def has_section(self, text: str, section_name: str) -> bool:
        sections = self.classify(text)
        return section_name in sections
