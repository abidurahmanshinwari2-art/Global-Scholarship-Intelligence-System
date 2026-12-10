"""
Unit tests for the ScholarshipCleaner service.

Tests cover:
- Text normalization
- Country normalization
- Date parsing
- Requirements deduplication
- GPA validation
- Email/URL cleaning
"""
import pytest
from datetime import datetime

from scraper.app.models.scholarship import (
    Scholarship,
    FundingType,
    ApplicationStatus
)
from scraper.utils.cleaner import ScholarshipCleaner, CleaningError


class TestScholarshipCleaner:
    """Test suite for ScholarshipCleaner."""
    
    @pytest.fixture
    def cleaner(self):
        """Fixture providing a ScholarshipCleaner instance."""
        return ScholarshipCleaner()
    
    @pytest.fixture
    def basic_scholarship(self):
        """Fixture providing a basic scholarship for testing."""
        return Scholarship(
            source="test_source",
            title="Test Scholarship",
            organization="Test Org"
        )
    
    def test_clean_basic_scholarship(self, cleaner, basic_scholarship):
        """Test cleaning a basic scholarship."""
        cleaned = cleaner.clean(basic_scholarship)
        
        assert cleaned.title == "Test Scholarship"
        assert cleaned.source == "test_source"
        assert cleaned.organization == "Test Org"
    
    def test_clean_whitespace_in_title(self, cleaner):
        """Test that excessive whitespace is normalized."""
        scholarship = Scholarship(
            source="test",
            title="  Test   Scholarship   ",
            organization="Org"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.title == "Test Scholarship"
    
    def test_clean_multiple_spaces(self, cleaner):
        """Test collapsing multiple spaces."""
        scholarship = Scholarship(
            source="test",
            title="Test    Multiple    Spaces",
            organization="Org"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.title == "Test Multiple Spaces"
    
    def test_normalize_country_usa(self, cleaner):
        """Test normalizing USA variations."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            country="usa"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.country == "United States"
        assert cleaned.country_code == "US"
    
    def test_normalize_country_uk(self, cleaner):
        """Test normalizing UK variations."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            country="Britain"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.country == "United Kingdom"
        assert cleaned.country_code == "GB"
    
    def test_country_code_unknown_country(self, cleaner):
        """Test that unknown countries don't get codes."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            country="Unknown Country"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.country == "Unknown Country"
        assert cleaned.country_code == ""
    
    def test_clean_gpa_valid(self, cleaner):
        """Test cleaning valid GPA."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            minimum_gpa=3.756
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.minimum_gpa == 3.76  # Rounded to 2 decimals
    
    def test_clean_gpa_out_of_range(self, cleaner):
        """Test that out-of-range GPA is set to None."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            minimum_gpa=5.0  # Invalid
        )
        
        # Override validation to create invalid object
        scholarship.minimum_gpa = 5.0
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.minimum_gpa is None
    
    def test_clean_amount_negative(self, cleaner):
        """Test that negative amounts are set to None."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            amount=-1000.0
        )
        
        # Override validation
        scholarship.amount = -1000.0
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.amount is None
    
    def test_clean_amount_rounding(self, cleaner):
        """Test amount rounding to 2 decimals."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            amount=1234.5678
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.amount == 1234.57
    
    def test_clean_requirements_duplicates(self, cleaner):
        """Test removing duplicate requirements."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            requirements=[
                "3.0 GPA",
                "US Citizen",
                "3.0 gpa",  # Duplicate (case-insensitive)
                "US Citizen",  # Exact duplicate
                "Essay required"
            ]
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert len(cleaned.requirements) == 3
        assert "3.0 GPA" in cleaned.requirements
        assert "US Citizen" in cleaned.requirements
        assert "Essay required" in cleaned.requirements
    
    def test_clean_requirements_empty_strings(self, cleaner):
        """Test removing empty requirements."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            requirements=["Valid", "", "  ", "Also Valid"]
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert len(cleaned.requirements) == 2
        assert "Valid" in cleaned.requirements
        assert "Also Valid" in cleaned.requirements
    
    def test_clean_tags_lowercase_and_sort(self, cleaner):
        """Test that tags are lowercased, deduped, and sorted."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            tags=["STEM", "undergraduate", "STEM", "Graduate"]
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.tags == ["graduate", "stem", "undergraduate"]
    
    def test_clean_email_lowercase(self, cleaner):
        """Test email is lowercased."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            contact_email="Test@Example.COM"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.contact_email == "test@example.com"
    
    def test_clean_email_invalid(self, cleaner):
        """Test invalid email is cleared."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            contact_email="not-an-email"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.contact_email == ""
    
    def test_clean_url_whitespace(self, cleaner):
        """Test URL whitespace is stripped."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            application_url="  https://example.com/apply  "
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.application_url == "https://example.com/apply"
    
    def test_clean_phone_formatting(self, cleaner):
        """Test phone number cleaning."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            contact_phone="+1 (555) 123-4567"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        # Should preserve digits, +, -, (), and spaces
        assert "555" in cleaned.contact_phone
        assert "123" in cleaned.contact_phone
    
    def test_clean_currency_uppercase(self, cleaner):
        """Test currency code is uppercased."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            currency="usd"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.currency == "USD"
    
    def test_clean_country_list(self, cleaner):
        """Test cleaning country code list."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            eligible_countries=["us", "  ca  ", "US", "gb"]
        )
        
        cleaned = cleaner.clean(scholarship)
        
        # Should be uppercase, deduped, and sorted
        assert cleaned.eligible_countries == ["CA", "GB", "US"]
    
    def test_updated_at_refreshed(self, cleaner):
        """Test that updated_at is refreshed during cleaning."""
        old_time = datetime(2020, 1, 1)
        scholarship = Scholarship(
            source="test",
            title="Test",
            created_at=old_time,
            updated_at=old_time
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.updated_at > old_time
        assert cleaned.created_at == old_time  # Should not change
    
    def test_clean_preserves_id(self, cleaner):
        """Test that ID is preserved."""
        scholarship = Scholarship(
            id=123,
            source="test",
            title="Test"
        )
        
        cleaned = cleaner.clean(scholarship)
        
        assert cleaned.id == 123
    
    def test_cleaning_invalid_scholarship_raises_error(self, cleaner):
        """Test that invalid scholarships raise CleaningError."""
        # Create a scholarship that will fail validation
        scholarship = Scholarship(
            source="test",
            title=""  # Empty title should fail
        )
        
        # Override to bypass initial validation
        scholarship.title = ""
        
        with pytest.raises(CleaningError):
            cleaner.clean(scholarship)