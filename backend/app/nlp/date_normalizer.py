import re
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple

import dateparser


class DateNormalizer:
    """Normalize and parse dates from resume text, calculate durations."""

    MONTH_NAMES = {
        "jan": 1, "january": 1,
        "feb": 2, "february": 2,
        "mar": 3, "march": 3,
        "apr": 4, "april": 4,
        "may": 5,
        "jun": 6, "june": 6,
        "jul": 7, "july": 7,
        "aug": 8, "august": 8,
        "sep": 9, "sept": 9, "september": 9,
        "oct": 10, "october": 10,
        "nov": 11, "november": 11,
        "dec": 12, "december": 12,
    }

    PRESENT_KEYWORDS = {"present", "current", "now", "today", "ongoing", "till date", "to date"}

    DATE_RANGE_PATTERNS = [
        re.compile(
            r"(\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
            r"aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
            r"[\s,]*\d{4})\s*[-–—to]+\s*"
            r"(\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
            r"aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
            r"[\s,]*\d{4}|present|current|now|today|ongoing)",
            re.IGNORECASE,
        ),
        re.compile(
            r"(\d{1,2}/\d{4})\s*[-–—to]+\s*(\d{1,2}/\d{4}|present|current|now|today|ongoing)",
            re.IGNORECASE,
        ),
        re.compile(
            r"(\d{4})\s*[-–—to]+\s*(\d{4}|present|current|now|today|ongoing)",
            re.IGNORECASE,
        ),
    ]

    def normalize_date(self, date_str: str) -> Optional[date]:
        if not date_str:
            return None

        cleaned = date_str.strip().lower()
        if cleaned in self.PRESENT_KEYWORDS:
            return date.today()

        parsed = dateparser.parse(
            date_str,
            settings={
                "PREFER_DAY_OF_MONTH": "first",
                "PREFER_DATES_FROM": "past",
                "REQUIRE_PARTS": ["year"],
            },
        )

        if parsed:
            return parsed.date()

        year_match = re.search(r"\b(19|20)\d{2}\b", date_str)
        if year_match:
            year = int(year_match.group())
            month_match = None
            for name, num in self.MONTH_NAMES.items():
                if name in cleaned:
                    month_match = num
                    break
            if month_match:
                return date(year, month_match, 1)
            return date(year, 1, 1)

        return None

    def is_present(self, date_str: str) -> bool:
        if not date_str:
            return False
        return date_str.strip().lower() in self.PRESENT_KEYWORDS

    def extract_date_ranges(self, text: str) -> List[Tuple[str, str]]:
        ranges = []
        for pattern in self.DATE_RANGE_PATTERNS:
            matches = pattern.findall(text)
            for match in matches:
                if isinstance(match, tuple) and len(match) >= 2:
                    ranges.append((match[0].strip(), match[1].strip()))
        return ranges

    def calculate_duration_months(self, start_str: str, end_str: str) -> int:
        start = self.normalize_date(start_str)
        if not start:
            return 0

        if self.is_present(end_str):
            end = date.today()
        else:
            end = self.normalize_date(end_str)

        if not end:
            return 0

        if end < start:
            return 0

        months = (end.year - start.year) * 12 + (end.month - start.month)
        return max(months, 1)

    def calculate_total_experience(self, date_ranges: List[Tuple[str, str]]) -> float:
        if not date_ranges:
            return 0.0

        intervals = []
        for start_str, end_str in date_ranges:
            start = self.normalize_date(start_str)
            if self.is_present(end_str):
                end = date.today()
            else:
                end = self.normalize_date(end_str)

            if start and end and end >= start:
                intervals.append((start, end))

        if not intervals:
            return 0.0

        intervals.sort(key=lambda x: x[0])
        merged = [intervals[0]]
        for start, end in intervals[1:]:
            prev_start, prev_end = merged[-1]
            if start <= prev_end:
                merged[-1] = (prev_start, max(prev_end, end))
            else:
                merged.append((start, end))

        total_months = 0
        for start, end in merged:
            total_months += (end.year - start.year) * 12 + (end.month - start.month)

        return round(total_months / 12.0, 1)

    def determine_experience_level(self, years: float) -> str:
        if years < 2:
            return "junior"
        elif years < 5:
            return "mid"
        elif years < 10:
            return "senior"
        else:
            return "lead"

    def format_duration(self, months: int) -> str:
        if months < 1:
            return "Less than 1 month"
        years = months // 12
        remaining_months = months % 12

        parts = []
        if years > 0:
            parts.append(f"{years} year{'s' if years != 1 else ''}")
        if remaining_months > 0:
            parts.append(f"{remaining_months} month{'s' if remaining_months != 1 else ''}")

        return " ".join(parts)
