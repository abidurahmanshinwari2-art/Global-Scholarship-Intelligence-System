"""
Tests for FastAPI endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from scraper.api.main import app
from scraper.database.connection import Base, get_db


# Create test database
engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Override dependency
app.dependency_overrides[get_db] = override_get_db

# Create tables
Base.metadata.create_all(bind=engine)

# Create test client
client = TestClient(app)


class TestAPI:
    """Test suite for API endpoints."""
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "total_scholarships" in data
    
    def test_create_scholarship(self):
        """Test creating a scholarship."""
        scholarship_data = {
            "source": "test",
            "title": "Test Scholarship",
            "organization": "Test Org",
            "amount": 5000.0,
            "currency": "USD",
            "status": "open"
        }
        
        response = client.post("/scholarships", json=scholarship_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Scholarship"
        assert data["amount"] == 5000.0
        assert "id" in data
    
    def test_get_scholarships(self):
        """Test getting all scholarships."""
        response = client.get("/scholarships")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_scholarship_by_id(self):
        """Test getting specific scholarship."""
        # Create first
        scholarship_data = {
            "source": "test",
            "title": "Test Scholarship",
            "organization": "Test Org"
        }
        create_response = client.post("/scholarships", json=scholarship_data)
        scholarship_id = create_response.json()["id"]
        
        # Get by ID
        response = client.get(f"/scholarships/{scholarship_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == scholarship_id
        assert data["title"] == "Test Scholarship"
    
    def test_get_scholarship_not_found(self):
        """Test getting non-existent scholarship."""
        response = client.get("/scholarships/9999")
        assert response.status_code == 404
    
    def test_update_scholarship(self):
        """Test updating a scholarship."""
        # Create first
        scholarship_data = {
            "source": "test",
            "title": "Original Title",
            "organization": "Test Org"
        }
        create_response = client.post("/scholarships", json=scholarship_data)
        scholarship_id = create_response.json()["id"]
        
        # Update
        update_data = {"title": "Updated Title"}
        response = client.patch(f"/scholarships/{scholarship_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
    
    def test_delete_scholarship(self):
        """Test deleting a scholarship."""
        # Create first
        scholarship_data = {
            "source": "test",
            "title": "To Delete",
            "organization": "Test Org"
        }
        create_response = client.post("/scholarships", json=scholarship_data)
        scholarship_id = create_response.json()["id"]
        
        # Delete
        response = client.delete(f"/scholarships/{scholarship_id}")
        assert response.status_code == 204
        
        # Verify deleted
        get_response = client.get(f"/scholarships/{scholarship_id}")
        assert get_response.status_code == 404
    
    def test_search_scholarships(self):
        """Test searching scholarships."""
        # Create test data
        scholarships = [
            {
                "source": "test",
                "title": "Engineering Scholarship",
                "organization": "Tech University",
                "field_of_study": "Engineering"
            },
            {
                "source": "test",
                "title": "Medical Scholarship",
                "organization": "Health Institute",
                "field_of_study": "Medicine"
            }
        ]
        
        for scholarship in scholarships:
            client.post("/scholarships", json=scholarship)
        
        # Search
        response = client.get("/scholarships/search/?keyword=engineering")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any("Engineering" in s["title"] for s in data)