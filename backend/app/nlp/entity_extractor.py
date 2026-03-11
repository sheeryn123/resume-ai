import re
from typing import Any, Dict, List, Optional

import spacy
from spacy.tokens import Doc

from app.nlp.section_classifier import SectionClassifier
from app.nlp.date_normalizer import DateNormalizer
from app.nlp.skill_taxonomy import SkillTaxonomy


class EntityExtractor:
    """Extract structured entities from resume text using SpaCy NER and pattern matching."""

    EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
    PHONE_PATTERN = re.compile(
        r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}"
    )
    URL_PATTERN = re.compile(
        r"(?:https?://)?(?:www\.)?(?:linkedin\.com|github\.com)/[\w\-./]+"
    )
    DEGREE_PATTERNS = [
        re.compile(r"\b(?:Ph\.?D|Doctor(?:ate)?)\b", re.IGNORECASE),
        re.compile(r"\b(?:M\.?S\.?c?|Master(?:'?s)?)\s+(?:of|in)\s+\w+", re.IGNORECASE),
        re.compile(r"\bMBA\b", re.IGNORECASE),
        re.compile(r"\b(?:B\.?S\.?c?|Bachelor(?:'?s)?)\s+(?:of|in)\s+\w+", re.IGNORECASE),
        re.compile(r"\b(?:B\.?Tech|B\.?E\.?)\b", re.IGNORECASE),
        re.compile(r"\b(?:M\.?Tech|M\.?E\.?)\b", re.IGNORECASE),
        re.compile(r"\bAssociate(?:'?s)?\s+(?:of|in)\s+\w+", re.IGNORECASE),
        re.compile(r"\b(?:B\.?A\.?|Bachelor\s+of\s+Arts)\b", re.IGNORECASE),
        re.compile(r"\b(?:M\.?A\.?|Master\s+of\s+Arts)\b", re.IGNORECASE),
    ]
    CERT_PATTERNS = [
        re.compile(r"\bAWS\s+(?:Certified|Solutions?\s+Architect|Developer|SysOps)\b", re.IGNORECASE),
        re.compile(r"\bAzure\s+(?:Administrator|Developer|Solutions?\s+Architect)\b", re.IGNORECASE),
        re.compile(r"\bGCP\s+(?:Professional|Associate)\s+\w+", re.IGNORECASE),
        re.compile(r"\bPMP\b"),
        re.compile(r"\bCSSLP\b"),
        re.compile(r"\bCISSP\b"),
        re.compile(r"\bCCNA\b"),
        re.compile(r"\bCCNP\b"),
        re.compile(r"\bCKA[DS]?\b"),
        re.compile(r"\bScrum\s+Master\b", re.IGNORECASE),
        re.compile(r"\bCSM\b"),
        re.compile(r"\bSAFe\s+\w+", re.IGNORECASE),
        re.compile(r"\bISTQB\b", re.IGNORECASE),
        re.compile(r"\bCompTIA\s+\w+", re.IGNORECASE),
        re.compile(r"\bCertified\s+\w+(?:\s+\w+){0,3}", re.IGNORECASE),
    ]
    JOB_TITLE_PATTERNS = [
        re.compile(
            r"\b(?:Senior|Junior|Lead|Principal|Staff|Chief|Head|VP|Director)\s+"
            r"(?:Software|Data|Machine\s+Learning|DevOps|Cloud|Full[\s-]?Stack|Front[\s-]?End|"
            r"Back[\s-]?End|Mobile|QA|Test|Security|Network|Systems?|Database|UI/UX|Product|"
            r"Project|Program|Engineering|Technical|Solutions?)\s*"
            r"(?:Engineer|Developer|Architect|Manager|Analyst|Scientist|Designer|Administrator|"
            r"Consultant|Specialist|Lead|Officer|Intern)?\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"\b(?:Software|Data|Machine\s+Learning|DevOps|Cloud|Full[\s-]?Stack|Front[\s-]?End|"
            r"Back[\s-]?End|Mobile|QA|Test|Security|Network|Systems?|Database|UI/UX|Product|"
            r"Project|Program|Engineering|Technical|Solutions?)\s+"
            r"(?:Engineer|Developer|Architect|Manager|Analyst|Scientist|Designer|Administrator|"
            r"Consultant|Specialist|Lead|Officer|Intern)\b",
            re.IGNORECASE,
        ),
        re.compile(r"\bCTO\b|\bCIO\b|\bVP\s+of\s+Engineering\b", re.IGNORECASE),
    ]

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        try:
            self.nlp = spacy.load(spacy_model)
        except OSError:
            from spacy.cli import download
            download(spacy_model)
            self.nlp = spacy.load(spacy_model)

        self.section_classifier = SectionClassifier()
        self.date_normalizer = DateNormalizer()
        self.skill_taxonomy = SkillTaxonomy()

    def extract_all(self, text: str) -> Dict[str, Any]:
        sections = self.section_classifier.classify(text)
        doc = self.nlp(text)

        contact = self._extract_contact(text, doc, sections.get("header", ""))
        skills = self._extract_skills(text, sections.get("skills", ""))
        education = self._extract_education(sections.get("education", ""), doc)
        experience = self._extract_experience(sections.get("experience", ""), doc)
        certifications = self._extract_certifications(text, sections.get("certifications", ""))
        summary = self._extract_summary(sections.get("summary", ""), sections.get("header", ""))

        date_ranges = []
        for exp in experience:
            if exp.get("start_date") and exp.get("end_date"):
                date_ranges.append((exp["start_date"], exp["end_date"]))

        total_years = self.date_normalizer.calculate_total_experience(date_ranges)
        exp_level = self.date_normalizer.determine_experience_level(total_years)

        return {
            "candidate_name": contact.get("name"),
            "candidate_email": contact.get("email"),
            "candidate_phone": contact.get("phone"),
            "links": contact.get("links", []),
            "summary": summary,
            "skills": skills,
            "education": education,
            "experience": experience,
            "certifications": certifications,
            "years_of_experience": total_years,
            "experience_level": exp_level,
            "sections_found": list(sections.keys()),
        }

    def _extract_contact(self, text: str, doc: Doc, header: str) -> Dict[str, Any]:
        contact: Dict[str, Any] = {"links": []}

        emails = self.EMAIL_PATTERN.findall(text)
        if emails:
            contact["email"] = emails[0]

        phones = self.PHONE_PATTERN.findall(text)
        if phones:
            cleaned = re.sub(r"[^\d+\-() ]", "", phones[0]).strip()
            if len(re.sub(r"\D", "", cleaned)) >= 7:
                contact["phone"] = cleaned

        urls = self.URL_PATTERN.findall(text)
        contact["links"] = urls

        name = self._extract_name(doc, header)
        if name:
            contact["name"] = name

        return contact

    def _extract_name(self, doc: Doc, header: str) -> Optional[str]:
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                name = ent.text.strip()
                if 2 <= len(name.split()) <= 4 and not any(c.isdigit() for c in name):
                    return name

        if header:
            first_line = header.split("\n")[0].strip()
            first_line = re.sub(r"[^a-zA-Z\s\.\'-]", "", first_line).strip()
            words = first_line.split()
            if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w):
                return first_line

        return None

    def _extract_skills(self, full_text: str, skills_section: str) -> List[Dict[str, Any]]:
        found_skills = set()

        text_to_search = skills_section if skills_section else full_text
        taxonomy_matches = self.skill_taxonomy.find_skills(text_to_search)
        for skill_name, category in taxonomy_matches:
            found_skills.add((skill_name, category))

        if skills_section:
            lines = skills_section.split("\n")
            for line in lines:
                line = re.sub(r"^[\s\-*•]+", "", line).strip()
                if not line:
                    continue
                parts = re.split(r"[,;|•·]", line)
                for part in parts:
                    skill = part.strip().rstrip(":").strip()
                    if skill and 1 < len(skill) < 50 and not skill[0].isdigit():
                        matched = self.skill_taxonomy.match_skill(skill)
                        if matched:
                            found_skills.add(matched)

        result = []
        seen = set()
        for name, category in found_skills:
            key = name.lower()
            if key not in seen:
                seen.add(key)
                result.append({"name": name, "category": category})

        return sorted(result, key=lambda x: x["name"])

    def _extract_education(self, edu_section: str, doc: Doc) -> List[Dict[str, Any]]:
        if not edu_section:
            return []

        entries = []
        lines = edu_section.split("\n")
        current_entry: Dict[str, Any] = {}

        for line in lines:
            line = line.strip()
            if not line:
                if current_entry:
                    entries.append(current_entry)
                    current_entry = {}
                continue

            degree_found = None
            for pattern in self.DEGREE_PATTERNS:
                match = pattern.search(line)
                if match:
                    degree_found = match.group()
                    break

            if degree_found:
                if current_entry and current_entry.get("degree"):
                    entries.append(current_entry)
                    current_entry = {}
                current_entry["degree"] = degree_found.strip()

                remainder = line.replace(degree_found, "").strip(" -–—,|")
                if remainder and "field" not in current_entry:
                    field = re.sub(r"^\s*(?:in|of)\s+", "", remainder, flags=re.IGNORECASE).strip()
                    if field and len(field) > 2:
                        current_entry["field"] = field

            date_ranges = self.date_normalizer.extract_date_ranges(line)
            if date_ranges:
                current_entry["start_date"] = date_ranges[0][0]
                current_entry["end_date"] = date_ranges[0][1]
            else:
                year_match = re.search(r"\b(19|20)\d{2}\b", line)
                if year_match and "end_date" not in current_entry:
                    current_entry["end_date"] = year_match.group()

            gpa_match = re.search(
                r"(?:GPA|CGPA|Grade)[:\s]*(\d+\.?\d*)\s*/?\s*(\d+\.?\d*)?",
                line, re.IGNORECASE,
            )
            if gpa_match:
                gpa_val = float(gpa_match.group(1))
                scale = float(gpa_match.group(2)) if gpa_match.group(2) else 4.0
                if scale > 0:
                    normalized = gpa_val if scale <= 4.0 else (gpa_val / scale) * 4.0
                    current_entry["gpa"] = round(normalized, 2)

            line_doc = self.nlp(line)
            for ent in line_doc.ents:
                if ent.label_ == "ORG" and "institution" not in current_entry:
                    if not any(p.search(ent.text) for p in self.DEGREE_PATTERNS):
                        current_entry["institution"] = ent.text

        if current_entry:
            entries.append(current_entry)

        return [e for e in entries if e.get("degree") or e.get("institution")]

    def _extract_experience(self, exp_section: str, doc: Doc) -> List[Dict[str, Any]]:
        if not exp_section:
            return []

        entries = []
        lines = exp_section.split("\n")
        current_entry: Dict[str, Any] = {}
        description_lines: List[str] = []

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if current_entry and current_entry.get("title"):
                    if description_lines:
                        current_entry["description"] = "\n".join(description_lines)
                        description_lines = []
                    entries.append(current_entry)
                    current_entry = {}
                continue

            title_found = None
            for pattern in self.JOB_TITLE_PATTERNS:
                match = pattern.search(stripped)
                if match:
                    title_found = match.group().strip()
                    break

            date_ranges = self.date_normalizer.extract_date_ranges(stripped)

            if title_found and (not current_entry.get("title") or date_ranges):
                if current_entry and current_entry.get("title"):
                    if description_lines:
                        current_entry["description"] = "\n".join(description_lines)
                        description_lines = []
                    entries.append(current_entry)
                    current_entry = {}

                current_entry["title"] = title_found

                if date_ranges:
                    current_entry["start_date"] = date_ranges[0][0]
                    current_entry["end_date"] = date_ranges[0][1]
                    months = self.date_normalizer.calculate_duration_months(
                        date_ranges[0][0], date_ranges[0][1]
                    )
                    current_entry["duration_months"] = months

                line_doc = self.nlp(stripped)
                for ent in line_doc.ents:
                    if ent.label_ == "ORG" and "company" not in current_entry:
                        if ent.text != title_found:
                            current_entry["company"] = ent.text
                    elif ent.label_ == "GPE" and "location" not in current_entry:
                        current_entry["location"] = ent.text

            elif date_ranges and current_entry and not current_entry.get("start_date"):
                current_entry["start_date"] = date_ranges[0][0]
                current_entry["end_date"] = date_ranges[0][1]
                months = self.date_normalizer.calculate_duration_months(
                    date_ranges[0][0], date_ranges[0][1]
                )
                current_entry["duration_months"] = months

            elif current_entry.get("title"):
                clean_line = re.sub(r"^[\s\-*•]+", "", stripped)
                if clean_line:
                    description_lines.append(clean_line)

                    if not current_entry.get("company"):
                        line_doc = self.nlp(stripped)
                        for ent in line_doc.ents:
                            if ent.label_ == "ORG":
                                current_entry["company"] = ent.text
                                break

        if current_entry and current_entry.get("title"):
            if description_lines:
                current_entry["description"] = "\n".join(description_lines)
            entries.append(current_entry)

        return entries

    def _extract_certifications(self, full_text: str, cert_section: str) -> List[Dict[str, Any]]:
        certs = []
        seen = set()

        text_to_search = cert_section if cert_section else full_text

        for pattern in self.CERT_PATTERNS:
            matches = pattern.findall(text_to_search)
            for match in matches:
                cert_name = match.strip()
                if cert_name.lower() not in seen and len(cert_name) > 2:
                    seen.add(cert_name.lower())
                    cert_entry = {"name": cert_name}

                    context_start = max(0, text_to_search.find(cert_name) - 50)
                    context_end = min(len(text_to_search), text_to_search.find(cert_name) + len(cert_name) + 100)
                    context = text_to_search[context_start:context_end]

                    date_ranges = self.date_normalizer.extract_date_ranges(context)
                    if date_ranges:
                        cert_entry["date"] = date_ranges[0][0]

                    certs.append(cert_entry)

        return certs

    def _extract_summary(self, summary_section: str, header_section: str) -> str:
        if summary_section:
            return summary_section.strip()

        if header_section:
            lines = header_section.split("\n")
            summary_lines = []
            for line in lines:
                stripped = line.strip()
                if len(stripped) > 60 and not self.EMAIL_PATTERN.search(stripped):
                    summary_lines.append(stripped)

            if summary_lines:
                return "\n".join(summary_lines[:3])

        return ""
