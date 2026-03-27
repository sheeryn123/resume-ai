import pytest
from app.bias.anonymizer import Anonymizer


@pytest.fixture(scope="module")
def anonymizer():
    return Anonymizer("en_core_web_sm")


class TestAnonymizer:
    def test_anonymize_email(self, anonymizer):
        text = "Contact me at john.doe@gmail.com for more info."
        result = anonymizer.anonymize_text(text, remove_name=False)
        assert "[EMAIL_REDACTED]" in result["anonymized_text"]
        assert "john.doe@gmail.com" not in result["anonymized_text"]

    def test_anonymize_phone(self, anonymizer):
        text = "Call me at +1 (555) 123-4567"
        result = anonymizer.anonymize_text(text, remove_name=False)
        assert "[PHONE_REDACTED]" in result["anonymized_text"]

    def test_anonymize_name(self, anonymizer):
        text = "My name is John Smith and I am a developer."
        result = anonymizer.anonymize_text(text, remove_email=False, remove_phone=False)
        assert "[NAME_REDACTED]" in result["anonymized_text"] or "John Smith" not in result["anonymized_text"]

    def test_anonymize_gender_indicators(self, anonymizer):
        text = "He is a skilled developer. His experience includes Python."
        result = anonymizer.anonymize_text(
            text, remove_name=False, remove_email=False, remove_phone=False
        )
        assert "[GENDER_REDACTED]" in result["anonymized_text"]

    def test_removed_fields_tracking(self, anonymizer):
        text = "John Smith\njohn@email.com\n+1 555-123-4567"
        result = anonymizer.anonymize_text(text)
        assert "email" in result["removed_fields"]

    def test_anonymize_structured_data(self, anonymizer):
        parsed_data = {
            "candidate_name": "John Smith",
            "candidate_email": "john@test.com",
            "candidate_phone": "+1-555-1234",
            "skills": [{"name": "Python"}],
            "experience": [{"title": "Engineer", "description": "Worked with Alice Johnson on ML project"}],
            "links": ["https://linkedin.com/in/johnsmith"],
        }
        result = anonymizer.anonymize_structured_data(parsed_data)
        assert result["candidate_name"] == "[REDACTED]"
        assert result["candidate_email"] == "[REDACTED]"
        assert result["candidate_phone"] == "[REDACTED]"
        assert result["_anonymization_applied"] is True

    def test_detect_pii(self, anonymizer):
        text = "John Smith - john@email.com - +1 555-123-4567 - https://linkedin.com/in/john"
        pii = anonymizer.detect_pii(text)
        assert "emails" in pii
        assert len(pii["emails"]) > 0

    def test_empty_text(self, anonymizer):
        result = anonymizer.anonymize_text("")
        assert result["anonymized_text"] == ""
        assert result["removed_fields"] == []

    def test_no_pii_text(self, anonymizer):
        text = "Experienced in Python and JavaScript development."
        result = anonymizer.anonymize_text(
            text, remove_name=False, remove_email=False, remove_phone=False,
            remove_address=False, remove_age_indicators=False, remove_gender_indicators=False,
        )
        assert result["anonymized_text"] == text

    def test_custom_patterns(self, anonymizer):
        text = "Employee ID: EMP-12345 works in department D-100"
        result = anonymizer.anonymize_text(
            text,
            remove_name=False,
            remove_email=False,
            remove_phone=False,
            custom_patterns=[r"EMP-\d+"],
        )
        assert "[CUSTOM_REDACTED]" in result["anonymized_text"]

    def test_url_anonymization(self, anonymizer):
        text = "My portfolio: https://github.com/johndoe"
        result = anonymizer.anonymize_text(text, remove_name=False, remove_email=False, remove_phone=False)
        assert "https://github.com/johndoe" not in result["anonymized_text"]
