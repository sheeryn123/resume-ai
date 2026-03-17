import re
from typing import Any, Dict, List, Optional, Set

import spacy


class Anonymizer:
    """Anonymize resume data to remove personally identifiable information."""

    GENDER_INDICATORS = {
        "he", "him", "his", "himself",
        "she", "her", "hers", "herself",
        "mr.", "mrs.", "ms.", "miss",
        "father", "mother", "husband", "wife",
        "son", "daughter", "brother", "sister",
        "boyfriend", "girlfriend",
        "paternity", "maternity",
    }

    AGE_PATTERNS = [
        re.compile(r"\b\d{1,2}\s*years?\s*old\b", re.IGNORECASE),
        re.compile(r"\bage[:\s]+\d{1,3}\b", re.IGNORECASE),
        re.compile(r"\bborn\s+(?:in\s+)?\d{4}\b", re.IGNORECASE),
        re.compile(r"\bdate\s+of\s+birth[:\s]+[\d/\-.]+\b", re.IGNORECASE),
        re.compile(r"\bdob[:\s]+[\d/\-.]+\b", re.IGNORECASE),
        re.compile(r"\b(?:19[4-9]\d|200[0-5])\b"),
    ]

    ADDRESS_PATTERNS = [
        re.compile(
            r"\d+\s+[\w\s]+(?:street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|"
            r"lane|ln|court|ct|circle|cir|way|place|pl)\b[,.]?\s*"
            r"(?:[\w\s]+,\s*)?(?:[A-Z]{2}\s+)?\d{5}(?:-\d{4})?",
            re.IGNORECASE,
        ),
        re.compile(r"\b\d{5}(?:-\d{4})?\b"),
        re.compile(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*,\s*[A-Z]{2}\b"),
    ]

    ETHNIC_NAME_INDICATORS = set()

    EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
    PHONE_PATTERN = re.compile(
        r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}"
    )
    URL_PATTERN = re.compile(r"https?://\S+")
    LINKEDIN_PATTERN = re.compile(r"(?:linkedin\.com/in/[\w\-]+)", re.IGNORECASE)

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        try:
            self.nlp = spacy.load(spacy_model)
        except OSError:
            from spacy.cli import download
            download(spacy_model)
            self.nlp = spacy.load(spacy_model)

    def anonymize_text(
        self,
        text: str,
        remove_name: bool = True,
        remove_email: bool = True,
        remove_phone: bool = True,
        remove_address: bool = True,
        remove_age_indicators: bool = True,
        remove_gender_indicators: bool = True,
        custom_patterns: List[str] = None,
    ) -> Dict[str, Any]:
        anonymized = text
        removed_fields = []

        if remove_email:
            emails = self.EMAIL_PATTERN.findall(anonymized)
            if emails:
                for email in emails:
                    anonymized = anonymized.replace(email, "[EMAIL_REDACTED]")
                removed_fields.append("email")

        if remove_phone:
            phones = self.PHONE_PATTERN.findall(anonymized)
            if phones:
                for phone in phones:
                    cleaned = phone.strip()
                    if len(re.sub(r"\D", "", cleaned)) >= 7:
                        anonymized = anonymized.replace(cleaned, "[PHONE_REDACTED]")
                if any(len(re.sub(r"\D", "", p.strip())) >= 7 for p in phones):
                    removed_fields.append("phone")

        if remove_name:
            doc = self.nlp(anonymized)
            person_entities = [ent for ent in doc.ents if ent.label_ == "PERSON"]
            for ent in sorted(person_entities, key=lambda e: e.start_char, reverse=True):
                anonymized = anonymized[:ent.start_char] + "[NAME_REDACTED]" + anonymized[ent.end_char:]
            if person_entities:
                removed_fields.append("name")

        if remove_address:
            for pattern in self.ADDRESS_PATTERNS:
                matches = pattern.findall(anonymized)
                for match in matches:
                    anonymized = anonymized.replace(match, "[ADDRESS_REDACTED]")
                if matches:
                    removed_fields.append("address")
                    break

        if remove_age_indicators:
            for pattern in self.AGE_PATTERNS:
                matches = pattern.findall(anonymized)
                for match in matches:
                    anonymized = anonymized.replace(match, "[AGE_REDACTED]")
                if matches and "age" not in removed_fields:
                    removed_fields.append("age")

        if remove_gender_indicators:
            words = anonymized.split()
            new_words = []
            gender_found = False
            for word in words:
                if word.lower().rstrip(".,;:!?") in self.GENDER_INDICATORS:
                    new_words.append("[GENDER_REDACTED]")
                    gender_found = True
                else:
                    new_words.append(word)
            anonymized = " ".join(new_words)
            if gender_found:
                removed_fields.append("gender_indicators")

        urls = self.URL_PATTERN.findall(anonymized)
        for url in urls:
            anonymized = anonymized.replace(url, "[URL_REDACTED]")

        linkedin = self.LINKEDIN_PATTERN.findall(anonymized)
        for link in linkedin:
            anonymized = anonymized.replace(link, "[LINKEDIN_REDACTED]")

        if custom_patterns:
            for pattern_str in custom_patterns:
                try:
                    pattern = re.compile(pattern_str, re.IGNORECASE)
                    anonymized = pattern.sub("[CUSTOM_REDACTED]", anonymized)
                except re.error:
                    continue

        return {
            "anonymized_text": anonymized,
            "removed_fields": list(set(removed_fields)),
            "original_length": len(text),
            "anonymized_length": len(anonymized),
        }

    def anonymize_structured_data(
        self,
        parsed_data: Dict[str, Any],
        remove_name: bool = True,
        remove_email: bool = True,
        remove_phone: bool = True,
    ) -> Dict[str, Any]:
        anonymized = dict(parsed_data)
        removed = []

        if remove_name and "candidate_name" in anonymized:
            anonymized["candidate_name"] = "[REDACTED]"
            removed.append("name")

        if remove_email and "candidate_email" in anonymized:
            anonymized["candidate_email"] = "[REDACTED]"
            removed.append("email")

        if remove_phone and "candidate_phone" in anonymized:
            anonymized["candidate_phone"] = "[REDACTED]"
            removed.append("phone")

        if "experience" in anonymized and anonymized["experience"]:
            for exp in anonymized["experience"]:
                if "description" in exp:
                    doc = self.nlp(exp["description"])
                    anon_desc = exp["description"]
                    for ent in sorted(doc.ents, key=lambda e: e.start_char, reverse=True):
                        if ent.label_ == "PERSON":
                            anon_desc = anon_desc[:ent.start_char] + "[NAME]" + anon_desc[ent.end_char:]
                    exp["description"] = anon_desc

        if "links" in anonymized:
            anonymized["links"] = ["[REDACTED]" for _ in anonymized.get("links", [])]
            removed.append("links")

        anonymized["_anonymization_applied"] = True
        anonymized["_fields_removed"] = removed
        return anonymized

    def detect_pii(self, text: str) -> Dict[str, List[str]]:
        pii = {}

        emails = self.EMAIL_PATTERN.findall(text)
        if emails:
            pii["emails"] = emails

        phones = self.PHONE_PATTERN.findall(text)
        valid_phones = [p for p in phones if len(re.sub(r"\D", "", p)) >= 7]
        if valid_phones:
            pii["phones"] = valid_phones

        doc = self.nlp(text)
        names = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
        if names:
            pii["names"] = names

        urls = self.URL_PATTERN.findall(text)
        if urls:
            pii["urls"] = urls

        for pattern in self.ADDRESS_PATTERNS:
            addresses = pattern.findall(text)
            if addresses:
                pii["addresses"] = addresses
                break

        return pii
