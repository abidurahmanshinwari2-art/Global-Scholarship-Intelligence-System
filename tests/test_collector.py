"""
Tests for the base collector and example collector.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock

from scraper.app.collectors.base import BaseCollector, CollectorError
from scraper.app.collectors.example import ExampleCollector
from scraper.app.models.scholarship import Scholarship


class TestBaseCollector:
    """Test suite for BaseCollector."""
    
    def test_collector_initialization(self):
        """Test that collector initializes with correct source name."""
        class TestCollector(BaseCollector):
            def collect(self):
                return iter([])
            
            def is_available(self):
                return True
        
        collector = TestCollector("test_source")
        assert collector.source_name == "test_source"
    
    def test_collector_repr(self):
        """Test string representation of collector."""
        class TestCollector(BaseCollector):
            def collect(self):
                return iter([])
            
            def is_available(self):
                return True
        
        collector = TestCollector("my_source")
        assert "my_source" in repr(collector)


class TestExampleCollector:
    """Test suite for ExampleCollector."""
    
    def test_collector_creation(self):
        """Test creating an ExampleCollector instance."""
        collector = ExampleCollector()
        assert collector.source_name == "example_scholarships"
    
    def test_collect_returns_iterator(self):
        """Test that collect returns an iterator of Scholarships."""
        collector = ExampleCollector()
        results = list(collector.collect())
        
        assert len(results) > 0
        assert all(isinstance(s, Scholarship) for s in results)
    
    def test_collected_scholarship_has_required_fields(self):
        """Test that collected scholarship has all required fields."""
        collector = ExampleCollector()
        scholarship = next(collector.collect())
        
        assert scholarship.source == "example_scholarships"
        assert scholarship.title != ""
        assert scholarship.organization != ""
    
    def test_is_available_with_mock(self):
        """Test is_available method with mocked response."""
        collector = ExampleCollector()
        
        with patch.object(collector.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_get.return_value = mock_response
            
            assert collector.is_available() is True
    
    def test_is_available_failure(self):
        """Test is_available returns False on failure."""
        collector = ExampleCollector()
        
        with patch.object(collector.client, 'get') as mock_get:
            mock_get.side_effect = Exception("Connection failed")
            
            assert collector.is_available() is False