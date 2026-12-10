"""
Tests for ScholarshipService.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from scraper.database.connection import Base
from scraper.services.scholarship_service import ScholarshipService
from scraper.app.models.scholarship import Scholarship


@pytest.fixture
def db_session():
    """Create a test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def service(db_session):
    """Create a service instance."""
    return ScholarshipService(db_session)


@pytest.fixture
def sample_scholarship():
    """Create a sample scholarship."""
    return Scholarship(
        source="test",
        title="  Test   Scholarship  ",  # With whitespace
        organization="Test Org"
    )


class TestScholarshipService:
    """Test suite for ScholarshipService."""
    
    def test_process_scholarship_creates_new(self, service, sample_scholarship):
        """Test processing a new scholarship."""
        result, is_new = service.process_scholarship(sample_scholarship)
        
        assert is_new is True
        assert result.id is not None
        assert result.title == "Test Scholarship"  # Cleaned
    
    def test_process_scholarship_updates_existing(self, service):
        """Test processing updates existing scholarship."""
        # Create first
        scholarship1 = Scholarship(
            source="test",
            external_id="12345",
            title="Original Title",
            organization="Org"
        )
        result1, is_new1 = service.process_scholarship(scholarship1)
        assert is_new1 is True
        
        # Process again with same external_id
        scholarship2 = Scholarship(
            source="test",
            external_id="12345",
            title="Updated Title",
            organization="Org"
        )
        result2, is_new2 = service.process_scholarship(scholarship2)
        
        assert is_new2 is False
        assert result2.id == result1.id
        assert result2.title == "Updated Title"
    
    def test_process_batch(self, service):
        """Test processing multiple scholarships."""
        scholarships = [
            Scholarship(source="test", title=f"Scholarship {i}", organization="Org")
            for i in range(5)
        ]
        
        results = service.process_batch(scholarships)
        
        assert results["total"] == 5
        assert results["created"] == 5
        assert results["updated"] == 0
        assert results["failed"] == 0
    
    def test_process_batch_with_duplicates(self, service):
        """Test batch processing with duplicates."""
        scholarships = [
            Scholarship(
                source="test",
                external_id="123",
                title="Scholarship 1",
                organization="Org"
            ),
            Scholarship(
                source="test",
                external_id="123",  # Duplicate
                title="Scholarship 1 Updated",
                organization="Org"
            ),
        ]
        
        results = service.process_batch(scholarships)
        
        assert results["created"] == 1
        assert results["updated"] == 1