"""
Tests for the scholarship data model.
"""
import pytest
from datetime import datetime

from scraper.app.models.scholarship import (
    Scholarship,
    FundingType,
    EligibilityLevel,
    ApplicationStatus
)


class TestScholarship:
    """Test suite for Scholarship model."""
    
    def test_create_valid_scholarship(self):
        """Test creating a scholarship with valid data."""
        scholarship = Scholarship(
            source="test_source",
            title="Test Scholarship",
            organization="Test Org"
        )
        
        assert scholarship.title == "Test Scholarship"
        assert scholarship.source == "test_source"
        assert scholarship.status == ApplicationStatus.UNKNOWN
    
    def test_missing_title_raises_error(self):
        """Test that missing title raises ValueError."""
        with pytest.raises(ValueError, match="title is required"):
            Scholarship(source="test", title="")
    
    def test_missing_source_raises_error(self):
        """Test that missing source raises ValueError."""
        with pytest.raises(ValueError, match="Source is required"):
            Scholarship(source="", title="Test")
    
    def test_scholarship_with_all_fields(self):
        """Test creating a fully populated scholarship."""
        deadline = datetime(2026, 12, 31)
        
        scholarship = Scholarship(
            source="fastweb",
            title="Full Ride Scholarship",
            organization="National Foundation",
            description="Comprehensive scholarship covering all costs",
            amount=50000.00,
            funding_type=FundingType.FULL,
            eligibility=EligibilityLevel.UNDERGRADUATE,
            deadline=deadline,
            requirements=["3.5 GPA", "US Citizen"],
            application_url="https://example.com/apply",
            contact_email="info@example.com",
            location="United States",
            status=ApplicationStatus.OPEN
        )
        
        assert scholarship.amount == 50000.00
        assert scholarship.funding_type == FundingType.FULL
        assert scholarship.deadline == deadline
        assert len(scholarship.requirements) == 2
    
    def test_default_timestamps(self):
        """Test that timestamps are auto-generated."""
        scholarship = Scholarship(
            source="test",
            title="Test"
        )
        
        assert scholarship.created_at is not None
        assert scholarship.updated_at is not None
        assert isinstance(scholarship.created_at, datetime)