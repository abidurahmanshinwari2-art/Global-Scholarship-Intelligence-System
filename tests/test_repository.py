"""
Tests for ScholarshipRepository.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from scraper.database.connection import Base
from scraper.database.models import ScholarshipDB
from scraper.database.repository import ScholarshipRepository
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
def repository(db_session):
    """Create a repository instance."""
    return ScholarshipRepository(db_session)


@pytest.fixture
def sample_scholarship():
    """Create a sample scholarship."""
    return Scholarship(
        source="test",
        title="Test Scholarship",
        organization="Test Org"
    )


class TestScholarshipRepository:
    """Test suite for ScholarshipRepository."""
    
    def test_create_scholarship(self, repository, sample_scholarship):
        """Test creating a scholarship."""
        result = repository.create(sample_scholarship)
        
        assert result.id is not None
        assert result.title == "Test Scholarship"
        assert result.source == "test"
    
    def test_get_by_id(self, repository, sample_scholarship):
        """Test getting scholarship by ID."""
        created = repository.create(sample_scholarship)
        retrieved = repository.get_by_id(created.id)
        
        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.title == created.title
    
    def test_get_by_id_not_found(self, repository):
        """Test getting non-existent scholarship."""
        result = repository.get_by_id(9999)
        assert result is None
    
    def test_get_all(self, repository):
        """Test getting all scholarships."""
        # Create multiple scholarships
        for i in range(5):
            scholarship = Scholarship(
                source="test",
                title=f"Scholarship {i}",
                organization="Test Org"
            )
            repository.create(scholarship)
        
        results = repository.get_all(limit=10)
        assert len(results) == 5
    
    def test_get_all_pagination(self, repository):
        """Test pagination."""
        # Create 10 scholarships
        for i in range(10):
            scholarship = Scholarship(
                source="test",
                title=f"Scholarship {i}",
                organization="Test Org"
            )
            repository.create(scholarship)
        
        # Get first page
        page1 = repository.get_all(skip=0, limit=5)
        assert len(page1) == 5
        
        # Get second page
        page2 = repository.get_all(skip=5, limit=5)
        assert len(page2) == 5
        
        # Ensure different results
        assert page1[0].id != page2[0].id
    
    def test_update_scholarship(self, repository, sample_scholarship):
        """Test updating a scholarship."""
        created = repository.create(sample_scholarship)
        
        # Update
        sample_scholarship.title = "Updated Title"
        updated = repository.update(created.id, sample_scholarship)
        
        assert updated.title == "Updated Title"
    
    def test_delete_scholarship(self, repository, sample_scholarship):
        """Test deleting a scholarship."""
        created = repository.create(sample_scholarship)
        
        # Delete
        success = repository.delete(created.id)
        assert success is True
        
        # Verify deleted
        result = repository.get_by_id(created.id)
        assert result is None
    
    def test_search_by_keyword(self, repository):
        """Test searching by keyword."""
        scholarship1 = Scholarship(
            source="test",
            title="Engineering Scholarship",
            organization="Tech University"
        )
        scholarship2 = Scholarship(
            source="test",
            title="Medical Scholarship",
            organization="Health Institute"
        )
        
        repository.create(scholarship1)
        repository.create(scholarship2)
        
        results = repository.search(keyword="engineering")
        assert len(results) == 1
        assert results[0].title == "Engineering Scholarship"
    
    def test_search_by_country(self, repository):
        """Test searching by country."""
        scholarship1 = Scholarship(
            source="test",
            title="US Scholarship",
            organization="Org",
            country="United States"
        )
        scholarship2 = Scholarship(
            source="test",
            title="UK Scholarship",
            organization="Org",
            country="United Kingdom"
        )
        
        repository.create(scholarship1)
        repository.create(scholarship2)
        
        results = repository.search(country="United States")
        assert len(results) == 1
        assert results[0].country == "United States"
    
    def test_find_duplicate_by_source_and_external_id(self, repository):
        """Test finding duplicate by source + external_id."""
        scholarship = Scholarship(
            source="test",
            external_id="12345",
            title="Test",
            organization="Org"
        )
        
        repository.create(scholarship)
        
        # Try to find duplicate
        duplicate_check = Scholarship(
            source="test",
            external_id="12345",
            title="Different Title",
            organization="Different Org"
        )
        
        duplicate = repository.find_duplicate(duplicate_check)
        assert duplicate is not None
        assert duplicate.external_id == "12345"
    
    def test_find_duplicate_by_url(self, repository):
        """Test finding duplicate by application URL."""
        scholarship = Scholarship(
            source="test",
            title="Test",
            organization="Org",
            application_url="https://example.com/apply"
        )
        
        repository.create(scholarship)
        
        # Try to find duplicate with same URL
        duplicate_check = Scholarship(
            source="different",
            title="Different",
            organization="Different",
            application_url="https://example.com/apply"
        )
        
        duplicate = repository.find_duplicate(duplicate_check)
        assert duplicate is not None
    
    def test_count(self, repository):
        """Test counting scholarships."""
        assert repository.count() == 0
        
        for i in range(3):
            scholarship = Scholarship(
                source="test",
                title=f"Scholarship {i}",
                organization="Org"
            )
            repository.create(scholarship)
        
        assert repository.count() == 3